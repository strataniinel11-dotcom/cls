"""Reads the exported .fbx back into an empty scene, reports what arrived, bends it with its skeleton into the sheet's flight pose and renders with back faces hidden, as Roblox draws them.
python check.py name out.png [px]"""
import bpy,sys,os,math,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *; import importlib; from mathutils import Matrix,Vector,Euler
# bone: (pitch, turn, lean) in degrees about the shared axes x (creature's left), z (up), y (back); .L is mirrored to .R unless given
POSE=dict(
 seeker=dict(cam=(52,10),rot=dict(Root=(42,0,0),Head=(-30,0,0),Jaw=(20,0,0),**{'WingUpper.L':(-34,0,-16),'WingUpper.R':(-34,0,22),'WingLower.L':(-14,0,-6),'WingFinger1A.L':(0,0,6),'Thigh.L':(-58,0,-4),'Shin.L':(44,0,0),'Foot.L':(-28,0,0),'Thigh.R':(-44,0,4),'Shin.R':(40,0,0),'Foot.R':(-30,0,0),'Tail1':(14,0,0),'Tail2':(8,0,0)})),
 scuttler=dict(cam=(54,10),rot=dict(Root=(58,0,0),Head=(-48,0,0),Abdomen1=(-10,0,0),Abdomen2=(-14,0,0),Abdomen3=(-16,0,0),**{'Mandible.L':(0,0,-10),'WingFore.L':(-62,0,-22),'WingFore.R':(-62,0,30),'WingHind.L':(-40,20,-18),'WingHind.R':(-40,-20,30),'LegFrontA.L':(-54,0,0),'LegFrontB.L':(24,0,0),'LegMidA.L':(-46,0,0),'LegMidB.L':(14,0,0),'LegHindA.L':(-34,0,0),'LegHindB.L':(26,0,0),'Antenna1.L':(-8,0,-6)})),
 drifter=dict(cam=(48,2),rot=dict(Root=(62,0,0),Head=(-46,0,0),**{'Wing1.L':(0,16,0),'Wing2.L':(0,22,0),'Wing3.L':(0,18,0),'Tail2':(8,0,0),'Tail3':(10,0,0),'Tail4':(8,0,0),'Tail5':(-6,0,0),'TentacleA2':(-10,0,0),'TentacleA3':(-12,0,0),'TentacleB2':(12,0,0),'TentacleC2':(-14,0,0)})),
 garg=dict(cam=(50,8),rot=dict(Root=(32,0,0),Chest=(8,0,0),Head=(-32,0,0),Jaw=(4,0,0),**{'WingUpper.L':(-26,0,-10),'WingUpper.R':(-26,0,16),'WingLower.L':(-12,0,-4),'UpperArm.L':(-46,0,-4),'ForeArm.L':(-30,0,0),'UpperArm.R':(-20,0,4),'ForeArm.R':(-46,0,0),'Thigh.L':(-64,0,-6),'Shin.L':(48,0,0),'Foot.L':(-20,0,0),'Thigh.R':(-20,0,6),'Shin.R':(44,0,0),'Tail1':(30,0,0),'Tail2':(14,0,0),'Tail3':(12,0,0)})))
def pose(rg,nm):
    R=dict(POSE[nm]['rot']); 
    for k in list(R):
        if k.endswith('.L') and k[:-1]+'R' not in R: p,t,l=R[k]; R[k[:-1]+'R']=(p,-t,-l)
    for k,(p,t,l) in R.items():
        pb=rg.pose.bones[k]; q=(Matrix.Rotation(math.radians(l),3,'Y')@Matrix.Rotation(math.radians(t),3,'Z')@Matrix.Rotation(math.radians(p),3,'X')); B=pb.bone.matrix_local.to_3x3(); w=rg.matrix_world.to_3x3().normalized(); pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(B.inverted()@w.inverted()@q@w@B).to_quaternion()
    bpy.context.view_layer.update()
def verts(ms): dg=bpy.context.evaluated_depsgraph_get(); return np.concatenate([(lambda e:np.array([e.matrix_world@v.co for v in e.data.vertices]))(o.evaluated_get(dg)) for o in ms])
def main(nm,out,px=700):
    N=importlib.import_module(nm).NAME; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=D+f'{N}/{N}.fbx'); s=bpy.context.scene; bpy.context.view_layer.update()
    rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH']; P=verts(ms); up=100. if P[:,2].max()<1 else 1.; P*=up; tr={o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in ms}
    print(N,'| bones',len(rg.data.bones),'meshes',len(ms),'tris',sum(tr.values()),'largest',max(tr.values()),'| size studs',(P.max(0)-P.min(0)).round(2),'lowest',P.min(0)[2].round(3),'| influences max',max(sum(g.weight>0 for g in v.groups) for o in ms for v in o.data.vertices),'unweighted',sum(not v.groups for o in ms for v in o.data.vertices),'| packed images',sum(bool(i.packed_file) or i.size[0]>0 for i in bpy.data.images),'of',len(ms and {m.name for o in ms for m in o.data.materials}),'| uv ok',all(len(o.data.uv_layers)==1 and max(max(abs(a) for a in d.uv) for d in o.data.uv_layers[0].data)<=1.001 for o in ms),flush=True)
    for m in bpy.data.materials:
        if not m.users: continue
        m.use_nodes=True; n=m.node_tree; im=[x for x in n.nodes if x.type=='TEX_IMAGE']; ou=[x for x in n.nodes if x.type=='OUTPUT_MATERIAL'][0]; d=n.nodes.new('ShaderNodeBsdfDiffuse'); t=n.nodes.new('ShaderNodeBsdfTransparent'); x=n.nodes.new('ShaderNodeMixShader'); g=n.nodes.new('ShaderNodeNewGeometry')
        if im: n.links.new(im[0].outputs[0],d.inputs[0])
        else: print('NO IMAGE',m.name)
        n.links.new(g.outputs['Backfacing'],x.inputs[0]); n.links.new(d.outputs[0],x.inputs[1]); n.links.new(t.outputs[0],x.inputs[2]); n.links.new(x.outputs[0],ou.inputs[0])
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.74,.75,.77,1); w.node_tree.nodes['Background'].inputs[1].default_value=.92; l=bpy.data.lights.new('l','SUN'); l.energy=1.5; l.angle=.3; lo=bpy.data.objects.new('l',l); lo.rotation_euler=(.75,.1,-.55); s.collection.objects.link(lo)
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; s.render.engine='CYCLES'; s.cycles.samples=12; s.cycles.use_denoising=True; s.cycles.transparent_max_bounces=16; s.render.resolution_x=s.render.resolution_y=int(px); s.view_settings.view_transform='Standard'; c.clip_start=.0001; ims=[]
    from PIL import Image
    for name,posed,az,el in(('rest',0,0,0),('flight',1,*POSE[nm]['cam']),('back',1,150,25)):
        if posed: pose(rg,nm)
        P=verts(ms); a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); M=np.array(co.rotation_euler.to_matrix()); q=P@M; lo_,hi=q.min(0),q.max(0); m=(lo_+hi)/2; m[2]=hi[2]+1/up; co.location=(M@m).tolist(); c.ortho_scale=float(max(hi[0]-lo_[0],hi[1]-lo_[1])*1.05); s.render.filepath=W+f'chk_{nm}_{name}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(s.render.filepath).convert('RGB'))
    k=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
    for i in ims: k.paste(i,(x,0)); x+=i.width
    k.save(out)
if __name__=='__main__': main(*sys.argv[1:])
