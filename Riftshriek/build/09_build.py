"""Builds Riftshriek_master.blend (meshes, materials, ink outline, skeleton, sheet behind the figure) and exports Riftshriek.fbx. 1 unit = 1 stud."""
import bpy, numpy as np, os, sys, math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rig as r; from mathutils import Vector
D,W,S=r.D,r.W,r.S; NAME=dict(torso='Torso',arm='Arm',leg='Leg',skull='Skull',jaw='Jaw',wing='Wing'); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.unit_settings.system='NONE'
def coll(n):
    c=bpy.data.collections.get(n)
    if not c: c=bpy.data.collections.new(n); sc.collection.children.link(c)
    return c
[coll(c) for c in('LOW','INK','RIG','REF','STUDIO')]
def nt(m): m.use_nodes=True; return m.node_tree
def mat(n):
    m=bpy.data.materials.get('Riftshriek_'+n)
    if m: return m
    m=bpy.data.materials.new('Riftshriek_'+n); t=nt(m); b=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0]; c=t.nodes.new('ShaderNodeTexImage'); c.image=bpy.data.images.load(D+f'textures/Riftshriek_{n}_Color.png'); c.location=(-500,250); t.links.new(c.outputs[0],b.inputs['Base Color'])
    k=t.nodes.new('ShaderNodeTexImage'); k.image=bpy.data.images.load(D+f'textures/Riftshriek_{n}_Normal.png'); k.image.colorspace_settings.name='Non-Color'; k.location=(-800,-150); q=t.nodes.new('ShaderNodeNormalMap'); q.location=(-300,-150); t.links.new(k.outputs[0],q.inputs['Color']); t.links.new(q.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=.6 if n in('Skull','Jaw') else .78; b.inputs['Specular IOR Level'].default_value=.18; m.use_backface_culling=True; return m
def ink():
    m=bpy.data.materials.new('Riftshriek_Ink'); t=nt(m); [t.nodes.remove(x) for x in list(t.nodes)]; N=t.nodes.new; l=t.links.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.006,.005,.008,1); tr=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); g=N('ShaderNodeNewGeometry'); lp=N('ShaderNodeLightPath'); a=N('ShaderNodeMath'); a.operation='SUBTRACT'; a.inputs[0].default_value=1; b=N('ShaderNodeMath'); b.operation='MULTIPLY'
    l(g.outputs['Backfacing'],a.inputs[1]); l(a.outputs[0],b.inputs[0]); l(lp.outputs['Is Camera Ray'],b.inputs[1]); l(b.outputs[0],mx.inputs[0]); l(tr.outputs[0],mx.inputs[1]); l(e.outputs[0],mx.inputs[2]); l(mx.outputs[0],o.inputs[0]); m.use_backface_culling=True; return m
IM=ink()
ad=bpy.data.armatures.new('Riftshriek_Rig'); rg=bpy.data.objects.new('Riftshriek_Rig',ad); coll('RIG').objects.link(rg); bpy.context.view_layer.objects.active=rg; bpy.ops.object.mode_set(mode='EDIT')
for n,b in r.BONES.items():
    e=ad.edit_bones.new(n); e.head=b['head']*S; e.tail=e.head+Vector((0,0,.22 if n[-1] in '12' and 'Wing' not in n else .5)); e.roll=0; e.use_deform=n!='Root'
    if b['parent']: e.parent=ad.edit_bones[b['parent']]
bpy.ops.object.mode_set(mode='OBJECT'); rg.show_in_front=True
def skinned(o,Wm):
    for i,b in enumerate(r.NAMES):
        w=Wm[:,i]
        if w.max()<=0: continue
        g=o.vertex_groups.new(name=b); [g.add(np.nonzero(w==x)[0].tolist(),float(x),'REPLACE') for x in np.unique(w[w>0])]
    m=o.modifiers.new('Rig','ARMATURE'); m.object=rg; o.parent=rg
for g,nm in NAME.items():
    q=np.load(W+f'low_{g}.npz'); ls,lv=q['ls'],q['lv']
    for side in((1,-1) if g in('arm','leg','wing') else (0,)):
        s=-1 if side<0 else 1; v=q['v']*[s,1,1]; n=q['n']*[s,1,1]; F=[np.arange(a,b)[::s] for a,b in zip(ls[:-1],ls[1:])]; od=np.concatenate(F); faces=[lv[f].tolist() for f in F]; Wm=np.round(r.weights(g,q,s),2); j=Wm.argmax(1); Wm[np.arange(len(v)),j]+=1-Wm.sum(1); full='Riftshriek_'+({1:'Left',-1:'Right'}[side] if side else '')+nm
        m=bpy.data.meshes.new(full); m.from_pydata((v*S).tolist(),[],faces); u=m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',q['uv'][od].astype('f').ravel()); m.shade_smooth(); m.normals_split_custom_set(n[lv[od]].tolist()); m.materials.append(mat(nm)); o=bpy.data.objects.new(full,m); coll('LOW').objects.link(o); skinned(o,Wm)
        if g=='wing': th=np.full(len(v),.55)
        else:
            kd=np.zeros(len(v),int); [kd.__setitem__(f,k) for f,k in zip(faces,q['kind'])]; th=np.select([kd==4,kd==3,kd==2,kd==10],[.28,.6,.6,.75],1.0)
        if g=='skull':                                                        # no outline hull inside sockets and nostrils
            K=__import__('importlib').import_module('03_skull'); dp=K.FULL(K.loc(q['v']*[1,1,1])); th=np.where((kd==10)&(dp<-.12),-.45,th)
        if g=='torso': rr=np.hypot(v[:,0],v[:,2]-271); th=np.where((kd==0)&(rr<13.2),.15,th)
        h=bpy.data.meshes.new(full+'_Ink'); h.from_pydata(((v+n*th[:,None])*S).tolist(),[],[f[::-1] for f in faces]); h.shade_smooth(); h.materials.append(IM); ho=bpy.data.objects.new(h.name,h); coll('INK').objects.link(ho); skinned(ho,Wm)
for n,(ax,_) in dict(front=(307-180,0),side=(615-445,0)).items():
    i=bpy.data.images.load(D+f'ref/{n}.png'); w,h=i.size; e=bpy.data.objects.new('REF_'+n,None); e.empty_display_type='IMAGE'; e.data=i; e.empty_display_size=max(w,h)*S; e.empty_image_offset=(-ax/w,-(h-397.5)/h); e.rotation_euler=(math.pi/2,0,0 if n=='front' else math.pi/2); e.location=(0,6,0) if n=='front' else (-6,0,0); e.hide_render=True; coll('REF').objects.link(e)
w=bpy.data.worlds.new('Studio'); sc.world=w; bg=[x for x in nt(w).nodes if x.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.56
for nme,rot,en,an in(('Key',(48,0,-32),1.25,.35),('Rim',(62,0,165),.7,.5)): l=bpy.data.lights.new(nme,'SUN'); l.energy=en; l.angle=an; o=bpy.data.objects.new(nme,l); o.rotation_euler=[math.radians(a) for a in rot]; coll('STUDIO').objects.link(o)
c=bpy.data.cameras.new('Cam'); c.type='ORTHO'; c.ortho_scale=410*S; o=bpy.data.objects.new('Cam',c); o.location=(0,-40,192.5*S); o.rotation_euler=(math.pi/2,0,0); coll('STUDIO').objects.link(o); sc.camera=o; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.cycles.transparent_max_bounces=32; sc.render.film_transparent=True
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=D+'Riftshriek_master.blend',compress=True)
bpy.ops.object.select_all(action='DESELECT'); rg.select_set(True); [o.select_set(True) for o in coll('LOW').objects]
bpy.ops.export_scene.fbx(filepath=D+'Riftshriek.fbx',use_selection=True,object_types={'ARMATURE','MESH'},global_scale=1.0,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',use_mesh_modifiers=False,mesh_smooth_type='OFF',use_tspace=False,add_leaf_bones=False,use_armature_deform_only=False,bake_anim=False,path_mode='COPY',embed_textures=True)
print('FBX %.1f MB, blend %.1f MB'%(os.path.getsize(D+'Riftshriek.fbx')/1e6,os.path.getsize(D+'Riftshriek_master.blend')/1e6),[(o.name,sum(len(p.vertices)-2 for p in o.data.polygons)) for o in coll('LOW').objects])
