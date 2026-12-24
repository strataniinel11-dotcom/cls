"""A long cloak on chains of three bones: hangs from the hips, trails in the air, is pushed by the legs and lies on the ground."""
import numpy as np, ctypes, os, subprocess
from rig import *
from scipy.ndimage import gaussian_filter1d as gf
H=os.path.dirname(os.path.abspath(__file__)); so=H+'/.work/cloak.so'; os.makedirs(H+'/.work',exist_ok=True)
if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(H+'/cloak.c'): subprocess.run(['gcc','-O2','-shared','-fPIC',H+'/cloak.c','-o',so,'-lm'],check=True)
Lb=ctypes.CDLL(so); P_=ctypes.POINTER(ctypes.c_double); d_=ctypes.c_double; i_=ctypes.c_int; Lb.cloak.argtypes=[i_]*4+[P_]*10+[d_]*4+[P_]*3
class Cloak:
    """chains: bone names per chain, in order around the body. legs: [(bone, point at rest, radius)]"""
    def __init__(s,k,hips,chains,legs,fq=(1.5,1.15,.95),zeta=.42,drag=1.3,ext=.6,marg=.45,tilt=.35):
        r=k.r; s.k=k; s.hips=r.i[hips]; s.ch=[[r.i[b] for b in c] for c in chains]; s.legs=[(r.i[b],np.array(p,float)-r.head[r.i[b]],w) for b,p,w in legs]; s.fq=np.array(fq); s.o=dict(zeta=zeta,drag=drag,ext=ext,marg=marg); s.tilt=tilt
        s.off=np.array([[r.off[c[1]],r.off[c[2]],r.tail[c[2]]-r.head[c[2]]] for c in s.ch]); s.set={j for c in s.ch for j in c}
    def run(s,o,loop,speed=0,wind=None,blow=None,lift=None,cuts=(),tilt=None,seam=True):
        r=s.k.r; W,X,t=o['W'],o['X'],o['t']; F=len(W); C=len(s.ch); mv=np.zeros((F,3)); mv[:,1]=-speed*np.arange(F)/60; gz=np.zeros(F)
        for c in cuts: q=X[c,0]-X[c-1,0]; mv[c:]-=q; gz[c:]-=q[2]
        Xs=X+mv[:,None]; Wh=W[:,s.hips]; root=np.stack([Xs[:,c[0]] for c in s.ch],1); K=len(s.legs); col=np.zeros((F,K,4))
        for n,(b,p,w) in enumerate(s.legs): col[:,n,:3]=Xs[:,b]+ap(W[:,b],p); col[:,n,3]=w
        yaw=np.unwrap(np.arctan2(Wh[:,1,0],Wh[:,0,0])); Ry_=Rz(np.degrees(yaw)); tl=log(T(Ry_)@Wh); G=Ry_@exp(tl*(s.tilt if tilt is None else tilt)); ctr=Xs[:,s.hips].copy()
        z=lambda a,n:np.zeros((F,n)) if a is None else np.broadcast_to(np.asarray(a,float).reshape(-1,n),(F,n)); a=[np.ascontiguousarray(q,dtype=float) for q in(s.off,root,G,col,ctr,gz,z(wind,3),z(blow,1),z(lift,1),s.fq)]; out=np.zeros((F,C,4,3)); f=lambda q:q.ctypes.data_as(P_)
        dn=np.ascontiguousarray(-Wh[:,:,2]); az=root-ctr[:,None]; az=np.ascontiguousarray(nrm(az-(az*dn[:,None]).sum(-1,keepdims=True)*dn[:,None]))
        Lb.cloak(F,C,K,4 if loop else 1,*[f(q) for q in a],s.o['zeta'],s.o['drag'],s.o['ext'],s.o['marg'],f(az),f(dn),f(out))
        N=out
        if not loop: N=np.concatenate([gf(p,.8,axis=0,mode='nearest') for p in np.split(N,list(cuts))]) if len(cuts) else gf(N,.8,axis=0,mode='nearest')
        L=o['L']; W=W.copy(); X=X.copy()
        for c,b in enumerate(s.ch):
            Rp=Wh
            for j in range(3): d=N[:,c,j+1]-N[:,c,j]; Rn=swing(ap(Rp,s.off[c,j]),d)@Rp; W[:,b[j]]=Rn; L[:,b[j]]=T(Rp)@Rn; Rp=Rn
        s.k.refk(W,X,t,None); o['W'],o['X']=W,X; return N
