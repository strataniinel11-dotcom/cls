"""Sheet above, model below, same camera scale. usage: 11_render.py view(front|side|back|tq|skullf|skulls|chest) ink(0|1)"""
import bpy,sys,os,math; from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__))+'/../'; bpy.ops.wm.open_mainfile(filepath=D+'Riftshriek_master.blend'); n,ink=sys.argv[1],int(sys.argv[2]); s=bpy.context.scene; S=5/146
az,c,sp=dict(front=(0,(0,0,192.5),410),side=(90,(0,-40,192.5),410),back=(180,(0,0,192.5),410),tq=(28,(0,-20,192.5),410),skullf=(0,(0,0,337),112),skulls=(90,(0,-112,337),112),chest=(0,(0,0,273),92),hero=(-32,(0,-30,200),420),herob=(150,(0,-20,205),420))[n]; el=dict(hero=6,herob=12).get(n,0)
for o in bpy.data.collections['INK'].objects: o.hide_render=not ink
a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); c=Vector(c)*S; o=s.camera; o.data.ortho_scale=sp*S; o.location=c+d*40; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); k=s.collection.children['STUDIO'].objects; 
for l in('Key','Rim'): k[l].rotation_euler.z+=a
s.render.resolution_x=s.render.resolution_y=1000; s.render.threads_mode='FIXED'; s.render.threads=2; s.cycles.samples=28; s.render.filepath=D+f'.work/r_{n}_{ink}.png'; bpy.ops.render.render(write_still=True)
