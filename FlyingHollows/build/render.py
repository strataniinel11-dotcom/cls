"""Final renders of <Name>.blend, with its ink line: rest pose from the front and the flight pose. python render.py name; python render.py board"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *; import importlib; ALL=('seeker','scuttler','drifter','garg')
def one(nm):
    import bpy,math,check; from mathutils import Vector
    N=importlib.import_module(nm).NAME; bpy.ops.wm.open_mainfile(filepath=D+f'{N}/{N}.blend'); s=bpy.context.scene; rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; rg.hide_render=True; ms=list(bpy.data.collections['LOW'].objects); s.cycles.samples=24; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; co=s.camera; c=co.data
    for tag,az,el,px in(('front',0,0,1000),('flight',*check.POSE[nm]['cam'],760)):
        if tag=='flight': check.pose(rg,nm)
        P=check.verts(ms); a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); M=np.array(co.rotation_euler.to_matrix()); q=P@M; lo,hi=q.min(0),q.max(0); m=(lo+hi)/2; m[2]=hi[2]+5; co.location=(M@m).tolist(); w,h=(hi-lo)[:2]*1.03; c.ortho_scale=float(max(w,h)); k=px/18.; s.render.resolution_x=int(w*k); s.render.resolution_y=int(h*k); s.render.filepath=W+f'fin_{nm}_{tag}.png'; bpy.ops.render.render(write_still=True)
def board():
    from PIL import Image,ImageDraw,ImageFont; ref=Image.open(D+'ref/sheet.jpg'); K=2; w=1344*K; top=ref.crop((0,140,1344,560)).resize((w,420*K),3); H=425*K; im=Image.new('RGB',(w,420*K+H),(222,222,222)); im.paste(top,(0,0)); T={'seeker':('WINGED SEEKER',(200,290),(330,415)),'scuttler':('SKY SCUTTLER',(516,286),(618,412)),'drifter':('AERIAL DRIFTER',(812,339),(930,415)),'garg':('GARG-FLYER',(1126,277),(1268,415))}; oy=420*K-140*K+16
    for nm,(t,c0,c1) in T.items():
        for tag,c,sc in(('front',c0,1),('flight',c1,1)):
            i=Image.open(W+f'fin_{nm}_{tag}.png'); wid={('seeker','front'):352,('scuttler','front'):250,('drifter','front'):294,('garg','front'):384,('seeker','flight'):150,('scuttler','flight'):118,('drifter','flight'):150,('garg','flight'):132}[nm,tag]*K; i=i.resize((wid,int(i.height*wid/i.width)),3); im.paste(i,(c[0]*K-wid//2,oy+(c[1]+(48 if tag=='flight' else 0))*K-i.height//2),i)
    d=ImageDraw.Draw(im); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26); d.rectangle((0,420*K,w,420*K+4),fill=(120,120,125)); d.text((20,8),'YOUR SHEET',fill=(60,60,64),font=f); d.text((20,420*K+18),'3D MODELS (Blender render)',fill=(60,60,64),font=f); im.save(D+'FlyingHollows_review.png')
if __name__=='__main__': board() if sys.argv[1]=='board' else one(sys.argv[1])
