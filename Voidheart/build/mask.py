"""Skull mask and lower jaw. Points are pixels of the two mask close-ups (4x crops): cs = side, cf = front.
Both drawn outlines are pushed through a curved shell, so the front and the side silhouette are met at once."""
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *
W=os.path.dirname(os.path.abspath(__file__))+'/../.work/'
def cs(cx,cy): return (-127.5+(cx-1163)/7.0,392.5-(cy-42)/6.84)                       # -> y,z
def cf(cx,cy): return (abs(cx-455.5)/6.76,392-(cy-52)/6.84)                             # -> x,z
def csi(y,z): return (1163+(y+127.5)*7.0,42+(392.5-z)*6.84)
def cfi(x,z): return (455.5-x*6.76,52+(392-z)*6.84)
SIDE=[cs(*p) for p in[(1455,43),(1472,41),(1480,50),(1533,176),(1528,202),(1482,245),(1452,310),(1444,372),(1470,397),(1456,428),(1420,456),(1360,500),(1318,484),(1284,500),(1262,560),(1150,560),(1163,500),(1160,436),(1186,392),(1192,374),(1188,345),(1200,298),(1235,226),(1272,163),(1370,98)]]
FRONT=[(-6,378.3)]+[cf(*p) for p in[(455,146),(400,135),(350,108),(310,76),(293,54),(281,50),(255,75),(193,158),(204,215),(226,300),(243,372),(227,415),(231,446),(266,488),(300,497),(312,488),(322,512),(341,500),(350,515),(357,496),(372,518),(400,508),(428,522),(455,538)]]+[(-6,321)]
JSIDE=[cs(*p) for p in[(1196,690),(1200,788),(1212,801),(1290,806),(1380,746),(1500,676),(1528,640),(1521,560),(1512,484),(1524,456),(1492,450),(1480,488),(1452,480),(1430,448),(1411,478),(1424,530),(1420,590),(1390,645),(1352,672),(1300,655)]]
JFRONT=[(-6,295.2)]+[cf(*p) for p in[(455,713),(425,722),(398,712),(372,730),(352,722),(334,731),(331,704),(312,703),(296,672),(289,690),(289,722),(368,793),(385,798)]]+[(-6,283)]
SEAM=[(15.7,373),(10.3,363),(6.8,354),(5.2,345),(4.7,337)]                                             # x,z
EYE=A([17.0,-114.5,342.7]); EN=A([.66,-.75,.05]); EN/=np.linalg.norm(EN); EF=A([.16,-.98,.05])/np.linalg.norm([.16,-.98,.05])
TOP=[(392.5,30,-86),(385,34,-95.5),(376,39.5,-110),(365,38,-117),(355,35,-122),(348,33,-123.8),(342,32,-122.8),(335,30.5,-126),(326,27,-126.2),(318,25,-126)]
def build(cut=True):
    s=Sculpt(); s.loft([(z,w,f-.3,-34,2.25) for z,w,f in TOP],2)
    s.tube([(18,-112,331,4.),(26,-108,330.5,5.),(32,-97,334.5,4.6),(32.5,-84,339.5,3.6)],4)                         # cheekbone and arch
    s.tube([(8,-119,350.5,2.),(15,-116.2,353.6,2.),(23,-111.2,353.5,2.),(28,-105,350,2.)],6)                          # brow
    if cut: s.loft([(357,14,-90,-34,2.2),(362,24,-103,-34,2.2),(376,33.5,-104.5,-34,2.25),(385,29,-90.5,-34,2.2),(400,24,-80,-34,2.2)],5,1)     # hollow behind the forehead, the head sits in it
    s.ell((33,-101,323),(9,12,7),None,3,1)                                                                               # hollow under the cheekbone
    s.outline(SIDE,0,1.6); s.outline(FRONT,1,1.4)
    s.line([(x,y,z,a) for (x,z),y,a in zip(SEAM,(-105,-116,-121,-123,-125),(.2,.5,.55,.5,.2))],.9,None)               # the drawn seam from the crest to the nose
    s.line([(x+1.8,y,z,-a) for (x,z),y,a in zip(SEAM,(-105,-116,-121,-123,-125),(.3,.6,.6,.4,.1))],1.8,None)
    if cut:
        [s.cone(EYE+e*14,EYE-e*8.5,r,r-.9,.8,1) for e,r in((EF,7.4),(EN,7.2))]                                                                            # round socket
        s.tube([(1.9,-126,335.2,.7),(2.9,-126.4,331.5,1.75),(3.7,-126.2,328.0,1.75),(3.9,-126,326.6,1.0)],.5,1); s.tube([(1.9,-123,335.0,.7),(2.9,-123,331.5,1.7),(3.7,-123,328.0,1.6)],.5,1)
    return s
def gum(up=True):
    s=Sculpt(); 
    if up: s.loft([(305,18.6,-121.6,-86,2.45),(312,19.3,-122.8,-84,2.45),(320,20.6,-123.2,-80,2.5),(330,21.5,-122.4,-76,2.5)],1); s.outline([(-125,333),(-125,310),(-99,314),(-88,316.5),(-78,320),(-78,333)],0,1.)
    else: s.loft([(290,19,-119.4,-88,2.6),(297,20.6,-121.6,-88,2.5),(308,19.2,-122.6,-86,2.45),(316,18.8,-121.6,-84,2.45)],1); s.outline([(-126,288),(-126,309.6),(-99,315),(-84,319),(-84,300),(-100,288)],0,1.)
    return s
def jaw():
    s=Sculpt(); s.loft([(281,11,-119,-84,2.8),(284,15,-121.6,-84,2.8),(294,24.4,-122.7,-80,2.8),(302,24.8,-122.8,-80,2.8)],1.5); s.outline(JFRONT,1,1.2)
    s.ell((0,-96,304),(18.5,22,15),None,3,1)                                                                            # hollow behind the chin
    s.bar([(19.0,-114,291,7.0,4.5),(22.5,-99,293,9,3.8),(25,-84,301,9,3.4),(25.4,-81,313,7.5,3.1),(26.2,-83,325,7,2.6),(26.4,-83,334,5,2.3)],3)
    s.outline([(-6,282.4),(12.4,282.6),(15,284),(24.8,294),(25.4,300),(31,316),(31,345),(-6,345)],1,2.); s.outline(JSIDE,0,1.3); return s
HOL=Sculpt(); HOL.outline([(-88,372),(-82.5,375.5),(-70,376),(-70,341),(-88,341),(-94,341.7),(-97.6,345.3),(-101,354.3),(-99.3,363.3),(-94,369)],0,2,0)
def hollow(P):
    """temple recess with the drawn crisp front edge: below zero inside"""
    x=np.abs(P[...,0]); return np.maximum(HOL(P).astype(float),np.interp(P[...,2],[338,345,355,368,377],[26.5,27.5,29.8,32.6,34.2])-x)
class Pair:
    """bone with the dark gum set into it; both stay readable apart for the painter"""
    def __init__(s,b,g,t=False): s.b,s.g,s.t=b,g,t
    def __call__(s,P): return np.minimum(s.bone(P),s.g(P))
    def bone(s,P): b=s.b(P).astype(float); return np.maximum(b,-hollow(P)) if s.t else b
    mesh=Sculpt.mesh; grad=Sculpt.grad; snap=Sculpt.snap
SKULL=Pair(build(),gum(),True); FULL=build(False); JAW=Pair(jaw(),gum(False))
BXS=((0,-132,300),(44,-60,396)); BXJ=((0,-128,278),(34,-68,342))
bite=lambda y: 308.8+(y+126)*.20
TEETH=[(3.05,-125.6,0,3.05),(9.0,-124.4,19,2.98),(14.4,-120.8,44,2.9),(18.2,-115.2,66,2.9),(20.3,-109.0,79,2.85),(21.4,-102.9,84,2.6)]
def tooth(x,y,a,w,up,n=14,m=9):
    """rounded peg: a super-ellipse section swept from inside the gum to the biting edge"""
    zb=bite(y)+(.12 if up else -.12); h=(9.9 if up else 7.9)*(1-.05*(a>60)); u=A([0,.05,.15,.36,.60,.77,.89,.96,1.]); m=len(u); z=zb+(h+2)*u*(1 if up else -1); r=A([.74,.93,1.,1.,.97,.88,.70,.46,.12]); th=np.linspace(0,2*np.pi,n+1); c,s_=np.cos(th),np.sin(th); e=2/3.; X=np.sign(c)*np.abs(c)**e*w; Y=np.sign(s_)*np.abs(s_)**e*2.7
    ca,sa=np.cos(np.radians(a)),np.sin(np.radians(a)); bulge=np.interp(u,[0,.3,1],[.3,0,1.]); P=np.stack([np.stack([x+ca*X*q-sa*(Y*q+b),y+sa*X*q+ca*(Y*q+b),np.full(n+1,zz)],-1) for q,zz,b in zip(r,z,bulge)])
    P=np.concatenate([P[:1].mean(1,keepdims=True).repeat(n+1,1),P]); uv=np.stack(np.meshgrid(th/(2*np.pi),np.r_[-.03,u]),-1); return P,uv
def eye(n=12,m=7):
    a,b=A([13.4,-114.0,341.4]),A([19.8,-111.0,344.3]); t=np.linspace(0,1,m); th=np.linspace(0,2*np.pi,n+1); C=a+(b-a)*t[:,None]+A([0,0,.35])*np.sin(np.pi*t)[:,None]; r=np.sin(np.pi*np.clip(t,.0,1))**.75*.66+.02; d=(b-a)/np.linalg.norm(b-a); q=np.cross(EN,d); q/=np.linalg.norm(q); f=np.cross(d,q); f=f if f@EN>0 else -f
    P=C[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*q+np.sin(th)[None,:,None]*f*.6); return P,np.stack(np.meshgrid(th/(2*np.pi),t),-1)
def grid(P,flip=None):
    n,m=P.shape[:2]; i=np.arange(n*m).reshape(n,m); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); v=P.reshape(-1,3); fn=np.cross(v[q[:,2]]-v[q[:,0]],v[q[:,3]]-v[q[:,1]]); s=(fn*(v[q].mean(1)-v.mean(0))).sum(); return v,(q[:,::-1] if s<0 else q)
if __name__=='__main__':
    for n,S,(lo,hi) in(('mask',SKULL,BXS),('jaw',JAW,BXJ)):
        lo=(-hi[0],lo[1],lo[2]); v,t=S.mesh(lo,hi,.7); np.savez(W+n+'_hi.npz',v=v,t=t); print(n,len(v),v.min(0).round(1),v.max(0).round(1))
    for n,L in(('teeth',[tooth(*p,u)[0]*[g,1,1] for p in TEETH for u in(True,False) for g in(1,-1)]),('eyes',[eye()[0]])):
        V=[];T=[];o=0
        for P in L: v,q=grid(P); V.append(v); T+=[q[:,[0,1,2]]+o,q[:,[0,2,3]]+o]; o+=len(v)
        np.savez(W+n+'_hi.npz',v=np.concatenate(V),t=np.concatenate(T))
