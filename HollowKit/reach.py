"""Hands that go to a point: reach(B,G) gives Q (a key that remembers the pose before it; tl, tr = left and right hand as left, ahead, up in studs from where the creature stands), where(tip) and start()."""
import numpy as np; from motion import *; from scipy.optimize import least_squares
def reach(B,G):
    k=B.k; r=k.r; tips=k.tips; P={}; miss=[0]
    def pose(ns,v):
        R=np.tile(np.eye(3),(1,r.n,1,1)); t=np.zeros((1,r.n,3))
        for n in ns:
            kd,to=k.ch[n]
            if kd=='pos': t[:,r.i[to]]+=np.array([v[n][1],-v[n][0],v[n][2]]); continue
            for o in to: R[:,r.i[o[0]]]=R[:,r.i[o[0]]]@turn(o[3] if len(o)>3 else kd,v[n][None]*o[1],SIDE(n) if n[0] in 'LR' else 1)
        return r.fk(R,t)
    def where(tip):
        b,q=tips[tip]; ns=['p','h','s','n']; x=r.at(*pose(ns,{n:k.fill(P,n) for n in ns}),b,q)[0]; return np.array([x[0],-x[1],x[2]])
    def place(side,at):
        b,q=tips['m'+side]; ns=['p','h','s',side+'a',side+'e',side+'w']; base={n:k.fill(P,n) for n in ns}; x0=np.r_[base[side+'a'][:2],base[side+'e'][0]].astype(float)
        def hand(x): v=dict(base); a=base[side+'a'].copy(); a[:2]=x[:2]; e=base[side+'e'].copy(); e[0]=x[2]; v[side+'a']=a; v[side+'e']=e; return r.at(*pose(ns,v),b,q)[0]
        g=np.array([at[0],-at[1],at[2]]); f=lambda x:np.r_[(hand(x)-g)*8,(x-x0)*.02,max(0,2-x[2])*.5,max(0,x[2]-125)*.5,max(0,x[0]-185)*.3,max(0,x[1]-110)*.3]
        best=min((least_squares(f,q) for q in (x0,np.array([40.,20,50]),np.array([110.,20,40]))),key=lambda s:s.cost); miss[0]=max(miss[0],np.linalg.norm(hand(best.x)-g)); x=best.x; return (x[0],x[1]),(x[2],0)
    def Q(f,e,name=None,base=None,tl=None,tr=None,**c):
        q=K(f,e,name,base=base,**c); P.update(q); miss[0]=0
        for s,t in(('L',tl),('R',tr)):
            if t is not None: a,x=place(s,t); q[s+'a'],q[s+'e']=a,x; P[s+'a'],P[s+'e']=a,x
        if miss[0]>.15: print('   hand misses by %.2f at frame %d %s'%(miss[0],f,q.n or ''))
        return q
    return Q,where,lambda **o:(P.clear(),P.update({**G,**o}))
