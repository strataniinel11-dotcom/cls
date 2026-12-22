"""Imports Bellwraith.fbx into an empty scene, checks what arrived, poses it with its own skeleton and renders with back faces hidden, as Roblox draws them.
usage: python check_export.py rest|posed azimuth elevation out.png [centre x y z, span in studs]"""
import bpy,sys,os,math,numpy as np
from mathutils import Matrix,Vector
D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/..')+'/'; mode,az,el,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),os.path.abspath(sys.argv[4])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=D+'Bellwraith.fbx'); s=bpy.context.scene; bpy.context.view_layer.update()
rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH']; up=100. if max((o.matrix_world@v.co).z for o in ms for v in o.data.vertices)<1 else 1.
tris=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons); P=np.array([o.matrix_world@v.co for o in ms for v in o.data.vertices])*up
if mode=='rest':
    for o in sorted(ms,key=lambda o:o.name): print('%-28s tris %6d'%(o.name,tris(o)))
    print('bones',len(rg.data.bones),'meshes',len(ms),'tris',sum(map(tris,ms)),'largest',max(map(tris,ms))); print('size studs W D H',(P.max(0)-P.min(0)).round(2),'lowest',P.min(0)[2].round(3))
    print('influences max',max(len([g for g in v.groups if g.weight>0]) for o in ms for v in o.data.vertices),'unweighted',sum(not v.groups for o in ms for v in o.data.vertices)); print('weight sum off',sum(abs(sum(g.weight for g in v.groups)-1)>.01 for o in ms for v in o.data.vertices)); print('images',[(i.name,tuple(i.size),bool(i.packed_file)) for i in bpy.data.images]); print('one uv',all(len(o.data.uv_layers)==1 for o in ms),'materials',all(o.data.materials and o.data.materials[0] for o in ms))
    assert max(map(tris,ms))<20000
for m in bpy.data.materials:
    m.use_nodes=True; n=m.node_tree; im=[x for x in n.nodes if x.type=='TEX_IMAGE']; o=[x for x in n.nodes if x.type=='OUTPUT_MATERIAL'][0]; d=n.nodes.new('ShaderNodeBsdfDiffuse'); t=n.nodes.new('ShaderNodeBsdfTransparent'); x=n.nodes.new('ShaderNodeMixShader'); g=n.nodes.new('ShaderNodeNewGeometry'); n.links.new(im[0].outputs[0],d.inputs[0]); n.links.new(g.outputs['Backfacing'],x.inputs[0]); n.links.new(d.outputs[0],x.inputs[1]); n.links.new(t.outputs[0],x.inputs[2]); n.links.new(x.outputs[0],o.inputs[0])
def turn(name,axis,deg):                                  # rotate a bone about a world axis through its joint
    pb=rg.pose.bones[name]; A_=rg.matrix_world; M=A_@pb.matrix; p=M.to_translation(); pb.matrix=A_.inverted()@(Matrix.Translation(p)@Matrix.Rotation(math.radians(deg),4,axis)@Matrix.Translation(-p)@M); bpy.context.view_layer.update()
if mode=='posed':
    turn('Skull','Z',8); turn('Body','Y',4)
    for i in range(8): t=i*math.pi/4; turn(f'BellFlap{i+1}',Vector((math.cos(t),math.sin(t),0)),-14 if i%2 else 10)
    for p,n,sg in(('LeftFront',9,1),('RightFront',9,-1),('LeftInnerFront',10,-1),('RightSide',7,1),('LeftSide',7,1),('LeftRear',9,-1),('RightInnerRear',9,1)):
        for k in range(1,n+1): turn(f'{p}{k}','Y',sg*(7 if k<4 else -9)); turn(f'{p}{k}','X',5*sg)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.62,.64,.67,1); b.inputs[1].default_value=.9
L=bpy.data.lights.new('l','SUN'); L.energy=2.5; lo=bpy.data.objects.new('l',L); lo.rotation_euler=(.7,.2,-.5); s.collection.objects.link(lo)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; s.render.engine='CYCLES'; s.cycles.samples=12; s.cycles.use_denoising=True; s.render.resolution_x=s.render.resolution_y=800; s.view_settings.view_transform='Standard'
a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); z=[float(q) for q in sys.argv[5:9]] or [0,0,8.1,18]; c.ortho_scale=z[3]/up; c.clip_start=.001; co.location=(Vector(z[:3])+d*60)/up; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.render.filepath=out; bpy.ops.render.render(write_still=True)
