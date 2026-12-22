"""Shared tools: mesh collector, field snapping, brushes and rasteriser."""
import numpy as np, sys, os
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, distance_transform_edt as edt
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); W=H+'/../.work/'
from sdf import *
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
        np.savez(W+name+'.npz',**d); print(name,'verts',len(V),'tris',2*len(F)+(sum(len(t)-2 for t in s.rawd['f']) if hasattr(s,'rawd') else 0)); return d
def circ(n): return np.linspace(0,2*np.pi,n+1)
def grad(f,v,h):
    e=np.eye(3)*h; return nz(np.stack([f(v+e[i])-f(v-e[i]) for i in range(3)],-1))
def finish(o,f,h=.5,it=5,ang=66):
    import bpy
    v=A([q.co[:] for q in o.data.vertices])
    for _ in range(it): e=np.eye(3)*h; G=np.stack([f(v+e[i])-f(v-e[i]) for i in range(3)],-1)/(2*h); v=v-G*np.clip(f(v)/np.maximum((G*G).sum(-1),.25),-.6,.6)[:,None]*.9
    T=A([list(p.vertices) for p in o.data.polygons]); E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); from scipy.sparse import coo_matrix as cm
    M=cm((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(len(v),)*2).tocsr(); M.data[:]=1; dg=np.asarray(M.sum(1)).ravel()[:,None]
    for k in range(30):                             # iron out folded slivers
        n=grad(f,v,h); g=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); q=(nz(g)*nz(n[T].sum(1))).sum(1); bad=q*np.sign(np.median(q))<.15
        if not bad.any(): break
        u=np.unique(T[bad]); v[u]=.5*v[u]+.5*(M@v/dg)[u]; w=v[u]; G=np.stack([f(w+e[i])-f(w-e[i]) for i in range(3)],-1)/(2*h) if k<20 else None
        if G is not None: v[u]=w-G*np.clip(f(w)/np.maximum((G*G).sum(-1),.25),-.4,.4)[:,None]*.8
    print('folded left',int(bad.sum()),'after',k); n=grad(f,v,h*.6); g=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); sg=np.sign(np.median((g*n[T].sum(1)).sum(1))); gn=np.zeros_like(v); [np.add.at(gn,T[:,i],g*sg) for i in range(3)]; gn=nz(gn); w=np.clip(((n*gn).sum(1)-.35)/.3,0,1)[:,None]; n=nz(n*w+gn*(1-w))
    o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
    if sg<0: [p.flip() for p in o.data.polygons]
    o.data.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(ang),island_margin=.002,area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
    fs=[tuple(p.vertices) for p in o.data.polygons]; uv=A([l.uv[:] for l in o.data.uv_layers.active.data]); k=0; ua=0
    for q in fs:
        p=uv[k:k+len(q)]; k+=len(q); ua+=.5*abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))
    uv=uv*np.sqrt(sum(p.area for p in o.data.polygons)/ua); return v,fs,n,uv
rs=np.random.RandomState(4); V3=[gf(rs.rand(48,48,48),1.0,mode='wrap') for _ in range(4)]; V3=[(v-v.mean())/v.std() for v in V3]
def noise(p,s,i=0): return mc(V3[i],(p/s).T%48,order=1,mode='wrap')
def ramp(t,c):
    t=np.clip(t,0,1); x=[a for a,_ in c]; v=A([b for _,b in c],float); return np.stack([np.interp(t,x,v[:,i]) for i in range(3)],-1)
def cel(t,n,soft=.3): q=t*n; f=np.floor(q); return (f+SM(.5-soft,.5+soft,q-f))/n
def mix(a,b,k): return a*(1-k[:,None])+A(b,float)*k[:,None]
def raster(uv,T,R,AT):
    out=np.zeros((R,R,AT.shape[2]),np.float32); m=np.zeros((R,R),bool)
    for t in range(len(uv)):
        p=uv[t]; x0,y0=np.maximum(np.floor(p.min(0)-.6).astype(int),0); x1,y1=np.minimum(np.ceil(p.max(0)+.6).astype(int),R-1)
        if x1<x0 or y1<y0: continue
        a,b,c=p; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; w0=1-w1-w2; e=.35/max(1,np.sqrt(abs(d))); i=(w0>=-e)&(w1>=-e)&(w2>=-e)
        if i.any(): yy,xx=np.where(i); out[yy+y0,xx+x0]=np.stack([w0,w1,w2],-1)[i]@AT[t]; m[yy+y0,xx+x0]=True
    return out,m
SLIV=1.5
def texels(n,R,probe=False):
    from pack import loops
    V,N,AT,PT,F,UV=loops(n); T=[];L=[];FI=[];k=0
    for fi,f in enumerate(F):
        for j in range(1,len(f)-1): FI.append(fi); T.append((f[0],f[j],f[j+1])); L.append((k,k+j,k+j+1))
        k+=len(f)
    T,L,FI=A(T),A(L),A(FI); at=np.concatenate([V[T],N[T],AT[T],np.repeat(PT[T[:,0]][:,None,None],3,1)],-1); uv=UV[L]*R; o,m=raster(uv,T,R,at); c=np.clip(uv.mean(1).astype(int),0,R-1); ua=np.abs((uv[:,1,0]-uv[:,0,0])*(uv[:,2,1]-uv[:,0,1])-(uv[:,2,0]-uv[:,0,0])*(uv[:,1,1]-uv[:,0,1]))/2; a3=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1)/2; bad=(np.linalg.norm(o[c[:,1],c[:,0],:3]-V[T].mean(1),axis=1)>.05+2.2*np.sqrt(a3/np.maximum(ua,1e-6)))&(2*ua/np.linalg.norm(uv-np.roll(uv,1,axis=1),axis=-1).max(1)>SLIV); print(n,'overlapping triangles',bad.sum(),flush=True)
    if probe: return FI[bad]
    assert bad.sum()==0,'uv overlap'; return o,m
def light(N,d=(-.38,-.50,.78),wrap=.35):
    l=nz(A(d,float)); a=(N@l+wrap)/(1+wrap); return np.clip(a,0,1)
def poly2(p,l):
    """distance to a polyline in 2D, and running parameter"""
    l=A(l,float); d=np.full(len(p),1e9)
    for a,b in zip(l[:-1],l[1:]): e=b-a; h=np.clip(((p-a)@e)/(e@e),0,1); d=np.minimum(d,np.linalg.norm(p-a-h[:,None]*e,axis=1))
    return d
def onsurf(d,u,v,N,iu,iv,lo=.22):
    """turn a distance measured in a flat projection into distance along the surface, so lines keep their width on steep flanks"""
    e=.12; g=np.zeros_like(N); g[:,iu]=(d(u+e,v)-d(u-e,v))/(2*e); g[:,iv]=(d(u,v+e)-d(u,v-e))/(2*e); g=nz(g); return d(u,v)/np.maximum(np.sqrt(np.clip(1-(N*g).sum(1)**2,0,1)),lo)
def curve(l,n=6):
    """rounded version of a sketched polyline"""
    from scipy.interpolate import CubicSpline
    l=A(l,float)
    if len(l)<4: return l
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))]; return CubicSpline(s,l)(np.linspace(0,s[-1],n*len(l)))
def strokes(P,N,ax,s=5.,i=0):
    """dry-brush streaks: noise stretched along a direction field"""
    a=nz(A(ax,float) if np.ndim(ax)>1 else np.broadcast_to(A(ax,float),P.shape)); q=sum(noise(P+a*k,s*.33,i) for k in np.linspace(-s,s,7))/7; return np.clip(q*2.0,-1.6,1.6)
