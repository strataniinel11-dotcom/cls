"""python shot.py out.png az el cx cz span W H [cy] [samples] [noink]  (cx.. in reference pixels; image plane centre)"""
import bpy, sys, math, os
from mathutils import Vector
D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/..')+'/'; S=5/110
a=sys.argv; out=a[1]; az,el,cx,cz,span=map(float,a[2:7]); Wd,H=int(a[7]),int(a[8]); cy=float(a[9]) if len(a)>9 else 0; sm=int(a[10]) if len(a)>10 else 24
bpy.ops.wm.open_mainfile(filepath=D+'Luremaw_master.blend'); s=bpy.context.scene; c=s.camera; c.data.ortho_scale=span*S
z,e=math.radians(az),math.radians(el); d=Vector((math.sin(z)*math.cos(e),-math.cos(z)*math.cos(e),math.sin(e))); c.location=Vector((cx,cy,cz+1.5))*S+d*50; c.data.clip_end=500; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
s.render.resolution_x,s.render.resolution_y=Wd,H; s.cycles.samples=sm; s.render.film_transparent=True; s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('T','4'))
if 'noink' in a: bpy.data.collections['INK'].hide_render=True
s.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
from PIL import Image
i=Image.open(out).convert('RGBA'); b=Image.new('RGBA',i.size,(222,222,222,255)); b.alpha_composite(i); b.convert('RGB').save(out)
