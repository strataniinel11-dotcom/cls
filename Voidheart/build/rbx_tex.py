"""Pictures for the Roblox effects, drawn with the same formulas as the web preview. python3 rbx_tex.py  ->  ../roblox/textures/*.png
Colours in the files are what the eye sees (sRGB). White parts are tinted in Roblox."""
import numpy as np,os,sys
from PIL import Image
from scipy.ndimage import map_coordinates
D=os.path.abspath(os.path.dirname(__file__)+'/..')+'/'; O=D+'roblox/textures/'; os.makedirs(O,exist_ok=True)
T=lambda n:np.asarray(Image.open(D+f'preview/tex/{n}.webp').convert('RGBA')).astype('f')/255
NO=T('noise')[...,:3]
def nz(u,v,c):                                       # repeating noise, bilinear
    h,w=NO.shape[:2]; return map_coordinates(NO[...,c],[(1-np.asarray(v))*h%h,np.asarray(u)*w%w],order=1,mode='grid-wrap')
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); sr=lambda x:np.where(x<.0031308,x*12.92,1.055*np.clip(x,0,None)**(1/2.4)-.055)
mix=lambda a,b,t:np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]; tone=lambda c:sr(np.clip(1-np.exp(-np.asarray(c)*1.15),0,1))
def bleed(rgb,a):                                    # colour runs on under the clear parts, so no dark or white fringe appears
    from scipy.ndimage import distance_transform_edt as E
    i=E(a<.02,return_distances=False,return_indices=True) if (a<.02).any() and (a>=.02).any() else None; return rgb if i is None else rgb[i[0],i[1]]
UP=('Beam','BeamStreak','Glow','Claw','Burn','Molten','RiftLines')
def save(n,rgb,a):
    a=np.clip(a,0,1); rgb=np.broadcast_to(np.asarray(rgb,'f'),a.shape+(3,))
    if n in UP: a=np.rot90(a); rgb=np.rot90(rgb)       # Roblox runs the picture of a Beam from bottom to top
    im=np.dstack([np.clip(bleed(rgb,a),0,1),a]); Image.fromarray((im*255+.5).astype('u1'),'RGBA').save(O+n+'.png',optimize=True); print(n,a.shape,round(float(a.max()),2))
def grid(w,h,x0=-1,x1=1,y0=1,y1=-1): return np.meshgrid(x0+(x1-x0)*(np.arange(w)+.5)/w,y0+(y1-y0)*(np.arange(h)+.5)/h)
# smoke: 64 pictures of a simulated puff, light already on it
for n,src in(('Dust','dust'),('Smoke','mist')):
    t=T(src); t=t.reshape(1024,2,1024,2,4); w=t[...,3:]; c=(t[...,:3]*w).sum((1,3))/np.maximum(w.sum((1,3)),1e-4); a=w.mean((1,3))[...,0]
    lin=np.array([.30,.32,.38])*(.35+.9*c[...,1:2])+np.array([.86,.86,.88])*c[...,:1]**2; k=np.arange(1024)%128; e=np.minimum(k,127-k); e=np.clip(e/5,0,1); save(n,sr(np.clip(lin*1.05,0,1)),ss(.02,1.0,np.clip(a*1.15,0,1))*np.outer(e,e))
# ink burst: black star with a cut white edge, 16 pictures
def ink(u,sd,q):
    x,y=q; r=np.hypot(x,y); an=np.arctan2(y,x)*.15915; n=nz(an*2+sd,.21+sd+0*r,2); m=nz(an*5+sd*2,.7+0*r,2); R=(.34+.62*n**1.5*1.3+.18*m)*(1-.25*u); d=R-r; hole=ss(u*1.15-.05,u*1.15+.05,r/np.maximum(R,1e-3)+.15*m); a=ss(0,.035,d)*hole; rim=ss(.11,.03,d); return rim*(1-u*.6),a
C=np.zeros((1024,1024)); A=C.copy(); g=grid(512,512,-1.06,1.06,1.06,-1.06); half=lambda z:z.reshape(256,2,256,2).mean((1,3))
for i in range(16): rim,a=ink(i/15.5,.137,g); y,x=divmod(i,4); s=np.s_[y*256:y*256+256,x*256:x*256+256]; A[s]=half(a); C[s]=half(rim)
save('Ink',np.repeat((.02+.98*sr(C))[...,None],3,2),A)
# Cero ball: 16 pictures that turn
C=np.zeros((1024,1024,3)); A=np.zeros((1024,1024)); x,y=grid(256,256,-1.10,1.10,1.10,-1.10); r2=x*x+y*y; z=np.sqrt(np.clip(1-r2,0,1)); f=z; X=np.sqrt(1-f*f)
for i in range(16):
    t=i/16.; a=np.arctan2(z,x)*.15915; sw=nz(a*2+y*.8-t,y*.35+t,0); s2=nz(a*3-y*1.3+t,y*.8,2); d=X+(sw-.5)*.34+(s2-.5)*.16
    c=mix(np.broadcast_to([8.5,6.4,6.],d.shape+(3,)),[6.6,.95,.62],ss(.22,.46,d)); c=mix(c,[2.3,.05,.05],ss(.52,.74,d)); c=mix(c,[.03,.002,.006],ss(.80,.93,d)); c=mix(c,[.02,.002,.004],ss(.70,.78,s2)*ss(.25,.5,X)*.9)
    al=ss(1.02,.93,np.sqrt(r2)+.10*(sw-.5)); p,q=divmod(i,4); s=np.s_[p*256:p*256+256,q*256:q*256+256]; C[s]=tone(c); A[s]=al
save('Orb',C,A)
# beam: length runs left to right and repeats, width top to bottom
W,Hh=1024,512; u=(np.arange(W)+.5)/W; v=2*(np.arange(Hh)+.5)/Hh-1; U,VV=np.meshgrid(u,v)
def beamtex(s1,s2,s3):
    a=np.arcsin(np.clip(VV,-1,1))/np.pi*.5; n1=nz(a*2+s1,U*2+s1,1); n2=nz(a*3+s2,U*4+s2,1); n3=nz(a*2+s3,U*3+s3,2); X=np.abs(VV); d=X+(n1-.5)*.34+(n2-.5)*.18
    c=mix(np.broadcast_to([8.5,6.2,5.8],d.shape+(3,)),[6.8,1.05,.62],ss(.34,.50,d)); c=mix(c,[3.,.08,.06],ss(.56,.72,d)); c=mix(c,[.03,.002,.006],ss(.84,.93,d)); b=ss(.055,0,np.abs(n3-.5+.35*(n1-.5)))*ss(.25,.6,X); c=mix(c,[.015,0,.004],b*.85); return c,1-ss(.97,1.03,d+.02)
c,a=beamtex(.1,.3,.6); q1=nz(VV*.55+.4,U*2+.7,2); q2=nz(VV*1.3+.2,U*4+.4,1); q3=nz(VV*2.2+.8,U*9+.1,2); q=q1*.5+q2*.35+q3*.25; q=(q-q.mean())/q.std()   # torn red patches in the white
c=mix(c,[7.2,2.3,1.5],ss(.0,.35,q)*ss(.9,.4,np.abs(VV))); c=mix(c,[4.6,.42,.22],ss(.45,.8,q)*ss(.9,.4,np.abs(VV))); save('Beam',tone(c),a*ss(1,.985,np.abs(VV)))
n1=nz(VV*.25+.3,U*2+.1,1); n2=nz(VV*.6+.7,U*5,2); k=np.exp(-VV**2*5)*ss(.50,.80,n1*.6+n2*.5)*ss(1,.7,np.abs(VV)); save('BeamStreak',[1,1,1],k)
save('Glow',[1,1,1],np.exp(-VV[:128*4:4,:64]**2*5.5)*ss(1,.6,np.abs(VV[::4,:64])))
# claw stroke: thin at both ends, torn, black skin round a pale blade
W,Hh=1024,256; U,VV=np.meshgrid((np.arange(W)+.5)/W,2*(np.arange(Hh)+.5)/Hh-1); x=np.abs(VV); body=ss(0,.66,U)*ss(1.0,.86,U); st=nz(U*.7+.2,VV*.05+.2,0); n=nz(U*2.1+.2,.4+VV*.11,1); e=body*1.02-(n-.5)*.24*body; e=np.clip(e,0,.97); aa=.03; al=ss(e+aa,e-aa,x)*ss(0,.03,e); al=np.where(x<e+aa,al,0); c=ss(e*.60+aa,e*.60-aa-.05,x+.22*(st-.5))*(.72+.35*st); save('Claw',np.repeat(sr(np.clip(c,.012,1))[...,None],3,2),al)
# plain stone, grey, so it takes the colour of the floor it breaks out of
k=T("dirt")[...,:3].mean(2); k=(k-k.mean())/k.std(); save("Stone",np.repeat(np.clip(.74+.12*k,.25,1)[...,None],3,2),np.ones_like(k))
# broken ground
k=T('crack'); g=np.linspace(-1,1,1024); r=np.hypot(*np.meshgrid(g,g)); di=np.array([.30,.295,.28])*(.14+k[...,1:2]**1.5*2.6); c=mix(di*(1-.5*k[...,2:3])+np.array([.42,.41,.385])*(.55+k[...,1:2]*.9)*.5*k[...,2:3],[.006,.005,.004],ss(.12,.7,k[...,0])); save('Crack',sr(np.clip(c,0,1)),k[...,3]*ss(1,.94,r))
# ring of pushed air on the ground: dark body for alpha, pale edge
q=grid(1024,1024); r=np.hypot(*q); an=np.arctan2(q[1],q[0])*.15915; life=.12; s=nz(r*.35-life*.3,an*3,0); n=nz(an*4,life*.3+0*r,2); e=ss(.45,.98,r)*ss(1,.985,r-.03*n); al=ss(.35+life*.5,.6+life*.5,s*.7+e*.5)*e; ed=np.exp(-((r-.955-.02*n)/.012)**2)*(r<1); save('Ring',np.repeat(sr(np.clip(.02+ed*.95,0,1))[...,None],3,2),np.clip(al*.8+ed,0,1)*(r<.998))
# thin ring for the roar
r2=r[::2,::2]; an2=an[::2,::2]; n=nz(an2*3,.4+0*r2,1); w=np.exp(-((r2-.86)/.030)**2)+.35*np.exp(-np.clip(.86-r2,0,9)/.10)*(r2<.86); save('AirRing',[1,1,1],w*(.35+.9*n)*(r2<.99))
# trench: dark burn and the molten line on it. length repeats left to right
W,Hh=1024,256; U,VV=np.meshgrid((np.arange(W)+.5)/W,2*(np.arange(Hh)+.5)/Hh-1); n=nz(VV*.35+.2,U,1); b=nz(VV*.9,U*3,2); x=np.abs(VV)+.42*(n-.5); e=ss(.92,.40,x)*ss(1,.9,np.abs(VV)); save('Burn',sr(np.array([.010,.007,.007])),e*.9)
ln=ss(.17,.02,x-.06*b); ve=ss(.62,.80,b)*ss(.75,.3,x); c=mix(np.broadcast_to([2.3,.10,.04],x.shape+(3,)),[7.,2.6,1.7],ss(.12,0,x)); save('Molten',tone(c),np.clip(ln+ve*.7,0,1)*e)
# spark, and the pale lines that run through the dark of the rift
x,y=grid(256,256); y=y*.5+.5; w=np.clip((1-y)/.55,0.02,1)**.6*(.30+.70*y); x=x*10/w; save('Spark',[1,1,1],np.exp(-x*x*2.4)*ss(0,.55,y)*ss(1,.96,y))   # a flame: thin tail, pointed head
x,y=grid(512,512); y=y*.5+.5; x=x*30; save('Streak',[1,1,1],np.exp(-x*x*2.2)*ss(0,.7,y)*ss(1,.93,y))
U,VV=np.meshgrid((np.arange(1024)+.5)/1024,(np.arange(256)+.5)/256); a=nz(U*1,VV*3,0); b=nz(U*1+.3,VV*7+.4,2); save('RiftLines',[1,1,1],.55*ss(.60,.92,a)+.6*ss(.70,.88,b))
