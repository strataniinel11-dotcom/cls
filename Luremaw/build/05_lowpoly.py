"""Quad retopology of the sculpt + authored parts, UVs, smooth normals taken from the analytic surface.
usage: python 05_lowpoly.py <group>   ->  .work/low_<group>.npz"""
import bpy, bmesh, numpy as np, sys, os, pickle, importlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *
W=os.path.dirname(os.path.abspath(__file__))+'/../.work/'
S2=importlib.import_module('02_sculpt')
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def sgrad(f,p,h=.9):
    e=np.eye(3)*h; return nrm(np.stack([f(p+e[i])-f(p-e[i]) for i in range(3)],-1))
def mk(name,v,f):
    m=bpy.data.meshes.new(name); m.from_pydata(np.asarray(v,float).tolist(),[],[list(map(int,q)) for q in f]); m.update(); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); return o
def sel(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def vnorm(v,q):
    n=np.zeros_like(v); a,b,c,d=(v[q[:,i]] for i in range(4)); fn=np.cross(c-a,d-b)
    for i in range(4): np.add.at(n,q[:,i],fn)
    return nrm(n)
CFG=dict(torso=(S2.torso_cut,4500,['torso']),arm=(S2.arm,2300,['arm']),leg=(S2.leg,1500,['leg']),hand=(S2.hand,3600,['claws_hand']),foot=(S2.foot,1900,['claws_foot']))
def main(g):
    bpy.ops.wm.read_factory_settings(use_empty=True); P=pickle.load(open(W+'parts.pkl','rb')); V=[];F=[];N=[];UV=[];ATT=[];KD=[];o0=0
    if g in CFG:
        f,nq,ex=CFG[g]; j=S2.JOBS[g]; vv,tt=mesh(j[0],A(j[1])+.13,j[2],j[3]*(1.5 if g=='torso' else 1.75)); o=mk('hi',vv,tt); sel(o)     # clean manifold input
        
        o.data.remesh_voxel_size=1.6 if g=='torso' else j[3]*1.6; bpy.ops.object.voxel_remesh()
        src=o; ok=False
        def vol(m):
            b=bmesh.new(); b.from_mesh(m); r=(abs(b.calc_volume()),sum(not e.is_manifold for e in b.edges)); b.free(); return r
        v0,b0=vol(src.data); assert b0==0,(g,'input not closed',b0)
        for seed in (5,6,7,8,9,1,2,3,4):                                             # reject torn or collapsed solutions
            o=src.copy(); o.data=src.data.copy(); bpy.context.scene.collection.objects.link(o); sel(o)
            r=bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=False,mode='FACES',target_faces=nq+(seed-1)*37,seed=seed)
            v1,bad=vol(o.data); ok='FINISHED' in r and bad==0 and abs(v1/v0-1)<.03; print(g,'quadriflow',seed,r,len(o.data.polygons),'vol %.3f open edges %d'%(v1/v0,bad))
            if ok: break
        assert ok,g
        v=A([q.co[:] for q in o.data.vertices])
        for _ in range(5): v=v-sgrad(f,v)*np.clip(f(v),-2,2)[:,None]*.9       # sit exactly on the sculpt
        o.data.vertices.foreach_set('co',v.ravel()); n=sgrad(f,v)
        o.data.update()
        for p in o.data.polygons:
            if np.dot(p.normal,n[list(p.vertices)].sum(0))<0: p.flip()          # solver leaves mixed winding
        o.data.update()
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(62),island_margin=.0,area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
        fs=[tuple(p.vertices) for p in o.data.polygons]; print(g,'base facing out:',np.mean([np.dot(p.normal,n[p.vertices[0]])>0 for p in o.data.polygons])); uv=A([l.uv[:] for l in o.data.uv_layers.active.data])
        # rescale uv to world units
        def area2(p): p=A(p); return .5*abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))
        ua=0;k=0
        for q in fs: ua+=area2(uv[k:k+len(q)]); k+=len(q)
        wa=sum(p.area for p in o.data.polygons); uv=uv*np.sqrt(wa/ua); print('islands area',wa)
        V.append(v);N.append(n);UV.append(uv);F+=fs;KD+=[0]*len(fs);ATT.append(np.tile([0.,0.,0.],(len(v),1))); o0=len(v)
        parts=[p for e in ex for p in P[e]]
    else: parts=P[g]
    for i,p in enumerate(parts):
        v,q=A(p['v']),A(p['q']); n=vnorm(v,q)
        if p['kind'] in('hem','tuft'): flip=(n*p['bn']).sum()<0
        elif p['kind'] in('tooth','eye'): flip=n[:,1].mean()>0
        else: c=v-v.mean(0); flip=(np.einsum('ij,ij->i',c[q[:,0]],np.cross(c[q[:,1]],c[q[:,2]]))+np.einsum('ij,ij->i',c[q[:,0]],np.cross(c[q[:,2]],c[q[:,3]]))).sum()<0
        if flip: q=q[:,::-1]; n=-n; print('flipped',i,p['kind'])
        # weld normals along duplicated seams / collapsed tips
        key=np.round(v,3); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); acc=np.zeros((inv.max()+1,3)); np.add.at(acc,inv,n); n=nrm(acc[inv])
        kd=dict(hem=1,tuft=2,claw=3,tooth=4,eye=5,stalk=6,ring=7,wrap=8,ribbon=9,tag=10)[p['kind']]; s=p.get('s',p['uv'][:,1]); u=p.get('u',p['uv'][:,0])
        if kd in(1,2):                                              # fur borrows the body normal so roots melt in
            k=np.clip((s-.35)/.65,0,1)[:,None]**1.5*.62; n=nrm(p['bn']*(1-k)+n*k)
        g3=v[q]; w=.5*(np.linalg.norm(np.diff(v.reshape(-1,3)[q],axis=1),axis=-1)); 
        # chart size from real edge lengths
        nv=len(np.unique(np.round(p['uv'][:,1],6))); nu=len(v)//nv; G=v.reshape(nv,nu,3)
        L=np.linalg.norm(np.diff(G,axis=0),axis=-1).sum(0).max(); B=np.linalg.norm(np.diff(G,axis=1),axis=-1).sum(1).max()
        if kd==1: B=p['W']*1.05
        uv=p['uv']*[B,L]
        if kd==1 and B>75:                                          # split long hems into short charts
            m=int(np.ceil(B/60)); col=np.arange(len(q))%(nu-1); ch=np.minimum((col*m)//(nu-1),m-1)
        else: ch=np.zeros(len(q),int)
        ok=np.linalg.norm(np.cross(g3[:,2]-g3[:,0],g3[:,3]-g3[:,1]),axis=1)>1e-5
        loc=uv[q]+np.stack([ch*3.0+i*1000,np.zeros_like(ch)+i*0.],-1)[:,None,:]
        V.append(v);N.append(n);UV.append(loc[ok].reshape(-1,2)); F+=[tuple(a+o0) for a in q[ok]]; KD+=[kd]*int(ok.sum()); ATT.append(np.stack([s,u,np.full(len(v),i+rng.random()*0)],-1)); o0+=len(v)
    V,N,UV,ATT=map(np.concatenate,(V,N,UV,ATT)); o=mk('low',V,F); u=o.data.uv_layers.new(name='UVMap')
    # split charts: vertices stay shared, only UV loops differ
    u.data.foreach_set('uv',UV.astype('f').ravel()); sel(o)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    try: r=bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.004,shape_method='CONCAVE')
    except Exception as e: print('pack',e)
    bpy.ops.object.mode_set(mode='OBJECT'); uv=np.empty(len(o.data.loops)*2,'f'); o.data.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    print(g,'uv range',uv.min(0),uv.max(0),'verts',len(V),'tris',sum(len(q)-2 for q in F))
    ls=np.cumsum([0]+[len(q) for q in F]); np.savez(W+'low_'+g+'.npz',v=V,n=N,lv=np.concatenate([list(q) for q in F]),ls=ls,uv=uv,att=ATT,kind=A(KD))
def mask():
    MK=importlib.import_module('03_mask'); bpy.ops.wm.read_factory_settings(use_empty=True)
    P,T,Z=MK.sheet(150,176); n,k=P.shape[:2]; q=MK.tris(n,k); hP,hT,hZ=MK.sheet(700,820); hn=vnorm(hP.reshape(-1,3),MK.tris(*hP.shape[:2])).reshape(hP.shape)
    uv=np.stack(np.meshgrid((T+1.06)/2.12,(Z-Z[0])/(Z[-1]-Z[0])),-1).reshape(-1,2)
    o=mk('mask',P.reshape(-1,3),q); u=o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',uv[q].astype('f').ravel()); sel(o)
    d=o.modifiers.new('d','DECIMATE'); d.ratio=17500/(2*len(q)); d.use_symmetry=False; bpy.ops.object.modifier_apply(modifier='d')
    v=A([a.co[:] for a in o.data.vertices]); F=[tuple(p.vertices) for p in o.data.polygons]; uv=A([l.uv[:] for l in o.data.uv_layers.active.data]); lv=np.concatenate([list(f) for f in F])
    vu=np.zeros((len(v),2)); vu[lv]=uv; from scipy.ndimage import map_coordinates as mc
    ti=np.interp(vu[:,0]*2.12-1.06,hT,np.arange(len(hT))); zi=np.interp(vu[:,1]*(hZ[-1]-hZ[0])+hZ[0],hZ,np.arange(len(hZ)))
    N=nrm(np.stack([mc(hn[...,c],[zi,ti],order=1) for c in range(3)],-1)); print('mask tris',sum(len(f)-2 for f in F),len(v))
    np.savez(W+'low_mask.npz',v=v,n=N,lv=lv,ls=np.cumsum([0]+[len(f) for f in F]),uv=uv*.996+.002,att=np.zeros((len(v),3)),kind=np.full(len(F),20))
rng=np.random.default_rng(3)
if __name__=='__main__':
    for g in sys.argv[1:]: mask() if g=='mask' else main(g)
