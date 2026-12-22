"""Imports one creature's FBX into an empty scene, checks what arrived, poses it with its own skeleton and renders with back faces hidden, as Roblox draws them.
python check_export.py <Name> rest|posed out.png az,el,cx,cy,cz,span ...   (studs)"""
import bpy,sys,os,math,numpy as np
from mathutils import Matrix,Vector
D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/..')+'/'; N,mode,out=sys.argv[1:4]; T=sys.argv[4:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=D+N+'.fbx'); s=bpy.context.scene; bpy.context.view_layer.update()
rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH']; up=100. if max((o.matrix_world@v.co).z for o in ms for v in o.data.vertices)<1 else 1.
tris=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons); P=np.array([o.matrix_world@v.co for o in ms for v in o.data.vertices])*up
if mode=='rest':
    for o in sorted(ms,key=lambda o:o.name):
        e={}
        for p in o.data.polygons:
            for k in p.edge_keys: e[k]=e.get(k,0)+1
        print('%-24s tris %6d  open edges %5d'%(o.name,tris(o),sum(v==1 for v in e.values())))
    print(N,'bones',len(rg.data.bones),'meshes',len(ms),'tris',sum(map(tris,ms)),'largest',max(map(tris,ms)),'size studs W D H',(P.max(0)-P.min(0)).round(2),'lowest',P.min(0)[2].round(3))
    inf=max(len([g for g in v.groups if g.weight>0]) for o in ms for v in o.data.vertices); un=sum(not v.groups for o in ms for v in o.data.vertices); off=sum(abs(sum(g.weight for g in v.groups)-1)>.01 for o in ms for v in o.data.vertices); im=[(i.name,tuple(i.size),bool(i.packed_file)) for i in bpy.data.images]
    print('influences max',inf,'unweighted',un,'weight sum off',off,'images',len(im),'packed',all(q[2] for q in im),'sizes',sorted({q[1] for q in im}),'one uv',all(len(o.data.uv_layers)==1 for o in ms)); assert max(map(tris,ms))<20000 and inf<=4 and un==0 and off==0 and all(q[2] for q in im) and len(im)==len(ms)
for m in bpy.data.materials:
    m.use_nodes=True; n=m.node_tree; im=[x for x in n.nodes if x.type=='TEX_IMAGE']; o=[x for x in n.nodes if x.type=='OUTPUT_MATERIAL'][0]; d=n.nodes.new('ShaderNodeBsdfDiffuse'); t=n.nodes.new('ShaderNodeBsdfTransparent'); x=n.nodes.new('ShaderNodeMixShader'); g=n.nodes.new('ShaderNodeNewGeometry'); n.links.new(im[0].outputs[0],d.inputs[0]); n.links.new(g.outputs['Backfacing'],x.inputs[0]); n.links.new(d.outputs[0],x.inputs[1]); n.links.new(t.outputs[0],x.inputs[2]); n.links.new(x.outputs[0],o.inputs[0])
def turn(name,axis,deg):                                  # rotate a bone about a world axis through its joint
    pb=rg.pose.bones.get(name)
    if pb is None: raise SystemExit('missing bone '+name)
    A_=rg.matrix_world; M=A_@pb.matrix; p=M.to_translation(); pb.matrix=A_.inverted()@(Matrix.Translation(p)@Matrix.Rotation(math.radians(deg),4,axis)@Matrix.Translation(-p)@M); bpy.context.view_layer.update()
WALK=[('Spine','Z',8),('Chest','Z',6),('Head','Z',-16),('LeftUpperArm','X',38),('LeftForearm','X',45),('RightUpperArm','X',-30),('RightUpperArm','Y',22),('RightForearm','X',30),('LeftThigh','X',-32),('LeftShin','X',38),('RightThigh','X',38),('RightShin','X',-46)]
FING=[(f'{s_}Finger{i}{k}','X',24) for s_ in('Left','Right') for i in(1,2,3) for k in 'AB']
POSE=dict(MaskedSentinel=WALK+FING+[('Jaw','X',14)],IronmaskBrute=WALK+[('Jaw','X',12),('LeftFingers','X',-40)],Jestermask=WALK+FING,
 Beastmast=[('Neck','Z',14),('Head','X',-10),('Jaw','X',16),('LeftFrontUpperLeg','X',30),('LeftFrontLowerLeg','X',-46),('RightFrontUpperLeg','X',-22),('LeftHindThigh','X',-24),('RightHindThigh','X',26),('RightHindShin','X',-24),('Tail1','Z',24),('Tail2','Z',26),('Spine','Z',-6)])
if mode=='posed': [turn(*q) for q in POSE[N]]
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.62,.64,.67,1); b.inputs[1].default_value=1.
L=bpy.data.lights.new('l','SUN'); L.energy=2.2; lo=bpy.data.objects.new('l',L); s.collection.objects.link(lo); c=bpy.data.cameras.new('c'); c.type='ORTHO'; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; s.render.engine='CYCLES'; s.cycles.samples=8; s.cycles.use_denoising=True; s.render.resolution_x=s.render.resolution_y=700; s.view_settings.view_transform='Standard'; c.clip_start=.001; ims=[]
from PIL import Image
for i,q in enumerate(T):
    az,el,*z=[float(a) for a in q.split(',')]; a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); c.ortho_scale=z[3]/up; co.location=(Vector(z[:3])+d*60)/up; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); lo.rotation_euler=(.8,0,a-.5); s.render.filepath=f'{os.path.abspath(out)}.{i}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(s.render.filepath).convert('RGB')); os.remove(s.render.filepath)
if ims: o=Image.new('RGB',(700*len(ims),700)); [o.paste(m,(700*i,0)) for i,m in enumerate(ims)]; o.save(out)
