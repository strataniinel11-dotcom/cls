"""Mask-like skull sculpt as a distance field. x,z come from the front callout (9.035 px per unit across, 9.74 down), depth from the side view."""
import numpy as np
from sdf import *
from geo import M2,SM,PI
fx=lambda u:(A(u,float)-490)/9.035
fz=lambda v:226.2-(A(v,float)-75)/9.74
def F(l): l=A(l,float); return np.stack([fx(l[:,0]),fz(l[:,1])],-1)
def sym(l): r=F(l); return np.r_[r,(r*[-1,1])[::-1]]
SIL=sym([(490,228),(530,220),(565,204),(620,180),(672,162),(700,146),(728,116),(752,88),(780,75),(806,84),(832,104),(850,126),(862,160),(868,200),(872,245),(886,295),(902,355),(892,405),(884,455),(886,485),(904,512),(932,548),(914,590),(890,632),(866,676),(836,696),(792,686),(764,700),(746,728),(738,765),(737,800),(730,826),(708,846),(640,850),(560,852),(490,852)])
EYE=F([(578,512),(592,486),(622,455),(655,424),(692,396),(730,378),(766,376),(790,396),(800,430),(800,478),(786,522),(758,556),(720,576),(680,572),(636,557),(600,541)])
RIM=F([(572,500),(620,440),(680,388),(735,362),(790,364),(822,396),(832,440),(826,500),(800,548),(756,582),(700,588),(640,580),(592,556)])
NOSE=sym([(490,592),(505,580),(518,582),(530,606),(545,644),(556,688),(546,712),(528,712),(508,696),(490,680)])
CRACK=F([(690,150),(680,185),(691,200),(664,236),(658,262),(630,296)])
FROWN=F([(590,328),(566,346),(548,372),(530,402)])
BROWL=F([(524,408),(520,440),(534,472),(560,488),(580,480)])
YF=PI([138,145,150,156,162,168,174,179,184,189,194,200,206,212,219,228],[-83,-84.6,-85.2,-85,-84.2,-83.9,-84.4,-84.9,-84.4,-83.5,-82.5,-80.6,-77.6,-74,-69.3,-63.5])
WZ=PI([138,150,158,166,174,182,228],[27,28,30,40,48,49,49]); DZ=PI([138,150,158,166,174,182,205,228],[24,25,26,32,38,40,38,34])
def front(ax,z): zc=np.clip(z,138,228); return YF(zc)+DZ(zc)*np.minimum(ax/WZ(zc),1.25)**2.25
YB=PI([138,158,168,178,200,228],[-58,-57,-50,-43,-43,-45])
def tube(q,pts,n=16):
    """smooth roll of clay along a curve: x, z, radius, how deep its centre sits under the face"""
    from scipy.interpolate import CubicSpline as CS
    p=A([(X,float(front(A(X),A(Z)))+o,Z,R) for X,Z,R,o in pts]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))]
    p[:,1]=np.polyval(np.polyfit(s,p[:,1],2),s); c=CS(s,p)(np.linspace(0,s[-1],n)); d=np.full(len(q),1e9)
    for a,b in zip(c[:-1],c[1:]): d=np.minimum(d,cone(q,a[:3],b[:3],a[3],b[3]))
    return d
TEMPLE=F([(858,120),(828,168),(815,220),(826,270),(856,328),(850,372),(866,402),(862,455),(888,515),(960,552),(940,440),(940,300),(900,120)])
UNDER=F([(960,560),(905,562),(880,604),(832,640),(762,641),(702,656),(670,690),(664,732),(684,792),(740,800),(780,780),(800,720),(870,720),(960,640)])
D=dict(temple=M2(TEMPLE,k=10,blur=3),under=M2(UNDER,k=10,blur=3),sil=M2(SIL,k=10),eye=M2(EYE,k=12,blur=3),rim=M2(RIM,k=12,blur=3),nose=M2(NOSE,k=14,blur=2))
S=SM
def skull(P):
    sh=P.shape[:-1]; Q=P.reshape(-1,3).astype(float); x,y,z=Q.T; ax=np.abs(x); q=np.stack([ax,y,z],-1); fr=front(ax,z)
    sil=D['sil'](x,z); d=smax(sil,(fr-y)*.78,2.3); d=smax(d,(y-YB(np.clip(z,138,228)))*.9,2)
    sy=lambda X,Z,o=0.:float(front(A(X),A(Z)))+o
    # temples and the hollow under the cheekbone
    d=smax(d,-ell(q,(46.5,-62,210),(9.5,10,14)),2.0); d=smax(d,-ell(q,(48.5,-61,187.5),(8,9,7.5)),1.8)
    d=smax(d,-ell(q,(0,-35,228),(36,16,25)),2.5)                # horns curl: the back is hollow between them
    d=smax(d,-ell(q,(31.5,sy(27,162,-1),162.5),(6.6,9,7.6)),2.6)
    # shallow scoop of the forehead between the horns
    d=smax(d,-ell(q,(0,sy(0,212,-5),214),(17,7.5,15)),5)
    # heavy brows running down to the bridge
    d=smin(d,tube(q,[(7.6,188.8,4.8,2.0),(13.3,194.0,5.0,2.0),(21,198.6,4.9,2.3),(29.5,200.6,4.4,2.7),(37.5,199.3,3.2,3.0)]),1.6)
    d=smax(d,-cone(q,(0,sy(0,197,-2.4),198),(0,sy(0,190,-2.0),189),2.8,1.8),2.0)
    # bridge of the nose
    n=chain(q,[(0,-81.5,187,3.4),(0,-84.0,181,3.9),(0,-84.6,177.4,3.3)],2); d=smin(d,n,3)
    d=smin(d,chain(q,[(5.4,-80.5,176,2.4),(8.6,-79.8,168,2.7),(7.2,-80.8,161.5,2.4)],2),2.6)
    # cheekbone sweeping out to the point
    d=smin(d,tube(q,[(12,170.8,2.8,1.9),(22,168.4,3.6,2.2),(33,169.6,4.2,2.0),(43,176,3.6,2.0)]),3.0)
    # gum with a soft bulge over every root
    for X,w,h in((4.05,2.7,.8),(11.9,2.5,.8),(20.6,3.4,1.5)): d=smin(d,cone(q,(X,sy(X,167)+w*.6,167),(X,sy(X,155)+w-h,154.5),w*.6,w),2.4)
    d=smax(d,sil-.35,1.2)
    # openings
    fl=fr+15; r=smax(D['rim'](ax,z),y-(fr+2.8),1); d=smax(d,-r,1.8); e=smax(D['eye'](ax,z),y-fl,1.2); d=smax(d,-e,.8)
    d=smax(d,-smax(D['nose'](x,z),y+74.5,1),.7)
    # cracked edge on the creature's left
    return d.reshape(sh)
_y=lambda X,Z,o:float(front(A(X),A(Z)))+o
# x, y, top, bottom, half width, half depth, turn, lean (dx,dy) at the tip, kind
TEETH=[(4.05,_y(4,150,1.7),152.6,138.2,4.35,3.5,4,(0,.6),'t'),(11.9,_y(11.9,150,1.6),152.2,139.2,3.95,3.3,14,(-.2,.6),'t'),(20.4,_y(20.4,152,1.7),156.2,128.2,4.75,4.1,24,(-4.0,-.6),'fang'),(26.2,_y(26.2,150,2.4),154.6,145.0,3.3,2.7,62,(-.3,.4),'t')]
