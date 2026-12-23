"""Cycles still from the master file. usage: render.py view ink(0|1)  -> .work/r_<view>_<ink>.png"""
import bpy,sys,os,math; from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__))+'/../'; bpy.ops.wm.open_mainfile(filepath=D+'CryptEmperor_master.blend'); n,ink=sys.argv[1],int(sys.argv[2]); s=bpy.context.scene; S=2/52
az,c,sp,el=dict(front=(0,(0,0,198.5),432,0),side=(90,(0,20,198.5),432,0),back=(180,(0,0,198.5),432,0),tq=(32,(8*math.cos(math.radians(32)),8*math.sin(math.radians(32)),198.5),432,0),skullf=(0,(0,0,320),92,0),skulls=(90,(0,4,320),92,0),chest=(0,(0,0,242),96,0),axe=(0,(68,0,336),150,0),hero=(28,(0,0,196),440,8),herob=(150,(0,0,196),440,14))[n]
for o in bpy.data.collections['INK'].objects: o.hide_render=not ink
a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); c=Vector(c)*S; o=s.camera; o.data.ortho_scale=sp*S; o.location=c+d*40; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); k=s.collection.children['STUDIO'].objects
for l in('Key','Rim'): k[l].rotation_euler.z+=a
s.render.resolution_x=s.render.resolution_y=1400 if n in('hero','herob') else 1000; s.render.threads_mode='FIXED'; s.render.threads=2; s.cycles.samples=24; s.render.filepath=D+f'.work/r_{n}_{ink}.png'; bpy.ops.render.render(write_still=True)
