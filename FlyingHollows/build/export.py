"""low meshes + textures -> rigged <Name>.blend, <Name>.fbx for Roblox Studio and a .glb for the browser. python export.py name"""
import bpy,sys,os,math,pickle,importlib,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *; import rigs; from mathutils import Vector
def coll(n):
    c=bpy.data.collections.get(n) or bpy.data.collections.new(n)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c
def mat(N,g):
    m=bpy.data.materials.get(f'{N}_{g}')
    if m: return m
    m=bpy.data.materials.new(f'{N}_{g}'); m.use_nodes=True; nt=m.node_tree; b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+f'{N}/textures/{N}_{g}_Color.png',check_existing=True); t.location=(-400,200); nt.links.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62 if g in('Skull','Mask','Jaw','Mandibles') else .85; b.inputs['Specular IOR Level'].default_value=.10; m.use_backface_culling=True; return m
def ink():
    m=bpy.data.materials.new('Ink'); m.use_nodes=True; nt=m.node_tree; [nt.nodes.remove(x) for x in list(nt.nodes)]; N=nt.nodes.new
    o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.0065,.0055,.007,1); t=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); g=N('ShaderNodeNewGeometry'); lp=N('ShaderNodeLightPath'); a=N('ShaderNodeMath'); a.operation='SUBTRACT'; a.inputs[0].default_value=1
    b=N('ShaderNodeMath'); b.operation='MULTIPLY'; L=nt.links.new; L(g.outputs['Backfacing'],a.inputs[1]); L(a.outputs[0],b.inputs[0]); L(lp.outputs['Is Camera Ray'],b.inputs[1]); L(b.outputs[0],mx.inputs[0]); L(t.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); m.use_backface_culling=True; return m
def light(s):
    w=bpy.data.worlds.new('Studio'); s.world=w; w.use_nodes=True; bg=[x for x in w.node_tree.nodes if x.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.86
    for n,rot,en,ang in(('Key',(50,0,-30),.62,.5),('Rim',(60,0,160),.38,.6)): l=bpy.data.lights.new(n,'SUN'); l.energy=en; l.angle=ang; o=bpy.data.objects.new(n,l); o.rotation_euler=[math.radians(a) for a in rot]; coll('STUDIO').objects.link(o)
def gnorm(v,F):
    n=np.zeros_like(v); T=A([(f[0],f[i],f[i+1]) for f in F for i in range(1,len(f)-1)]); c=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); [np.add.at(n,T[:,i],c) for i in range(3)]; _,i=np.unique(np.round(v,3),axis=0,return_inverse=True); i=i.ravel(); a=np.zeros((i.max()+1,3)); np.add.at(a,i,n); return nrm(a[i])
def variants(g,q):
    """paired groups become .L and .R meshes"""
    if not q['pair']: return [(g,q)]
    o=[]; k=0; uv=[]
    for f in q['f']: uv.append(q['uv'][k:k+len(f)][::-1]); k+=len(f)
    m=dict(q); [m.__setitem__(a,q[a]*[-1,1,1]) for a in('v','n','P0')]; m['f']=[f[::-1] for f in q['f']]; m['uv']=np.concatenate(uv); return [(g+'.L',q),(g+'.R',m)]
def main(nm):
    M=importlib.import_module(nm); N=M.NAME; L=pickle.load(open(W+nm+'_low.pkl','rb')); R=getattr(rigs,nm)(); BN=rigs.expand(R); GZ=-min(q['v'][:,2].min() for q in L.values()); OFF=A([0,0,GZ])
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.unit_settings.system='NONE'; [coll(c) for c in('LOW','INK','RIG','STUDIO','REF')]; im=ink()
    ad=bpy.data.armatures.new(N+'_Rig'); rg=bpy.data.objects.new(N+'_Rig',ad); coll('RIG').objects.link(rg); bpy.context.view_layer.objects.active=rg; bpy.ops.object.mode_set(mode='EDIT')
    for b in BN:
        e=ad.edit_bones.new(b['name']); e.head=((b['a']+OFF)*S).tolist(); e.tail=e.head+Vector((0,0,.5)); e.roll=0; e.use_deform=b['name']!='Root'
        if b['parent']: e.parent=ad.edit_bones[b['parent']]; e.use_connect=False
    bpy.ops.object.mode_set(mode='OBJECT'); rg.show_in_front=True; ax={tuple(np.round(np.array(b.matrix_local)[:3,:3].ravel(),3)) for b in ad.bones}; assert len(ax)==1; tot=0; NB=[b['name'] for b in BN]; used=np.zeros(len(NB))
    def bind(o,w):
        for i in np.nonzero(w.max(0)>0)[0]:
            g=o.vertex_groups.new(name=NB[i]); c=w[:,i]
            for val in np.unique(c[c>0]): g.add(np.nonzero(c==val)[0].tolist(),float(val),'REPLACE')
        m=o.modifiers.new('Rig','ARMATURE'); m.object=rg; o.parent=rg; o.matrix_parent_inverse.identity()
    parts=[(f'{N}_{g}',g0,q) for g0,q0 in L.items() for g,q in variants(g0,q0)]; WT=rigs.solve(nm,parts,R,BN)
    for g0,q0 in L.items():
        for g,q in variants(g0,q0):
            full=f'{N}_{g}'; m=bpy.data.meshes.new(full); V=(q['v']+OFF)*S; m.from_pydata(V.tolist(),[],[list(map(int,f)) for f in q['f']]); u=m.uv_layers.new(name='UVMap'); assert len(u.data)==len(q['uv']); u.data.foreach_set('uv',q['uv'].astype('f').ravel()); m.shade_smooth(); m.update()
            vn=np.empty(len(m.loops),'i'); m.loops.foreach_get('vertex_index',vn); fn=np.concatenate([np.repeat(A(p.normal)[None],p.loop_total,0) for p in m.polygons]); ln=q['n'][vn]; need=np.clip(.30-(ln*fn).sum(1),0,None); ln=nrm(ln+fn*need[:,None]*1.25); m.normals_split_custom_set(ln.tolist()); m.materials.append(mat(N,g0)); o=bpy.data.objects.new(full,m); coll('LOW').objects.link(o)
            w=WT[full]; used+=w.sum(0); bind(o,w); t=sum(len(f)-2 for f in q['f']); tot+=t; assert t<20000,(full,t)
            th=np.full(len(V),.62); kv=np.empty(len(V),object)
            for f,k in zip(q['f'],q['kind']): kv[f]=k
            th[np.isin(kv.astype(str),['fang','tooth','vein','spur'])]=.38; th[kv=='maw']=-.3; h=bpy.data.meshes.new(full+'_Ink'); h.from_pydata((V+gnorm(V,q['f'])*th[:,None]*S).tolist(),[],[list(map(int,f[::-1])) for f in q['f']]); h.shade_smooth(); h.materials.append(im); ho=bpy.data.objects.new(h.name,h); coll('INK').objects.link(ho); bind(ho,w)
    print(N,'tris',tot,'bones',len(NB),'unused',[n for n,x in zip(NB,used) if x==0],'height studs',round(max(q['v'][:,2].max()+GZ for q in L.values())*S,2),'span',round(2*max(q['v'][:,0].max() for q in L.values())*S,2),flush=True)
    light(s); s.render.engine='CYCLES'; s.cycles.samples=48; s.cycles.use_denoising=True; s.view_settings.view_transform='Standard'; s.cycles.transparent_max_bounces=32; i=bpy.data.images.load(D+'ref/sheet.jpg',check_existing=True); e=bpy.data.objects.new('REF_sheet',None); e.empty_display_type='IMAGE'; e.data=i; wd,hd=i.size; e.empty_display_size=wd*S; cx=M.CROP[0]+M.X0/M.K; cz=M.CROP[1]+M.Z0/M.K; e.empty_image_offset=(-cx/wd,-(hd-cz)/hd); e.rotation_euler=(math.pi/2,0,0); e.location=(0,120*S,GZ*S); e.hide_render=True; coll('REF').objects.link(e)
    c=bpy.data.cameras.new('Cam'); c.type='ORTHO'; c.ortho_scale=400*S; co=bpy.data.objects.new('Cam',c); co.location=(0,-40,(150+GZ)*S); co.rotation_euler=(math.pi/2,0,0); coll('STUDIO').objects.link(co); s.camera=co
    p=D+f'{N}/{N}'; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=p+'.blend',compress=True); bpy.ops.object.select_all(action='DESELECT'); rg.select_set(True); [o.select_set(True) for o in coll('LOW').objects]
    bpy.ops.export_scene.fbx(filepath=p+'.fbx',use_selection=True,object_types={'ARMATURE','MESH'},global_scale=1.,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',use_mesh_modifiers=False,mesh_smooth_type='OFF',add_leaf_bones=False,use_armature_deform_only=False,bake_anim=False,path_mode='COPY',embed_textures=True)
    bpy.ops.export_scene.gltf(filepath=W+nm+'.glb',export_format='GLB',export_image_format='WEBP',use_selection=True,export_animations=False,export_yup=True); print({x:round(os.path.getsize(f)/1e6,2) for x,f in(('fbx',p+'.fbx'),('blend',p+'.blend'),('glb',W+nm+'.glb'))},flush=True)
if __name__=='__main__': main(sys.argv[1])
