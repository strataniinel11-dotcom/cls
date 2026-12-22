"""Imports Luremaw.fbx into an empty scene, checks what arrived, poses it with the skeleton and renders with back faces hidden, as Roblox draws them."""
import bpy,sys,os,math,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rig as r; from anim_data import S as ST; from mathutils import Matrix,Vector
D=os.path.abspath(r.D)+'/'; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=D+'Luremaw.fbx'); s=bpy.context.scene; bpy.context.view_layer.update()
rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH']; up=100. if max((o.matrix_world@v.co).z for o in ms for v in o.data.vertices)<1 else 1.
P=np.array([o.matrix_world@v.co for o in ms for v in o.data.vertices])*up; print('bones',len(rg.data.bones),'meshes',len(ms),'tris',sum(len(p.vertices)-2 for o in ms for p in o.data.polygons),'largest',max(sum(len(p.vertices)-2 for p in o.data.polygons) for o in ms)); print('size studs W D H',(P.max(0)-P.min(0)).round(2),'lowest',P.min(0)[2].round(3))
print('influences max',max(len([g for g in v.groups if g.weight>0]) for o in ms for v in o.data.vertices),'unweighted',sum(not v.groups for o in ms for v in o.data.vertices)); print('images',[(i.name,tuple(i.size),bool(i.packed_file)) for i in bpy.data.images]); print('uv',all(len(o.data.uv_layers)==1 for o in ms),'mats',all(o.data.materials and o.data.materials[0] for o in ms))
for m in bpy.data.materials:
    m.use_nodes=True; n=m.node_tree; im=[x for x in n.nodes if x.type=='TEX_IMAGE']; out=[x for x in n.nodes if x.type=='OUTPUT_MATERIAL'][0]; d=n.nodes.new('ShaderNodeBsdfDiffuse'); t=n.nodes.new('ShaderNodeBsdfTransparent'); x=n.nodes.new('ShaderNodeMixShader'); g=n.nodes.new('ShaderNodeNewGeometry')
    if im: n.links.new(im[0].outputs[0],d.inputs[0])
    else: print('no image on',m.name)
    n.links.new(g.outputs['Backfacing'],x.inputs[0]); n.links.new(d.outputs[0],x.inputs[1]); n.links.new(t.outputs[0],x.inputs[2]); n.links.new(x.outputs[0],out.inputs[0])
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.64,.67,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
L=bpy.data.lights.new('l','SUN'); L.energy=2.5; lo=bpy.data.objects.new('l',L); lo.rotation_euler=(.7,.2,-.5); s.collection.objects.link(lo)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; s.render.engine='CYCLES'; s.cycles.samples=12; s.cycles.use_denoising=True; s.render.resolution_x=s.render.resolution_y=620; s.view_settings.view_transform='Standard'
def pose(k):
    p,M=r.solve(k); err=0
    if k.get('air'): M=r.world(dict(p,up=p['up']+k['air']))
    A=rg.matrix_world; Ai=A.inverted()
    for n in r.NAMES:                                       # target world motion of the bone, in the imported scene's units
        m=M[n].copy(); m[:3,3]*=r.S/up; pb=rg.pose.bones[n]; pb.matrix=Ai@Matrix(m.tolist())@A@pb.bone.matrix_local; bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); G=r.geo(); q=np.array([o.matrix_world@v.co for o in ms if 'Hand' in o.name and '.L' in o.name for v in o.evaluated_get(dg).data.vertices])*up; t=r.skin(*G['hand.L'],M)*r.S; from scipy.spatial import cKDTree as K; return K(t).query(q)[0].max()
for name,k,az,el in(('rest',None,-28,8),('swipe',ST['swipe'][3],-40,8),('roar',ST['roar'][3],-40,6)):
    if k: print(name,'worst hand error in studs %.4f'%pose(k))
    a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); c.ortho_scale=(18 if not k else 26)/up; c.clip_start=.001; co.location=(Vector((0,-2,8.5))+d*80)/up; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.render.filepath=D+f'.work/rt_{name}.png'; bpy.ops.render.render(write_still=True)
