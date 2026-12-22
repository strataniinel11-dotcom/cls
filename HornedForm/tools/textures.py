"""Effect textures: tileable noise, painted energy strokes, simulated fire lick and explosion flipbooks.  python textures.py [name]"""
import numpy as np, sys, os
from scipy import fft
from scipy.ndimage import map_coordinates as mc, gaussian_filter as gf, zoom
from PIL import Image
O=os.path.dirname(os.path.abspath(__file__))+'/../web/tex/'; rs=np.random.RandomState(7)
save=lambda a,n,q=88: Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(O+n,quality=q,method=6) if n.endswith('webp') else Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(O+n,optimize=True)
norm=lambda a,lo=.5,hi=99.5:(lambda p,q:np.clip((a-p)/(q-p),0,1))(*np.percentile(a,[lo,hi]))
def spec(n,beta,lo=1,hi=1e9,seed=0,ax=1.,ay=1.):
    r=np.random.RandomState(seed); f=np.fft.fftfreq(n)*n; x,y=np.meshgrid(f*ax,f*ay); k=np.hypot(x,y); k[0,0]=1e9; a=k**-beta*(k>=lo)*(k<=hi); return np.fft.ifft2(np.fft.fft2(r.randn(n,n))*a).real
def noise():
    n=512; base=norm(spec(n,1.65,2,90,1)); wx,wy=spec(n,2.2,2,20,2),spec(n,2.2,2,20,3); wx/=wx.std(); wy/=wy.std(); g=np.mgrid[0:n,0:n].astype(float)
    rid=1-np.abs(spec(n,1.7,3,60,4)); rr=spec(n,1.75,3,70,5); rid=norm(-np.abs(rr/rr.std())**.8); warp=mc(rid,[g[0]+wy*16,g[1]+wx*16],order=1,mode='wrap')      # curling ridges
    p=rs.rand(70,2)*n; d=np.full((2,n,n),1e9)
    for q in p:
        dx=np.abs(g[1]+wx*5-q[0])%n; dx=np.minimum(dx,n-dx); dy=np.abs(g[0]+wy*5-q[1])%n; dy=np.minimum(dy,n-dy); e=np.hypot(dx,dy); s=e<d[0]; d[1]=np.where(s,d[0],np.minimum(d[1],e)); d[0]=np.where(s,e,d[0])
    save(np.stack([base,warp,norm(d[1]-d[0],0,99)],-1),'noise.png')
def strokes():
    """long tapered brush strokes along x, painted one over another; tiles both ways. value = brightness of the stroke, 0 = gap"""
    W,H=1024,512; im=np.zeros((H,W),'f'); X=np.arange(W); r=np.random.RandomState(21)
    for i in range(330):
        L=int(r.uniform(180,900)*(1 if i<230 else .5)); w=r.uniform(1.2,11)*(1 if i<190 else .45); x0=r.randint(W); y0=r.uniform(0,H); a,b=r.uniform(-9,9),r.uniform(-7,7); ph=r.uniform(0,6.28); v=r.choice([0,.25,.45,.65,.85,1.],p=[.24,.18,.2,.16,.12,.1]); dry=r.rand()<.5; hair=r.randn(64)
        t=np.linspace(0,1,L); yc=y0+a*np.sin(t*3.1+ph)+b*np.sin(t*7+ph*2)*.4; hw=w*np.minimum(np.clip(t/.22,0,1)**.7,np.clip((1-t)/.55,0,1)**.9)
        R=int(w+3); off=np.arange(-R,R+1)[:,None]; yy=np.round(yc).astype(int)+off; d=np.abs(yy-yc)
        m=np.clip(hw-d+.5,0,1)
        if dry: m*=np.clip(1.25+.55*hair[(off+32)%64]-1.5*np.clip(t-.45,0,1)*(1+hair[(off+11)%64]),0,1)
        xs=(x0+np.arange(L))%W; ys=yy%H; im[ys,np.broadcast_to(xs,ys.shape)]=im[ys,np.broadcast_to(xs,ys.shape)]*(1-m)+v*m
    save(gf(im,(.55,.8),mode='wrap'),'strokes.png')
class Fluid:
    def __init__(s,n): s.n=n; s.u=np.zeros((2,n,n)); k=np.pi*np.arange(n)/n; a,b=np.meshgrid(2-2*np.cos(k),2-2*np.cos(k),indexing='ij'); s.L=a+b; s.L[0,0]=1; s.g=np.mgrid[0:n,0:n].astype(float)
    def adv(s,q,dt): 
        m=s.g-dt*s.u; h=mc(q,s.g*0+m,order=1,mode='constant'); b=mc(h,s.g+dt*s.u,order=1,mode='constant'); lo,hi=np.minimum(q,h),np.maximum(q,h); return mc(q+.5*(q-b)*(np.abs(q-b)<.4),m,order=1,mode='constant')
    def project(s,ex=0):
        u=s.u; d=np.zeros((s.n,s.n))-ex; d[:-1]+=u[0][:-1]; d[1:]-=u[0][:-1]; d[:,:-1]+=u[1][:,:-1]; d[:,1:]-=u[1][:,:-1]; p=fft.idctn(fft.dctn(-d,type=2,workers=2)/s.L,type=2,workers=2); u[0][:-1]-=p[1:]-p[:-1]; u[1][:,:-1]-=p[:,1:]-p[:,:-1]
    def open(s,ex):
        n=s.n; k=np.pi*np.arange(1,n+1)/(n+1); c=2-2*np.cos(k); u=s.u; d=np.zeros((n,n))-ex; d+=u[0]; d[1:]-=u[0][:-1]; d+=u[1]; d[:,1:]-=u[1][:,:-1]; p=fft.idstn(fft.dstn(-d,type=1,workers=2)/(c[:,None]+c[None]),type=1,workers=2); q=np.pad(p,1); u[0]-=q[2:,1:-1]-p; u[1]-=q[1:-1,2:]-p
    def step(s,dt,f,eps,ex=0,opn=False):
        w=np.gradient(s.u[1],axis=0)-np.gradient(s.u[0],axis=1); a=np.abs(w); gy,gx=np.gradient(gf(a,1)); m=np.hypot(gx,gy)+1e-5; s.u[0]+=dt*(f[0]-eps*gx/m*w); s.u[1]+=dt*(f[1]+eps*gy/m*w); (s.open if opn else s.project)(ex); s.u=np.stack([s.adv(s.u[0],dt),s.adv(s.u[1],dt)])
def sheet(fr,n,cell=192):
    A=np.zeros((8*cell,8*cell),'f')
    for i,f in enumerate(fr[:64]): r,c=divmod(i,8); A[r*cell:(r+1)*cell,c*cell:(c+1)*cell]=np.clip(zoom(f,cell/f.shape[0],order=1),0,1)
    save(A,n,86)
def fade(n,w=14): e=np.minimum(np.arange(n),np.arange(n)[::-1])/w; e=np.clip(e,0,1); e=e*e*(3-2*e); return e[:,None]*e[None]
def lick():
    """a sustained fire that loops: tongues rise, neck and tear off"""
    n=256; F=Fluid(n); T=np.zeros((n,n)); y,x=F.g; out=[]; E=fade(n,10); tu=np.stack([spec(n,1.6,3,40,s) for s in(31,32,33)]); tu/=tu.std((1,2),keepdims=True)
    for f in range(-34,80):
        for s in range(4):
            q=f+s/4; w=[np.roll(t,-int(q*7),0) for t in tu]; src=np.exp(-(((x-n/2)/44)**4+((y-n*.93)/12)**2))*np.clip(.75+.45*np.sin(x*.12+q*.5)+.4*w[0],0,1.4); T=np.clip(T+src*.30,0,1.15)
            up=np.clip((n-y)/n,0,1); F.step(.6,(-1.25*T+.10*w[1],.55*w[2]*T-.020*(x-n/2)*T*up),.30); T=F.adv(T,.6); T=np.clip(T-.0052-.016*np.clip(.55-T,0,1)*up-.013*up**2,0,None); F.u*=.985; F.u[:,:4]*=.6
        if f>=0: out.append(np.clip(T,0,1)*E)
    L=[out[i+16]*(1-max(0,(i-47)/16.))+out[max(i-48,0)]*max(0,(i-47)/16.) for i in range(64)]; sheet(L,'lick.webp'); return L
def burst():
    """one blast: gas expands from the middle in lobes, burns out from the inside, smoke hangs"""
    n=288; F=Fluid(n); y,x=F.g; c=n/2; dx,dy=x-c,y-c; R=np.hypot(dx,dy)+1e-3; an=np.arctan2(dy,dx); r=np.random.RandomState(12); lob=1+sum(a*np.sin(k*an+r.uniform(0,6.28)) for k,a in((3,.12),(5,.2),(8,.2),(13,.22),(21,.2))); tu=spec(n,1.4,4,60,9); tu/=tu.std(); tz=spec(n,1.5,9,40,19); tz/=tz.std()
    T=(np.clip(1.25-(R/(20*np.clip(lob,.5,1.9)))**3,0,1.25)); D=T.copy(); H=[];S=[]; E=fade(n,12)
    for f in range(64):
        for s in range(4):
            q=f+s/4; k=np.exp(-q/3.4); ex=k*.43*np.clip(T*1.4,0,1)*(1+.85*np.clip(tz,-1,1.4)); 
            F.step(.5,(-.13*T+.16*tu*T,.16*np.roll(tu,90,1)*T),.50,ex,True); g=1+.5*k*.36
            T=F.adv(T,.5); D=F.adv(D,.5); T=np.clip(T+.05*k*np.clip(T,0,1)-(.0050+.010*np.exp(-(R/(8+q*2.6))**2)*(q>7))-.010*np.clip(.5-T,0,1),0,1.25); D=np.clip(D+.02*k*np.clip(D,0,1)-.0010-.0034*(f>26),0,1.2); F.u*=.93
        H.append(np.clip(T,0,1)*E); S.append(np.clip(D,0,1)*E)
    sheet(H,'burst_heat.webp'); sheet(S,'burst_smoke.webp'); return H
if __name__=='__main__':
    for k in sys.argv[1:] or ['noise','strokes','lick','burst']: globals()[k](); print(k)
