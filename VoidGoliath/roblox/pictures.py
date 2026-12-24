"""Draws the pictures that only the Roblox version needs and copies the shared ones. Run: hxpy pictures.py"""
import os,shutil,math,numpy as np; from PIL import Image,ImageDraw,ImageFilter; from scipy.ndimage import gaussian_filter as G,zoom
H=os.path.dirname(os.path.abspath(__file__)); O=H+'/pictures/'; T=H+'/../../HollowKit/vfx_textures/'; R=np.random.default_rng(7)
for n in('CeroBeam_Core_tile','CeroBeam_Skin_tile','CeroOrb_2x2','GroundCrack','ShockRing','DustBurst_8x8','MistWisp_8x8','NegacionShaft_tile'): shutil.copy(T+n+'.png',O+n+'.png')
def save(n,a,rgb=1.):
    """a: opacity 0..1, rgb: brightness 0..1 or h,w,3"""
    a=np.clip(a,0,1); c=np.clip(np.broadcast_to(np.asarray(rgb,float)[...,None] if np.ndim(rgb)<3 else rgb,a.shape+(3,)),0,1); Image.fromarray((np.dstack([c,a])*255+.5).astype('u1')).save(O+n+'.png',optimize=True)
def load(n): return np.asarray(Image.open(T+n+'.png').convert('RGBA')).astype(float)/255
def noise(h,w,fy,fx,o=4,tile=True):
    """tiling noise: fy, fx = blobs along each side"""
    s=0; k=1.
    for i in range(o): g=R.random((max(2,fy<<i),max(2,fx<<i))); g=np.tile(g,(3,3)); z=zoom(g,(h/(max(2,fy<<i)),w/(max(2,fx<<i))),order=3,mode='nearest'); s=s+k*z[h:2*h,w:2*w]; k*=.5
    return (s-s.min())/np.ptp(s)
def grid(h,w): y,x=np.mgrid[0:h,0:w]; return (y+.5)/h*2-1,(x+.5)/w*2-1
def poly(sz,pts,ss=4): im=Image.new('L',(sz[1]*ss,sz[0]*ss),0); ImageDraw.Draw(im).polygon([(x*ss,y*ss) for x,y in pts],fill=255); return np.asarray(im.resize((sz[1],sz[0]),Image.LANCZOS)).astype(float)/255
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# light that shines out of the cracks
k=load('GroundCrack'); y,x=grid(1024,1024); r=np.hypot(x,y); d=k[...,3]*(1-sm(.02,.22,k[...,:3].max(-1))); core=G(d,1.2); save('CrackGlow',np.clip(core*1.1+G(d,7)*.55,0,1)*(1-sm(.55,1.,r)))
# burnt ground, and the hot edge of it on its own
k=load('Scorch'); hot=np.clip((k[...,0]-k[...,2])*1.6,0,1)*k[...,3]; g=k[...,:3].min(-1)*.55; save('Burnt',k[...,3]*.92,np.dstack([g*1.04,g,g*.98])); save('BurntGlow',np.clip(hot*1.5,0,1))
# pushed air: thin strokes to both sides of a ribbon's middle line (nobody can say which side Studio puts at the top)
h,w=1024,256; y,x=grid(h,w); n=noise(h,w,46,2,4); m=noise(h,w,9,1,3); n2=noise(h,w,40,2,4); e=abs(x+.12*(m-.5)); n=np.where(x>0,n,n2); reach=.16+.80*n**1.4; a=(1-sm(reach-.34,reach,e))*(.30+.70*m)*(.30+.70*sm(.35,.62,n)); save('WaveStreak',a*.95)
# lightning, standing upright: hard-edged strokes with side branches, four shapes joined top to bottom are not needed: one tall bolt
h,w=1024,256; im=Image.new('L',(w*4,h*4),0); D=ImageDraw.Draw(im)
def bolt(p,q,wd,rough,depth):
    P=[np.array(p,float),np.array(q,float)]; s=rough
    for _ in range(6): P=[z for a,b in zip(P,P[1:]) for z in(a,(a+b)/2+np.array([-(b-a)[1],(b-a)[0]])*(R.random()-.5)*s)]+[P[-1]]; s*=.86
    N=len(P)
    for i,(a,b) in enumerate(zip(P,P[1:])): u=i/N; t=wd*(math.sin(math.pi*min(1,u*.94+.05))**.5)*(.65+.6*R.random()); D.line([*(a*4),*(b*4)],fill=255,width=max(2,int(t*4)))
    if depth:
        for f in depth: i=int(f*N); a=P[i]; dr=P[min(N-1,i+3)]-a; dr/=max(1e-6,np.linalg.norm(dr)); sd=R.choice([-1,1]); L=45+55*R.random(); b=a+L*(dr*.8+sd*np.array([-dr[1],dr[0]])*.75); b[0]=np.clip(b[0],12,w-12); bolt(a,b,wd*.5,.45,None)
bolt((128,2),(128,h-2),21,.27,(.18,.34,.52,.63,.8)); a=np.asarray(im.resize((w,h),Image.LANCZOS)).astype(float)/255; save('InkBolt',a)
# impact: four hand-cut stars with hard edges, no soft glow
a=np.zeros((1024,1024))
for c in range(4):
    n=[11,13,10,14][c]; P=[]; base=R.random()*6.28
    for i in range(n): t=base+(i+.55*(R.random()-.5))*2*math.pi/n; L=(150+95*R.random()) if i%2 else (60+90*R.random()); wd=.10+.05*R.random(); P+=[(256+math.cos(t-wd*2.1)*26,256+math.sin(t-wd*2.1)*26),(256+math.cos(t-.035)*L*.55,256+math.sin(t-.035)*L*.55),(256+math.cos(t)*L,256+math.sin(t)*L),(256+math.cos(t+.05)*L*.42,256+math.sin(t+.05)*L*.42)]
    q=poly((512,512),P)
    for i in range(16): t=R.random()*6.28; r0=120+70*R.random(); L=16+42*R.random(); s=.012+.012*R.random(); q=np.maximum(q,poly((512,512),[(256+math.cos(t-s)*r0,256+math.sin(t-s)*r0),(256+math.cos(t)*(r0+L),256+math.sin(t)*(r0+L)),(256+math.cos(t+s)*r0,256+math.sin(t+s)*r0),(256+math.cos(t)*(r0-L*.4),256+math.sin(t)*(r0-L*.4))]))
    a[c//2*512:c//2*512+512,c%2*512:c%2*512+512]=q
save('Impact_2x2',a)
# a spark: thin, sharp, with a bright head at the top
h,w=256,64; y,x=grid(h,w); u=(1-y)/2; hw=.55*np.clip(u,0,1)**.8*np.clip((1-u)/.10,0,1)**.5+.001; save('Spark',np.clip((hw-abs(x))/.10,0,1)*sm(0,.5,u))
# floor warnings
y,x=grid(1024,1024); r=np.hypot(x,y); t=np.arctan2(y,x); px=2/1024; band=lambda a,b:np.clip((r-a)/px/2,0,1)*np.clip((b-r)/px/2,0,1); dash=np.clip((np.abs((t/(2*math.pi)*48)%1-.5)-.17)*14,0,1); notch=sum(np.clip((.045-np.abs(((t-i*math.pi/2+math.pi)%(2*math.pi))-math.pi))/.006,0,1) for i in range(4)); a=band(.955,.985)+band(.905,.922)*dash*.75+notch*band(.86,.955); save('WarnRing',np.clip(a,0,1))
n=noise(1024,1024,12,12,4); hat=.5+.5*np.sin((x+y)*math.pi*34); a=band(-1,.985)*(.26+.42*r**3+.10*(n-.5)+.16*np.clip((hat-.5)*4,0,1)*sm(.25,.9,r)); save('WarnFill',a)
e=np.maximum(abs(x),abs(y)); sq=lambda a,b:np.clip((e-a)/px/2,0,1)*np.clip((b-e)/px/2,0,1); save('WarnLane',sq(.95,.99)+sq(.875,.90)*.45); save('WarnLaneFill',sq(-1,.99)*(.30+.30*e**4+.10*(n-.5)))
# the tongue as a ribbon: round, wet, with a groove down the middle
h,w=512,256; y,x=grid(h,w); n=noise(h,w,24,5,4); c=np.sqrt(np.clip(1-x*x,0,1)); groove=np.exp(-(x/.07)**2); wet=np.exp(-((x+.38)/.09)**2)*sm(.45,.75,noise(h,w,30,3,3)); base=np.array([.60,.20,.235]); q=(.22+.80*c**1.3)*(.78+.38*n)*(1-.55*groove); col=base*q[...,None]+wet[...,None]*np.array([.42,.34,.34]); a=np.clip((1-abs(x))/.03,0,1); save('Tongue_tile',a,col)
f=sorted(os.listdir(O)); W=Image.new('RGB',(5*260,((len(f)+4)//5)*260),(96,100,104))
for i,n in enumerate(f): im=Image.open(O+n).convert('RGBA'); im.thumbnail((250,250)); W.paste(im,(i%5*260,i//5*260),im)
W.save(os.environ.get('SHEET','/tmp/sheet.png')); print(len(f),f)
