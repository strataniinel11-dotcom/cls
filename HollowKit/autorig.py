"""Gives a model made of loose meshes a skeleton. Used by <Creature>/rig/rig.py:
  build(src, dest folder, Name, joints, skin=[...], rigid={mesh: bone or fn(centre)->bone}, join={new mesh: [old,...]}, spin=True)
joints: {bone: (parent, head, tail)} in studs, front = -Y, +X = the creature's left. 'Left..' bones are mirrored to 'Right..' by themselves."""
import bpy,numpy as np,os
from mathutils import Matrix,Vector
def mirror(J):
    o={}
    for n,(p,h,t) in J.items(): o[n]=(p,h,t)
    for n,(p,h,t) in J.items():
        if n.startswith('Left'): o['Right'+n[4:]]=(('Right'+p[4:]) if p and p.startswith('Left') else p,(-h[0],h[1],h[2]),(-t[0],t[1],t[2]))
    out={}
    def add(n):
        if n in out: return
        if o[n][0]: add(o[n][0])
        out[n]=o[n]
    for n in o: add(n)
    return out
def islands(me):
    p=list(range(len(me.vertices)))
    def f(i):
        while p[i]!=i: p[i]=p[p[i]]; i=p[i]
        return i
    for e in me.edges: a,b=f(e.vertices[0]),f(e.vertices[1]); p[a]=b
    g={}
    for i in range(len(p)): g.setdefault(f(i),[]).append(i)
    return list(g.values())
def seg(P,a,b): d=b-a; u=np.clip(((P-a)@d)/max(d@d,1e-9),0,1); return np.linalg.norm(P-a-u[:,None]*d,axis=1)
def build(src,D,NAME,J,skin,rigid,join={},spin=True,ren=lambda n:n,smooth=3,keep=None,limit=None):
    J=mirror(J); D=os.path.abspath(D)+'/'; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src)); S=bpy.context.scene
    for o in list(bpy.data.objects):
        if o.type!='MESH': bpy.data.objects.remove(o)
    ob=[o for o in bpy.data.objects if o.type=='MESH']; R=Matrix.Rotation(np.pi if spin else 0,4,'Z')
    for o in ob:
        o.hide_set(False); o.hide_viewport=False; o.data=o.data.copy() if o.data.users>1 else o.data; m=R@o.matrix_world; o.parent=None; o.modifiers.clear(); o.vertex_groups.clear(); o.data.transform(m); o.matrix_world=Matrix.Identity(4)
        if m.determinant()<0: o.data.flip_normals()
    C=bpy.data.collections.new('LOW'); S.collection.children.link(C)
    for o in ob:
        for c in list(o.users_collection): c.objects.unlink(o)
        C.objects.link(o)
    ad=bpy.data.armatures.new(NAME+'_Rig'); rg=bpy.data.objects.new(NAME+'_Rig',ad); C.objects.link(rg); bpy.context.view_layer.objects.active=rg; rg.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,h,t) in J.items(): b=ad.edit_bones.new(n); b.head=h; b.tail=t; b.parent=ad.edit_bones[p] if p else None; b.use_deform=n!='Root'
    bpy.ops.object.mode_set(mode='OBJECT'); by={o.name:o for o in ob}
    for n in skin:                                                           # soft flesh: heat weights, then smoothed
        o=by[n]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); rg.select_set(True); bpy.context.view_layer.objects.active=rg; bpy.ops.object.parent_set(type='ARMATURE_AUTO'); nm=list(J); ix={x:i for i,x in enumerate(nm)}; me=o.data; W=np.zeros((len(me.vertices),len(nm))); g=[x.name for x in o.vertex_groups]
        for v in me.vertices:
            for e in v.groups: W[v.index,ix[g[e.group]]]=e.weight
        co=np.array([v.co[:] for v in me.vertices]); bad=W.sum(1)<.05; print(n,'verts',len(W),'without heat',int(bad.sum()))
        if bad.any():
            d=np.stack([seg(co[bad],np.array(h,float),np.array(t,float)) if x!='Root' else np.full(bad.sum(),1e9) for x,(p,h,t) in J.items()],1); q=1/np.maximum(d,.05)**4; q[d>2.2*d.min(1,keepdims=True)]=0; W[bad]=q/q.sum(1,keepdims=True)
        if limit: W=limit(co,W,ix)
        E=np.array([e.vertices[:] for e in me.edges]); dg=np.bincount(E.ravel(),minlength=len(W))[:,None]
        for _ in range(smooth): A=np.zeros_like(W); np.add.at(A,E[:,0],W[E[:,1]]); np.add.at(A,E[:,1],W[E[:,0]]); W=.5*W+.5*A/np.maximum(dg,1)
        k=np.sort(W,1)[:,-4][:,None]; W[W<k]=0; W[W<.015]=0; W/=W.sum(1,keepdims=True); o.vertex_groups.clear(); vg={}
        for j,x in enumerate(nm):
            idx=np.where(W[:,j]>0)[0]
            if len(idx): v=o.vertex_groups.new(name=x); [v.add([int(i)],float(W[i,j]),'REPLACE') for i in idx]
    for n,r in rigid.items():                                                # bone and claw: whole pieces follow one bone
        o=by[n]; V=[v.co[:] for v in o.data.vertices]
        if isinstance(r,str) and r[0]=='=':                                  # '=Body': every loose piece copies the skin under its root, so it stays stuck to soft flesh
            q=by[r[1:]]; Q=np.array([v.co[:] for v in q.data.vertices]); gn=[g.name for g in q.vertex_groups]
            for I in islands(o.data):
                P=np.array([V[i] for i in I]); d=np.linalg.norm(P[:,None]-Q[None],axis=2); near=np.argsort(d.min(0))[:8]; w={}
                for i in near:
                    for e in q.data.vertices[int(i)].groups: w[gn[e.group]]=w.get(gn[e.group],0)+e.weight/8
                w=dict(sorted(w.items(),key=lambda t:-t[1])[:4]); t=sum(w.values()); [(o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add(I,x/t,'REPLACE') for b,x in w.items()]
            continue
        for I in islands(o.data): c=np.mean([V[i] for i in I],0); b=r if isinstance(r,str) else r(c); (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add(I,1.,'REPLACE')
    for o in ob: o.parent=None; o.modifiers.clear(); o.matrix_world=Matrix.Identity(4)
    for new,old in join.items():
        L=[by.pop(x) for x in old]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]; 
        if len(L)>1: bpy.ops.object.join()
        L[0].name=new; by[new]=L[0]
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=rg; rg.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for b in ad.edit_bones: b.use_connect=False
    for b in ad.edit_bones: b.tail=b.head+Vector((0,0,.5)); b.align_roll((0,-1,0))
    bpy.ops.object.mode_set(mode='OBJECT'); T=0
    for n,o in list(by.items()): o.name=ren(o.name); o.data.name=o.name; o.parent=rg; m=o.modifiers.new('Armature','ARMATURE'); m.object=rg; o.data.validate(); q=sum(len(p.vertices)-2 for p in o.data.polygons); T+=q; assert q<=20000,(n,q); assert all(len(v.groups) for v in o.data.vertices),n; print(o.name,q,'tris',len(o.vertex_groups),'bones')
    print('bones',len(ad.bones),'tris',T); bpy.context.preferences.filepaths.save_version=0
    for i in bpy.data.images:
        if i.filepath and i.size[0]: i.filepath=os.path.relpath(bpy.path.abspath(i.filepath),D) and '//'+os.path.relpath(bpy.path.abspath(i.filepath),D)
    bpy.ops.wm.save_as_mainfile(filepath=D+NAME+'_master.blend',compress=True); bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active=rg
    bpy.ops.export_scene.fbx(filepath=D+NAME+'_rigged.fbx',use_selection=True,object_types={'ARMATURE','MESH'},global_scale=1.,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',use_mesh_modifiers=False,mesh_smooth_type='OFF',add_leaf_bones=False,use_armature_deform_only=False,bake_anim=False,path_mode='COPY',embed_textures=True); print('fbx MB',round(os.path.getsize(D+NAME+'_rigged.fbx')/1e6,1))
