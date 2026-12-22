"""python shot.py out.png az el cx cy cz span W H [samples] [noink]   (sheet pixels)"""
import bpy,sys,math,os
from mathutils import Vector
D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/..')+'/'; S=5/115.; a=sys.argv; az,el,cx,cy,cz,span=map(float,a[2:8]); bpy.ops.wm.open_mainfile(filepath=D+'Bellwraith_master.blend'); s=bpy.context.scene; c=s.camera; c.data.ortho_scale=span*S; c.data.clip_end=500; z,e=math.radians(az),math.radians(el); d=Vector((math.sin(z)*math.cos(e),-math.cos(z)*math.cos(e),math.sin(e))); c.location=Vector((cx,cy,cz))*S+d*60; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
s.render.resolution_x,s.render.resolution_y=int(a[8]),int(a[9]); s.cycles.samples=int(a[10]) if len(a)>10 else 12; s.render.film_transparent=True
if 'noink' in a: bpy.data.collections['INK'].hide_render=True
s.render.filepath=os.path.abspath(a[1]); bpy.ops.render.render(write_still=True)
from PIL import Image
i=Image.open(a[1]).convert('RGBA'); b=Image.new('RGBA',i.size,(221,221,221,255)); b.alpha_composite(i); b.convert('RGB').save(a[1])
