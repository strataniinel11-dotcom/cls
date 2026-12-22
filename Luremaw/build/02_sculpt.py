"""HIGH sculpt of every soft mass. All numbers are pixels read off ref/front.png (x,z) and ref/side.png (y,z)."""
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(__file__))
from sdf import *
from scipy.interpolate import PchipInterpolator as PI
W=os.path.dirname(__file__)+'/../.work/'; os.makedirs(W,exist_ok=True)
HOLE=(0.,142.)      # chest hole centre x,z ; ring 35 -> 27
def tab(rows):
    from scipy.ndimage import gaussian_filter1d as g1
    r=A(sorted(rows),float); q=np.arange(r[0,0],r[-1,0]+.5,.5); v=PI(r[:,0],r[:,1])(q)
    e=np.clip(np.minimum(q-q[0],q[-1]-q)/14,0,1); v=v*(1-e)+g1(v,7,mode='nearest')*e
    return lambda z: np.interp(z,q,v)
# half width (front view), front depth and back depth (side view) per height
WX=tab([(60,2),(63,9),(68,21),(76,38),(89,57),(100,66),(112,74),(125,77),(140,75.5),(155,74),(170,72.5),(181,73),(200,78),(230,83),(258,83),(270,80),(283,75),(300,65.5),(310,58),(320,46),(329,31),(333,19),(336,3)])
YF=tab([(60,2),(63,-8),(68,-20),(76,-33),(89,-46),(100,-51),(111,-53.5),(120,-51.5),(135,-48),(149,-48),(158,-50),(168,-57),(178,-63),(190,-65),(205,-62),(230,-58),(262,-55),(290,-59),(310,-61),(322,-60),(329,-55),(333,-40),(336,-20)])
YB=tab([(60,8),(63,17),(68,27),(76,40),(89,56),(100,64),(112,68.5),(125,71.5),(140,71),(155,70),(170,71),(190,74),(216,79),(240,78),(262,71),(280,62),(300,48),(312,37),(322,24),(329,10),(333,-2),(336,-14)])
def torso(P):
    x,y,z=P[...,0],P[...,1],P[...,2]; zc=np.clip(z,60,336)
    w,f,b=WX(zc),YF(zc),YB(zc); c=(f+b)/2; hy=np.maximum((b-f)/2,1); w=np.maximum(w,1)
    lo=np.clip((190-z)/50,0,1); p=2.4+.55*lo+1.5*np.exp(-((z-142)/26)**2)
    r=((np.abs(x)/w)**p+(np.abs(y-c)/hy)**p+1e-9)**(1/p)
    m=np.minimum(w,hy); d=(r-1)*(m*.75+.25*np.maximum(w,hy))
    d=smax(d,z-335.5,3); d=smax(d,60.5-z,3)
    # pectorals, sitting under the chin, crease above the hole
    for s in(1,-1):
        d=smin(d,ell(P,(s*37,-37,192),(36,29,22),rot(0,s*-16,s*12)),3.5)
        d=smin(d,ell(P,(s*66,4,250),(26,34,30),rot(0,s*30,0)),12)     # trapezius slope into the shoulder
    d=smin(d,ell(P,(0,-24,103),(50,30,34)),12)              # round belly under the hole
    # ruff: the hood swells forward to wrap the rim of the mask
    zs=(316,300,282,262,246,230,214,203); hw=(33,47.5,52.5,58.5,53,48,45.5,42); yr=(-57,-54,-51,-47.5,-52,-56,-60,-65)
    ax=np.abs(x); PP=np.stack([ax,y,z],-1); rf=None
    for i in range(len(zs)-1):
        c=cone(PP,(hw[i]-4.5,yr[i]+9.5,zs[i]),(hw[i+1]-4.5,yr[i+1]+9.5,zs[i+1]),8.2,8.2); rf=c if rf is None else np.minimum(rf,c)
    d=smin(d,rf,9)
    # recessed collar so that the tunnel is short enough to see through at three quarter
    rr=np.hypot(x-HOLE[0],z-HOLE[1])
    dish=np.clip(1-((rr-30)/27),0,1); dish=dish*dish*(3-2*dish)
    rim=np.exp(-((rr-53)/9)**2)*np.clip((np.abs(y)-15)/20,0,1)
    d=d+np.where(y>10,dish*27-rim*4,dish*11-rim*4)
    return d
def hole_r(y):                                              # hourglass bore: 35 at both mouths, 27 inside
    t=np.clip(np.abs(y-4)/33,0,1); return 27.2+8.4*t**1.9
def torso_cut(P):
    x,y,z=P[...,0],P[...,1],P[...,2]
    return smax(torso(P),hole_r(y)+.0-np.hypot(x-HOLE[0],z-HOLE[1]),2.0)
def arm(P):
    d=ell(P,(83,3,236.5),(31.5,32,34.5),rot(0,-24,0))              # deltoid
    d=smin(d,ell(P,(100,7,200),(26.5,28,32),rot(0,-22,0)),8)  # biceps/triceps
    d=smin(d,ell(P,(98,-6,196),(17,20,22),rot(0,-25,0)),7)
    d=smin(d,cone(P,(84,2,240),(58,0,262),26,17),8)               # shoulder runs up under the hood
    f=ell(P,(112,11,167),(30.5,32,34),rot(-8,-10,0))         # furry forearm
    f=smin(f,cone(P,(113,8,158),(114.5,3,140),29.5,27),5)
    f=smax(f,151-z_(P),6)
    return smin(d,f,7.5)
def z_(P): return P[...,2]
def leg(P):
    d=ell(P,(54,-4,82),(35,41,37),rot(6,-6,0))
    d=smin(d,ell(P,(58,-8,60),(29.5,33,24)),8)                   # knee mass
    c=cone(P,(54.5,3,50),(54,9,27),25.5,24)
    d=smin(d,c,5)
    return smax(d,27-z_(P),3)
# --- red hand (x>0 side): forearm, palm, knuckles, 3 fingers + thumb -----------------------------
FING=[ # name, joints (x,y,z,r): mcp, pip, dip(claw base), claw tip -- read off the front (x,z) and side (y,z) views
 ('index',[(129,-37.5,88,8.0),(126.2,-42,67.5,7.0),(117,-41.3,55,5.7),(106,-37.5,46,0)]),
 ('middle',[(136.5,-23,87,7.6),(138,-25.3,64.5,6.6),(129.5,-24.3,51,5.5),(117,-19.5,40.5,0)]),
 ('ring',[(137.5,-7,86,7.1),(138.3,-7.2,63.5,6.3),(130,-6.2,51.5,5.3),(119.5,-2.5,43.5,0)]),
 ('thumb',[(107,-35,102,8.3),(100,-42,87.5,6.8),(98.8,-44,78,5.7),(101.5,-47,63,0)])]
def hand(P):
    d=chain(P,[(119,2,160,16.5),(119.5,-4.5,142,17.2),(123,-20,115,16.4)],5)          # radius side
    d=smin(d,chain(P,[(119,8,160,16),(119.5,6.5,141,16.3),(124,-8,113,14.6)],5),5)     # ulna side: the wrist is deeper than it is wide
    d=smin(d,ell(P,(126,-20,103),(16.5,25.5,22),rot(12,-8,0)),6)       # palm
    d=smin(d,ell(P,(133.5,-22,92),(9.5,22.5,10)),5)
    d=smin(d,chain(P,[(119,-19,117,10),(107,-35,102,8.3)],4),6)        # thumb root
    for n,j in FING:
        f=None
        for a,b in zip(j[:-2],j[1:-1]):
            c=cone(P,a[:3],b[:3],a[3]*.95,b[3]*.93); f=c if f is None else smin(f,c,1.4)
        f=smin(f,ell(P,A(j[1][:3])+[.9 if n!='thumb' else -.4,-.5,.3],(j[1][3]*1.0,j[1][3]*.98,j[1][3]*.92)),1.8)   # knuckle
        f=smin(f,ell(P,A(j[2][:3]),(j[2][3]*1.03,)*3),1.6)
        d=smin(d,f,2.6 if n!='thumb' else 4)
        if n!='thumb':
            d=smin(d,ell(P,A(j[0][:3])+[5.3,0,1],(3.6,4.4,6.0)),2.6)                                     # mcp knuckle
            d=smin(d,cone(P,A(j[0][:3])+[7.4,0,3],(137.5,-14+.3*(j[0][1]+20),113),2.1,1.0),2.6)            # tendon
    d=smin(d,ell(P,(138.0,-4,121),(3.0,5.5,6)),4)                          # ulna bump
    return smax(d,z_(P)-160,2)
TOES=[ # base, knuckle, claw base, claw tip
 ('outer',[(72,-1,12,10.5),(87.5,-15,9.8,8.2),(95.5,-23.5,8.2,6.7),(106.3,-36,.6,0)]),
 ('mid',[(65,-8,12.5,11.5),(76,-28.5,10.2,8.6),(80.5,-38,8.5,7.0),(87.5,-54.5,.4,0)]),
 ('inner',[(53,-8,12,10.8),(58,-31.5,10,8.5),(60,-41.5,8.3,7.0),(63.7,-58.5,.3,0)])]
def foot(P):
    d=ell(P,(50,20,11.5),(17.6,18.5,13.5))                                # heel
    d=smin(d,cone(P,(54,11,31),(54,10,15),19,17.5),6)                     # ankle
    d=smin(d,ell(P,(60,-7,11.5),(25,24,14.5),rot(0,0,-28)),7)              # instep
    for n,j in TOES:
        f=chain(P,j[:3],2)
        f=smin(f,ell(P,A(j[1][:3])+[0,0,1.4],(7.6,8.8,7.6)),3)
        d=smin(d,f,4.2)
    d=smax(d,-1.5-z_(P),2.2)
    return smax(d,z_(P)-34,2)
JOBS=dict(torso=(torso_cut,(-98,-78,54),(98,92,342),1.0),
 arm=(arm,(34,-42,128),(150,52,282),.9), leg=(leg,(8,-52,18),(96,46,126),.9),
 hand=(hand,(84,-60,34),(152,32,164),.55), foot=(foot,(24,-64,-3),(116,46,38),.5))
if __name__=='__main__':
    only=[a for a in sys.argv[1:] if a in JOBS] or list(JOBS)
    global go
    def go(n):
        v,t=mesh(*JOBS[n]); np.savez(W+n+'_hi.npz',v=v,t=t); print(n,len(v),v.min(0).round(1),v.max(0).round(1),flush=True)
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as p: p.map(go,only,1)
