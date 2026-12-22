"""Skeleton, skin and maths shared by every creature.
Blender axes in studs: x = the creature's left, -y = front, z = up. Every bone's rest frame is world aligned, so a bone rotation is simply a turn about the world axes at rest."""
import numpy as np, os, json, subprocess, sys
D=np.pi/180
def _m(a,i,j,k):
    a=np.asarray(a,float)*D; c,s=np.cos(a),np.sin(a); R=np.zeros(a.shape+(3,3)); R[...,i,i]=1; R[...,j,j]=c; R[...,k,k]=c; R[...,j,k]=-s; R[...,k,j]=s; return R
Rx=lambda a:_m(a,0,1,2)
Ry=lambda a:_m(a,1,2,0)
Rz=lambda a:_m(a,2,0,1)
def rod(ax,deg):
    """turn about any axis; ax (...,3) unit, deg (...)"""
    ax=np.asarray(ax,float); a=np.asarray(deg,float)*D; ax=np.broadcast_to(ax,a.shape+(3,)); K=np.zeros(a.shape+(3,3)); K[...,0,1]=-ax[...,2]; K[...,0,2]=ax[...,1]; K[...,1,0]=ax[...,2]; K[...,1,2]=-ax[...,0]; K[...,2,0]=-ax[...,1]; K[...,2,1]=ax[...,0]
    s,c=np.sin(a)[...,None,None],np.cos(a)[...,None,None]; return np.eye(3)+s*K+(1-c)*(K@K)
def log(R):
    """rotation vector in degrees"""
    from scipy.spatial.transform import Rotation as Q; return np.degrees(Q.from_matrix(R.reshape(-1,3,3)).as_rotvec()).reshape(R.shape[:-2]+(3,))
def exp(v):
    from scipy.spatial.transform import Rotation as Q; return Q.from_rotvec(np.radians(np.asarray(v,float).reshape(-1,3))).as_matrix().reshape(np.shape(v)[:-1]+(3,3))
T=lambda R:np.swapaxes(R,-1,-2)
ap=lambda R,v:np.einsum('...ij,...j->...i',R,v)
nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def swing(a,b):
    """smallest turn taking direction a to b"""
    a,b=nrm(a),nrm(b); v=np.cross(a,b); c=(a*b).sum(-1); K=np.zeros(v.shape[:-1]+(3,3)); K[...,0,1]=-v[...,2]; K[...,0,2]=v[...,1]; K[...,1,0]=v[...,2]; K[...,1,2]=-v[...,0]; K[...,2,0]=-v[...,1]; K[...,2,1]=v[...,0]; return np.eye(3)+K+K@K/(1+c)[...,None,None]
def turn(kind,v,s=1):
    """v (...,n) degrees -> matrices. s = +1 left side or middle, -1 right side (mirrored).
    body: pitch forward, turn to its left, lean to its left
    limb: raise forward, raise outward, roll inward, swing across the chest
    wing: flap up, sweep forward, leading edge up
    tail: lift, swing to its left, roll"""
    v=np.asarray(v,float); g=lambda i:v[...,i] if i<v.shape[-1] else 0*v[...,0]
    if kind=='body': return Rz(g(1)*s)@Ry(g(2)*s)@Rx(g(0))
    if kind=='limb': return Rz(-g(3)*s)@Rx(-g(0))@Ry(-g(1)*s)@Rz(-g(2)*s)
    if kind=='wing': return Ry(-g(0)*s)@Rz(-g(1)*s)@Rx(-g(2))
    if kind=='tail': return Rz(-g(1)*s)@Rx(g(0))@Ry(g(2)*s)
    if kind[0]=='hang':                                    # a hanging arm that points away from the middle at angle kind[1]: curl outward, curl sideways
        a=kind[1]*D; o=np.array([np.cos(a),np.sin(a),0]); return rod(np.cross([0,0,-1],o),g(0))@rod(o,g(1)*s)
    if kind[0]=='curl': return rod(np.asarray(kind[1],float),g(0))              # a finger: positive closes it, negative opens it
    raise KeyError(kind)
class Rig:
    def __init__(s,z):
        d=np.load(z,allow_pickle=False); s.names=[str(x) for x in d['names']]; s.i={n:k for k,n in enumerate(s.names)}; s.par=d['par']; s.head=d['head']; s.tail=d['tail']; s.n=len(s.names); s.P=d['P']; s.bi=d['bi']; s.bw=d['bw']; s.mesh=d['mesh']; s.meshes=[str(x) for x in d['meshes']]
        s.rest=d['rest'] if 'rest' in d.files else np.tile([[1.,0,0],[0,0,-1],[0,1,0]],(s.n,1,1)); s.off=np.array([s.head[k]-(s.head[p] if p>=0 else 0) for k,p in enumerate(s.par)])
        s.kids={k:[j for j in range(s.n) if s.par[j]==k] for k in range(s.n)}
    def fk(s,R,t):
        """local turns R (F,B,3,3) and extra offsets t (F,B,3) -> world turns and bone heads"""
        W=np.empty_like(R); X=np.empty_like(t)
        for k,p in enumerate(s.par):
            if p<0: W[:,k]=R[:,k]; X[:,k]=s.off[k]+t[:,k]
            else: W[:,k]=W[:,p]@R[:,k]; X[:,k]=X[:,p]+ap(W[:,p],s.off[k]+t[:,k])
        return W,X
    def local(s,W): return np.stack([W[:,k] if p<0 else T(W[:,p])@W[:,k] for k,p in enumerate(s.par)],1)
    def at(s,W,X,b,p):
        k=s.i[b]; return X[:,k]+ap(W[:,k],np.asarray(p,float)-s.head[k])
    def skin(s,W,X,sel):
        """selected mesh points in the pose: (F,n,3)"""
        out=0
        for j in range(s.bi.shape[1]):
            b=s.bi[sel,j]; w=s.bw[sel,j][None,:,None]; out=out+w*(X[:,b]+np.einsum('fnij,nj->fni',W[:,b],s.P[sel]-s.head[b]))
        return out
    def owner(s): return s.bi[np.arange(len(s.P)),s.bw.argmax(1)]
def dump(blend,out,coll='LOW'):
    """write skeleton and skin of a rigged .blend to .npz (runs in Blender's Python)"""
    import bpy; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend)); rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; B=list(rg.data.bones); names=[b.name for b in B]; ix={n:k for k,n in enumerate(names)}
    rest=np.array([np.array(b.matrix_local.to_3x3()) for b in B]); assert np.abs(rest.transpose(0,2,1)@rest-np.eye(3)).max()<1e-4
    par=np.array([ix[b.parent.name] if b.parent else -1 for b in B]); assert all(p<k for k,p in enumerate(par))
    P=[];I=[];W=[];M=[];ms=[]
    obs=[o for o in (bpy.data.collections[coll].objects if coll in bpy.data.collections else bpy.data.objects) if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]
    for o in obs:
        mw=np.array(o.matrix_world); g=[x.name for x in o.vertex_groups]; n=len(o.data.vertices); co=np.empty(n*3); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]; bi=np.zeros((n,4),int); bw=np.zeros((n,4))
        for v in o.data.vertices:
            q=sorted(((e.weight,ix[g[e.group]]) for e in v.groups if g[e.group] in ix),reverse=True)[:4]
            for j,(w,b) in enumerate(q): bi[v.index,j]=b; bw[v.index,j]=w
        bw/=np.maximum(bw.sum(1,keepdims=True),1e-9); P.append(co); I.append(bi); W.append(bw); M.append(np.full(n,len(ms))); ms.append(o.name)
    np.savez_compressed(out,names=names,par=par,head=np.array([b.head_local[:] for b in B]),tail=np.array([b.tail_local[:] for b in B]),P=np.concatenate(P),bi=np.concatenate(I),bw=np.concatenate(W),mesh=np.concatenate(M),meshes=ms,rest=rest)
