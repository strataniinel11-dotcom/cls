"""Sculpting kit: every creature is a list of named parts (distance fields). Parts carry material and bone, so mesh, paint and rig all read the same source.
Units are sheet pixels, ground z=0, front = -y, +x = the creature's left. Symmetric groups are written for x>0 and seen through |x|."""
import numpy as np, sys, os
from kit import *
from scipy.interpolate import CubicSpline as CS, PchipInterpolator as PI
from scipy.spatial import cKDTree as KD
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor as TE
def nrm(v): v=A(v,float); return v/np.linalg.norm(v)
def boxed(fn,lo,hi,pad=15.):
    lo=A(lo,float); hi=A(hi,float)
    def g(P):
        d=np.linalg.norm(np.maximum(np.maximum(lo-P,P-hi),0),axis=-1); m=d<pad; o=d.astype(float)
        if m.any(): o[m]=fn(P[m])
        return o
    g.lo,g.hi=lo,hi; return g
def seg(P,a,b,ra,rb):
    ba=b-a; L=max(np.linalg.norm(ba),1e-9); q=P-a; x=q@ba/L; y=np.sqrt(np.maximum((q*q).sum(1)-x*x,0)); s=np.clip((rb-ra)/L,-.95,.95); h=np.clip((x+y*s/np.sqrt(1-s*s))/L,0,1); return np.hypot(x-h*L,y)-(ra+(rb-ra)*h)
def tube(pts,n=None,sq=None):
    """smooth roll through (x,y,z,r) points. sq=(axis,scale): squash the section along a direction"""
    p=A(pts,float)
    if len(p)>2 and n!=0:
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))]; t=np.linspace(0,s[-1],n or 9*(len(p)-1)+1); c=np.c_[CS(s,p[:,:3])(t),PI(s,p[:,3])(t)]
    else: c=p
    def f(P):
        d=np.full(len(P),1e9)
        for a,b in zip(c[:-1],c[1:]): d=np.minimum(d,seg(P,a[:3],b[:3],a[3],b[3]))
        return d
    r=c[:,3:4]; g=boxed(f,(c[:,:3]-r).min(0),(c[:,:3]+r).max(0)); g.c=c; return g
def facet(pts,side=(0,-1,0),n=260,corner=None):
    """a horn cut with flat faces: six sided, one ridge turned to the side given. corner: index of a point that stays a hard bend"""
    p=A(pts,float); f=lambda q,n: q if len(q)<3 else (lambda s,t:np.c_[CS(s,q[:,:3])(t),PI(s,q[:,3])(t)])(*(lambda s:(s,np.linspace(0,s[-1],n)))(np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1))]))
    c=f(p,n) if corner is None else np.r_[f(p[:corner+1],n//3),f(p[corner:],n)[1:]]; T=nz(np.gradient(c[:,:3],axis=0)); base=tube(c[::6] if (len(c)-1)%6==0 else np.r_[c[::6],c[-1:]],0); TR=KD(c[:,:3]); sd=nrm(side)
    def g(P):
        i=TR.query(P)[1]; q=P-c[i,:3]; t=T[i]; v=nz(sd-(t@sd)[:,None]*t); u=np.cross(t,v); a=np.abs((q*u).sum(1)); b=np.abs((q*v).sum(1)); r=c[i,3]; return smax(base(P)-.09*r,np.maximum(a,.5*a+.866*b)-.93*r,.25)
    r=c[:,3:4]*1.1; h=boxed(g,(c[:,:3]-r).min(0),(c[:,:3]+r).max(0)); h.c=c; return h
def frame(t,hint=(0,-1,0)):
    t=nrm(t); u=A(hint,float); u=u-(u@t)*t
    if np.linalg.norm(u)<1e-3: u=A([1.,0,0])-t[0]*t
    u=nrm(u); return np.stack([np.cross(u,t),u,t],-1)              # columns: side, hint direction, along
def E_(c,r,R=None):
    c=A(c,float); r=A(r,float); m=r.max() if R is not None else r; return boxed(lambda P:ell(P,c,r,R),c-m,c+m)
def mus(a,b,w,d=None,hint=(0,-1,0),ov=1.12):
    """muscle belly from a to b, half width w, half depth d towards the hint"""
    a=A(a,float); b=A(b,float); return E_((a+b)/2,(w,d or w,np.linalg.norm(b-a)/2*ov),frame(b-a,hint))
class M2:
    """distance to a flat outline, rasterised"""
    def __init__(s,poly,pad=8,k=10,blur=2.5,sharp=False):
        poly=A(poly,float); s.p=poly; s.o=poly.min(0)-pad; n=np.ceil((poly.max(0)+pad-s.o)*k).astype(int); im=Image.new('L',(n[0],n[1])); ImageDraw.Draw(im).polygon([tuple(q) for q in (poly-s.o)*k],fill=1); a=A(im)>0; s.d=gf(((edt(~a)-edt(a))/k).astype(np.float32),blur); s.k=k; s.lo,s.hi=poly.min(0),poly.max(0)
    def __call__(s,u,v):
        d=mc(s.d,[(v-s.o[1])*s.k,(u-s.o[0])*s.k],order=1,mode='nearest'); ou=np.maximum(np.maximum(s.o[0]-u,u-s.o[0]-s.d.shape[1]/s.k),0); ov=np.maximum(np.maximum(s.o[1]-v,v-s.o[1]-s.d.shape[0]/s.k),0); return d+np.hypot(ou,ov)
def onto(f,u,v,off=0.,ax=1,way=-1,far=260):
    """march on to a form along an axis: the place on it at (u,v) seen from the front (ax=1, way=-1), the back or the side"""
    o=[i for i in range(3) if i!=ax]; p=np.zeros((1,3)); p[0,o]=(u,v); p[0,ax]=way*far
    best=(1e9,None)
    for _ in range(400):
        d=float(f(p)[0])-off
        if d<best[0]: best=(d,p.copy())
        if d<.01: return p[0].copy()
        p[0,ax]-=way*np.clip(d*.8,.05,12)
        if p[0,ax]*way<-far: break
    p=best[1]                                      # sketched just past the edge: settle on the flank
    for _ in range(12): p=p-grad(f,p,.2)*(f(p)-off)[:,None]*.9
    return p[0].copy()
def ride(f,pts,off=0.,ax=1,way=-1,n=None):
    """a roll lying on a form: pts (u,v,radius[,extra height]) sketched in one view"""
    q=[(*onto(f,p[0],p[1],off+(p[3] if len(p)>3 else 0),ax,way),p[2]) for p in pts]; return tube(q,n)
def half(p,n):
    """everything on the far side of a plane, for trimming"""
    p=A(p,float); n=nrm(n); g=lambda P:-(P-p)@n; g.lo=A([-1e3]*3); g.hi=A([1e3]*3); return g
def plate(base,off,poly,y0=99,y1=-99,k=1.2,ax=(0,2)):
    """armour: the base form grown by off, cut out along an outline drawn in one view"""
    m=poly if isinstance(poly,M2) else M2(poly)
    def f(P):
        d=smax(base(P)-off,m(P[:,ax[0]],P[:,ax[1]]),k)
        if y0<90: d=smax(d,P[:,1]-y0,k)
        if y1>-90: d=smax(d,y1-P[:,1],k)
        return d
    lo=base.lo-off; hi=base.hi+off; lo=lo.copy(); hi=hi.copy()
    for i,a in enumerate(ax): lo[a]=max(lo[a],m.lo[i]); hi[a]=min(hi[a],m.hi[i])
    if y0<90: hi[1]=min(hi[1],y0)
    if y1>-90: lo[1]=max(lo[1],y1)
    return boxed(f,lo,hi)
def trim(f,poly,ax=(0,2),k=1.5):
    """cut a finished plate along a second outline"""
    m=poly if isinstance(poly,M2) else M2(poly); return boxed(lambda P:smax(f(P),m(P[:,ax[0]],P[:,ax[1]]),k),f.lo,f.hi)
def join(*fs,k=2.):
    def f(P):
        d=fs[0](P)
        for g in fs[1:]: d=smin(d,g(P),k)
        return d
    return boxed(f,np.min([g.lo for g in fs],0),np.max([g.hi for g in fs],0))
def slab(a,b,w,d,r=1.2,hint=(0,-1,0)):
    """rounded bar from a to b, half width w, half depth d"""
    a=A(a,float); b=A(b,float); R=frame(b-a,hint); L=np.linalg.norm(b-a)/2; h=A([w,d,L])-r; m=(a+b)/2; e=np.linalg.norm([w,d,L])
    def f(P): q=np.abs((P-m)@R)-h; return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
    return boxed(f,m-e,m+e)
def cut(a,*bs,k=.8):
    def f(P):
        d=a(P)
        for b in bs: d=smax(d,-b(P),k)
        return d
    return boxed(f,a.lo,a.hi)
def claw(a,b,r,bend=(0,0,0),n=20):
    """curved spike from a to a sharp tip b"""
    a=A(a,float); b=A(b,float); m=(a+b)/2+A(bend,float); t=np.linspace(0,1,n)[:,None]; c=(1-t)**2*a+2*t*(1-t)*m+t*t*b; return tube(np.c_[c,r*(1-t[:,0]**1.35)*.97+.10],0)
def hole(c,r,y0=-99,y1=99,axis=(0,1,0),fun=0.):
    """round bore along an axis; r=(half width, half height)"""
    c=A(c,float); t=nrm(axis); R=frame(t,(0,0,1)); r=np.broadcast_to(A(r,float),2)
    def f(P): q=(P-c)@R; w=1+fun*np.abs(q[:,2])/r.min(); e=np.hypot(q[:,0]/r[0],q[:,1]/r[1])/w; return np.maximum(np.maximum((e-1)*r.min(),y0-q[:,2]),q[:,2]-y1)
    f.lo=A([-1e3]*3); f.hi=A([1e3]*3); return f
class Part:
    def __init__(s,name,fn,mat='flesh',bone=None,k=.6,op='+',lid=None,sym=True): s.name=name; s.fn=fn; s.mat=mat; s.bone=bone; s.k=k; s.op=op; s.lid=lid or (mat if mat=='flesh' else name); s.sym=sym
CARE_INV,CARE_F=True,.003
class Group:
    """parts melted into one mesh"""
    def __init__(s,name,parts,h=.6,tris=9500,sym=True,hide=None,ang=58,floor=True,warp=None,grow=0,care=None): s.care=care; s.name=name; s.parts=parts; s.h=h; s.tris=tris; s.sym=sym; s.hide=hide; s.ang=ang; s.floor=floor; s.warp=warp; s.grow=grow
    def ev(s,p,P,Q): return p.fn(Q if p.sym else P)
    def field(s,P):
        P=np.asarray(P,float); sh=P.shape[:-1]; P=P.reshape(-1,3); Z0=P[:,2]; P=P if s.warp is None else s.warp(P); Q=P*[1,1,1]; Q[:,0]=np.abs(Q[:,0]); d=None
        for p in s.parts:
            e=s.ev(p,P,Q)
            if p.op=='+': d=e if d is None else smin(d,e,p.k)
            else: d=smax(d,-e,p.k)
        if s.floor: d=smax(d,-Z0,.5)
        return d.reshape(sh)
    def bounds(s):
        a=[p for p in s.parts if p.op=='+']; lo=np.min([p.fn.lo for p in a],0)-2-s.grow; hi=np.max([p.fn.hi for p in a],0)+2+s.grow; xm=max(abs(lo[0]),abs(hi[0]))
        lo[0]=0 if s.sym else -xm; hi[0]=xm; return lo,hi
    def ids(s,P):
        """nearest part, distance to it, distance to the nearest part drawn as a separate thing, distance to cuts and which"""
        P=P if s.warp is None else s.warp(P); Q=P.copy(); Q[:,0]=np.abs(Q[:,0]); add=[i for i,p in enumerate(s.parts) if p.op=='+']; cu=[i for i,p in enumerate(s.parts) if p.op!='+']; D=np.stack([s.ev(s.parts[i],P,Q) for i in add],-1); Cc=[(i,s.ev(s.parts[i],P,Q)) for i in cu]
        for i,e in Cc: j_=[j for j,a in enumerate(add) if a<i]; D[:,j_]=np.maximum(D[:,j_],-e[:,None])      # what a cut took away is no longer there
        b=D.argmin(-1); lid=[s.parts[i].lid for i in add]; u={l:j for j,l in enumerate(dict.fromkeys(lid))}; L=A([u[l] for l in lid]); D2=np.where(L[None]==L[b][:,None],99,D).min(-1); D3=np.where(np.arange(len(add))[None]==b[:,None],99,D).min(-1); C=np.stack([e for _,e in Cc],-1) if cu else np.full((len(P),1),99.); pid=A(add)[b]
        for j,i in enumerate(cu): C[:,j]=np.where(pid>i,99,C[:,j])          # a cut only bites what was there before it
        return pid,D[np.arange(len(P)),b],D2,C,cu,D3
def fuse(parts,*skip):
    """the melted form of some parts, to lay armour on"""
    ps=[p for p in parts if p.op=='+' and p.mat=='flesh' and p.name not in skip]; g=Group('t',ps,floor=False); return boxed(g.field,np.min([p.fn.lo for p in ps],0),np.max([p.fn.hi for p in ps],0))
def swing(c,deg):
    """turn a group about a crosswise axis through c=(y,z); positive opens a jaw"""
    a=np.radians(deg); C,S_=np.cos(a),np.sin(a); y0,z0=c
    def w(P): y,z=P[:,1]-y0,P[:,2]-z0; return np.stack([P[:,0],y0+C*y+S_*z,z0-S_*y+C*z],-1)
    return w
def par(f,P,n=16):
    with TE(4) as ex: return np.concatenate(list(ex.map(lambda i:f(P[i]),np.array_split(np.arange(len(P)),n))))
def build(g,out):
    """field -> triangles -> clean low mesh with exact normals, one half for symmetric groups"""
    import bpy,warnings; warnings.filterwarnings('ignore'); bpy.ops.wm.read_factory_settings(use_empty=True); lo,hi=g.bounds(); lo[2]=max(lo[2],-.6 if g.floor else lo[2]); P,o=grid(lo,hi,g.h); sh=P.shape[:-1]; C_,_=grid(lo,hi+4*g.h,4*g.h); Dc=par(lambda q:g.field(q).astype(np.float32),C_.reshape(-1,3),8).reshape(C_.shape[:-1])
    ix_=np.meshgrid(*[np.arange(n)/4 for n in sh],indexing='ij'); D=mc(Dc,ix_,order=1,mode='nearest'); near=np.abs(D)<4*g.h*1.6+1.2; D[near]=par(lambda q:g.field(q).astype(np.float32),P[near],24); D=np.where(np.abs(D)<2e-3,np.where(D<0,-2e-3,2e-3),D).astype(np.float32); v,t,_,_=measure.marching_cubes(D,0,allow_degenerate=False); v=v*g.h+o; t=t[:,::-1]
    from scipy.sparse.csgraph import connected_components as cc; from scipy.sparse import coo_matrix as cm
    k,l=cc(cm((np.ones(len(t)*2),(t[:,[0,1]].ravel(),t[:,[1,2]].ravel())),shape=(len(v),)*2),directed=False); c=np.bincount(l[t[:,0]],minlength=k); t=t[c[l[t[:,0]]]>60]; us=np.unique(t); ix=np.full(len(v),-1); ix[us]=np.arange(len(us)); v=v[us]; t=ix[t]
    want=g.tris
    for go in range(4):                              # thin the closed form, then drop what the body hides
        m=bpy.data.meshes.new('s'); m.from_pydata(v.tolist(),[],t.tolist()); ob=bpy.data.objects.new('s',m); bpy.context.scene.collection.objects.link(ob); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob; dm=ob.modifiers.new('d','DECIMATE'); dm.ratio=min(1,want/len(t))
        if g.care is not None: vg=ob.vertex_groups.new(name='care'); vg.add(np.where(g.care(v))[0].tolist(),.95,'REPLACE'); dm.vertex_group='care'; dm.vertex_group_factor=CARE_F; dm.invert_vertex_group=CARE_INV      # keep fine rims fine
        bpy.ops.object.modifier_apply(modifier='d')
        if g.hide is not None:
            q=A([p.co[:] for p in ob.data.vertices]); b=par(g.hide,q)<0; T=A([list(p.vertices) for p in ob.data.polygons]); keep=~b[T].all(1); T=T[keep]; us=np.unique(T); ix=np.full(len(q),-1); ix[us]=np.arange(len(us)); m2=bpy.data.meshes.new('s2'); m2.from_pydata(q[us].tolist(),[],ix[T].tolist()); ob.data=m2
        n_=len(ob.data.polygons); print('pass',go,'want',round(want),'got',n_,flush=True)
        if .94*g.tris<n_<=g.tris*1.005 or want>=len(t): break
        if n_>want*1.5 and g.hide is None or n_>g.tris*3: v=v+np.random.RandomState(go).uniform(-1,1,v.shape)*2e-3*(np.abs(v[:,:1])>.01)      # stuck on a freak triangle: nudge and retry
        else: want*=g.tris/n_*.995
        bpy.data.objects.remove(ob)
    assert n_<=g.tris*1.02,'did not simplify %d'%n_
    if g.sym:
        for q in ob.data.vertices:
            if q.co.x<g.h*.45: q.co.x=0
    zero=A([q.co.x==0 for q in ob.data.vertices]) if g.sym else None
    V,f,n,uv=finish(ob,lambda q:par(g.field,q.reshape(-1,3),8).reshape(q.shape[:-1]) if len(q)>4000 else g.field(q),h=.3,it=2,ang=g.ang)
    if g.sym: V[zero,0]=0; n[zero,0]=0; n=nz(n)
    np.savez(W+out+'.npz',v=np.zeros((0,3)),q=np.zeros((0,4),int),n=np.zeros((0,3)),uv=np.zeros((0,2)),at=np.zeros((0,3)),pt=np.zeros(0),rv=V,rn=n,ruv=uv,rlv=A([i for q in f for i in q]),rls=np.cumsum([0]+[len(q) for q in f]),rpart=0); print(out,'dense',len(t),'low',len(f),'pieces',int((c>60).sum()),flush=True)
def clo(l,n=80):
    """rounded closed outline through the sketched points"""
    q=A(l,float); q=np.r_[q,q[:1]]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; return CS(s,q,bc_type='periodic')(np.linspace(0,s[-1],n,endpoint=False))
def tooth(x,y,zt,zb,w,d=None,lean=(0,0),turn=0):
    """a tooth with a rounded crown: from the gum zt to the tip zb"""
    a=A([x,y,zt],float); b=A([x+lean[0],y+lean[1],zb],float); g=np.radians(turn); return E_((a+b)/2,(w,d or w*.9,abs(zt-zb)/2*1.08),frame(b-a,(np.sin(g),-np.cos(g),0)))
