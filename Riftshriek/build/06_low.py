"""Game meshes: mirror and cut the retopologised halves, add claws/teeth/spikes, unwrap and pack. usage: 06_low.py <group>... -> .work/low_<group>.npz
kind: 0 skin, 1 wing bone, 2 spike, 3 claw, 4 tooth, 5 wing skin, 10 skull bone. Left-side pieces are stored; right side is their mirror."""
import bpy, bmesh, numpy as np, sys, os, pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *
W=os.path.dirname(os.path.abspath(__file__))+'/../.work/'; KD=dict(bone=1,spike=2,claw=3,tooth=4)
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def mk(v,F):
    m=bpy.data.meshes.new('m'); m.from_pydata(A(v,float).tolist(),[],[list(map(int,q)) for q in F]); m.update(); o=bpy.data.objects.new('m',m); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; return o
def region(c):
    x,z=c[:,0],c[:,2]; arm=np.where(z>225,x>48.5,np.where(z>168,x>62,x>71)); leg=~arm&(z<150+1.1*np.minimum(x,40)); return np.where(arm,1,np.where(leg,2,0))
def half(n):
    q=np.load(W+f'half_{n}.npz'); F=q['lv'].reshape(-1,q['ls'][1]); v=q['v'].copy(); 
    return v,q['n'],F,q['bv']
def pick(v,n,F,k):
    F=F[k]; u=np.unique(F); mp=-np.ones(len(v),int); mp[u]=np.arange(len(u)); return v[u],n[u],mp[F],u
def mirror(v,n,F,bv):
    N=len(v); i=np.arange(N); j=np.where(bv)[0]; r=np.cumsum(~bv)-1; mp=np.where(bv,i,N+r); v2=np.concatenate([v,(v*[-1,1,1])[~bv]]); n2=np.concatenate([n,(n*[-1,1,1])[~bv]]); return v2,n2,np.concatenate([F,mp[F][:,::-1]])
def unwrap(v,F,angle=60):
    o=mk(v,F); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(angle),island_margin=0.,area_weight=.6,correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT'); uv=A([l.uv[:] for l in o.data.uv_layers.active.data]); k=len(F[0]); q=uv.reshape(-1,k,2)
    ua=sum(.5*abs(np.cross(q[:,i]-q[:,0],q[:,i+1]-q[:,0])).sum() for i in range(1,k-1)); return uv*np.sqrt(sum(p.area for p in o.data.polygons)/ua)
np.cross2=None
def cross2(a,b): return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def main(g):
    bpy.ops.wm.read_factory_settings(use_empty=True); P=pickle.load(open(W+'parts.pkl','rb')); V=[];N=[];UV=[];F=[];K=[];AT=[]; o0=0
    np_c=np.cross; np.cross=lambda a,b,**k: cross2(a,b) if a.shape[-1]==2 else np_c(a,b,**k)
    def add(v,n,f,uv,kd,at):
        nonlocal o0; V.append(v);N.append(n);UV.append(uv);F.extend([tuple(int(a)+o0 for a in q) for q in f]);K.extend([kd]*len(f));AT.append(at);o0+=len(v)
    parts=[]
    if g in('torso','arm','leg'):
        v,n,f,bv=half('body'); r=region(v[f].mean(1)); v2,n2,f2,u=pick(v,n,f,r=={'torso':0,'arm':1,'leg':2}[g])
        if g=='torso': v2,n2,f2=mirror(v2,n2,f2,bv[u])
        add(v2,n2,f2,unwrap(v2,f2),0,np.zeros((len(v2),3))); C=P['claws']; parts={'torso':P['spikes'],'arm':C[:4]+C[8:9],'leg':C[4:8]}[g]
    if g in('skull','jaw'):
        v,n,f,bv=half(g); v2,n2,f2=mirror(v,n,f,bv); add(v2,n2,f2,unwrap(v2,f2,64),10,np.zeros((len(v2),3))); T=P['teeth_up' if g=='skull' else 'teeth_low']
        parts=T+[dict(p,v=p['v']*[-1,1,1],q=p['q'][:,::-1]) for p in T]
    if g=='wing':
        m=P['membrane']; M=len(m['v'])//2; vv=m['v']; nn=m['n']; 
        for s in(0,1):
            idx=np.arange(M)+s*M; f=m['t'][:len(m['t'])//2] if s==0 else m['t'][len(m['t'])//2:]-M; pp=m['p'][:M]*[1 if s==0 else -1,1]; vs=vv[idx]; w=np.sqrt(np.linalg.norm(np_c(vs[f[:,1]]-vs[f[:,0]],vs[f[:,2]]-vs[f[:,0]]),axis=1).sum()/abs(cross2(pp[f[:,1]]-pp[f[:,0]],pp[f[:,2]]-pp[f[:,0]])).sum()); add(vs,nn[idx],f,(pp*w)[f].reshape(-1,2)+[s*400,0],5,np.stack([m['db'][idx],np.full(M,float(s)),np.zeros(M)],-1))
        # thin rim joins both faces; it borrows the front chart's edge
        r=m['rim']; ux=(m['p'][:M]*w); add_f=[tuple(q) for q in r]; F.extend(add_f); K.extend([5]*len(r)); UV.append(np.concatenate([ux[r%M]],0).reshape(-1,2)); parts=P['wing']
    for i,p in enumerate(parts):
        v,q=A(p['v'],float),A(p['q']); nr=len(np.unique(np.round(p['uv'][:,1],6))); nu=len(v)//nr; G=v.reshape(nr,nu,3); c=np.repeat(G[:,:-1].mean(1),nu,0); fn=np_c(v[q[:,2]]-v[q[:,0]],v[q[:,3]]-v[q[:,1]]); fl=np.einsum('ij,ij->i',fn,v[q].mean(1)-c[q].mean(1)).sum()<0; q=q[:,::-1] if fl else q; fn=-fn if fl else fn; n=np.zeros_like(v); [np.add.at(n,q[:,j],fn) for j in range(4)]
        _,iv=np.unique(np.round(v,3),axis=0,return_inverse=True); iv=iv.ravel(); ac=np.zeros((iv.max()+1,3)); np.add.at(ac,iv,n); n=nrm(ac[iv]); uv=p['uv']*[np.linalg.norm(np.diff(G,axis=1),axis=-1).sum(1).max(),np.linalg.norm(np.diff(G,axis=0),axis=-1).sum(0).max()]
        ok=np.linalg.norm(fn,axis=1)>1e-6; q=q[ok]; add(v,n,q,uv[q].reshape(-1,2)+[1000.*(i+1),0],KD[p['kind']],np.stack([p['uv'][:,1],p['uv'][:,0],np.full(len(v),float(i))],-1))
    V,N,UV,AT=map(np.concatenate,(V,N,UV,AT)); np.cross=np_c; o=mk(V,F); l=o.data.uv_layers.new(name='UVMap'); assert len(UV)==len(o.data.loops),(len(UV),len(o.data.loops)); l.data.foreach_set('uv',UV.astype('f').ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.003,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); uv=np.empty(len(o.data.loops)*2,'f'); o.data.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    # tangent frame for the normal map (same one the engine builds)
    o.data.normals_split_custom_set_from_vertices(N.tolist()); T=o.data.copy(); b=bmesh.new(); b.from_mesh(T); 
    try: o.data.calc_tangents(uvmap='UVMap')
    except Exception: b.free(); raise
    tg=np.empty(len(o.data.loops)*3,'f'); o.data.loops.foreach_get('tangent',tg); sg=np.empty(len(o.data.loops),'f'); o.data.loops.foreach_get('bitangent_sign',sg)
    q3=uv; ls=np.r_[0,np.cumsum([len(q) for q in F])]; ar=0
    for a,b_ in zip(ls[:-1],ls[1:]): p=uv[a:b_]; ar+=.5*abs(np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)))
    np.savez(W+f'low_{g}.npz',v=V,n=N,lv=np.concatenate([list(q) for q in F]),ls=ls,uv=uv,att=AT,kind=A(K),tan=tg.reshape(-1,3),sgn=sg); print(g,'verts',len(V),'tris',sum(len(q)-2 for q in F),'uv used %.2f'%ar,flush=True)
if __name__=='__main__':
    for g in sys.argv[1:]: main(g)
