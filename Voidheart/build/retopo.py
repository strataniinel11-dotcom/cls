"""Quad retopology of one half (x>=0) of a sculpt; the other half is its exact mirror. usage: retopo.py body|mask|jaw  -> .work/half_<name>.npz"""
import bpy, bmesh, numpy as np, sys, os, importlib, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *
W=os.path.dirname(os.path.abspath(__file__))+'/../.work/'
def get(n):
    if n=='body': B=importlib.import_module('body'); return B.BODY,((0,-120,-3),(168,64,390)),.95,12500,None
    K=importlib.import_module('mask')
    return (K.SKULL,((0,-132,300),(44,-60,396)),.45,6300,None) if n=='mask' else (K.JAW,((0,-128,278),(34,-68,342)),.45,3000,None)
def main(n):
    t0=time.time(); S,(lo,hi),h,nq,post=get(n); v,t=S.mesh(lo,hi,h); v[np.abs(v[:,0])<1e-4,0]=0
    # largest shell only (a sealed socket or pocket would confuse the solver)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    e=t[:,[0,1,1,2]].reshape(-1,2); _,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2),directed=False); k=np.argmax(np.bincount(l)); keep=l[t[:,0]]==k; print(n,'shells',l.max()+1,'dropped',(~keep).sum()); t=t[keep]; u=np.unique(t); mp=np.zeros(len(v),int); mp[u]=np.arange(len(u)); v=v[u]; t=mp[t]
    bpy.ops.wm.read_factory_settings(use_empty=True); m=bpy.data.meshes.new('s'); m.from_pydata(v.tolist(),[],t.tolist()); b=bmesh.new(); b.from_mesh(m); bmesh.ops.dissolve_degenerate(b,dist=.02*h,edges=b.edges); bmesh.ops.triangulate(b,faces=b.faces); b.to_mesh(m); b.free(); area=sum(p.area for p in m.polygons)
    if n!='body':                                     # rigid bone: triangles spent where the shape turns, so the openings keep crisp edges
        o=bpy.data.objects.new('s',m); bpy.context.scene.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=nq/len(m.polygons); d.use_collapse_triangulate=True; e=bpy.context.evaluated_depsgraph_get().id_data if 0 else o.evaluated_get(bpy.context.evaluated_depsgraph_get()); o.data=bpy.data.meshes.new_from_object(e); o.modifiers.clear()
    for seed in(3,1,2,5,7,8) if n=='body' else ():
        o=bpy.data.objects.new('s',m.copy()); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        r=bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=True,smooth_normals=False,mode='FACES',target_faces=nq+seed*31,seed=seed); b=bmesh.new(); b.from_mesh(o.data)
        bd=[e for e in b.edges if e.is_boundary]; off=max([abs(x.co.x) for e in bd for x in e.verts] or [99]); bad=sum(not e.is_manifold and not e.is_boundary for e in b.edges); a1=sum(f.calc_area() for f in b.faces); b.free(); ok='FINISHED' in r and bad==0 and off<1.2 and abs(a1/area-1)<.06; print(n,'seed',seed,r,len(o.data.polygons),'bad',bad,'border off plane %.2f'%off,'area %.3f'%(a1/area),round(time.time()-t0),'s',flush=True)
        if ok: break
    assert n!='body' or ok
    b=bmesh.new(); b.from_mesh(o.data); bv=np.zeros(len(b.verts),bool); [bv.__setitem__(x.index,True) for e in b.edges if e.is_boundary for x in e.verts]; b.free()
    v=A([q.co[:] for q in o.data.vertices],float); F=[tuple(p.vertices) for p in o.data.polygons]
    for _ in range(6): g=S.grad(v); g[bv,0]=0; v[bv,0]=0; v=v-g*np.clip(S(v).astype(float),-1.5,1.5)[:,None]*.8
    if n=='body':                                     # relax folded or stretched spots, then lay them back on the sculpt
        Q=A([list(q) for q in F]); E=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0)
        def badv():
            g=S.grad(v,.55); b=np.abs(S(v))>.25; sg=0
            for i in range(4):                          # every corner of every quad must face the way the surface does
                c=np.cross(v[Q[:,(i+1)%4]]-v[Q[:,i]],v[Q[:,(i-1)%4]]-v[Q[:,i]]); c/=np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-9); d=(c*g[Q[:,i]]).sum(1); sg=sg or np.sign(np.median(d)); b[Q[d*sg<-.05].ravel()]=True
            return b
        print('folded spots before',badv().sum(),end=' '); best=(badv().sum(),v.copy())
        for _ in range(40):
            b=badv(); 
            if not b.any(): break
            m=np.zeros_like(v); c=np.zeros(len(v)); [(np.add.at(m,E[:,i],v[E[:,1-i]]),np.add.at(c,E[:,i],1)) for i in(0,1)]; m/=c[:,None]; r=b.copy(); np.logical_or.at(r,E[:,0],b[E[:,1]]); np.logical_or.at(r,E[:,1],b[E[:,0]]); v[r]=v[r]*.45+m[r]*.55; v[bv,0]=0; g=S.grad(v); g[bv,0]=0; v[r]-=(g*np.clip(S(v).astype(float),-1,1)[:,None])[r]*.9
            for _k in range(3): g=S.grad(v); g[bv,0]=0; v[r]-=(g*np.clip(S(v).astype(float),-1,1)[:,None])[r]*.8
            if badv().sum()<best[0]: best=(badv().sum(),v.copy())
        v=best[1]; print('after',best[0])
    if n=='body':                                     # a point that slipped off in a tight crease goes back between its neighbours
        E=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0)
        for _ in range(6):
            o_=np.where(np.abs(S(v))>.5)[0]
            for i in o_: v[i]=v[np.r_[E[E[:,0]==i,1],E[E[:,1]==i,0]]].mean(0)
    v[bv,0]=0; N=S.grad(v,.55 if n=='body' else .4); N[bv,0]=0; N/=np.linalg.norm(N,axis=1,keepdims=True); print('left from surface',np.abs(S(v)).max().round(3),np.abs(S(v)).mean().round(4))
    f0=A([q[:3] for q in F]); fl=np.einsum('ij,ij->i',np.cross(v[f0[:,1]]-v[f0[:,0]],v[f0[:,2]]-v[f0[:,0]]),N[f0].sum(1)); print('facing out',(fl>0).mean().round(4)); fl_=np.median(fl)<0
    if fl_: F=[q[::-1] for q in F]
    if post: v=post(v); N=N@importlib.import_module('mask').M
    ls=np.r_[0,np.cumsum([len(q) for q in F])]; np.savez(W+f'half_{n}.npz',v=v,n=N,lv=np.concatenate([list(q) for q in F]),ls=ls,bv=bv); print(n,'quads',len(F),'non-quads',sum(len(q)!=4 for q in F),'open edges off the mirror plane',int((np.abs(v[bv,0])>1e-6).sum()),round(time.time()-t0),'s')
main(sys.argv[1])
