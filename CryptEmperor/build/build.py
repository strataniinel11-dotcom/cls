"""Builds CryptEmperor_master.blend (meshes, materials, ink outline, skeleton, sheet behind the figure) and exports CryptEmperor.fbx. 1 unit = 1 stud."""
import bpy, numpy as np, os, sys, math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rig as r; from low_names import NAME; from mathutils import Vector
D,W,S=r.D,r.W,r.S; M_='CryptEmperor_'; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.unit_settings.system='NONE'
def coll(n):
    c=bpy.data.collections.get(n)
    if not c: c=bpy.data.collections.new(n); sc.collection.children.link(c)
    return c
[coll(c) for c in('LOW','INK','RIG','REF','STUDIO')]
def nt(m): m.use_nodes=True; return m.node_tree
RO=dict(Skull=.6,Jaw=.6,Crown=.42,Gold=.42,Axe=.5)
def mat(n):
    m=bpy.data.materials.get(M_+n)
    if m: return m
    m=bpy.data.materials.new(M_+n); t=nt(m); b=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0]; c=t.nodes.new('ShaderNodeTexImage'); c.image=bpy.data.images.load(D+f'textures/{M_}{n}_Color.png'); c.location=(-500,250); t.links.new(c.outputs[0],b.inputs['Base Color'])
    k=t.nodes.new('ShaderNodeTexImage'); k.image=bpy.data.images.load(D+f'textures/{M_}{n}_Normal.png'); k.image.colorspace_settings.name='Non-Color'; k.location=(-800,-150); q=t.nodes.new('ShaderNodeNormalMap'); q.location=(-300,-150); t.links.new(k.outputs[0],q.inputs['Color']); t.links.new(q.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=RO.get(n,.82); b.inputs['Specular IOR Level'].default_value=.35 if n in('Crown','Gold','Axe') else .15; m.use_backface_culling=True; return m
def ink():
    m=bpy.data.materials.new(M_+'Ink'); t=nt(m); [t.nodes.remove(x) for x in list(t.nodes)]; N=t.nodes.new; l=t.links.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.005,.0045,.005,1); tr=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); g=N('ShaderNodeNewGeometry'); lp=N('ShaderNodeLightPath'); a=N('ShaderNodeMath'); a.operation='SUBTRACT'; a.inputs[0].default_value=1; b=N('ShaderNodeMath'); b.operation='MULTIPLY'
    l(g.outputs['Backfacing'],a.inputs[1]); l(a.outputs[0],b.inputs[0]); l(lp.outputs['Is Camera Ray'],b.inputs[1]); l(b.outputs[0],mx.inputs[0]); l(tr.outputs[0],mx.inputs[1]); l(e.outputs[0],mx.inputs[2]); l(mx.outputs[0],o.inputs[0]); m.use_backface_culling=True; return m
IM=ink()
ad=bpy.data.armatures.new(M_+'Rig'); rg=bpy.data.objects.new(M_+'Rig',ad); coll('RIG').objects.link(rg); bpy.context.view_layer.objects.active=rg; bpy.ops.object.mode_set(mode='EDIT')
for n,b in r.BONES.items():
    e=ad.edit_bones.new(n); e.head=b['head']*S; e.tail=e.head+Vector((0,0,.16 if n[-1] in '12' and any(f in n for f in r.FN) else .5)); e.roll=0; e.use_deform=n!='Root'
    if b['parent']: e.parent=ad.edit_bones[b['parent']]
bpy.ops.object.mode_set(mode='OBJECT'); rg.show_in_front=True
def skinned(o,Wm):
    for i,b in enumerate(r.NAMES):
        w=Wm[:,i]
        if w.max()<=0: continue
        g=o.vertex_groups.new(name=b); [g.add(np.nonzero(w==x)[0].tolist(),float(x),'REPLACE') for x in np.unique(w[w>0])]
    m=o.modifiers.new('Rig','ARMATURE'); m.object=rg; o.parent=rg
INK=dict(skull=.45,jaw=.4,ribs=.35,armL=.32,armR=.32,leg=.4,crown=.35,gold=.3,axe=.55,collar=.09,mantle=.12,coat=.6,robe=.55,sash=.5)
for g,nm in NAME.items():
    q=np.load(W+f'low_{g}.npz')
    for side in((1,-1) if g=='leg' else (0,)):
        s=-1 if side<0 else 1; v=q['v']*[s,1,1]+[9 if s<0 else 0,0,0]; n=q['n']*[s,1,1]; f=q['f'][:,::s]; od=np.arange(q['f'].size).reshape(-1,3)[:,::s].ravel(); Wm=np.round(r.weights(g,q if s>0 else {**{k:q[k] for k in q.files}},s),2); j=Wm.argmax(1); Wm[np.arange(len(v)),j]+=1-Wm.sum(1); full=M_+({1:'Left',-1:'Right'}[side] if side else '')+nm
        m=bpy.data.meshes.new(full); m.from_pydata((v*S).tolist(),[],f.tolist()); u=m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.clip(q['uv'][od],0,1).astype('f').ravel()); m.shade_smooth(); m.normals_split_custom_set(n[f.ravel()].tolist()); m.materials.append(mat(nm)); o=bpy.data.objects.new(full,m); coll('LOW').objects.link(o); skinned(o,Wm); assert len(m.polygons)==len(f)
        th=np.full(len(v),INK[g])
        if g=='skull': x=np.abs(v[:,0]); th=np.where((np.hypot((x-9)/6.3,(v[:,2]-321.5)/5.6)<1)&(v[:,1]>-20.5)&(v[:,1]<6)|(np.hypot(x/4,(v[:,2]-314)/6)<1)&(v[:,1]>-23.4)&(v[:,1]<2),-.4,th)
        # split normals on hard edges would tear the outline open: average them over points that sit in one place
        _,iv=np.unique(np.round(v/.02).astype(int),axis=0,return_inverse=True); iv=iv.ravel(); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); an=np.zeros((iv.max()+1,3)); fn=fn/np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9)*np.sqrt(np.linalg.norm(fn,axis=1,keepdims=True)); [np.add.at(an,iv[f[:,k]],fn) for k in range(3)]; nl=np.linalg.norm(an,axis=1,keepdims=True); an=np.where(nl>1e-6,an/np.maximum(nl,1e-9),0)[iv]; hn=n if g in('collar','mantle') else an
        h=bpy.data.meshes.new(full+'_Ink'); h.from_pydata(((v+hn*th[:,None])*S).tolist(),[],f[:,::-1].tolist()); h.shade_smooth(); h.materials.append(IM); ho=bpy.data.objects.new(h.name,h); coll('INK').objects.link(ho); skinned(ho,Wm)
i=bpy.data.images.load(D+'ref/sheet.jpg'); w,h=i.size
for n,ax,rot,loc in(('front',251,0,(0,8,0)),('side',516,math.pi/2,(-8,0,0))): e=bpy.data.objects.new('REF_'+n,None); e.empty_display_type='IMAGE'; e.data=i; e.empty_display_size=max(w,h)*S; e.empty_image_offset=(-ax/w,-(h-502.5)/h); e.rotation_euler=(math.pi/2,0,rot); e.location=loc; e.hide_render=True; e.hide_viewport=True; coll('REF').objects.link(e)
w=bpy.data.worlds.new('Studio'); sc.world=w; bg=[x for x in nt(w).nodes if x.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.62
for nme,rot,en,an in(('Key',(48,0,-32),1.3,.35),('Rim',(62,0,165),.7,.5)): l=bpy.data.lights.new(nme,'SUN'); l.energy=en; l.angle=an; o=bpy.data.objects.new(nme,l); o.rotation_euler=[math.radians(a) for a in rot]; coll('STUDIO').objects.link(o)
c=bpy.data.cameras.new('Cam'); c.type='ORTHO'; c.ortho_scale=432*S; o=bpy.data.objects.new('Cam',c); o.location=(0,-40,198.5*S); o.rotation_euler=(math.pi/2,0,0); coll('STUDIO').objects.link(o); sc.camera=o; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.cycles.transparent_max_bounces=48; sc.render.film_transparent=True
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=D+M_+'master.blend',compress=True)
bpy.ops.object.select_all(action='DESELECT'); rg.select_set(True); [o.select_set(True) for o in coll('LOW').objects]
bpy.ops.export_scene.fbx(filepath=D+'CryptEmperor.fbx',use_selection=True,object_types={'ARMATURE','MESH'},global_scale=.01,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='OFF',use_tspace=False,add_leaf_bones=False,use_armature_deform_only=False,bake_anim=False,path_mode='COPY',embed_textures=True)
t=[(o.name[13:],len(o.data.polygons)) for o in coll('LOW').objects]; print('FBX %.1f MB, blend %.1f MB'%(os.path.getsize(D+'CryptEmperor.fbx')/1e6,os.path.getsize(D+M_+'master.blend')/1e6),t,'total',sum(b for _,b in t))
