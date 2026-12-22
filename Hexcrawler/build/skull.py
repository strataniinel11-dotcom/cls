"""Skull sculpt as a distance field. x,z read off the front callout (20.45 px per unit), y,z off the side view (8 px per unit).
Units: sheet pixels, ground z=0, front = -y, +x = the creature's left."""
import numpy as np
from sdf import *
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, map_coordinates as mc
from PIL import Image, ImageDraw
fx=lambda u:(A(u,float)-619)/20.45
fz=lambda v:78.5+(1830-A(v,float))/20.45
sy=lambda u:A(u,float)/8-108
sz=lambda v:173-A(v,float)/8
def F(l): l=A(l,float); return np.stack([fx(l[:,0]),fz(l[:,1])],-1)
def Sd(l): l=A(l,float); return np.stack([sy(l[:,0]),sz(l[:,1])],-1)
def tab(r): r=A(sorted(r),float); f=PI(r[:,0],r[:,1]); return lambda z: f(np.clip(z,r[0,0],r[-1,0]))
HW=tab([(78.4,3),(79,6.2),(80,7.3),(83.6,10.6),(88.7,15.1),(91.5,18.1),(93,19.2),(98,20.4),(106,20.9),(112,22.0),(118,24.0),(122,25.2),(127.6,27.2),(131,28.0),(138,27.5),(144,25.2),(149,21.6),(153,17.5),(156,12.6),(157.6,8.4),(158.6,3.5)])
YF=tab([(78.4,-84.5),(79.2,-87.2),(81,-89.2),(84,-90.2),(88,-89.6),(91,-88.0),(94,-88.8),(98,-90.2),(103,-90.4),(110,-90.2),(118,-89.6),(121.5,-91.0),(124,-92.4),(128,-92.4),(132,-91.7),(140,-87.6),(146,-83.6),(152,-79.6),(155.5,-75),(157.5,-71.5),(158.6,-68)])
YB=tab([(78.4,-83.5),(79.2,-80.5),(81,-77.5),(84,-73),(88,-67),(91,-63),(94,-61.4),(104,-60),(112,-59),(117,-56),(122,-52.4),(130,-50.6),(139,-50.6),(148,-52),(153,-54),(156,-57),(157.5,-59.5),(158.6,-62)])
EYE=F([(212,960),(228,935),(252,912),(290,903),(370,910),(430,937),(480,968),(517,992),(512,1030),(480,1058),(440,1077),(370,1090),(300,1082),(250,1050),(224,1005)])
CHEEK=Sd([(222,552),(232,533),(250,523),(276,517),(281,556),(279,590),(269,620),(253,641),(236,652),(222,650),(217,610),(218,575)])
CHEEK2=Sd([(313,515),(350,498),(346,525),(334,545),(320,540)])
TEMP=Sd([(420,200),(380,206),(340,215),(290,238),(262,264),(244,300),(238,332),(246,355),(266,378),(270,405),(288,428),(328,443),(375,441),(430,432),(520,425),(520,190)])
LIP=F([(412,1537),(450,1512),(500,1492),(560,1485),(600,1494),(620,1499),(640,1494),(680,1485),(740,1494),(790,1518),(828,1537)])
CRACK=[F(l) for l in ([(222,375),(233,430),(232,488),(262,512),(294,533),(300,590),(326,652)],[(915,585),(902,645),(880,690),(898,768),(872,820),(855,860),(858,925)],[(342,1098),(322,1140),(290,1190),(268,1232),(262,1278)],[(884,1100),(905,1140),(918,1188),(945,1210),(960,1238),(980,1292)])]
FROWN=[F(l) for l in ([(484,775),(520,808),(562,836),(590,880),(596,930),(575,975),(540,992)],[(752,775),(716,808),(676,836),(648,880),(642,930),(663,975),(698,992)])]
FOLD=[F(l) for l in ([(372,1565),(395,1610),(430,1642),(466,1655)],[(866,1565),(845,1610),(812,1642),(776,1655)])]
NOSEL=[F(l) for l in ([(528,1212),(500,1240),(490,1280),(506,1306),(540,1316),(572,1338),(620,1364),(668,1338),(700,1316),(734,1306),(748,1280),(738,1240),(710,1212)],)]
class M2:
    """signed distance raster of a 2D polygon"""
    def __init__(s,poly,pad=12,k=12):
        s.o=poly.min(0)-pad; n=np.ceil((poly.max(0)+pad-s.o)*k).astype(int); im=Image.new('L',(n[0],n[1])); ImageDraw.Draw(im).polygon([tuple(q) for q in (poly-s.o)*k],fill=1); a=A(im)>0; s.d=gf((edt(~a)-edt(a))/k,4); s.k=k
    def __call__(s,u,v): 
        U=(u-s.o[0])*s.k; V=(v-s.o[1])*s.k; return mc(s.d,[V,U],order=1,mode='nearest')
class L2:
    def __init__(s,l,pad=8,k=12):
        s.o=l.min(0)-pad; n=np.ceil((l.max(0)+pad-s.o)*k).astype(int); im=Image.new('L',(n[0],n[1])); ImageDraw.Draw(im).line([tuple(q) for q in (l-s.o)*k],fill=1,width=1); s.d=edt(A(im)==0)/k; s.k=k
    def __call__(s,u,v): return mc(s.d,[(v-s.o[1])*s.k,(u-s.o[0])*s.k],order=1,mode='constant',cval=9)
D=dict(eye=M2(EYE),cheek=M2(CHEEK),cheek2=M2(CHEEK2),temp=M2(TEMP),lip=L2(LIP),frown=[L2(l) for l in FROWN],fold=[L2(l) for l in FOLD],crack=[L2(l) for l in CRACK],nose=L2(NOSEL[0]))
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def base(x,y,z):
    zc=np.clip(z,78.4,158.6); w,f,b=HW(zc),YF(zc),YB(zc); mid=f+(b-f)*(.5+.05*S(110,130,zc)); hf=np.where(y<mid,mid-f,b-mid); hf=np.maximum(hf,.8); w=np.maximum(w,.8)
    p=np.where(y<mid,2.25+.35*S(100,84,zc),2.7); r=((np.abs(x)/w)**p+(np.abs(y-mid)/hf)**p+1e-9)**(1/p); hs=np.maximum((b-f)/2,.8); m=np.minimum(w,hs); d=(r-1)*(.72*m+.28*np.maximum(w,hs))
    return smax(smax(d,z-158.6,1.2),78.5-z,2.0)
ORB=lambda y,z:np.hypot(y+86.3,(z-119.6)*1.06)-4.7                     # the orbit as the side view shows it
def skull(P):
    x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x); Q=np.stack([ax,y,z],-1); d=base(x,y,z)
    # hollow of the cheek and flat side planes of the jaw
    d=smax(d,-ell(Q,(21.6,-91.6,98),(9.6,13.6,12)),3.5)
    # temple plane: sunk inside the ridge line, ridge raised in front of it
    t=D['temp'](y,z); side=S(10,20,ax)*S(155,146,z); d=d+side*(1.25*S(1.5,-1.5,t)-.55*np.exp(-np.clip(t,0,None)/3.4)*S(-1.5,1.5,t))
    # cheekbone and arch
    c=ell(Q,(15.6,-81.0,109.6),(7.6,7.2,4.7),rot(0,10,26)); c=smin(c,cone(Q,(17.8,-78.5,110.0),(22.6,-68,113.8),4.1,3.9),3); c=smin(c,cone(Q,(22.6,-68,113.8),(20.6,-59.5,117.2),3.9,2.9),2.5); c=smax(c,ax-26.4+.42*np.abs(z-115.2),1.2); d=smin(d,c,2.4)
    d=smax(d,-smax(ell(Q,(25.5,-64,107.5),(5.0,8,3.4)),-(ax-20.2),1),1.6)            # undercut below the arch
    # brow
    b=chain(Q,[(3.6,-92.6,120.8,2.5),(7.5,-92.0,122.8,2.8),(13.2,-89.0,125.6,2.9),(18.6,-83.0,125.6,2.6),(22.0,-76.5,122.0,2.1)],1.5); d=smin(d,b,2.0)
    d=smax(d,-cone(Q,(0,-96.4,121.5),(0,-94.6,126),1.2,.7),1.8)                       # frown notch
    # lower orbit rim
    d=smin(d,chain(Q,[(6.0,-88.6,113.6,1.5),(12.5,-87.0,111.6,2.0),(18.5,-81.5,113.4,2.0)],1.5),2.6)
    # nose
    n=chain(P,[(0,-90.6,120,1.7),(0,-93.4,112.5,2.0),(0,-95.2,105.6,2.35)],1); n=smin(n,cone(Q,(1.9,-88.5,118),(3.2,-89.5,106),2.0,3.0),2.2); n=smin(n,ell(P,(0,-94.7,104.7),(2.9,2.9,2.3)),1.3); n=smin(n,ell(Q,(3.9,-90.4,105.6),(2.6,4.0,2.5)),1.6); n=smax(n,102.2-z+.16*(y+97),.8)
    d=smin(d,n,1.6)
    d=smax(d,-ell(Q,(2.5,-92.2,102.1),(1.15,2.0,.9)),.6)                             # nostrils
    # mouth
    d=smin(d,ell(Q,(3.0,-87.7,96.0),(6.6,3.0,1.35),rot(0,13,-14)),1.4); d=smin(d,ell(P,(0,-86.9,92.6),(7.4,3.4,2.0)),1.6)
    fr=S(-72,-80,y); lp=D['lip'](x,z); d=d+fr*.52*np.exp(-(lp/.6)**2)
    d=d+fr*.6*np.exp(-((z-90.2)/1.0)**2)*S(8.5,5,ax)                                    # crease under the lower lip
    d=smin(d,ell(P,(0,-86.2,84.2),(8.2,5.2,4.6)),2.0)                                  # chin block
    for f in D['fold']: d=d+fr*.12*np.exp(-(f(x,z)/.6)**2)
    for f in D['frown']: d=d+fr*.28*np.exp(-(f(x,z)/.6)**2)
    for f in D['crack']: d=d+fr*.25*np.exp(-(f(x,z)/.35)**2)
    # sockets
    eye=smax(D['eye'](np.where(x>0,-x,x),z),y+75,1); eye=smin(eye,smax(ORB(y,z),13.5-ax,1),1.2); d=smax(d,-eye,.7)
    ch=smax(D['cheek'](y,z),11.0-ax,1); d=smax(d,-ch,.7); c2=smax(D['cheek2'](y,z),16.5-ax,.6); d=smax(d,-c2,.5)
    return d
# --- horn blade: heights with half width, front edge, back edge
SP=A([(168.2,0,-76.0,-76.0),(166.0,1.0,-78.9,-76.2),(163,2.1,-82.6,-76.9),(159,3.3,-87.0,-77.9),(155.5,4.9,-89.9,-78.6),(152.5,6.2,-91.9,-78.4),(149,6.8,-93.4,-79.6),(146,6.5,-94.0,-81.8),(142,5.6,-94.2,-84.8),(138,4.1,-93.9,-87.6),(134,2.2,-92.9,-89.8),(131.4,.9,-92.1,-90.6),(130,0,-91.6,-91.4)])
