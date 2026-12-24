"""Sheet above, model below, same camera scale. usage: render.py view(front|side|back|tq|skullf|skulls|chest) ink(0|1)"""
import bpy,sys,os,math; from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__))+'/../'; bpy.ops.wm.open_mainfile(filepath=D+'Voidheart_master.blend'); n,ink=sys.argv[1],int(sys.argv[2]); s=bpy.context.scene; S=5/117
az,c,sp=dict(front=(0,(0,0,198),420),side=(90,(0,-27.5,198),420),back=(180,(-.5,0,198),420),tq=(30,(0,0,198),420),maskf=(0,(0,0,335),116),masks=(90,(0,-80,335),116),chest=(0,(0,0,255),112),fur=(180,(0,0,322),160),hero=(-34,(0,-20,200),440),herob=(148,(0,-10,205),440))[n]; el=dict(hero=6,herob=12).get(n,0)
for o in bpy.data.collections['INK'].objects: o.hide_render=not ink
t=bpy.data.materials['Voidheart_Mane'].node_tree; ou=[x for x in t.nodes if x.type=='OUTPUT_MATERIAL'][0]; b_=ou.inputs[0].links[0].from_socket; g_=t.nodes.new('ShaderNodeNewGeometry'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader')     # single-sided, as in the engine: the chest hole stays open
t.links.new(g_.outputs['Backfacing'],mx.inputs[0]); t.links.new(b_,mx.inputs[1]); t.links.new(tr.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],ou.inputs[0])
bpy.context.scene.view_settings.exposure+=.40
a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); c=Vector(c)*S; o=s.camera; o.data.ortho_scale=sp*S; o.location=c+d*60; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); k=s.collection.children['STUDIO'].objects; 
for l in('Key','Rim'): k[l].rotation_euler.z+=a
s.render.resolution_x=s.render.resolution_y=1240; s.render.threads_mode='FIXED'; s.render.threads=2; s.cycles.samples=28; s.render.filepath=D+f'.work/r_{n}_{ink}.png'; bpy.ops.render.render(write_still=True)
