"""Signed-distance sculpting kit. A sculpt is an ordered list of operations evaluated in parallel by numba.
Units are sheet pixels; x is evaluated as |x| when the sculpt is symmetric."""
import numpy as np, numba as nb
from skimage import measure
A=np.array
def rot(rx=0,ry=0,rz=0):
    rx,ry,rz=np.radians([rx,ry,rz]); cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz)
    return A([[cz,-sz,0],[sz,cz,0],[0,0,1]])@A([[cy,0,sy],[0,1,0],[-sy,0,cy]])@A([[1,0,0],[0,cx,-sx],[0,sx,cx]])
@nb.njit(fastmath=True,inline='always')
def _smin(a,b,k):
    if k<=0: return min(a,b)
    h=.5+.5*(b-a)/k; h=min(max(h,0.),1.); return b*(1-h)+a*h-k*h*(1-h)
@nb.njit(parallel=True,fastmath=True)
def _eval(P,ty,md,kk,off,cnt,bb,dat,tz0,tdz,tab,sym):
    n=len(P); out=np.empty(n,np.float32); m=len(ty)
    for i in nb.prange(n):
        x=P[i,0]; y=P[i,1]; z=P[i,2]
        if sym: x=abs(x)
        d=60.
        for j in range(m):
            if x<bb[j,0] or y<bb[j,1] or z<bb[j,2] or x>bb[j,3] or y>bb[j,4] or z>bb[j,5]: continue
            o=off[j]; t=ty[j]; k=kk[j]; e=1e3
            if t==0:                                        # ellipsoid
                qx=x-dat[o]; qy=y-dat[o+1]; qz=z-dat[o+2]
                a=(qx*dat[o+6]+qy*dat[o+9]+qz*dat[o+12]); b=(qx*dat[o+7]+qy*dat[o+10]+qz*dat[o+13]); c=(qx*dat[o+8]+qy*dat[o+11]+qz*dat[o+14])
                r0=dat[o+3]; r1=dat[o+4]; r2=dat[o+5]
                k0=np.sqrt((a/r0)**2+(b/r1)**2+(c/r2)**2); k1=np.sqrt((a/r0/r0)**2+(b/r1/r1)**2+(c/r2/r2)**2); e=k0*(k0-1)/max(k1,1e-6)
            elif t==1:                                      # rounded cone, optional flattening f along unit axis n
                ax=dat[o]; ay=dat[o+1]; az=dat[o+2]; bx=dat[o+3]-ax; by=dat[o+4]-ay; bz=dat[o+5]-az; ra=dat[o+6]; rb=dat[o+7]; nx=dat[o+8]; ny=dat[o+9]; nz=dat[o+10]; f=dat[o+11]
                qx=x-ax; qy=y-ay; qz=z-az; h=(qx*bx+qy*by+qz*bz)/(bx*bx+by*by+bz*bz); h=min(max(h,0.),1.)
                qx-=h*bx; qy-=h*by; qz-=h*bz
                if f!=1: s=(qx*nx+qy*ny+qz*nz)*(1/f-1); qx+=s*nx; qy+=s*ny; qz+=s*nz
                e=(np.sqrt(qx*qx+qy*qy+qz*qz)-(ra+(rb-ra)*h))
                if f<1: e*=.5+.5*f
            elif t==2:                                      # loft along z: superellipse from tables w, front, back, exponent
                zc=min(max(z,dat[o]),dat[o+1]); u=(zc-tz0)/tdz; i0=int(u); f=u-i0; T=int(dat[o+2])
                w=tab[T,i0]*(1-f)+tab[T,i0+1]*f; fr=tab[T+1,i0]*(1-f)+tab[T+1,i0+1]*f; ba=tab[T+2,i0]*(1-f)+tab[T+2,i0+1]*f; p=tab[T+3,i0]*(1-f)+tab[T+3,i0+1]*f
                cy=.5*(fr+ba); hy=max(.5*(ba-fr),1.); w=max(w,1.); r=((abs(x)/w)**p+(abs(y-cy)/hy)**p+1e-9)**(1/p); e=(r-1)*(.75*min(w,hy)+.25*max(w,hy)); e=max(e,abs(z-zc)*1.) if z!=zc and e<abs(z-zc) else e
            elif t==5:                                      # smooth tube through many points (x,y,z,r)
                np_=int(dat[o]); e=1e9
                for q in range(np_-1):
                    v=o+1+4*q; ax=dat[v]; ay=dat[v+1]; az=dat[v+2]; bx=dat[v+4]-ax; by=dat[v+5]-ay; bz=dat[v+6]-az; qx=x-ax; qy=y-ay; qz=z-az
                    h=(qx*bx+qy*by+qz*bz)/(bx*bx+by*by+bz*bz+1e-9); h=min(max(h,0.),1.); g=np.sqrt((qx-h*bx)**2+(qy-h*by)**2+(qz-h*bz)**2)-(dat[v+3]*(1-h)+dat[v+7]*h)
                    if g<e: e=g
            elif t==6:                                      # flat bar through points (x,y,z,r,thickness), thin along x
                np_=int(dat[o]); e=1e9
                for q in range(np_-1):
                    v=o+1+5*q; ax=dat[v]; ay=dat[v+1]; az=dat[v+2]; bx=dat[v+5]-ax; by=dat[v+6]-ay; bz=dat[v+7]-az; qx=x-ax; qy=y-ay; qz=z-az
                    h=(qy*by+qz*bz)/(by*by+bz*bz+1e-9); h=min(max(h,0.),1.); r=dat[v+3]*(1-h)+dat[v+8]*h; w=dat[v+4]*(1-h)+dat[v+9]*h
                    g=(np.sqrt(((qx-h*bx)*r/w)**2+(qy-h*by)**2+(qz-h*bz)**2)-r)*(.45+.55*w/r)
                    if g<e: e=g
            elif t==7:                                      # outline of a drawn view pushed through the figure: polygon in (y,z) or (|x|,z)
                np_=int(dat[o+1]); ax=y if dat[o]==0 else x; e=1e9; ins=False; v2=o+2+2*(np_-1)
                for q in range(np_):
                    v=o+2+2*q; ay=dat[v]; az=dat[v+1]; bx=dat[v2]-ay; bz=dat[v2+1]-az; qx=ax-ay; qz=z-az; h=(qx*bx+qz*bz)/(bx*bx+bz*bz+1e-9); h=min(max(h,0.),1.); g=(qx-h*bx)**2+(qz-h*bz)**2
                    if g<e: e=g
                    if (az>z)!=(dat[v2+1]>z) and ax<(dat[v2]-ay)*(z-az)/(dat[v2+1]-az)+ay: ins=not ins
                    v2=v
                e=np.sqrt(e); e=-e if ins else e
            elif t==3:                                      # raised / cut line on the surface: polyline (x,y,z,amp), width w, dropped axis, limit axis/sign/threshold
                w=dat[o]; dr=int(dat[o+1]); la=int(dat[o+2]); ls=dat[o+3]; lt=dat[o+4]; np_=int(dat[o+5]); lu=dat[o+6]; bd=1e9; am=0.
                for q in range(np_-1):
                    v=o+7+4*q; ax=dat[v]; ay=dat[v+1]; az=dat[v+2]; bx=dat[v+4]-ax; by=dat[v+5]-ay; bz=dat[v+6]-az; qx=x-ax; qy=y-ay; qz=z-az
                    if dr==0: bx=0.; qx=0.
                    if dr==1: by=0.; qy=0.
                    h=(qx*bx+qy*by+qz*bz)/(bx*bx+by*by+bz*bz+1e-9); h=min(max(h,0.),1.); g=(qx-h*bx)**2+(qy-h*by)**2+(qz-h*bz)**2
                    if g<bd: bd=g; am=dat[v+3]*(1-h)+dat[v+7]*h
                g=am*np.exp(-bd/(w*w))
                if la>=0:
                    c=x if la==0 else (y if la==1 else z); s=(ls*(c-lt)+3)/6; s=min(max(s,0.),1.); g*=s*s*(3-2*s); s=min(max((lu-ls*c+2)/4,0.),1.); g*=s*s*(3-2*s)
                d+=g; continue
            if md[j]==0: d=_smin(d,e,k)
            elif md[j]==1: d=-_smin(-d,e,k)
            elif md[j]==2: d=-_smin(-d,-e,k)
        out[i]=d
    return out
class Sculpt:
    def __init__(s,sym=True): s.o=[]; s.tabs=[]; s.sym=sym; s.c=None
    def _a(s,t,m,k,d,lo,hi,M=None): M=k+14 if M is None else M; s.o.append((t,m,k,list(map(float,d)),A(lo,float)-M,A(hi,float)+M)); s.c=None; return s
    def ell(s,c,r,R=None,k=4,m=0):
        R=np.eye(3) if R is None else R; e=np.sqrt(((R*A(r,float))**2).sum(1)); return s._a(0,m,k,[*c,*r,*R.ravel()],A(c)-e,A(c)+e)
    def cone(s,a,b,ra,rb,k=3,m=0,n=(1,0,0),f=1.):
        r=max(ra,rb); return s._a(1,m,k,[*a,*b,ra,rb,*(A(n,float)/np.linalg.norm(n)),f],np.minimum(a,b)-r,np.maximum(a,b)+r)
    def chain(s,p,k=3,**q):
        for a,b in zip(p[:-1],p[1:]): s.cone(a[:3],b[:3],a[3],b[3],k,**q)
        return s
    def tube(s,p,k=4,m=0,n=14):
        """p rows x,y,z,r: one smooth limb, no bulge at the joints"""
        from scipy.interpolate import PchipInterpolator as PI, CubicSpline as CS
        p=A(p,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))]; u=np.linspace(0,t[-1],n*(len(p)-1)+1); q=np.c_[CS(t,p[:,:3])(u),PI(t,p[:,3])(u)]; r=q[:,3].max()
        return s._a(5,m,k,[len(q),*q.ravel()],q[:,:3].min(0)-r,q[:,:3].max(0)+r)
    def bar(s,p,k=3,n=22):
        from scipy.interpolate import PchipInterpolator as PI, CubicSpline as CS
        p=A(p,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,1:3],axis=0),axis=1))]; u=np.linspace(0,t[-1],n*(len(p)-1)+1); q=np.c_[PI(t,p[:,0])(u),CS(t,p[:,1:3])(u),PI(t,p[:,3:])(u)]; r=q[:,3].max()
        return s._a(6,0,k,[len(q),*q.ravel()],q[:,:3].min(0)-r,q[:,:3].max(0)+r)
    def loft(s,rows,k=3,m=0):
        """rows: z,w,front,back,p"""
        from scipy.interpolate import PchipInterpolator as PI
        r=A(sorted(rows),float); z=np.arange(-20,420,.5); zc=np.clip(z,r[0,0],r[-1,0]); T=len(s.tabs); s.tabs+=[PI(r[:,0],r[:,i])(zc) for i in(1,2,3,4)]
        return s._a(2,m,k,[r[0,0],r[-1,0],T],[-r[:,1].max(),r[:,2].min(),r[0,0]],[r[:,1].max(),r[:,3].max(),r[-1,0]])
    def outline(s,p,drop,k=2,m=2):
        """p: drawn outline, (y,z) points when drop=0 or (|x|,z) when drop=1. m=2 keeps the inside, m=1 cuts it away"""
        q=A(p,float); lo=A([-900.,-900,-900]); hi=-lo
        if m==1: lo[2]=q[:,1].min(); hi[2]=q[:,1].max(); a=1 if drop==0 else 0; lo[a]=q[:,0].min(); hi[a]=q[:,0].max()
        return s._a(7,m,k,[drop,len(q),*q.ravel()],lo,hi)
    def line(s,p,w,amp=None,drop=-1,lim=None):
        """p rows x,y,z(,amp): negative amp raises, positive cuts"""
        p=[(*q,amp) if len(q)==3 else tuple(q) for q in p]; q=A(p,float); lo=q[:,:3].min(0); hi=q[:,:3].max(0)
        if drop>=0: lo[drop]=-900; hi[drop]=900
        la,ls,lt,lu=(*lim,900)[:4] if lim else (-1,1,0,900); return s._a(3,0,0,[w,drop,la,ls,lt,len(p),lu,*q.ravel()],lo,hi,2.6*w)
    def pack(s):
        if s.c is None:
            o=s.o; cnt=A([len(q[3]) for q in o]); off=np.r_[0,np.cumsum(cnt)[:-1]]
            s.c=(A([q[0] for q in o]),A([q[1] for q in o]),A([q[2] for q in o],float),off,cnt,A([np.r_[q[4],q[5]] for q in o]),np.concatenate([q[3] for q in o]).astype(float),-20.,.5,A(s.tabs) if s.tabs else np.zeros((4,880)))
        return s.c
    def __call__(s,P):
        P=np.ascontiguousarray(P,np.float64); return _eval(P.reshape(-1,3),*s.pack(),s.sym).reshape(P.shape[:-1])
    def mesh(s,lo,hi,h):
        ax=[np.arange(l,u+h,h) for l,u in zip(lo,hi)]; D=np.stack([s(np.stack(np.meshgrid([a],ax[1],ax[2],indexing='ij'),-1))[0] for a in ax[0]]); v,t,_,_=measure.marching_cubes(D,0); return v*h+A(lo,float),t[:,::-1]
    def grad(s,p,h=.7):
        e=np.eye(3)*h; g=np.stack([s(p+e[i]).astype(float)-s(p-e[i]) for i in range(3)],-1); return g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-9)
    def snap(s,p,it=5):
        for _ in range(it): p=p-s.grad(p)*np.clip(s(p).astype(float),-3,3)[...,None]*.9
        return p
