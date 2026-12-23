"""Geometry kit: torn cloth shells with thickness, swept tubes, lathes, and the fast software viewer.
Units are sheet pixels while modelling: x = its left (screen right in the front view), -y = front, z = up, floor z=0."""
import numpy as np, numba as nb, os
from PIL import Image
from scipy.interpolate import PchipInterpolator as PI, CubicSpline as CS, RegularGridInterpolator as RGI
A=np.array; D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/..')+'/'; W=D+'.work/'
SM=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def cross2(a,b): return a[...,0]*b[...,1]-a[...,1]*b[...,0]
rs=np.random.RandomState(4)
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
V3=[gf(rs.rand(64,64,64),1.0,mode='wrap') for _ in range(3)]; V3=[(v-v.mean())/v.std() for v in V3]
def noise(p,s,i=0): p=np.asarray(p,float); return mc(V3[i],(p/s).reshape(-1,3).T%64,order=1,mode='grid-wrap').reshape(p.shape[:-1])
# ------------------------------------------------------------------ views of the sheet: camera azimuth, world -> sheet pixel
AZ=dict(front=0,side=90,back=180,tq=32)
def cam(az,el=0):
    a,e=np.radians(az),np.radians(el); d=A([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); r=A([np.cos(a),np.sin(a),0]); return r,np.cross(d,r),d
VX=dict(front=251,side=516,back=842,tq=1141)
def tosheet(n,P): r,_,_=cam(AZ[n]); return VX[n]+P@r,502.5-P[...,2]
# ------------------------------------------------------------------ curves
def spl(p,n,closed=False):
    p=A(p,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))]; u=np.linspace(0,t[-1],n)
    return np.c_[CS(t,p[:,:3])(u),PI(t,p[:,3:])(u)] if p.shape[1]>3 else CS(t,p)(u)
def dens(P,step,close=True):
    P=A(P,float); Q=np.roll(P,-1,0) if close else P[1:]; o=[]
    for a,b in zip(P,Q): n=max(1,int(round(np.linalg.norm(b-a)/step))); o+=[a+(b-a)*i/n for i in range(n)]
    return A(o if close else o+[P[-1]])
# ------------------------------------------------------------------ flat outline -> triangles -> bent shell with thickness
def tess(out,holes,h,step,lines=None):
    import bpy, mathutils.geometry as mg; from mathutils import Vector as V_; from skimage.measure import points_in_poly as pip
    from scipy.spatial import cKDTree as KD
    ob=dens(out,step); hs=[dens(x,step*.8) for x in holes]; lo,hi=ob.min(0),ob.max(0); g=np.stack(np.meshgrid(np.arange(lo[0],hi[0]+h,h),np.arange(lo[1],hi[1]+h,h*.87),indexing='ij'),-1); g[:,1::2,0]+=h/2; g=g.reshape(-1,2)
    al=np.concatenate([ob]+hs); d,_=KD(al).query(g); g=g[(d>h*.55)&pip(g,ob)]
    for x in hs: g=g[~pip(g,x)]
    if lines is not None: g=g[:0]
    P=np.concatenate([ob]+hs+[g]); E=[]; k=0
    for l in [ob]+hs: E+=[(k+i,k+(i+1)%len(l)) for i in range(len(l))]; k+=len(l)
    if lines is not None:                                                  # columns of vertices that run along the folds, so no crease is cut by a triangle edge
        kd=KD(np.concatenate([dens(ob,1.)]+[dens(x,1.) for x in hs]))
        def inside(q):
            m=pip(q,ob)
            for x in hs: m&=~pip(q,x)
            return m
        add=[]; n0=len(P)
        for q in lines:
            q=A(q,float); d=kd.query(q)[0]; ok=inside(q)&(d>1.1); md=(q[1:]+q[:-1])/2; lk=ok[1:]&ok[:-1]&inside(md)&(kd.query(md)[0]>.6)&inside(q[1:]*.25+q[:-1]*.75)&inside(q[1:]*.75+q[:-1]*.25); idx=-np.ones(len(q),int); c=np.where(ok)[0]; idx[c]=n0+np.arange(len(c)); add.append(q[c]); n0+=len(c); E+=[(int(idx[i]),int(idx[i+1])) for i in np.where(lk)[0]]
        P=np.concatenate([P]+add)
    r=mg.delaunay_2d_cdt([V_(p) for p in P.tolist()],E,[],0,1e-4); p=A([q[:] for q in r[0]]); t=A(r[2]); c=p[t].mean(1); ok=pip(c,ob)
    for x in hs: ok&=~pip(c,x)
    t=t[ok]; ar=cross2(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); t=t[np.abs(ar)>1e-4]; u=np.unique(t); mp=-np.ones(len(p),int); mp[u]=np.arange(len(u)); p=p[u]; t=mp[t]; ar=cross2(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); t[ar<0]=t[ar<0][:,::-1]
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); s=np.sort(e,1); w,iv,cn=np.unique(s,axis=0,return_inverse=True,return_counts=True); be=e[cn[iv.ravel()]==1]
    dd=np.full(len(p),0.); al=np.concatenate([dens(ob,.8)]+[dens(x,.8) for x in hs]); dd=KD(al).query(p)[0]
    return p,t,be,dd
def frame(pos,p,e=1.6):
    du=(pos(p+[e,0])-pos(p-[e,0]))/(2*e); dv=(pos(p+[0,e])-pos(p-[0,e]))/(2*e); return du,dv,nrm(np.cross(du,dv))
def shell(out,pos,kind,holes=(),h=5,step=3,th=1.2,flip=False,fine=None,name=None,lines=None):
    """pos maps flat (u,v) points onto the 3D surface; fine is the same surface with finer folds for the normal map"""
    p,t,be,dd=tess(A(out,float),[A(x,float) for x in holes],h,step,lines) if lines is not None else tess(A(out,float),[A(x,float) for x in holes],h,step); P=pos(p); du,dv,n=frame(pos,p); sg=-1. if flip else 1.; n=n*sg; T=th(p) if callable(th) else np.full(len(p),float(th)); N=len(p)
    a3=.5*np.linalg.norm(np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]),axis=1).sum(); a2=.5*np.abs(cross2(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])).sum(); k=np.sqrt(a3/a2)
    f=t if sg>0 else t[:,::-1]; v=np.concatenate([P+n*T[:,None]/2,P-n*T[:,None]/2]); nn=np.concatenate([n,-n]); F=[f,f[:,::-1]+N]; w=p.max(0)[0]-p.min(0)[0]; uv0=p*k; UV=[uv0[f].reshape(-1,2),(uv0*[-1,1]-[5,0])[f[:,::-1]].reshape(-1,2)+[0,2*(p[:,1].max()-p[:,1].min())*k]]
    # rim strip
    b=be if sg>0 else be[:,::-1]; m=len(b); a_,b_=b[:,0],b[:,1]; en=nrm(np.cross(P[b_]-P[a_],n[a_]+n[b_])); vn=np.zeros((N,3)); np.add.at(vn,a_,en); np.add.at(vn,b_,en); vn=nrm(vn); u=np.unique(b); mp=np.zeros(N,int); mp[u]=np.arange(len(u)); o=2*N; v=np.concatenate([v,v[u],v[N:][u]]); nn=np.concatenate([nn,vn[u],vn[u]]); q=np.stack([mp[a_]+o,mp[a_]+o+len(u),mp[b_]+o+len(u),mp[b_]+o],1); F+=[q[:,[0,1,2]],q[:,[0,2,3]]]
    ra=uv0[a_]; rb=uv0[b_]; ua,ub=ra,rb; UV+=[np.stack([ua,ua,ub],1).reshape(-1,2),np.stack([ua,ub,ub],1).reshape(-1,2)]
    side=np.r_[np.zeros(N),np.ones(N),np.full(2*len(u),2.)]; idx=np.r_[np.arange(N),np.arange(N),u,u]; at=np.c_[p[idx],dd[idx],side]; return dict(name=name or kind,kind=kind,v=v,n=nn,f=np.concatenate(F),uv=np.concatenate(UV),att=at)
def patch(G,N,kind,att=None,name=None,flip=False,uv=None):
    """grid of points -> mesh with a doubled seam column"""
    n,m=G.shape[:2]; i=np.arange(n*m).reshape(n,m); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    L=np.linalg.norm(np.diff(G,axis=1),axis=-1).sum(1).max(); H=np.linalg.norm(np.diff(G,axis=0),axis=-1).sum(0).max()
    if uv is None: uv=np.stack(np.meshgrid(np.linspace(0,L,m),np.linspace(0,H,n)),-1)
    v=G.reshape(-1,3); f=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); f=f[:,::-1] if flip else f; a=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1); f=f[a>1e-7]
    at=np.zeros((n*m,4)) if att is None else att.reshape(-1,4); return dict(name=name or kind,kind=kind,v=v,n=N.reshape(-1,3),f=f,uv=uv.reshape(-1,2)[f].reshape(-1,2),att=at)
def sweep(C,R,k,kind,sx=1.,up=(0,0,1),name=None,closed=False,fix=False):
    """tube along C; R radius per point; sx flattens across 'up'. att: arc fraction, angle, 0, 0"""
    C=A(C,float); n=len(C); R=np.broadcast_to(A(R,float),(n,)); T=nrm(np.roll(C,-1,0)-np.roll(C,1,0)) if closed else nrm(np.gradient(C,axis=0)); u=A(up,float); th=np.linspace(0,2*np.pi,k+1); P=[];N=[]; sx=np.broadcast_to(A(sx,float),(n,))
    for i in range(n):
        a=nrm((A(up,float) if fix else u)-T[i]*((A(up,float) if fix else u)@T[i])); u=a; b=np.cross(T[i],a); c,s=np.cos(th)[:,None],np.sin(th)[:,None]; P.append(C[i]+R[i]*(c*a*sx[i]+s*b)); N.append(nrm(c*a/sx[i]+s*b))
    P,N=A(P),A(N)
    if not closed:
        dr=np.gradient(R)/np.maximum(np.linalg.norm(np.gradient(C,axis=0),axis=1),1e-6); N=nrm(N-T[:,None]*np.clip(dr,-3,3)[:,None,None])
    if closed: P=np.concatenate([P,P[:1]]); N=np.concatenate([N,N[:1]])
    m=len(P); at=np.zeros((m,k+1,4)); at[...,0]=np.linspace(0,1,m)[:,None]; at[...,1]=np.linspace(0,1,k+1)[None]; return patch(P,N,kind,at,name)
def lathe(prof,o,ax,k,kind,ref=(0,0,1),name=None,hard=()):
    """profile rows (distance along axis, radius); listed rows get a hard edge"""
    ax=nrm(A(ax,float)); a=nrm(A(ref,float)-ax*(A(ref,float)@ax)); b=np.cross(ax,a); pr=A(prof,float); S=np.split(np.arange(len(pr)),[i+1 for i in hard]); segs=[]; st=0
    cuts=[0]+sorted(hard)+[len(pr)-1]; out=[]; th=np.linspace(0,2*np.pi,k+1)
    for c0,c1 in zip(cuts[:-1],cuts[1:]):
        q=pr[c0:c1+1]; 
        if len(q)<2: continue
        d=np.gradient(q,axis=0) if len(q)>2 else np.repeat(q[1:]-q[:1],2,0); nz,nr_=-d[:,1],d[:,0]; l=np.hypot(nz,nr_)+1e-9; nz,nr_=nz/l,nr_/l
        c,s=np.cos(th),np.sin(th); rad=c[:,None]*a+s[:,None]*b; G=A(o)+q[:,0][:,None,None]*ax+q[:,1][:,None,None]*rad; N=nz[:,None,None]*ax+nr_[:,None,None]*rad; at=np.zeros((len(q),k+1,4)); at[...,0]=q[:,0][:,None]; at[...,1]=np.linspace(0,1,k+1); at[...,2]=q[:,1][:,None]; out.append(patch(G,N,kind,at,name))
    return merge(out,kind,name)
def merge(L,kind=None,name=None):
    v=[];n=[];f=[];uv=[];at=[];o=0;off=0
    for p in L: v.append(p['v']);n.append(p['n']);f.append(p['f']+o);q=p['uv']-p['uv'].min(0);uv.append(q+[off,0]);off+=q[:,0].max()+3;at.append(p['att']);o+=len(p['v'])
    return dict(name=name or L[0]['name'],kind=kind or L[0]['kind'],v=np.concatenate(v),n=np.concatenate(n),f=np.concatenate(f),uv=np.concatenate(uv),att=np.concatenate(at))
def outward(p):
    """flip faces that disagree with their normals"""
    f=p['f']; fn=np.cross(p['v'][f[:,1]]-p['v'][f[:,0]],p['v'][f[:,2]]-p['v'][f[:,0]]); s=(fn*p['n'][f].sum(1)).sum(1)<0
    if s.any(): f=f.copy(); uv=p['uv'].reshape(-1,3,2).copy(); f[s]=f[s][:,::-1]; uv[s]=uv[s][:,::-1]; p=dict(p,f=f,uv=uv.reshape(-1,2))
    return p
# ------------------------------------------------------------------ radial cloth surface: r(angle, height) around a centre line
class Radial:
    def __init__(s,cx,cy,ang,rows,K=55.,fold=None):
        """ang in degrees (0 front, 90 its left, 180 back); rows: z -> radii"""
        z=A(sorted(rows),float); R=A([rows[k] for k in sorted(rows)],float); s.K=K; s.fold=fold; a=A(ang,float); s.full=abs(a[-1]-a[0]-360)<1e-6
        zz=np.arange(z[0]-30,z[-1]+30,1.); R=PI(z,R)(np.clip(zz,z[0],z[-1])); s.a0,s.a1=a[0],a[-1]; aa=np.arange(a[0]-(40 if s.full else 0),a[-1]+(41 if s.full else 1),1.)
        if s.full: per=np.r_[a[:-1]-360,a[:-1],a[:-1]+360]; Rr=np.c_[R[:,:-1],R[:,:-1],R[:,:-1]]; T=PI(per,Rr,axis=1)(aa)
        else: T=PI(a,R,axis=1)(aa)
        T=gf(T,(3,3 if s.full else 2.5),mode='nearest'); s.f=RGI((zz,aa),T,bounds_error=False,fill_value=None); s.cx,s.cy=cx,cy; s.zz=zz; s.aa=aa
    def r(s,th,z): return s.f(np.stack([np.clip(z,s.zz[0],s.zz[-1]),np.clip(th,s.aa[0],s.aa[-1])],-1))
    def fine(s,p):
        o=s.fold; s.fold=getattr(o,'fine',o); q=s(p); s.fold=o; return q
    def __call__(s,p):
        """flat point (angle*K in rad, -z)"""
        p=np.asarray(p,float); th=np.degrees(p[...,0]/s.K); z=-p[...,1]; r=s.r(th,z); a=np.radians(th)
        if s.fold is not None: r=r+s.fold(th,z)
        return np.stack([s.cx+r*np.sin(a),s.cy-r*np.cos(a),z],-1)
    def uv(s,P): P=A(P,float); return np.stack([np.radians(P[:,0])*s.K,-P[:,1]],-1)
    def onto(s,view,pts,lim):
        """sheet-traced points of a view -> flat coordinates, keeping to the side of the cloth that faces the viewer"""
        r,_,d=cam(AZ[view]); th=np.linspace(lim[0],lim[1],1200); out=[]
        for x,z in pts:
            X=x if view=='front' else -x if view=='back' else x; q=np.stack([np.radians(th)*s.K,np.full(len(th),-z)],-1); P=s(q); u=P@r; e=np.abs(u-X); k=np.argmin(e); out.append(q[k])
        return A(out)
class Rings:
    """sleeve: ellipses c + a cos + b sin at stations t"""
    def __init__(s,rows,K=28.,L=80.,fold=None):
        q=A([[t,*c,*a,*b] for t,c,a,b in rows],float); s.p=PI(q[:,0],q[:,1:],extrapolate=True); s.K=K; s.L=L; s.fold=fold
    def __call__(s,p):
        p=np.asarray(p,float); ph=p[...,0]/s.K; t=p[...,1]/s.L; q=s.p(t); c,a,b=q[...,:3],q[...,3:6],q[...,6:9]; g=1+(s.fold(ph,t) if s.fold is not None else 0); g=np.asarray(g)[...,None] if np.ndim(g) else g; return c+g*(a*np.cos(ph)[...,None]+b*np.sin(ph)[...,None])
    def uv(s,P): P=A(P,float); return np.stack([np.radians(P[:,0])*s.K,P[:,1]*s.L],-1)
# ------------------------------------------------------------------ viewer
@nb.njit(fastmath=True)
def zras(S,T,H,Wd):
    zb=np.full((H,Wd),1e9); ti=np.full((H,Wd),-1,np.int64); B=np.zeros((H,Wd,2))
    for t in range(len(T)):
        a=S[T[t,0]]; b=S[T[t,1]]; c=S[T[t,2]]; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-12: continue
        x0=max(int(np.floor(min(a[0],b[0],c[0])-.5)),0); x1=min(int(np.ceil(max(a[0],b[0],c[0])+.5)),Wd-1); y0=max(int(np.floor(min(a[1],b[1],c[1])-.5)),0); y1=min(int(np.ceil(max(a[1],b[1],c[1])+.5)),H-1)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                X=x+.5-a[0]; Y=y+.5-a[1]; u=(X*(c[1]-a[1])-(c[0]-a[0])*Y)/d; v=((b[0]-a[0])*Y-X*(b[1]-a[1]))/d
                if u<-1e-6 or v<-1e-6 or u+v>1+1e-6: continue
                z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2])
                if z<zb[y,x]: zb[y,x]=z; ti[y,x]=t; B[y,x,0]=u; B[y,x,1]=v
    return zb,ti,B
COL=dict(bone=(222,210,184),gold=(214,170,70),coat=(84,84,90),robe=(70,70,76),lining=(50,50,55),sash=(176,54,56),fur=(74,68,68),axe=(98,100,106),wrap=(140,100,66))
def clay(M,az,el,c,span,res,ss=2,ink=2.2):
    r,u,d=cam(az,el); H=int(res*ss); s=H/span; V=[];T=[];N=[];C=[];o=0
    for p in M: V.append(p['v']);T.append(p['f']+o);N.append(p['n']);C.append(np.broadcast_to(A(COL.get(p['kind'],(180,180,180)),float),(len(p['v']),3)));o+=len(p['v'])
    V,T,N,C=map(np.concatenate,(V,T,N,C)); q=V-A(c,float); S=np.stack([(q@r)*s+H/2,H/2-(q@u)*s,-(q@d)],-1); z,ti,B=zras(S,T.astype(np.int64),H,H); m=ti>=0; tt=T[ti[m]]; b=B[m]; w=np.stack([1-b.sum(1),b[:,0],b[:,1]],-1)[...,None]
    fn=np.cross(V[tt[:,1]]-V[tt[:,0]],V[tt[:,2]]-V[tt[:,0]]); n=nrm((N[tt]*w).sum(1)); cc=(C[tt]*w).sum(1); bad=((fn@d)<0); n[(n@d)<0]*=-1; key=nrm(-r*.45+u*.75+d*.75); l=np.clip(n@key,0,1)*.85+.35; im=np.full((H,H,3),221.); q=np.clip(cc*l[:,None],0,255); q[bad]=q[bad]*[1,.5,1]+[40,0,60]; im[m]=q
    zz=np.where(m,z,1e4); e=np.zeros((H,H),bool)
    for ax in(0,1): g=np.abs(np.diff(zz,axis=ax))>ink; e[tuple(slice(0,-1) if a==ax else slice(None) for a in(0,1))]|=g
    im[e]*=.25; I=lambda a:A(Image.fromarray(a.astype('uint8')).resize((res,res),Image.BOX)); return I(im),I(m*255.)>127
def beside(M,out,box=(-160,410,-15),views=('front','side','back','tq'),res=900,over=True):
    """sheet crop above, model below. box: left edge, span, bottom"""
    im=Image.open(D+'ref/sheet.jpg').convert('RGB'); R=[]
    for n in views:
        cx={'front':0,'side':25,'back':0,'tq':0}[n]; r,_,_=cam(AZ[n]); span=box[1]; zc=box[2]+span/2; X=VX[n]+cx; ref=im.crop((int(X-span/2),int(502.5-zc-span/2),int(X+span/2),int(502.5-zc+span/2))).resize((res,res),Image.LANCZOS); g,m=clay(M,AZ[n],0,r*cx+A([0,0,zc]),span,res); w=int(res*.86) if n!='side' else int(res*.7); k=(res-w)//2; R.append(np.vstack([A(ref)[:,k:k+w],g[:,k:k+w]]))
    Image.fromarray(np.hstack(R)).save(out)
def tris(M): return sum(len(p['f']) for p in M)
