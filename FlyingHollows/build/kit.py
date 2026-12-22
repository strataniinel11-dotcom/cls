"""Shared sculpt kit for the Flying Hollows. Units are model sheet pixels (x = creature's left, -y = front, z = up)."""
import numpy as np, os, pickle, numba as nb
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, zoom
from scipy.interpolate import PchipInterpolator as PI
A=np.array; D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/..')+'/'; W=D+'.work/'; os.makedirs(W,exist_ok=True)
S=5/110                                                   # studs per sheet pixel: the grey avatar on the sheet is 5 studs tall
SM=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
# ------------------------------------------------------------------ signed distance shapes
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def rot(rx=0,ry=0,rz=0):
    rx,ry,rz=np.radians([rx,ry,rz]); cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz)
    return A([[cz,-sz,0],[sz,cz,0],[0,0,1]])@A([[cy,0,sy],[0,1,0],[-sy,0,cy]])@A([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def ell(P,c,r,R=None):
    q=P-A(c,'f')
    if R is not None: q=q@R.astype('f')
    r=A(r,'f'); k0=np.sqrt(((q/r)**2).sum(-1)); k1=np.sqrt(((q/r**2)**2).sum(-1)); return k0*(k0-1)/np.maximum(k1,1e-6)
def cone(P,a,b,ra,rb):
    a=A(a,'f');b=A(b,'f');ba=b-a; h=np.clip(((P-a)@ba)/(ba@ba),0,1); q=P-a-h[...,None]*ba; return np.sqrt((q*q).sum(-1))-(ra+(rb-ra)*h)
def chain(P,pts,k=2,sub=0):
    """rounded tube through (x,y,z,r) points; sub>0 smooths the path first"""
    if sub: pts=smooth(pts,(len(pts)-1)*sub+1)
    d=None
    for p,q in zip(pts[:-1],pts[1:]):
        c=cone(P,p[:3],q[:3],p[3],q[3]); d=c if d is None else smin(d,c,k)
    return d
def smooth(pts,n):
    """centripetal style resampling of a point list (any number of columns)"""
    p=A(pts,float); L=np.r_[0,np.cumsum(np.maximum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1),1e-6))]; t=np.linspace(0,L[-1],n)
    if len(p)<3: return np.stack([np.interp(t,L,p[:,i]) for i in range(p.shape[1])],-1)
    from scipy.interpolate import CubicSpline as CS
    x=CS(L,p[:,:3],bc_type='natural')(t); r=np.stack([PI(L,p[:,i])(t) for i in range(3,p.shape[1])],-1) if p.shape[1]>3 else np.zeros((n,0)); return np.concatenate([x,r],1)
def tab(rows):
    r=A(sorted(rows),float); f=PI(r[:,0],r[:,1]); q=np.linspace(r[0,0],r[-1,0],600); v=f(q); return lambda z: np.interp(z,q,v).astype('f')
def lathe(P,WX,YF,YB,z0,z1,p=2.2,k=3):
    """mass described by half width, front depth and back depth at each height"""
    x,y,z=P[...,0],P[...,1],P[...,2]; zc=np.clip(z,z0,z1); w=np.maximum(WX(zc),.6); f,b=YF(zc),YB(zc); c=(f+b)/2; hy=np.maximum((b-f)/2,.6)
    r=((np.abs(x)/w)**p+(np.abs(y-c)/hy)**p+1e-9)**(1/p); d=(r-1)*np.minimum(w,hy)*.95; return smax(smax(d,z-z1,k),z0-z,k)
def poly_sdf(poly,holes=(),pad=30,h=.5):
    """2D distance field of an outline as a lookup function of (x,z)"""
    import cv2; from scipy.ndimage import distance_transform_edt as edt
    p=A(poly,float); lo=p.min(0)-pad; hi=p.max(0)+pad; n=np.ceil((hi-lo)/h).astype(int)+1; ss=4; im=np.zeros((n[1]*ss,n[0]*ss),np.uint8); T=lambda q:np.round(((A(q,float)-lo)/h+.5)*ss*16).astype(np.int32)
    cv2.fillPoly(im,[T(p)],255,shift=4)
    for q in holes: cv2.fillPoly(im,[T(q)],0,shift=4)
    m=im>127; d=(edt(~m)-edt(m))/ss*h; d=d.reshape(n[1],ss,n[0],ss).mean((1,3)).astype('f')
    return lambda x,z: mc(d,[(z-lo[1])/h,(x-lo[0])/h],order=1,mode='nearest')
# ------------------------------------------------------------------ sculpt: sparse volume, isosurface, reduction, normals from the volume
class Vol:
    def __init__(s,D,lo,h,sym): s.D,s.lo,s.h,s.sym=D,A(lo,float),h,sym; s.B={}
    def bl(s,sig):
        if sig not in s.B: s.B[sig]=s.D if sig==0 else gf(s.D,sig/s.h,mode=['mirror' if s.sym else 'nearest','nearest','nearest'],truncate=3)
        return s.B[sig]
    def at(s,P,sig=0,order=1):
        q=np.abs(P[:,0]) if s.sym else P[:,0]; return mc(s.bl(sig),[(q-s.lo[0])/s.h,(P[:,1]-s.lo[1])/s.h,(P[:,2]-s.lo[2])/s.h],order=order,mode='nearest')
    def grad(s,P,sig=.6,e=None):
        e=e or s.h; g=np.stack([s.at(P+d,sig)-s.at(P-d,sig) for d in np.eye(3)*e],-1); return g/(2*e)
    def project(s,P,it=4):
        P=P.copy()
        for _ in range(it):
            g=s.grad(P,0); P-=g/np.maximum((g*g).sum(-1,keepdims=True),.25)*np.clip(s.at(P),-1.5,1.5)[:,None]
        return P
    def save(s,f): np.savez(f,D=s.D.astype(np.float16),lo=s.lo,h=s.h,sym=s.sym)
    @staticmethod
    def load(f): q=np.load(f); return Vol(q['D'].astype('f'),q['lo'],float(q['h']),bool(q['sym']))
def volume(f,lo,hi,h,sym=True,B=8):
    lo=A(lo,float); hi=A(hi,float)
    if sym: lo[0]=0
    n=(np.ceil((hi-lo)/h/B).astype(int))*B+1; hi=lo+(n-1)*h; H=h*B; ax=[lo[i]+np.arange((n[i]-1)//B+1)*H for i in range(3)]; g=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype('f'); C=f(g.reshape(-1,3)).reshape(g.shape[:3])
    c8=np.stack([C[i:C.shape[0]-1+i,j:C.shape[1]-1+j,k:C.shape[2]-1+k] for i in(0,1) for j in(0,1) for k in(0,1)]); near=(np.abs(c8).min(0)<H*1.35)|((c8.min(0)<0)&(c8.max(0)>0))
    V=np.empty(n,'f'); idx=np.stack(np.meshgrid(*[np.arange(m)/B for m in n],indexing='ij')); V[:]=mc(C,idx,order=1); del idx
    bl=np.argwhere(near); o=np.stack(np.meshgrid(*[np.arange(B+1)]*3,indexing='ij'),-1).reshape(-1,3)
    for i in range(0,len(bl),600):
        q=(bl[i:i+600,None,:]*B+o[None]).reshape(-1,3); V[q[:,0],q[:,1],q[:,2]]=f((lo+q*h).astype('f'))
    return Vol(V,lo,h,sym)
def iso(vol):
    from skimage import measure
    v,t,_,_=measure.marching_cubes(vol.D,0); return v*vol.h+vol.lo,t[:,::-1]
def reduce(v,t,n,sym,dens=None):
    import bpy
    m=bpy.data.meshes.new('t'); m.vertices.add(len(v)); m.vertices.foreach_set('co',v.astype('f').ravel()); m.loops.add(t.size); m.loops.foreach_set('vertex_index',t.astype('i').ravel()); m.polygons.add(len(t)); m.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype='i')); m.update(calc_edges=True); m.validate()
    o=bpy.data.objects.new('t',m); bpy.context.scene.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=n/len(t)
    if dens is not None:
        g=o.vertex_groups.new(name='d'); w=np.round((1-.85*np.clip(dens(v),0,1))*20)/20
        for x in np.unique(w): g.add(np.nonzero(w==x)[0].tolist(),float(x),'REPLACE')
        d.vertex_group='d'; d.vertex_group_factor=1.
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V=np.empty(len(e.vertices)*3,'f'); e.vertices.foreach_get('co',V); e.calc_loop_triangles(); T=np.empty(len(e.loop_triangles)*3,'i'); e.loop_triangles.foreach_get('vertices',T); bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    V=V.reshape(-1,3).astype(float); T=T.reshape(-1,3)
    if sym:
        ed=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); u,c=np.unique(ed,axis=0,return_counts=True); b=np.unique(u[c==1]); b=b[np.abs(V[b,0])<1.2]; V[b,0]=0
    return V,T
def part(v,f,n,kind,s=None,u=None,uv=None,bake=None,vol=None,P0=None,tag=0):
    k=len(v); return dict(v=A(v,float),f=[list(map(int,q)) for q in f],n=A(n,float),kind=kind,s=np.zeros(k) if s is None else A(s,float),u=np.zeros(k) if u is None else A(u,float),uv=uv,bake=np.ones(len(f),bool) if bake is None else bake,vol=vol,P0=A(v,float).copy() if P0 is None else P0,tag=np.full(k,float(tag)))
def sculpt(name,f,lo,hi,h,tris,sym=True,kind=0,dens=None,nsig=.7):
    """returns a part; its volume is kept in .work so the painter can read curvature from it"""
    keep=os.environ.get('KEEP','').split(','); c_=W+f'part_{name}.pkl'
    if (name in keep or keep==['all']) and os.path.exists(c_): return pickle.load(open(c_,'rb'))                          # KEEP=a,b reuses finished sculpts
    vol=volume(f,lo,hi,h,sym); v,t=iso(vol); V,T=reduce(v,t,tris,sym,dens); x0=V[:,0]==0; V=vol.project(V); V[x0&sym,0]=0
    N=nrm(vol.grad(V,nsig)); 
    if sym: N[x0,0]=0; N=nrm(N)
    fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); T=T[np.linalg.norm(fn,axis=1)>1e-7]; fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
    if ((fn*N[T].sum(1)).sum(1)>0).mean()<.5: T=T[:,::-1]
    vol.save(W+f'vol_{name}.npz'); print(name,'hi',len(t),'low',len(T),flush=True); p=part(V,T,N,kind,vol=name); pickle.dump(p,open(c_,'wb')); return p
def split(p,mask):
    """divide a part by a face mask; both halves keep identical border vertices and normals"""
    out=[]
    for m in(mask,~mask):
        F=[f for f,k in zip(p['f'],m) if k]; ids=np.unique(np.concatenate(F)) if F else np.zeros(0,int); r=np.full(len(p['v']),-1); r[ids]=np.arange(len(ids))
        q=dict(p); q['f']=[[int(r[i]) for i in f] for f in F]; q['bake']=p['bake'][m]
        for k in('v','n','s','u','P0','tag'): q[k]=p[k][ids].copy()
        out.append(q)
    return out
def bend(p,off,ax):
    """sway a symmetric sculpt sideways: off(P)->offset that only varies along axis ax. The painter keeps the straight position."""
    e=np.eye(3)[ax]*.5; p['bent']=(off(p['v']),off(p['v']+e)-off(p['v']-e),ax); return p
def _bent(p,sx):
    q=dict(p); o,g,ax=p['bent']; q['v']=p['v']*[sx,1,1]+o; n=p['n']*[sx,1,1]; n[:,ax]-=(g*n).sum(1); q['n']=nrm(n); return q
def straight(p): return _bent(p,1) if 'bent' in p else p
def mirror(p):
    q=_bent(p,-1) if 'bent' in p else dict(p,v=p['v']*[-1,1,1],n=p['n']*[-1,1,1])
    q['P0']=p['P0']*[-1,1,1]; q['f']=[f[::-1] for f in p['f']]; q['mir']=True; q['bake']=np.zeros(len(p['f']),bool); return q
# ------------------------------------------------------------------ swept parts: claws, horns, teeth, tentacles, legs
def sweep(pts,kind,nu=12,nv=16,flat=1.,up=(0,0,1),tag=0,section=None,rings=None,sm=True,hook=None):
    """tube through (x,y,z,r). flat squashes the section along the frame's second axis; section(theta,s)->radius factor"""
    q=smooth(pts,nv) if sm else A(pts,float)
    if rings is not None: q=rings(q)
    nv=len(q); c=q[:,:3]; r=q[:,3]; t=nrm(np.gradient(c,axis=0)); a=np.cross(t[0],A(up,float)); a=nrm(a if np.linalg.norm(a)>1e-3 else np.cross(t[0],[1.,.3,0])); fr=[]
    for i in range(nv): a=nrm(a-t[i]*(a@t[i])); fr.append(a)
    X=A(fr); Y=np.cross(t,X); th=np.linspace(0,2*np.pi,nu+1); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; s=L/L[-1]
    R=r[:,None]*(np.stack([section(th,x) for x in s]) if section else 1.)*np.ones((nv,nu+1)); fl=flat(s)[:,None] if callable(flat) else flat
    G=c[:,None]+X[:,None]*(R*np.cos(th))[...,None]+Y[:,None]*(R*np.sin(th)*fl)[...,None]
    i,j=np.meshgrid(np.arange(nv-1),np.arange(nu),indexing='ij'); k=lambda a,b:a*(nu+1)+b; F=np.stack([k(i,j),k(i,j+1),k(i+1,j+1),k(i+1,j)],-1).reshape(-1,4)
    V=G.reshape(-1,3); N=np.zeros_like(V); p=V[F]; fn=np.cross(p[:,2]-p[:,0],p[:,3]-p[:,1]); [np.add.at(N,F[:,m],fn) for m in range(4)]; N=N.reshape(nv,nu+1,3); e=N[:,0]+N[:,-1]; N[:,0]=N[:,-1]=e
    if r[-1]<.02: N[-1]=t[-1]
    if r[0]<.02: N[0]=-t[0]
    N=nrm(N).reshape(-1,3)
    if (N.reshape(nv,nu+1,3)[nv//2]*(G[nv//2]-c[nv//2])).sum()<0: F=F[:,::-1]; N=-N; 
    if r[-1]<.02: N.reshape(nv,nu+1,3)[-1]=t[-1]
    if r[0]<.02: N.reshape(nv,nu+1,3)[0]=-t[0]
    C=2*np.pi*r.max()*(1+(np.mean(fl) if not np.isscalar(fl) else fl))/2; uv=np.stack(np.broadcast_arrays(th[None]/(2*np.pi)*C,L[:,None]),-1).reshape(-1,2)
    good=np.linalg.norm(np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]),axis=1)>1e-6; F=[list(dict.fromkeys(f)) for f in F[good]]
    def tri(f):                                          # collapse the pinched side at a point
        o=[]
        for x in f:
            if not any(np.linalg.norm(V[x]-V[y])<1e-6 for y in o): o.append(x)
        return o
    F=[g for g in map(tri,F) if len(g)>2]
    return part(V,F,N,kind,np.repeat(s,nu+1),np.tile(th/(2*np.pi),nv),uv,tag=tag)
def cat(ps,kind=None):
    """several swept parts painted with the same rules -> list flattened"""
    return [q for p in ps for q in (p if isinstance(p,list) else [p])]
# ------------------------------------------------------------------ thin skins: wing and tail membranes
def dense(poly,step):
    p=A(poly,float); o=[]
    for a,b in zip(p,np.roll(p,-1,0)):
        n=max(1,int(np.ceil(np.linalg.norm(b-a)/step))); o+=[a+(b-a)*i/n for i in range(n)]
    return A(o)
def curve(pts,step=2.):
    """open smooth 2D curve through points"""
    p=A(pts,float); 
    if len(p)<3: return p
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; from scipy.interpolate import CubicSpline as CS; return CS(L,p)(np.linspace(0,L[-1],max(3,int(L[-1]/step)+1)))
def membrane(poly,Y,kind,th=.45,holes=(),step=2.2,inner=5.,tag=0):
    from scipy.spatial import Delaunay; from inpoly import inside
    B=[dense(poly,step)]+[dense(h,1.2) for h in holes]; ed=np.concatenate(B); sd=poly_sdf(poly,holes,h=.4); lo,hi=ed.min(0),ed.max(0); g=[]
    for i,z in enumerate(np.arange(lo[1],hi[1],inner*.866)):
        x=np.arange(lo[0],hi[0],inner)+(i%2)*inner/2; g.append(np.stack([x,np.full(len(x),z)],-1))
    g=np.concatenate(g); g=g[sd(g[:,0],g[:,1])<-step*.75]; P=np.concatenate([ed,g]); T=Delaunay(P).simplices; c=P[T].mean(1); T=T[inside(c,poly,holes)]
    a=P[T]; e1,e2=a[:,1]-a[:,0],a[:,2]-a[:,0]; ar=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]; T=T[np.abs(ar)>1e-3]; ar=ar[np.abs(ar)>1e-3]; T[ar<0]=T[ar<0][:,::-1]                   # counter clockwise in (x,z)
    y=Y(P[:,0],P[:,1]); e=.5; gx=(Y(P[:,0]+e,P[:,1])-Y(P[:,0]-e,P[:,1]))/(2*e); gz=(Y(P[:,0],P[:,1]+e)-Y(P[:,0],P[:,1]-e))/(2*e); n=nrm(np.stack([gx,-np.ones(len(P)),gz],-1)); C=np.stack([P[:,0],y,P[:,1]],-1); dd=-sd(P[:,0],P[:,1]); t=th*(.45+.55*SM(0,4,dd))[:,None]
    m=len(P); V=np.concatenate([C+n*t,C-n*t]); N=np.concatenate([n,-n]); F=[list(q) for q in T]+[list(q[::-1]+m) for q in T]; bake=[True]*len(T)+[False]*len(T); k=0
    for b in B:                                            # rim
        l=len(b)
        for i in range(l): i0,i1=k+i,k+(i+1)%l; F.append([i1,i0,i0+m,i1+m]); bake.append(False)
        k+=l
    fv=A([V[f[0]] for f in F]); 
    # orient the front sheet towards -y
    q=F[0]; 
    if np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]])@N[q[0]]<0: F=[f[::-1] for f in F]
    q=F[2*len(T)]; mid=V[q].mean(0); fn=np.cross(V[q[2]]-V[q[0]],V[q[3]]-V[q[1]]); inw=C[ed.shape[0]:].mean(0)-mid if len(g) else -fn
    r=0
    for f in F[2*len(T):2*len(T)+len(B[0])]:
        fn=np.cross(V[f[2]]-V[f[0]],V[f[3]]-V[f[1]]); c=V[f].mean(0); o=nrm(fn)*.8; r+=1 if sd(A([c[0]+o[0]]),A([c[2]+o[2]]))[0]>sd(A([c[0]-o[0]]),A([c[2]-o[2]]))[0] else -1
    if r<0: F[2*len(T):]=[f[::-1] for f in F[2*len(T):]]
    return part(V,F,N,kind,np.tile(dd,2),np.r_[np.zeros(m),np.ones(m)],np.tile(P,(2,1)),A(bake),tag=tag)
def wing_surface(bones,billow=5.,sig=16.,back=0.):
    """height of the skin behind the wing plane: pinned to the finger bones, sagging backwards between them"""
    q=np.concatenate([dense3(b) for b in bones])
    def Y(x,z):
        x=np.asarray(x,float); z=np.asarray(z,float); sh=x.shape; p=np.stack([x.ravel(),z.ravel()],-1); o=np.empty(len(p))
        for i in range(0,len(p),20000):
            d2=((p[i:i+20000,None]-q[None][:,:,[0,2]])**2).sum(-1); w=1/(d2+9)**2; o[i:i+20000]=(w*q[:,1]).sum(1)/w.sum(1)+billow*(1-np.exp(-np.sqrt(d2.min(1))/sig))
        return o.reshape(sh)
    return Y
def dense3(p,step=3.):
    p=A(p,float)[:,:3]; o=[]
    for a,b in zip(p[:-1],p[1:]): n=max(1,int(np.linalg.norm(b-a)/step)); o+=[a+(b-a)*i/n for i in range(n)]
    return A(o+[p[-1]])
def spindle(P,a,b,r,e=.30,flat=1.,n=(0,-1,0),pk=.5):
    """muscle belly between two attachments: thickest at pk along its length, thin at both tendons, flattened along n"""
    a=A(a,'f');b=A(b,'f');ba=b-a; v=P-a; h=np.clip((v@ba)/(ba@ba),0,1); w=v-h[...,None]*ba
    if flat!=1.: m=nrm(A(n,'f')-ba*(A(n,'f')@ba)/(ba@ba)).astype('f'); w=w+(w@m)[...,None]*m*(1/flat-1)
    t=np.where(h<pk,h/pk*.5,.5+(h-pk)/(1-pk)*.5); return (np.sqrt((w*w).sum(-1))-r*(e+(1-e)*np.clip(np.sin(np.pi*t),0,1)**.85))*(1 if flat==1 else flat**.5)
def blob(c,r,kind,R=None,nu=16,nv=10,tag=0):
    """closed ellipsoid part"""
    a=np.linspace(0,np.pi,nv); p=sweep(np.c_[np.zeros(nv),np.zeros(nv),-np.cos(a),np.maximum(np.sin(a),.001)],kind,nu,sm=False,tag=tag); R=np.eye(3) if R is None else R; r=A(r,float)
    p['v']=(p['v']*r)@R.T+A(c,float); p['n']=nrm((p['n']/r)@R.T); p['P0']=p['v'].copy(); p['uv']=p['uv']*r.mean(); return p
