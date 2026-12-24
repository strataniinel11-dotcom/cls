"""Game meshes: mirror and cut the retopologised halves, add claws, teeth and fur locks, unwrap and pack. usage: low.py <group>... -> .work/low_<group>.npz
kind: 0 skin, 2 fur lock, 3 claw, 4 tooth, 5 eye, 6 skin tuft, 7 fur body, 10 bone. Left-side pieces are stored; the right side is their mirror."""
import bpy, bmesh, numpy as np, sys, os, pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *; import furmass as fm, body
W=fm.W; nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def mk(v,F):
    m=bpy.data.meshes.new('m'); m.from_pydata(A(v,float).tolist(),[],[list(map(int,q)) for q in F]); m.update(); o=bpy.data.objects.new('m',m); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; return o
def region(c):
    x,z=c[:,0],c[:,2]; arm=(z>48)&(x>np.interp(z,[90,150,200,240,275,330],[88,85,79,72.5,73.5,78])); leg=~arm&(z<135+.80*np.minimum(x,60)); return np.where(arm,1,np.where(leg,2,0))
def half(n): q=np.load(W+f'half_{n}.npz'); return q['v'].copy(),q['n'],q['lv'].reshape(-1,q['ls'][1]),q['bv']
def pick(v,n,F,k): F=F[k]; u=np.unique(F); mp=-np.ones(len(v),int); mp[u]=np.arange(len(u)); return v[u],n[u],mp[F],u
def mirror(v,n,F,bv):
    N=len(v); i=np.arange(N); r=np.cumsum(~bv)-1; mp=np.where(bv,i,N+r); return np.concatenate([v,(v*[-1,1,1])[~bv]]),np.concatenate([n,(n*[-1,1,1])[~bv]]),np.concatenate([F,mp[F][:,::-1]])
def unwrap(v,F,angle=60):
    o=mk(v,F); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(angle),island_margin=0.,area_weight=.6,correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT'); uv=A([l.uv[:] for l in o.data.uv_layers.active.data]); k=len(F[0]); q=uv.reshape(-1,k,2); c2=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
    ua=sum(.5*abs(c2(q[:,i]-q[:,0],q[:,i+1]-q[:,0])).sum() for i in range(1,k-1)); return uv*np.sqrt(sum(p.area for p in o.data.polygons)/ua)
def main(g):
    bpy.ops.wm.read_factory_settings(use_empty=True); P=pickle.load(open(W+'parts.pkl','rb')); V=[];N=[];UV=[];F=[];K=[];AT=[]; o0=0
    def add(v,n,f,uv,kd,at,s=1.):
        nonlocal o0; V.append(v);N.append(n);UV.append(uv*s);F.extend([tuple(int(a)+o0 for a in q) for q in f]);K.extend([kd]*len(f));AT.append(at);o0+=len(v)
    parts=[]; sc=1.
    if g in('torso','arm','leg'):
        v,n,f,bv=half('body'); r=region(v[f].mean(1)); cen=v[f].mean(1); x_,z_,r_=body.HOLE; bore=np.hypot(cen[:,0],cen[:,2]-z_)<r_+5
        deep=(fm.MANE(v)[f].max(1)<-5)&~bore if g=='torso' else np.zeros(len(f),bool)                                    # skin nobody can ever see under the fur
        v2,n2,f2,u=pick(v,n,f,(r=={'torso':0,'arm':1,'leg':2}[g])&~deep)
        if g=='torso': v2,n2,f2=mirror(v2,n2,f2,bv[u])
        add(v2,n2,f2,unwrap(v2,f2),0,np.zeros((len(v2),3))); parts={'torso':[],'arm':P['claws_arm']+P['tufts'],'leg':P['claws_leg']}[g]; sc=1.25
    if g in('mask','jaw'):
        v,n,f,bv=half(g); v2,n2,f2=mirror(v,n,f,bv); uu=unwrap(v2,f2,64)
        import mask as MK; S=MK.SKULL if g=='mask' else MK.JAW; vi=f2.ravel(); ce=np.repeat(v2[f2].mean(1),f2.shape[1],0); nc=S.grad(v2[vi]*.7+ce*.3,.3); crisp=(nc*n2[vi]).sum(1)<.86; nn=np.where(crisp[:,None],nc,n2[vi])      # crisp bone edges: a corner takes the normal of its own side
        _,fi,iv=np.unique(np.c_[vi,np.round(nn*6)],axis=0,return_index=True,return_inverse=True); v2,n2,f2=v2[vi][fi],nn[fi],iv.reshape(f2.shape); add(v2,n2,f2,uu,10,np.zeros((len(v2),3))); parts=P['teeth_up' if g=='mask' else 'teeth_low']; sc=1.2
    if g in('mane','cuff'): q=np.load(W+f'shell_{g}.npz'); add(q['v'],q['n'],q['f'],unwrap(q['v'],q['f'],66)*.62,7,np.zeros((len(q['v']),3))); parts=P[g]
    if g=='eyes': parts=P['eyes']
    for p in parts: add(p['v'],p['n'],p['f'],p['uv'],p['kind'],p['att'],1. if p['kind'] in(2,5) else sc)
    V,N,UV,AT=map(np.concatenate,(V,N,UV,AT)); o=mk(V,F); l=o.data.uv_layers.new(name='UVMap'); assert len(UV)==len(o.data.loops); l.data.foreach_set('uv',(UV*.002).astype('f').ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); fur=g in('mane','cuff'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0022 if fur else .003,shape_method='AABB' if fur else 'CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); uv=np.empty(len(o.data.loops)*2,'f'); o.data.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    o.data.normals_split_custom_set_from_vertices(N.tolist()); o.data.calc_tangents(uvmap='UVMap') if max(map(len,F))<5 else None; tg=np.empty(len(o.data.loops)*3,'f'); o.data.loops.foreach_get('tangent',tg); sg=np.empty(len(o.data.loops),'f'); o.data.loops.foreach_get('bitangent_sign',sg)
    ls=np.r_[0,np.cumsum([len(q) for q in F])]; ar=sum(.5*abs(np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))) for p in(uv[a:b] for a,b in zip(ls[:-1],ls[1:])))
    np.savez(W+f'low_{g}.npz',v=V,n=N,lv=np.concatenate([list(q) for q in F]),ls=ls,uv=uv,att=AT,kind=A(K),tan=tg.reshape(-1,3),sgn=sg); print(g,'verts',len(V),'tris',sum(len(q)-2 for q in F),'uv used %.2f'%ar,flush=True)
if __name__=='__main__': [main(g) for g in sys.argv[1:]]
