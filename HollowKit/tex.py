"""VFX textures for Studio, drawn from the same maths as the preview. hxpy tex.py -> vfx_textures/*.png (white or tinted, with alpha)"""
import numpy as np, os; from PIL import Image; H=os.path.dirname(os.path.abspath(__file__)); O=H+'/vfx_textures/'; os.makedirs(O,exist_ok=True)
Nz=np.asarray(Image.open(H+'/web/tex/noise.webp').convert('RGB')).astype(float)/255; n0=Nz.shape[0]
def tx(u,v,c=0):
    x=(u%1)*n0-.5; y=((-v)%1)*n0-.5; i,j=np.floor(x).astype(int),np.floor(y).astype(int); a,b=x-i,y-j; g=lambda p,q:Nz[q%n0,p%n0,c]; return (g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,t:a+(b-a)*t[...,None]
RED=[np.array(x) for x in([.10,.004,.008],[1.7,.05,.06],[5,.55,.35],[8,5,4.2])]
def ramp(h,R=RED): return mix(mix(R[0],R[1],ss(0,.42,h)),mix(R[2],R[3],ss(.72,1.05,h)),ss(.40,.80,h))
aces=lambda x:np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
def out(n,c,a):
    c=aces(np.broadcast_to(c,a.shape+(3,)))**(1/2.2) if np.ndim(c)>1 else np.broadcast_to(c,a.shape+(3,)); im=np.dstack([c,np.clip(a,0,1)]); Image.fromarray((im*255).round().astype('u1'),'RGBA').save(O+n+'.png',optimize=True); print(n,im.shape)
def grid(w,h): x,y=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h); return x,1-y
S=512; x,y=grid(S,S); qx,qy=x*2-1,y*2-1; r=np.hypot(qx,qy); an=np.arctan2(qy,qx)/2/np.pi; W=(1.,1.,1.)
# charge orb, 4 frames
sheet=[]
for k in range(4):
    t=k*.09; R=r*1.55; n=tx(an*2+t*.35,R*.35-t*.9); m=tx(an*3-t*.6,R*.25+t*.4,1); d=R/(1+.55*(n-.5)*.5); ball=ss(1,.93,d) if 0 else 1-ss(.93,1,d); sp=ss(.35,.95,abs(np.sin(an*2*np.pi*2+np.log(np.maximum(R,.02))*3.4-t*9)))*ss(.2,.9,d); h=ball*(1.06-.62*d**1.7-sp*.25+.22*(m-.5)); ink=(1-ss(.94,1.16+.14*n,d))*(1-ball); fl=np.maximum(0,1-R/1.55)**2.2*ss(.9,1,d)*(.4+n); c=ramp(h)*ball[...,None]+RED[1]*fl[...,None]*1.1; a=np.clip(ball+ink*.8+fl*.9,0,1)*(1-ss(.94,1,r)); sheet.append((c/np.maximum(a,.05)[...,None],a))
c=np.vstack([np.hstack([sheet[0][0],sheet[1][0]]),np.hstack([sheet[2][0],sheet[3][0]])]); a=np.vstack([np.hstack([sheet[0][1],sheet[1][1]]),np.hstack([sheet[2][1],sheet[3][1]])]); out('CeroOrb_2x2',c,a)
# beam strips: tile along the length (V)
w,h=512,1024; x2,y2=grid(w,h); per=lambda f:sum(f(y2-j)*k for j,k in((0,1-y2),(-1,y2))); s=per(lambda v:tx(v*.6,x2*.9)); m=per(lambda v:tx(v*.35,x2*1.3,1)); e=abs(x2*2-1); f=np.sqrt(np.maximum(0,1-e**2)); hh=ss(.15,.95,f)*(1.02+.12*(m-.5))+.16*(s-.5); out('CeroBeam_Core_tile',ramp(hh),ss(0,.16,f+.16*(m-.5)))
kk=ss(.46,.78,s*.62+m*.38)*(1-ss(.72,1,e)); out('CeroBeam_Skin_tile',(RED[1]*(kk*(.5+.8*s))[...,None]+RED[2]*(kk**3)[...,None]*.6)/np.maximum(kk*.62,.05)[...,None],kk*.8)
# slash trails, U = along the swing (1 = newest), V = tip
w,h=1024,256; x2,y2=grid(w,h); st=tx(x2*.42+.1,y2*.62+.17); cl=tx(x2*.9,y2*.5,1); body=ss(0,1,x2)*(1-ss(.985,1,x2)); G=lambda v,q:np.exp(-((y2-v)/q)**2); e=ss(.05,.62,y2)*(1-ss(.93,1,y2))
claw=.82*G(.885,.026)+.75*G(.755,.022)+.55*G(.625,.018)+.38*G(.49,.015); blade=.62*G(.84,.085)*(.35+.9*cl)+.2*G(.6,.1)*st
for n,l in(('ClawTrail',claw),('BladeTrail',blade)): out(n,W,np.clip(body**1.25*(l*(.55+.45*st)*1.2+e*st*st*.42),0,1))
# web, tear, ring, bolt, streak, scorch
k=13.; a0=an+.5; reach=.72+.28*tx(np.floor(a0*k)/k*.7+.1,0*r+.3,2); sa=abs((a0*k+.5)%1-.5); spoke=(1-ss(.004,.010,sa/k*6.283*r))*(r<reach); kk=abs((a0*k)%1-.5)*2; rr=r+.045*(1-kk*kk)*(.5+r); fr=abs((rr**.72*8+.5)%1-.5); ringw=(1-ss(.03,.08,fr*(.35+.9*rr)))*(rr<reach-.04)*(r>.06); out('SilkWeb',W,np.maximum(spoke,ringw*.9))
w,h=1024,512; x2,y2=grid(w,h); X,Y=x2*2-1,y2*2-1; lens=np.maximum(0,1-X*X)**.75; cell=np.floor((X+1)*9); up=(Y>0)*1.; j=tx(cell*.137+up*.31+.2,0*X+.4,2); j2=tx(X*.8+.2,up*.5,1); tooth=1-abs(((X+1)*9)%1-.5)*2; lip=lens*(.5+.16*j2)-lens*(.1+.22*j)*tooth; d=lip-abs(Y); in_=ss(-.006,.006,d); rim=(1-ss(0,.045,abs(d)))*(lens>.02); gl=np.exp(-np.maximum(0,-d)*16)*(1-in_)*(lens>.02)*(1-ss(.8,1,abs(Y))); a=np.maximum(in_,np.maximum(rim*.7,gl*.35)); out('RiftTear',(np.array([1.4,1.1,2.6])*(rim*1.3+gl*.32)[...,None])/np.maximum(a,.05)[...,None],a)
out('ShockRing',W,(np.exp(-((r-.93-.02*tx(an*4,0*r,2))/.03)**2)*.7+ss(.6,.93,r)*(r<.94)*(.16+.6*ss(.45,1,tx(r*.35,an*3))))*(1-ss(.97,1,r)))
ed=.62+.36*tx(an*2+.3,0*r+.3,2); m=tx(qx*1.1,qy*1.1,2); q=r+.08*(m-.5); inn=1-ss(ed-.06,ed,q); lipp=ss(ed-.14,ed-.02,q); out('Scorch',(np.array([.035,.03,.03])*(.35+.5*m)[...,None]+np.array([1.6,.14,.07])*(lipp*(.35+m))[...,None]),inn*.86*(1-.45*ss(.2,1,r))*(.6+.55*tx(qx*.42,qy*.42,1)))
ray=np.clip(tx(an+.37,0*r+.5,2)*tx(an*3+.11,0*r+.6,2)*1.75,0,1)**2.6; out('ImpactBurst',W,np.exp(-r*r*26)*1.4+ray*np.exp(-r*4.2)*(1-ss(.5,1,r))*1.6)
rg=np.random.default_rng(3); sh=np.zeros((1024,512))
for k in range(4):
    yy=(np.arange(256)+.5)/256; p=np.cumsum(rg.normal(0,1,17)); p-=np.linspace(p[0],p[-1],17); p=p/abs(p).max()*.30; c0=np.interp(yy*16,np.arange(17),p); X=(np.arange(512)+.5)/512; dd=abs(yy[None]*0+0); b=np.zeros((256,512)); cx=np.interp(X*16,np.arange(17),p)*.8+.5; D=abs(yy[:,None]-cx[None]); b=np.exp(-(D/.018)**2)+.35*np.exp(-(D/.07)**2); sh[k*256:k*256+256]=b*np.sin(np.pi*X)[None]**.35
out('Lightning_1x4',W,sh)

# garganta: 16 stages of the tear opening, standing upright. negacion: the wall of the light shaft
def garganta(op,S=512,n=28,seed=.37,H=18.5):
    U_,V_=grid(S,S); qx=((1-V_)*2-1)*1.05; qy=(U_*2-1)*1.10; px=.13/H*1.5; sd_=seed
    def jaw(side,sd,k):
        X=(qx*1.02+1)*.5*n+sd; X=X+.42*np.sin(X*1.9+sd*3)+.25*np.sin(X*4.3+sd_*5); i=np.floor(X); fx=X%1; a=tx(i*.117+side*.43+sd,0*X+sd_*.7+sd,2); b=tx(i*.271+side*.19+sd,0*X+sd_+.6,1); cx=(i+.5-sd)/n*2-1; env=np.maximum(0,1-cx*cx*.98)**.74; o1=np.clip(op*1.28-.28*b,0,1); return env*o1*(.6+.62*(a-.25))*k-.10*env*ss(.30,.5,abs(fx-.5))*o1+(fx-.5)*.4*(b-.5)*env*o1,i
    s=(qy>=0)*1.; bow=.05*np.sin(qx*3+sd_*6)*(1-qx*qx); y_=abs(qy-bow); a,i1=jaw(s,0.,1.); b,i2=jaw(s,7.3,.74); a=a-y_; b=b-y_; w=2.4/S; hole=ss(-w,w,a); deep=ss(-w,w,b); g=tx(qx*2.2+s*.3,qy*.35)
    lip=np.array([.011,.011,.016])*((.55+.9*g)*(.7+.6*tx(i2*.31,0*g+.2,2)))[...,None]+np.array([.035,.035,.046])*((1-ss(0,.035,-b))*(b<0)*(.4+g))[...,None]; inn=np.broadcast_to(np.array([.0022,.002,.0036]),lip.shape); c=mix(lip,inn,deep) if 0 else lip*(1-deep[...,None])+inn*deep[...,None]
    edge=(1-ss(px*.35,px*1.6,abs(a)))*(op>.004); shade=ss(-.10,0,a)*(1-hole)*ss(0,.25,op)*.42; col=np.array([1.3,1.25,1.4]); al=np.maximum(hole,np.maximum(edge*.95,shade)); c=c*hole[...,None]+col*(edge*.46*(.55+.6*g))[...,None]
    ax=abs(qx)+(abs(qx)>1)*9; z=bow+.05*np.sin(qx*17+sd_*9)*(1-ax)+.02*np.sin(qx*43); line=(1-ss(px*.3,px*1.5,abs(qy-z)))*(ax<.25+.75*min(1,op*14))*(1-hole)*(1-ss(.06,.4,np.float64(op))); return c+col*line[...,None]*.8,np.maximum(al,line)
G_=[garganta(max(.012,1-(1-k/15)**3) if k else .012) for k in range(16)]; out('GargantaOpen_4x4',np.vstack([np.hstack([G_[r_*4+c_][0] for c_ in range(4)]) for r_ in range(4)]),np.vstack([np.hstack([G_[r_*4+c_][1] for c_ in range(4)]) for r_ in range(4)]))
w,h=1024,1024; x2,y2=grid(w,h); s=tx(x2*5,y2,2); m=tx(x2*2+.3,y2,1); k=ss(.60,.92,s)*.55+m*.25+.12; out('NegacionShaft_tile',np.array([1.95,1.45,.52])*(.55+.9*k)[...,None],np.clip(k*.75,0,1))
