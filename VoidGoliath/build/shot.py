"""python shot.py <creature> out.png W H  az,el,cx,cy,cz,span ... (sheet pixels) | sheet=0,1  puts the sheet's own view beside each. samples=12  noink=1"""
import bpy,sys,math,importlib; from lib import *; from mathutils import Vector
c=sys.argv[1]; M=importlib.import_module(c); a=[x for x in sys.argv[2:] if '=' not in x]; kw=dict(x.split('=') for x in sys.argv[2:] if '=' in x); out,Wd,Ht=a[0],int(a[1]),int(a[2]); T=a[3:]; cr=[]; S=1/17
for i in kw.get('sheet','').split(','):
    if i=='': continue
    (az,(x0,y0,x1,y1),cx,gz,*mo)=M.VIEWS[int(i)]; el,sc=(mo+[0,1])[:2] if len(mo)>1 else (mo+[0])[:1]+[1]; o=((x0+x1)/2-cx)*sc; w_=max(x1-x0,(y1-y0)*Wd/Ht); T.append(f'{az},{el},{o*math.cos(math.radians(az))},{o*math.sin(math.radians(az))},{(gz-(y0+y1)/2)*sc/math.cos(math.radians(el))},{w_*max(1,Ht/Wd)*sc}'); yy=w_*Ht/Wd/2; cr.append(Image.open(H+'/../ref/sheet.jpg').convert('RGB').crop((round((x0+x1)/2-w_/2),round((y0+y1)/2-yy),round((x0+x1)/2+w_/2),round((y0+y1)/2+yy))).resize((Wd,Ht),3))
bpy.ops.wm.open_mainfile(filepath=H+f'/../{M.NAME}.blend'); s=bpy.context.scene; k=s.camera; k.data.clip_end=500; s.render.resolution_x,s.render.resolution_y=Wd,Ht; s.cycles.samples=int(kw.get('samples',12)); s.render.film_transparent=True; ims=[]; key=bpy.data.objects['Key']
if 'noink' in kw: bpy.data.collections['INK'].hide_render=True
for i,t in enumerate(T):
    az,el,cx,cy,cz,sp=map(float,t.split(',')); z,e=math.radians(az),math.radians(el); d=Vector((math.sin(z)*math.cos(e),-math.cos(z)*math.cos(e),math.sin(e))); k.data.ortho_scale=sp*S; k.location=Vector((cx,cy,cz))*S+d*60; k.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); key.rotation_euler=(math.radians(50),0,math.radians(az-24)); f=f'{out}.{i}.png'; s.render.filepath=os.path.abspath(f); bpy.ops.render.render(write_still=True); q=Image.open(f).convert('RGBA'); b=Image.new('RGBA',q.size,(221,221,221,255)); b.alpha_composite(q); ims.append(b.convert('RGB')); os.remove(f)
n=2 if cr else 1; b=Image.new('RGB',(Wd*len(ims)*n,Ht))
for i,m in enumerate(ims):
    if cr: b.paste(cr[i],(2*i*Wd,0))
    b.paste(m,(n*i*Wd+(n-1)*Wd,0))
b.save(out,quality=93)
