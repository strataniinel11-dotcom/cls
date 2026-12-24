"""Visible skins of the two fur bodies, thinned out. -> .work/shell_<name>.npz"""
import bpy, bmesh, numpy as np, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *; import furmass as fm
W=fm.W
def go(n,S,cnt):
    q=np.load(W+n+'_hi.npz'); v,t=q['v'],q['t']; t=t[(fm.SOLID(v[t].mean(1))>-1.2)]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    e=t[:,[0,1,1,2]].reshape(-1,2); _,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2),directed=False); t=t[l[t[:,0]]==np.argmax(np.bincount(l[t[:,0]]))]; u=np.unique(t); mp=np.zeros(len(v),int); mp[u]=np.arange(len(u)); v=v[u]; t=mp[t]
    bpy.ops.wm.read_factory_settings(use_empty=True); m=bpy.data.meshes.new('s'); m.from_pydata(v.tolist(),[],t.tolist()); o=bpy.data.objects.new('s',m); bpy.context.scene.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=cnt/len(t); d.use_collapse_triangulate=True; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=bpy.data.meshes.new_from_object(e)
    v=A([x.co[:] for x in m.vertices],float); F=A([list(p.vertices) for p in m.polygons]); N=S.grad(v,1.2); f=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); s=(f*N[F].sum(1)).sum(1); F=F[:,::-1] if np.median(s)<0 else F; np.savez(W+'shell_'+n+'.npz',v=v,n=N,f=F); print('shell',n,len(F))
go('mane',fm.MANE,4200); go('cuff',fm.CUFF,700)
