"""Smooth fur bodies: the mane (head fur, collar and back V) and the forearm cuffs. Locks are planted on them later."""
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *; import body
W=body.W; SM=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
smin=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1)); smax=lambda a,b,k:-smin(-a,-b,k)
SOLID=body.build(False)
HF=A([(0,270.5),(12,275),(33,285),(52,296),(63,309),(72,325),(79,335),(84,346),(92,380)]); HB=A([(0,249),(9,255),(17,267),(36,284),(52,299),(68,306),(76,327),(81,337),(85,346),(92,380)])
YF=A([(262,-75),(272,-77),(285,-81),(300,-80),(325,-79),(334,-80),(341,-82),(353,-83),(366,-74),(376,-70),(400,-66)])
class Mass:
    mesh=Sculpt.mesh; grad=Sculpt.grad; snap=Sculpt.snap
class Mane(Mass):
    def __init__(s):
        m=s.m=Sculpt(); m.loft([(236,40,-25,42,2.1),(258,58,-36,53,2.1),(280,68,-42,57,2.1),(300,72,-46,60,2.1),(320,77,-46,60,2.1),(335,78,-44,58,2.1),(346,73,-39,53,2.1),(356,62,-32,46.5,2.1),(366,46,-24,37,2.1),(373,30,-16,26,2.05),(377,12,-6,14,2)],4)
        m.ell((0,-57,350),(43.5,33,44),rot(-8,0,0),9); m.ell((0,-59,306),(38,25,34),None,9); m.ell((0,-56,284),(28,17,17),None,9)
    def __call__(s,P):
        x,y,z=np.abs(P[...,0]),P[...,1],P[...,2]; d=smin(s.m(P).astype(float),SOLID(P).astype(float)-6.0,6.)
        k=SM(-18,28,y); h=np.interp(x,HF[:,0],HF[:,1])*(1-k)+np.interp(x,HB[:,0],HB[:,1])*k; d=smax(d,(h-z)*.72,5.)
        yf=np.interp(z,YF[:,0],YF[:,1])+16*SM(366,380,z)*(1-SM(18,30,x)); return smax(d,yf-y,3.5)
CX=[(152,231),(145,208),(133,184),(121,163),(110,148),(108,139),(125,137),(140,133),(175,131),(175,235)]
CY=[(39,226),(37,205),(28,182),(12,160),(1,148),(-7,129),(-20,131),(-42,131.5),(-60,149),(-50,170),(-35,188),(-16,204),(10,216)]
class Cuff(Mass):
    def __init__(s): s.c=Sculpt(); s.c.outline(CX,1,2,0); s.c.outline(CY,0,4)
    def __call__(s,P): r=s.c(P).astype(float); return smax(SOLID(P).astype(float)-4.4*SM(3,-13,r),r,2.5)
MANE,CUFF=Mane(),Cuff(); BXM=((0,-92,240),(94,74,396)); BXC=((98,-66,124),(170,46,236))
if __name__=='__main__':
    for n,S,(lo,hi) in(('mane',MANE,BXM),('cuff',CUFF,BXC)):
        if n=='mane': lo=(-hi[0],lo[1],lo[2])
        v,t=S.mesh(lo,hi,1.4); np.savez(W+n+'_hi.npz',v=v,t=t); print(n,len(v),v.min(0).round(1),v.max(0).round(1))
