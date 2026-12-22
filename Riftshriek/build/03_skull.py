"""Skull and lower jaw. Points are pixels of the two skull callouts (3x crops): cs = side callout, cf = front callout.
The skull is sculpted in a tilted frame whose z runs up the snout, then turned back into place."""
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *
W=os.path.dirname(os.path.abspath(__file__))+'/../.work/'
def cs(cx,cy): return (-162.5+(cx-657)/5.79,301+(550-cy)/5.79)                       # -> y,z
def cf(cx,cy): return (abs(cx-235)/6.36,387.5-(cy-30)/6.42)                             # -> x,z
JA=np.radians(2.6)                                                                             # the front callout shows the mouth a little wider open than the side one: rest pose sits between
def opn(yz,a=JA):
    h=A([-81.,342.]); q=A(yz,float)-h; c,s=np.cos(a),np.sin(a); return np.stack([q[...,0]*c-q[...,1]*s,q[...,0]*s+q[...,1]*c],-1)+h
def csj(cx,cy): return tuple(opn(cs(cx,cy)))
O=A([0,-160.,305.]); TH=np.radians(38); C_,S_=np.cos(TH),np.sin(TH)
M=A([[1,0,0],[0,S_,-C_],[0,C_,S_]])                                                        # world -> local (local z up the snout, local -y = top of the snout)
def loc(p): return (A(p,float)-O)@M.T
def wor(p): return A(p,float)@M+O
def L(x,cx,cy): return loc((x,*cs(cx,cy)))
def build(cut=True):
    s=Sculpt()
    top=[(660,540),(676,480),(690,440),(706,412),(765,362),(820,305),(880,250),(930,205),(985,150)]; bot=[(668,556),(700,545),(735,500),(765,470),(800,451),(870,430),(935,404),(1000,375),(1040,356)]
    T=A([L(0,*p)[[2,1]] for p in top]); B=A([L(0,*p)[[2,1]] for p in bot]); T=T[np.argsort(T[:,0])]; B=B[np.argsort(B[:,0])]
    sw=[(-2,2.6),(4,5.2),(10,6.9),(16,8.2),(22,8.9),(30,8.7),(38,8.8),(46,10.2),(54,12.6),(62,14.5),(70,15)]
    s.loft([(q,w,np.interp(q,T[:,0],T[:,1]),np.interp(q,B[:,0],B[:,1]),2.5) for q,w in sw])
    ell=lambda c,r,R=np.eye(3),k=4,m=0: s.ell(loc(c),r,M@R,k,m)
    ell((0,-85.2,364.3),(24.4,24.6,21.6),k=5); ell((0,-99,357.5),(21.5,20.5,19),k=9); ell((0,-87,350),(14.5,14,11),k=6)      # brain case, forehead, base
    ell((15,-74,358),(9,11,11),k=6)
    P=lambda x,cx,cy,r: (*L(x,cx,cy),r)
    s.tube([P(8.5,872,372,5.2),P(12.5,930,338,5.0),P(16.8,985,318,4.3),P(21,1040,302,3.6),P(23.9,1090,278,3.3),P(24.3,1140,254,3.4),P(22.2,1185,242,4.0)],3.5)            # cheek bone and arch
    s.tube([P(22.6,1060,292,3.0),P(23.2,1062,255,2.7),P(22.6,1056,215,3.0),P(20,1040,180,3.4)],4)                          # bar behind the eye
    # orbit: raised rim, then the socket
    c=A([15.6,*cs(990,252)]); nn=A([.73,-.67,.10]); nn/=np.linalg.norm(nn); u=np.cross([0,0,1],nn); u/=np.linalg.norm(u); v=np.cross(nn,u); a=np.linspace(0,2*np.pi,17)
    ring=c+nn*1.2+np.outer(np.cos(a)*11.0,u)+np.outer(np.sin(a)*9.2,v); s.tube([(*loc(p),2.2) for p in ring],3,n=2)
    s.tube([(*loc(p),r) for p,r in(((4.6,-125.5,347.6),2.8),((8.0,-120.5,353.0),4.3),((13.2,-113.5,359.6),4.4),((19.0,-105.5,363.2),3.5))],3)                             # heavy brow, angry slope
    R=np.stack([u,v,nn],-1); s.ell(loc(c+nn*2),(10.4,8.4,13.0),M@R@rot(0,0,-8),1.1,1) if cut else 0; s.cone(loc((11.4,-114.2,348.6)),loc((16.0,-106.5,352.3)),3.7,7.2,1.2,1) if cut else 0
    # nostrils, slit in front of the eye, temple plate
    d=A([0,*cs(766,384)])-A([0,*cs(692,478)]); d/=np.linalg.norm(d); e=np.cross([1,0,0],d); R=np.stack([[1,0,0],e,d],-1)
    yy=np.arange(-40,30,.1); hit=lambda x,z: (lambda d: yy[np.argmax(d<0)])(s(np.stack([np.full(len(yy),x),yy,np.full(len(yy),z)],-1))); nos=A([(x,hit(x,z),z) for x,z in zip((5.0,5.0,4.5,3.5,2.0),loc([(0,-142.6,328.),(0,-146.6,323.5),(0,-151.,318.6),(0,-154.4,314.4),(0,-157.,310.6)])[:,2])]); NOS[:]=[nos]; dn=A([0,1.,0])
    if cut:
        for h in(0,2.2,4.2): s.tube([(*(q+dn*h),r) for q,r in zip(nos,(.35,1.6,2.7,2.3,.8))],.9,1)
    d=A([0,*cs(918,302)])-A([0,*cs(832,356)]); d/=np.linalg.norm(d); e=np.cross([1,0,0],d); R=np.stack([[1,0,0],e,d],-1); s.cone(L(12.6,906,309),L(11.0,822,364),2.7,.6,.9,1) if cut else 0
    s.ell(loc((36.0,*cs(1116,188))),(14.7,17.0,14.2),M@rot(-22,0,0),.35,1)
    SD=dict(drop=0,lim=(0,1,6))
    q=lambda p: [(*L(0,a,b),c) for a,b,c in p]
    s.line(q([(905,215,.4),(925,190,1.),(965,160,.4)]),1.8,None,**SD)
    s.line(q([(770,372,-.2),(840,312,-1.),(900,262,-.5)]),2.6,None,drop=0,lim=(0,1,2.5)); s.line(q([(800,392,.3),(850,372,1.1),(910,356,.5)]),2.6,None,**SD)     # nasal ridge, hollow along the snout
    s.line(q([(760,455,-.9),(745,420,-1.1),(742,395,-.3)]),2.4,None,drop=0,lim=(0,1,4))                                   # canine root
    for a in(885,915,945,975): s.line(q([(a,410-.43*(a-885),-.7),(a-8,385-.43*(a-885),-.3)]),1.5,None,**SD)                # tooth roots
    s.line([(*loc((0,-104,375)),.2),(*loc((0,-122,361)),1.1),(*loc((0,-126,352)),.9),(*loc((0,-140,338)),.35),(*loc((0,-152,327)),.35)],1.1,None)                       # seam down the snout
    return s
def jaw():
    s=Sculpt(); p=lambda x,cx,cy: (x,*csj(cx,cy)); X=(1,0,0)
    s.cone(p(0,764,582),p(3.6,792,582),4.3,4.6,3)
    B=lambda x,cx,cy,r,w: (*p(x,cx,cy),r,w)
    s.bar([B(3.4,768,581,4.4,3.6),B(6.0,805,572,4.8,3.4),B(7.9,860,545,5.0,3.0),B(10.4,935,503,5.5,2.7),B(13.6,1015,455,6.7,2.6),B(17.4,1090,400,8.8,2.7),B(19.4,1122,345,6.6,2.6),B(20.4,1138,292,3.4,2.3)],2.5)
    s.bar([B(18.4,1080,392,5.2,2.2),B(19.4,1078,350,3.6,1.9),B(20,1092,316,2.0,1.5)],3)
    s.bar([B(6.2,806,560,2.4,2.4),B(8.8,880,526,2.6,2.6),B(11.8,1005,446,3.0,2.7)],2.5)
    q=lambda P: [(0,*csj(a,b),c) for a,b,c in P]
    s.line(q([(1060,440,.3),(1105,410,1.3),(1118,360,.8)]),4.5,None,drop=0,lim=(0,1,14)); s.line(q([(860,545,.2),(940,500,.8),(1020,450,.3)]),2.6,None,drop=0,lim=(0,1,6)); s.line(q([(800,592,-.4),(900,548,-.8),(1010,488,-.7),(1090,448,-.4)]),2.2,None,drop=0,lim=(0,1,3))
    return s
NOS=[None]; SKULL=build(); FULL=build(False); JAW=jaw()                                               # FULL: the skull before its openings are cut, tells the painter how deep a point lies
if __name__=='__main__':
    v,t=SKULL.mesh((-31,-34,-6),(31,52,128),.6); v=wor(v); t=t if np.linalg.det(M)>0 else t[:,::-1]; np.savez(W+'skull_hi.npz',v=v,t=t); print('skull',len(v),v.min(0).round(1),v.max(0).round(1))
    v,t=JAW.mesh((-28,-160,282),(28,-70,354),.6); np.savez(W+'jaw_hi.npz',v=v,t=t); print('jaw',len(v),v.min(0).round(1),v.max(0).round(1))
