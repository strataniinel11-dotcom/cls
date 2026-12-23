"""how far the coat stands clear of what lies under it (negative = pokes through)"""
import numpy as np, pickle; from kit import *; import cloth
C={p['name']:p for p in pickle.load(open(W+'cloth.pkl','rb'))}; p=C['coat']; m=p['att'][:,3]==1; P=p['v'][m]
def gap(S,P,zr):
    q=P[(P[:,2]>zr[0])&(P[:,2]<zr[1])]; th=np.degrees(np.arctan2(q[:,0]-S.cx,-(q[:,1]-S.cy))); th=np.where(th<S.aa[0]+5,th+360,th); r=np.hypot(q[:,0]-S.cx,q[:,1]-S.cy); s=S(S.uv(np.c_[th,q[:,2]])); return q,th,r-np.hypot(s[:,0]-S.cx,s[:,1]-S.cy)
for n,S,zr in(('skirt',cloth.SKIRT,(20,205)),('belt',cloth.BELT,(184,209)),('wrap',cloth.WR2,(204,230))):
    q,th,g=gap(S,P,zr); b=g<1.6; print(n,'min %.1f'%g.min(),'bad',b.sum(),'/',len(g)); 
    if b.any():
        for z in range(zr[0],zr[1],15):
            k=b&(np.abs(q[:,2]-z)<7.5)
            if k.any(): print('  z',z,'angles %d..%d'%(th[k].min(),th[k].max()),'worst %.1f'%g[k].min())
