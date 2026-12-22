"""Fluid-simulated smoke flipbooks for the effects: python3 build/13_smoke.py dust|mist
Each 8x8 sheet stores sunlight in R, ambient light in G and density in A, so the engine can light and tint it."""
import sys,os; os.environ.setdefault('NUMBA_NUM_THREADS','2'); import numpy as np, numba as nb; from scipy import fft; from scipy.ndimage import gaussian_filter as gf, zoom; from PIL import Image
K=sys.argv[1]; N=128; H=os.path.dirname(os.path.abspath(__file__))+'/../'; rng=np.random.default_rng(5 if K=='dust' else 11); f4=np.float32
@nb.njit(parallel=True,fastmath=True)
def adv(q,u,v,w,dt):
    n=q.shape[0]; o=np.empty_like(q)
    for i in nb.prange(n):
        for j in range(n):
            for k in range(n):
                x=min(max(i-dt*u[i,j,k],0.),n-1.001); y=min(max(j-dt*v[i,j,k],0.),n-1.001); z=min(max(k-dt*w[i,j,k],0.),n-1.001); a=int(x); b=int(y); c=int(z); fx=x-a; fy=y-b; fz=z-c
                o[i,j,k]=((q[a,b,c]*(1-fx)+q[a+1,b,c]*fx)*(1-fy)+(q[a,b+1,c]*(1-fx)+q[a+1,b+1,c]*fx)*fy)*(1-fz)+((q[a,b,c+1]*(1-fx)+q[a+1,b,c+1]*fx)*(1-fy)+(q[a,b+1,c+1]*(1-fx)+q[a+1,b+1,c+1]*fx)*fy)*fz
    return o
def sharp(q,u,v,w,dt):                                   # MacCormack: keeps the billows crisp
    a=adv(q,u,v,w,dt); b=adv(a,u,v,w,-dt); c=a+.5*(q-b); return np.clip(c,a-.15*abs(a)-.02,a+.15*abs(a)+.02)
kx=np.fft.fftfreq(N)[:,None,None]*2*np.pi; ky=np.fft.fftfreq(N)[None,:,None]*2*np.pi; kz=np.fft.rfftfreq(N)[None,None,:]*2*np.pi; k2=(kx*kx+ky*ky+kz*kz).astype(f4); k2[0,0,0]=1
def project(u,v,w):
    U,V,W=[fft.rfftn(a,workers=2) for a in(u,v,w)]; d=(kx*U+ky*V+kz*W)/k2; return [fft.irfftn(a,s=(N,)*3,workers=2).astype(f4) for a in(U-kx*d,V-ky*d,W-kz*d)]
def noise(s,seed): 
    r=np.random.default_rng(seed); o=0
    for q,a in((s,1),(s/2,.5),(s/4,.25)): m=gf(r.standard_normal((N,)*3).astype(f4),q,mode='wrap'); o=o+a*m/m.std()
    return o
g=np.mgrid[:N,:N,:N].astype(f4); c=N/2; X,Y,Z=(g[0]-c)/N,(g[1]-c)/N,(g[2]-c)/N
if K=='dust': R=np.sqrt(X**2+Y**2+(Z*1.25+.04)**2); n=noise(8,21); d=(np.clip((.098+.036*n-R)*15,0,1)*(.75+.25*np.tanh(noise(5,22)))).astype(f4); u,v,w=[(3.6*noise(8,q)*np.exp(-(R/.24)**2)).astype(f4) for q in(24,25,26)]; T=d*1.; buoy,conf,diss,dt=.42,.40,.006,1.
else: R=np.sqrt((X*1.1)**2+Y**2+(Z*.9+.12)**2); n=noise(8,3); d=np.clip((.10+.045*n-R)*16,0,1).astype(f4); u,v,w=[(4.5*noise(10,s)*np.exp(-(R/.3)**2)).astype(f4) for s in(4,5,6)]; w+=4*np.exp(-(R/.16)**2); T=d*1.; buoy,conf,diss,dt=1.7,.50,.012,1.
u,v,w=project(u,v,w)
def curl(u,v,w): G=lambda a,ax:(np.roll(a,-1,ax)-np.roll(a,1,ax))*.5; return G(w,1)-G(v,2),G(u,2)-G(w,0),G(v,0)-G(u,1)
@nb.njit(fastmath=True)
def light(d,k,sx):                                        # sunlight marched down through the volume, slanted
    n=d.shape[0]; L=np.ones_like(d); T=np.ones((n,n),np.float32)
    for z in range(n-1,-1,-1):
        S=np.ones((n,n),np.float32)
        for x in range(n):
            q=x+sx; a=int(np.floor(q)); f=q-a
            for y in range(n):
                t0=T[a,y] if 0<=a<n else 1.; t1=T[a+1,y] if 0<=a+1<n else 1.; S[x,y]=(t0*(1-f)+t1*f)*np.exp(-k*d[x,y,z]); L[x,y,z]=S[x,y]
        T=S
    return L
def shot(d):
    d=np.where(d>.004,d,0).astype(f4); L=light(d,.30,-.75); A=np.exp(-.42*gf(d,5)*3)*(.75+.25*np.clip(Z*2.4+.5,0,1)); a=1-np.exp(-.42*d); T=np.cumprod(1-a,1)/(1-a+1e-6); W=T*a; al=W.sum(1); r=(W*L).sum(1)/(al+1e-4); m=(W*A).sum(1)/(al+1e-4); return np.stack([r,m,al],-1)
fr=[]; STEP=2 if K=='dust' else 2
for t in range(64):
    fr.append(shot(d))
    for _ in range(STEP):
        a,b,e=curl(u,v,w); m=np.sqrt(a*a+b*b+e*e); G=lambda q,ax:(np.roll(q,-1,ax)-np.roll(q,1,ax))*.5; gx,gy,gz=[G(m,i) for i in range(3)]; l=np.sqrt(gx*gx+gy*gy+gz*gz)+1e-4; gx,gy,gz=gx/l,gy/l,gz/l
        u=u+conf*.22*(gy*e-gz*b); v=v+conf*.22*(gz*a-gx*e); w=w+conf*.22*(gx*b-gy*a)+buoy*.06*T*(1 if K=='mist' else .5); u,v,w=project(u*.985,v*.985,w*.985)
        s=.5; ex=(.0165 if K=='dust' else .008)*np.exp(-t/11); u,v,w=u+ex*2*N*X,v+ex*2*N*Y,w+ex*2*N*Z   # the cloud swells quickly, then settles
        d2=np.clip(sharp(d,u,v,w,dt*s),0,2); T=adv(T,u,v,w,dt*s)*.985; u,v,w=[adv(q-ex*2*N*A,u,v,w,dt*s).astype(f4) for q,A in((u,X),(v,Y),(w,Z))]; d=gf((d2*(1-diss*(t/40))-.0006*(t/20)).clip(0),.16+.10*t/64).astype(f4)
F=np.array(fr); np.save(H+f'.work/sim/{K}.npy',F); C=256; sheet=np.zeros((C*8,C*8,4),f4)
for i,q in enumerate(F):
    q=q[:,::-1].transpose(1,0,2); q=np.stack([zoom(q[...,k],2,order=3) for k in range(3)],-1); e=np.linspace(-1,1,C); rr=np.hypot(e[:,None],e[None]); vg=np.clip((1-rr)/.34,0,1); vg=vg*vg*(3-2*vg); fade=np.clip((64-i)/18,0,1); a=np.clip(q[...,2]*vg*1.04-.01,0,1)*fade**.8
    sheet[i//8*C:i//8*C+C,i%8*C:i%8*C+C]=np.stack([np.clip(q[...,0],0,1),np.clip(q[...,1],0,1),0*a,a],-1)
im=Image.fromarray((sheet*255).round().astype('u1'),'RGBA'); im.save(H+f'preview/tex/{K}.webp',quality=86,method=4,exact=True); print(K,F[...,2].max((1,2))[::9].round(2),os.path.getsize(H+f'preview/tex/{K}.webp')//1024)
