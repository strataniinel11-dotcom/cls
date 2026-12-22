"""All geometry of the Hexcrawler. Every number is a sheet pixel read off the model sheet (front, side, back and callouts).
usage: python geo.py [body skull shell legs]  ->  .work/<object>.npz"""
import numpy as np, sys, os
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); W=H+'/../.work/'
from sdf import *
from scipy.interpolate import PchipInterpolator as PI
SM=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def nz(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
class Obj:
    """collects parts; per vertex: a,b = surface parameters for the painter, part id, smoothing group"""
    def __init__(s): s.V=[];s.F=[];s.UV=[];s.AT=[];s.PT=[];s.G=[];s.N=[];s.isl=0;s.n=0
    def grid(s,P,part,a=None,b=None,flip=False,group=0,uv=None,c=None):
        P=A(P,float); r,k,_=P.shape; i=np.arange(r*k).reshape(r,k); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
        if flip: q=q[:,::-1]
        v=P.reshape(-1,3); area=np.linalg.norm(np.cross(v[q[:,2]]-v[q[:,0]],v[q[:,3]]-v[q[:,1]]),axis=1); q=q[area>1e-4]
        if uv is None:
            du=np.linalg.norm(np.diff(P,axis=1),axis=-1); dv=np.linalg.norm(np.diff(P,axis=0),axis=-1); L=du.sum(1).max(); u=np.r_[0,np.cumsum(du.max(0))]; u=u/u[-1]*L if u[-1]>0 else u; w=np.r_[0,np.cumsum(dv.max(1))]; uv=np.stack(np.meshgrid(u,w),-1)
        z=np.zeros((r,k)); a=z if a is None else np.broadcast_to(a,(r,k)); b=z if b is None else np.broadcast_to(b,(r,k)); c=z if c is None else np.broadcast_to(c,(r,k))
        s.V.append(v); s.F.append(q+s.n); s.UV.append(uv.reshape(-1,2)+[s.isl*1000.,0]); s.AT.append(np.stack([a,b,c],-1).reshape(-1,3)); s.PT.append(np.full(len(v),part)); s.G.append(np.full(len(v),group)); s.N.append(np.zeros((len(v),3))); s.isl+=1; s.n+=len(v)
    def raw(s,v,f,n,uv,part):                      # triangles/quads with split uv corners
        lv=A([i for t in f for i in t]); s.rawd=dict(v=v,f=f,n=n,uv=uv,part=part)
    def save(s,name):
        V=np.concatenate(s.V) if s.V else np.zeros((0,3)); F=np.concatenate(s.F) if s.F else np.zeros((0,4),int); G=np.concatenate(s.G) if s.G else np.zeros(0)
        n=np.zeros_like(V); fn=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]) if len(F) else np.zeros((0,3))
        for i in range(4): np.add.at(n,F[:,i],fn)
        if len(V):
            _,inv=np.unique(np.c_[np.round(V,2),G],axis=0,return_inverse=True); inv=inv.ravel(); acc=np.zeros((inv.max()+1,3)); np.add.at(acc,inv,n); n=nz(acc[inv])
        d=dict(v=V,q=F,n=n,uv=np.concatenate(s.UV) if s.UV else np.zeros((0,2)),at=np.concatenate(s.AT) if s.AT else np.zeros((0,3)),pt=np.concatenate(s.PT) if s.PT else np.zeros(0))
        if hasattr(s,'rawd'):
            r=s.rawd; d.update(rv=r['v'],rn=r['n'],ruv=r['uv'],rlv=A([i for t in r['f'] for i in t]),rls=np.cumsum([0]+[len(t) for t in r['f']]),rpart=r['part'])
        for p in np.unique(d['pt']):
            if name=='shell' and 20<=p<28:               # open strips have no volume: the edge shared with the plate must run the other way round
                ids=np.unique(np.round(V,3),axis=0,return_inverse=True)[1].ravel(); E=[{(a,b) for f in ids[F[d['pt'][F[:,0]]==q]] for a,b in zip(f,np.roll(f,-1)) if a!=b} for q in(p-10,p)]; assert not E[0]&E[1] and len(E[1]&{(b,a) for a,b in E[0]})>40,(name,p,'lip inside out'); continue
            for sg in(1,-1):
                f=F[(d['pt'][F[:,0]]==p)&((V[F].mean(1)[:,0]*sg>0)|(p not in(5,)))]; v=V[f]; v=v-v.reshape(-1,3).mean(0); vol=sum(np.einsum('ij,ij->i',v[:,0],np.cross(v[:,i],v[:,i+1])).sum() for i in(1,2)); assert vol>0 or not len(f),(name,p,'inside out')
        np.savez(W+name+'.npz',**d); print(name,'verts',len(V),'tris',2*len(F)+(sum(len(t)-2 for t in s.rawd['f']) if hasattr(s,'rawd') else 0))
def circ(n): return np.linspace(0,2*np.pi,n+1)
# ============================================================ THORAX
HOLE=(0.,61.0); SIDE=(-3.0,63.4)
rf=lambda y: 12.4+5.2*np.clip((np.abs(y)-24)/19,0,1)**1.7            # front/back bore flares to a dark collar
rs=lambda x: 11.5+1.5*np.clip((np.abs(x)-26)/16,0,1)**1.4
def thorax0(P):
    d=ell(P,(0,1,75.2),(43.6,46.5,45.0)); d=smin(d,ell(P,(0,-7,103),(41.5,40,29)),9); d=smin(d,ell(P,(0,30,103),(42,30,29)),9); return smin(d,ell(P,(0,-33,100),(25,17,20)),9)
def thorax(P):
    x,y,z=P[...,0],P[...,1],P[...,2]; d=thorax0(P); r1=np.hypot(x,z-HOLE[1]+1.6*np.clip((np.abs(y)-24)/19,0,1)); r2=np.hypot(y-SIDE[0],z-SIDE[1])
    f=1-SM(28,38,np.abs(x))
    lip=(1-.85*SM(62,46,z))*(.5*np.exp(-((r1-19.8)/1.5)**2)+1.0*np.exp(-((r1-18.5)/5.0)**2))*SM(20,34,np.abs(y))*f+.35*np.exp(-((r2-15.0)/1.3)**2)*SM(26,36,np.abs(x)); d=d-lip      # raised collar of plating round each mouth
    return smax(smax(d,rf(y)-r1,1.6),rs(x)-r2,1.6)
ANG=float(os.environ.get("ANG","56"))
HIPS=dict(F=((37.2,-24.2,91.0),(.78,-.60,.10),14.0),M=((41.4,7.6,89.2),(.98,.05,.10),12.8),R=((38.4,37.4,88.6),(.84,.52,.10),12.8))
def quadmesh(f,box,h,nq,name):
    """marching cubes -> quadriflow -> snapped to the field, smart uv"""
    import bpy,bmesh; bpy.ops.wm.read_factory_settings(use_empty=True)
    def mk(v,t):
        m=bpy.data.meshes.new('m'); m.from_pydata(v.tolist(),[],t.tolist()); o=bpy.data.objects.new('m',m); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; return o
    v,t=mesh(f,A(box[0])+.13,box[1],h); src=mk(v,t); src.data.remesh_voxel_size=h; bpy.ops.object.voxel_remesh(); best=None
    def st(m): b=bmesh.new(); b.from_mesh(m); r=(abs(b.calc_volume()),sum(not e.is_manifold for e in b.edges)); b.free(); return r
    v0,_=st(src.data)
    for sd in range(8):
        o=src.copy(); o.data=src.data.copy(); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        r=bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=False,mode='FACES',target_faces=nq+sd*41,seed=sd); v1,bad=st(o.data); print(name,'quadriflow',sd,r,len(o.data.polygons),round(v1/v0,3),bad,flush=True)
        if 'FINISHED' in r and bad==0 and abs(v1/v0-1)<.03: break
    else: raise SystemExit('no clean remesh')
    return finish(o,f)
def grad(f,v,h):
    e=np.eye(3)*h; return nz(np.stack([f(v+e[i])-f(v-e[i]) for i in range(3)],-1))
def finish(o,f,h=.5,it=5,ang=66):
    import bpy
    v=A([q.co[:] for q in o.data.vertices])
    for _ in range(it): e=np.eye(3)*h; G=np.stack([f(v+e[i])-f(v-e[i]) for i in range(3)],-1)/(2*h); v=v-G*np.clip(f(v)/np.maximum((G*G).sum(-1),.25),-.6,.6)[:,None]*.9
    o.data.vertices.foreach_set('co',v.ravel()); n=grad(f,v,h); o.data.update()
    for p in o.data.polygons:
        if np.dot(p.normal,n[list(p.vertices)].sum(0))<0: p.flip()
    o.data.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(ang),island_margin=.002,area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
    fs=[tuple(p.vertices) for p in o.data.polygons]; uv=A([l.uv[:] for l in o.data.uv_layers.active.data]); k=0; ua=0
    for q in fs:
        p=uv[k:k+len(q)]; k+=len(q); ua+=.5*abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))
    uv=uv*np.sqrt(sum(p.area for p in o.data.polygons)/ua); return v,fs,n,uv
def body():
    o=Obj(); o.raw(*quadmesh(thorax,((-50,-52,24),(50,66,138)),.8,7200,'body'),0)
    # neck: three dark overlapping rings. (front point top/bottom, half width) read off the side view
    ST=[((-51.0,133.5),(-58.5,99.0),15.5),((-45.2,132.0),(-53.0,93.5),18.5),((-38.5,130.5),(-47.0,88.5),21.5),((-26.0,126.0),(-27.0,83.0),25.0)]
    ph=circ(30); 
    for i in range(3):
        a,b=ST[i],ST[i+1]; R=[];aa=[]
        for s,k in ((-.10,-3.2),(-.02,-1.2),(.06,.1),(.2,.8),(.45,1.0),(.7,.7),(.9,.1),(1.0,-1.6)):
            T=A(a[0])+(A(b[0])-A(a[0]))*s; B=A(a[1])+(A(b[1])-A(a[1]))*s; w=a[2]+(b[2]-a[2])*s+k; c=(T+B)/2; h=(T-B)/2; hl=np.linalg.norm(h); h=h*(hl+k)/hl
            R.append(np.stack([w*np.sin(ph),c[0]+h[0]*np.cos(ph),c[1]+h[1]*np.cos(ph)],-1)); aa.append(s)
        o.grid(R,1+i,a=A(aa)[:,None],b=ph[None],flip=False,group=10+i)
    # red hip cups
    for j,(k,(c,n,r)) in enumerate(HIPS.items()):
        for sd in(1,-1):
            n_=nz(A(n)); up=nz(A([0,0,1.])-n_*n_[2]); t=np.cross(up,n_); R=[];aa=[]
            for s,(rr,h) in enumerate(((1.0,-6.0),(1.03,-2.0),(1.02,.8),(.99,2.4),(.93,3.6),(.82,3.8),(.71,3.1),(.62,1.6),(.55,-1.0))):
                R.append(A(c)+n_*h+(np.cos(ph)[:,None]*up*1.02+np.sin(ph)[:,None]*t*.97)*r*rr); aa.append(s/8)
            R=A(R)*[sd,1,1]; o.grid(R,5,a=A(aa)[:,None],b=ph[None],flip=sd>0,group=20+j*2+(sd>0))
    o.save('body')
# ============================================================ SKULL
def skull():
    import bpy; from skull import skull as f,SP
    bpy.ops.wm.read_factory_settings(use_empty=True); v,t=mesh(f,(-31,-101,74),(31,-46,162),.42)
    from scipy.sparse.csgraph import connected_components as cc; from scipy.sparse import coo_matrix as cm
    k,l=cc(cm((np.ones(len(t)*2),(t[:,[0,1]].ravel(),t[:,[1,2]].ravel())),shape=(len(v),)*2),directed=False); b=np.bincount(l).argmax(); print('skull pieces',k,np.bincount(l)[:6]); keep=l==b; ix=np.cumsum(keep)-1; t=ix[t[keep[t[:,0]]]]; v=v[keep]
    m=bpy.data.meshes.new('s'); m.from_pydata(v.tolist(),[],t.tolist()); o=bpy.data.objects.new('s',m); bpy.context.scene.collection.objects.link(o); o.select_set(True); bpy.context.view_layer.objects.active=o
    d=o.modifiers.new('d','DECIMATE'); d.ratio=18200/len(t); bpy.ops.object.modifier_apply(modifier='d'); ob=Obj(); ob.raw(*finish(o,f,h=.35,it=2,ang=ANG),0)
    q=np.linspace(0,1,34); L=np.r_[0,np.cumsum(np.hypot(np.diff(SP[:,0]),np.diff(SP[:,2])))]; L/=L[-1]; z,hw,yf,yb=(PI(L,SP[:,i])(q) for i in range(4)); a=np.linspace(0,1,9)
    for sd in(1,-1):                                # two halves meet in a hard keel at the front
        X=np.interp(a,(0,.2,.45,.6,.8,1),(0,.52,.95,1,.72,0)); Y=np.interp(a,(0,.2,.45,.6,.8,1),(0,.16,.42,.58,.84,1))
        # keel edge stays crisp, flank slightly hollow like split bone
        G=np.stack([sd*hw[:,None]*X[None],yf[:,None]+(yb-yf)[:,None]*Y[None],np.repeat(z[:,None],9,1)],-1); ob.grid(G,1,a=q[:,None],b=a[None],flip=sd>0,group=1+(sd>0),c=sd)
    ob.save('skull')
# ============================================================ SHELL PLATES + BELLY
# rear edge of plate k: T top, B bottom (y,z), half width
RE=[((10.7,131.6),(9.5,100),44.0),((28.9,135.6),(35.0,103),45.5),((57.0,153.0),(61.0,108.6),51.5),((91.0,157.0),(86.6,110.8),53.6),((118.5,146.0),(106.6,110.0),45.0),((136.6,129.2),(123.6,106.0),35.5),((147.2,111.6),(135.4,100.6),27.0)]
MID=[(-15.5,140.0,42.5),(20.0,132.2,45.0),(42.0,146.0,49.5),(74.5,158.6,54.6),(105.5,152.8,50.5),(128.5,138.4,41.0),(142.8,121.0,32.0)]
WAVE=PI([0,.05,.13,.25,.45,.65,.78,.9,.96,1],[9.5,4.2,1.2,4.4,6.8,3.0,.4,.6,2.2,6.0])
PL=[]                                               # (Tf,Tm,Tr,Bf,Br,wf,wm,wr)
for k in range(7):
    T,B,w=RE[k]
    if k==0: Tf,Bf,wf=(-39.5,133.6),(-43,100),29.5
    else: Tf,Bf,wf=(RE[k-1][0][0]-3.2,RE[k-1][0][1]-2.6),(RE[k-1][1][0]-3.2,RE[k-1][1][1]+1.0),RE[k-1][2]-2.6
    if k: g=A(MID[k-1][:2])-A(RE[k-1][0]); g=g/np.linalg.norm(g)*4.5; Tf=(Tf[0]+g[0],Tf[1]+g[1]-.3)          # hidden tuck under the plate in front
    PL.append((Tf,MID[k][:2],T,Bf,B,wf,MID[k][2],w))
PL.append(((142.4,115.0),(150.4,103.6),(151.6,89.6),(132.4,101.6),(151.2,89.4),24.6,16.5,.35))
def lag(a,b,c,s): return A(a)*((s-.5)*(s-1)*2)[...,None]+A(b)*(-4*s*(s-1))[...,None]+A(c)*(s*(s-.5)*2)[...,None]
def plate(o,k):
    Tf,Tm,Tr,Bf,Br,wf,wm,wr=PL[k]; Ls=np.linalg.norm(A(Tr)-A(Tm))+np.linalg.norm(A(Tm)-A(Tf)); Ls2=max(Ls,np.linalg.norm(A(Br)-A(Bf))); r=2.1; tail=k==7
    def pt(s,b):
        T=lag(Tf,Tm,Tr,s); B=A(Bf)*(1-s)[...,None]+A(Br)*s[...,None]; w=lag([wf],[wm],[wr],s)[...,0]; HH=np.maximum(np.linalg.norm(T-B,axis=-1),.3)
        if k==0: L=WAVE(s)
        elif tail: L=0*s
        else: q=min(.32,5.0/Ls2); e=np.clip((np.abs(2*s-1)-(1-2*q))/(2*q),0,1); L=5.0*(1-np.sqrt(np.clip(1-e*e,0,1)))
        ph=b*np.arccos(np.clip(L/HH,0,.95)); h=np.cos(ph)**.93; p=B+(T-B)*h[...,None]; return np.stack([w*np.sin(ph),p[...,0],p[...,1]],-1)
    Lb=1.35*np.hypot(wm,A(Tm)[1]-(Bf[1]+Br[1])/2)/1.0
    ed=A([0,.18,.55,1.15,2.1,3.6]); ns=max(5,int(Ls/4.5)); s=np.r_[ed/Ls2,np.linspace(5.6,Ls2-5.6,ns)/Ls2,1-ed[::-1]/Ls2]
    if tail: s=np.r_[ed/Ls2,np.linspace(.3,1,9)]
    nb=30 if not tail else 20; b=np.r_[-1+ed/Lb,np.linspace(-1+6/Lb,1-6/Lb,nb),1-ed[::-1]/Lb]
    S,B=np.meshgrid(s,b,indexing='ij'); e=1e-3; P=pt(S,B); du=pt(np.clip(S+e,0,1),B)-pt(np.clip(S-e,0,1),B); dv=pt(S,np.clip(B+e,-1,1))-pt(S,np.clip(B-e,-1,1)); N=nz(np.cross(dv,du)); c=P-[0,70 if k>2 else 0,95]; 
    if (N*c).sum()<0: N=-N
    ds=np.minimum(S,1-S if not tail else 9)*Ls2; db=(1-np.abs(B))*Lb; a1,a2=np.clip(r-ds,0,r),np.clip(r-db,0,r); q=np.minimum(np.hypot(a1,a2),r); off=r*(1-np.sqrt(np.clip(1-(q/r)**2,0,1))); dl=np.minimum(ds,db)
    ridge=.55*np.exp(-((dl-2.6)/1.3)**2)                                # soft bead just inside the rim, as the sheet draws it
    puff=(1.1 if not tail else .5)*np.sin(np.pi*np.clip(S,0,1))**.7
    P=P+N*(puff+ridge-off)[...,None]; o.grid(P,10+k,a=S,b=B,c=dl,flip=False,group=30+k)
    # folded-under lip closes the plate against the body
    i=np.arange(P.shape[0]*P.shape[1]).reshape(P.shape[:2]); lo=np.r_[i[0,:-1],i[:-1,-1],i[-1,:0:-1],i[::-1,0]]; p=P.reshape(-1,3)[lo]; n=N.reshape(-1,3)[lo]; cen=P.reshape(-1,3).mean(0); td=nz((cen-p)-n*((cen-p)*n).sum(-1,keepdims=True))
    o.grid([p,p-n*1.5+td*.25,p-n*2.5+td*1.6,p-n*2.6+td*5.0]+([] if tail else [p-n*13+td*7]),20+k,a=A([0,.3,.6,1]+([] if tail else [1]))[:,None],flip=True,group=30+k)
SEAM=A([47,63.5,84,103,121,133]); 
TOP=PI([36,48,57,75,91,105,118,128,136,143,150.5],[128,137,147,153,151.5,146,138,129,120,109,90.5]); BOT=PI([36,46,56,67,80,94,108,117,130,142,150.5],[81,78,73.4,70.8,70.8,72.6,76.4,80,85.6,89.0,90.0])
WID=PI([36,46,62,75,86,97,106,117,127,138,146,150.5],[38,44,49.5,51.6,51.4,47.6,43.4,36,29,18.5,8,.2]); CEN=PI([36,60,90,110,125,140,150.5],[106,109,111,109.5,105,98.5,90.2])
def shell():
    o=Obj()
    for k in range(8): plate(o,k)
    ys=np.unique(np.round(np.r_[np.linspace(38,150.4,26),*[q+A([-1.6,-.7,0,.7,1.6]) for q in SEAM]],2)); keep=[ys[0]]
    for y in ys[1:]:
        if y-keep[-1]>.45: keep.append(y)
    ys=A(keep); ph=circ(36); Y=np.repeat(ys[:,None],37,1); w,t,b,c=WID(ys)[:,None],TOP(ys)[:,None]-5,BOT(ys)[:,None],CEN(ys)[:,None]; t=np.maximum(t,c+.1); co,si=np.cos(ph)[None],np.sin(ph)[None]
    f=(np.abs(co)**2.15+np.abs(si)**2.15)**(-1/2.15); X=w*si*f*np.where(co>0,.93,1); Z=c+np.where(co>0,(t-c),(c-b))*co*f
    sd=np.min(np.abs(Y[...,None]-SEAM),-1); g=1-.021*np.exp(-(sd/.8)**2)+.012*np.exp(-((sd-3)/2.5)**2); X*=g; Z=c+(Z-c)*g
    Y2=Y+.075*(CEN(ys)[:,None]-Z)*np.clip((ys[:,None]-40)/20,0,1)*np.clip((149-ys[:,None])/12,0,1); o.grid(np.stack([X,Y2,Z],-1),18,a=Y,b=ph[None],c=sd,flip=False,group=50); o.save('shell')
# ============================================================ LEGS
J=dict(F=[(39.9,-26.2,89.4),(47.6,-27.5,58.6),(81.5,-55.5,83.0),(102.5,-80,41.5),(106.8,-85.0,11.5)],M=[(45.2,8.0,87.8),(54.0,6.5,58.4),(96.5,13.0,89.0),(124.5,15.2,43.5),(128.6,16.2,11.5)],R=[(41.0,38.6,87.2),(55.5,43.2,58.6),(77.8,74.0,88.0),(91.2,99.4,42.0),(95.6,104.6,11.0)])
FD=dict(F=(.68,-.73),M=(1.,.04),R=(.44,.90))
# section radii along each segment: t, outer, inner, side
PROF=[A([(0,8.0,8.0,8.0),(.12,8.5,8.4,8.3),(.3,8.0,8.0,8.0),(.55,7.0,7.0,7.2),(.78,7.6,7.4,7.6),(.92,8.9,8.8,8.6),(1,9.3,9.0,8.6)]),
 A([(0,9.3,9.0,8.6),(.09,9.6,9.4,8.8),(.28,8.2,8.6,8.0),(.52,6.6,7.0,6.7),(.76,7.4,7.2,7.0),(.92,9.0,8.2,8.0),(1,8.8,8.0,7.8)]),
 A([(0,8.6,7.8,7.6),(.07,9.4,8.0,8.2),(.25,9.2,7.8,8.2),(.45,7.3,6.5,6.7),(.62,6.5,5.8,6.1),(.80,7.5,7.6,7.4),(.92,8.5,8.7,8.3),(1,8.1,8.3,7.9)]),
 A([(0,6.9,7.1,6.7),(.10,7.3,7.6,7.1),(.32,6.0,6.3,6.0),(.55,5.5,5.6,5.5),(.78,6.3,6.2,6.1),(.93,7.4,7.2,7.0),(1,7.0,6.8,6.6)])]
RING=[(8.6,2.7),(7.7,2.7),(6.3,2.5),(5.6,2.6)]            # red joint discs at j1, apex, j3, ankle: radius, half thickness
def xsec(phi):                                            # faint keel along the outside, flattened flanks: the sheet's three painted planes
    p=2.35; r=(np.abs(np.cos(phi))**p+np.abs(np.sin(phi))**p)**(-1/p); return r*(1+.035*np.exp(-(np.angle(np.exp(1j*phi))/.42)**2))
def leg(k,nu=22):
    o=Obj(); j=[A(q,float) for q in J[k]]; fd=nz(A([*FD[k],0.])); ph=circ(nu); hv=nz((j[4]-j[0])*[1,1,0]); D=[nz(j[i+1]-j[i]) for i in range(4)]
    e2=[nz(np.cross(hv,[0,0,1.]))]*4; e2=[nz(e-d*(e@d)) for e,d in zip(e2,D)]; mit=[D[0]]+[nz(D[i]+D[i+1]) for i in range(3)]+[nz(D[3]+A([0,0,-1.]))]
    for i in range(4):
        a,b=j[i],j[i+1]; ga=0 if i==0 else 2.1; gb=2.1; L=np.linalg.norm(b-a); pr=PROF[i]; f=[PI(pr[:,0],pr[:,c]) for c in(1,2,3)]
        # rows: rolled rim at each end, dense at the flares
        ed=A([(0,.80),(.0,.90),(.35,.965),(1.0,.995)]); mids=np.linspace(2.4,L-ga-gb-2.4,13); rows=[(q,k_) for q,k_ in ed]+[(q,1.) for q in mids]+[(L-ga-gb-q,k_) for q,k_ in ed[::-1]]; Ln=L-ga-gb
        if i==0: rows=[(-8.4,.02),(-8.1,.27),(-7.1,.52),(-5.2,.77),(-2.8,.93),(0,1.0)]+[(q,1.) for q in mids]+rows[-4:]
        R=[];T=[]; bend=.6 if i==2 else 0
        for q,sc in rows:
            t=np.clip(q/Ln,0,1); na=mit[i] if i else D[0]; nb=mit[i+1]; wa=1-SM(0,.42,t); wb=SM(.58,1,t); n=nz(D[i]+(na-D[i])*wa+(nb-D[i])*wb); c0=a+(na*ga if i else 0); c1=b-nb*gb*1.0; c=c0+(c1-c0)*(q/Ln if i==0 and q<0 else t)+(np.cross(e2[i],D[i])*0)
            u2=nz(e2[i]-n*(e2[i]@n)); u1=np.cross(u2,n); 
            if u1@A([hv[0]*.6,hv[1]*.6,.8])<0 and i!=0: pass
            ro,ri,rsd=(float(g(t)) for g in f); co,si=np.cos(ph),np.sin(ph); r1=np.where(co>0,ro,ri); w=xsec(ph)*sc; R.append(c+(co*r1*w)[:,None]*u1+(si*rsd*w)[:,None]*u2); T.append(t if not(i==0 and q<0) else q/40)
        R=A(R); cap=lambda p:np.repeat(p.mean(0)[None],nu+1,0)
        R=np.concatenate([[cap(R[0])],R,[cap(R[-1])]]) ; T=A([T[0]-.01]+T+[T[-1]+.01]); o.grid(R,30+i,a=T[:,None],b=ph[None],c=A([1.]+[0.]*(len(R)-2)+[1.])[:,None],flip=False,group=60+i)
    for i in range(4):                                    # joint discs, bulging band
        n=mit[i+1]; u2=nz(e2[i]-n*(e2[i]@n)); u1=np.cross(u2,n); r,h=RING[i]; R=[]; 
        for x,k_ in((-1.35,.55),(-1.1,.86),(-.75,.955),(-.3,1.0),(.3,1.0),(.75,.955),(1.1,.86),(1.35,.55)): R.append(j[i+1]+n*h*x+r*k_*(np.cos(ph)[:,None]*u1*1.04+np.sin(ph)[:,None]*u2))
        if i<3: o.grid(R,40+i,a=np.linspace(0,1,8)[:,None],b=ph[None],flip=False,group=70+i)
    # foot: red ankle ball and hooked claws
    c=j[4]+fd*1.6+A([0,0,-3.6]); lat=A([-fd[1],fd[0],0]); th=np.linspace(0,np.pi,11); R=[]
    for t in th: zz=np.cos(t)*(6.4 if t<np.pi/2 else 6.0); R.append(c+A([0,0,1.])*np.maximum(zz,.25-c[2])+(np.sin(t)**.7)*(1-.22*np.clip(zz/6.8,0,1))*((np.cos(ph)*np.where(np.cos(ph)>0,7.2,4.7))[:,None]*fd+(np.sin(ph)*5.1)[:,None]*lat)+fd*(.9-zz*.16))
    o.grid(R,44,a=np.linspace(0,1,11)[:,None],b=ph[None],flip=True,group=74)
    toes=[(0,0,1.18)] if k=='M' else [(-3.0,-14,1.0),(3.0,14,1.0)]
    for ti,(sx,an,sc) in enumerate(toes):
        g=np.radians(an); d=fd*np.cos(g)+lat*np.sin(g); l2=np.cross([0,0,1.],d); s0=c+lat*sx; z0=c[2]
        cp=A([(-3.0,-1.0,.02),(-2.4,-1.0,1.7),(-.6,-.8,3.0),(1.6,-.4,3.75),(4.5,1.0,4.3),(7.6,1.9,4.25),(10.6,1.1,3.7),(13.6,-1.4,2.75),(16.2,-4.6,1.55),(18.0,None,0.02)],dtype=object); xs=A([q[0] for q in cp],float)*(sc if sc>1 else 1); zs=A([q[1] if q[1] is not None else .15-z0 for q in cp],float); rr=A([q[2] for q in cp],float)*sc; q=np.linspace(0,1,17); L=np.r_[0,np.cumsum(np.hypot(np.diff(xs),np.diff(zs)))]; L/=L[-1]; X,Z,RR=(PI(L,q_)(q) for q_ in(xs,zs,rr)); dX,dZ=np.gradient(X),np.gradient(Z); nn=14; p2=circ(nn); R=[]
        for i in range(len(q)):
            t=nz(A([dX[i],dZ[i]])); up=d*-t[1]+A([0,0,1.])*t[0]; co,si=np.cos(p2),np.sin(p2); rz=np.where(co>0,1.05,.92); R.append(s0+d*X[i]+A([0,0,1.])*Z[i]+RR[i]*((co*rz)[:,None]*up+(si*.84)[:,None]*l2))
        R=A(R); R[...,2]=np.maximum(R[...,2],.0); o.grid(R,45+ti,a=q[:,None],b=p2[None],flip=True,group=80+ti)
    o.save('leg'+k)
if __name__=='__main__':
    w=sys.argv[1:] or ['body','skull','shell','legs']
    if 'body' in w: body()
    if 'skull' in w: skull()
    if 'shell' in w: shell()
    if 'legs' in w: [leg(k) for k in 'FMR']
