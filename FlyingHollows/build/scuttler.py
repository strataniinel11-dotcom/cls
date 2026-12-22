"""Sky Scuttler: wasp with a bone face. F(cx,cy) turns a pixel of the 5x crop into (x,z)."""
from kit import *
NAME='SkyScuttler'; X0,Z0,K=657.,1110.,5.; CROP=(385,170,5); REFSIZE=(290,235)
F=lambda cx,cy:(abs(cx-X0)/K,(Z0-cy)/K)
def P3(cx,cy,y,*r): x,z=F(cx,cy); return (x,y,z,*r)
q=lambda *p:[F(*a) for a in p]
# ---- thorax: collar, saddle and side plates as stepped shells
WX=tab([(78,4),(81,9),(86,11.6),(92,13.4),(98,16.0),(104,19.5),(110,21.6),(117,23),(124,24.2),(131,25.6),(138,26),(144,24),(150,19),(156,12),(160,4)])
YF=tab([(78,-1),(81,-5),(86,-7),(92,-9),(98,-13),(104,-16.5),(110,-18.5),(117,-19.5),(124,-19.5),(131,-18),(138,-15),(144,-12),(150,-9),(156,-5),(160,-1)])
YB=tab([(78,4),(81,9),(86,11),(92,13),(98,16.5),(104,20),(110,22),(117,23.5),(124,24),(131,23),(138,21),(144,18),(150,13),(156,8),(160,3)])
HR=8.7; HZ=109.8; HS=.20
def bore(P): return np.hypot(P[...,0],(P[...,2]-HZ-HS*(P[...,1]+18)))-(HR-.02*(P[...,1]+18))
def thorax(P):
    x,y,z=P[...,0],P[...,1],P[...,2]; d=lathe(P,WX,YF,YB,78.5,159,2.3,3)
    # saddle plate over the back, overlapping the flanks with a scalloped lower edge
    e=6+3.2*np.cos((z-104)*.21)+.35*np.abs(x)-.0*z; sad=smax(d-1.5,-(y-e+4),1.0); sad=smax(sad,102-z,1); d=smin(d,sad,.5)
    d=smin(d,ell(P,(0,16,125),(15,10,19)),4)                                              # humped back
    d=smin(d,ell(P,(17.5,9.5,139),(7.5,8.5,7.5),rot(0,-20,0)),2.0)                               # wing hinge boss
    d=smin(d,ell(P,(18.5,11,127),(6.5,7,6)),2.0)
    # collar ring behind the head
    d=smin(d,smax(ell(P,(0,0,147.5),(20.6,9.5,18.2)),-ell(P,(0,-14,149),(18.5,14,17)),1.0),1.2)
    for zz,ww,k in((92.5,1.0,1.0),(86.2,1.0,1.0)): d=d+1.0*np.exp(-((z-zz-.012*x*x)/.8)**2)                         # waist rings
    rr=np.hypot(x,z-HZ-HS*(y+18)); d=d-1.3*np.exp(-((rr-HR-2.6)/1.8)**2)*(np.abs(y)>8)
    for x0,y0,z0,s in((23.0,-5,124.2,4.0),(19.2,-9,110,3.5),(13.6,-7,94.8,3.8)): d=smin(d,ell(P,(x0,y0,z0),(s,s,s)),1.0)      # hip sockets
    return smax(d,-bore(P),1.1)
AW=tab([(20,0.6),(24,1.6),(28,4.2),(32,7.6),(38,12.2),(45,16.4),(52,19.4),(60,21.2),(66,21.3),(72,20.3),(77,18.4),(81,15.8),(84,14.2),(87,11.6),(89.5,7)])
def ay(z): return 6+.0042*np.clip(84-z,0,80)**2*1.0                                             # the abdomen hangs and hooks backwards
BANDS=(73.4,60.4,48.6,39.2)
def abdomen(P):
    x,y,z=P[...,0],P[...,1],P[...,2]; zc=np.clip(z,20,89.5); w=AW(zc); yy=y-ay(zc); r=np.sqrt(x*x+(yy*1.04)**2+1e-6); d=(r-w)*.86
    zz=z-.0105*x*x+.05*yy                                                                      # bands dip around the front
    for b in BANDS: t=zz-b; d=d+np.where(t<0,.55*np.exp(t/3.0),0)*SM(0,.5,-t)                         # each plate tucks under the one above
    return smax(d,z-89,2)
def sting(): return sweep([(0,float(ay(31))-.2,31.5,3.9),(0,float(ay(27)),27,2.7),(0,float(ay(22))+.4,22,1.4),(0,float(ay(17.5))+1.4,17.6,0)],'sting',10,12)
# ---- bone face
EYE=((14.9,-29.0,151.8),(5.7,7.0,9.9))
ER=rot(6,-17,34)
def head(P):
    x,y,z=P[...,0],P[...,1],P[...,2]
    d=ell(P,(0,-18,152.5),(21.0,17.5,19.9)); d=smin(d,ell(P,(0,-27,147),(13.5,10.5,17)),6)
    d=smin(d,chain(P,[(0,-34.5,146,8.2),(0,-37.5,138.5,8.4)],3),5)                                 # muzzle
    for s in((4.6,-41.3,135.4),): d=smin(d,ell(P,s,(4.6,4.2,5.2),rot(-14,10,0)),1.4)                   # two swollen lip plates with a seam
    d=smax(d,-(np.hypot(x*1.,(y+45.2)*.9)-.45)*(z<141.5)-9*(z>=141.5),.6)
    d=smin(d,chain(P,[(10,-31.5,138,3.6),(14.5,-27,139,3.8),(18.2,-20,142,3.4)],3),3)                         # cheek bar under the eye
    d=smin(d,chain(P,[(5,-33,161,1.0),(10.5,-29.6,162.4,1.6),(17,-21,162.6,.8)],1),6)                         # brow
    e=ell(P,EYE[0],EYE[1],ER); d=d-.95*np.exp(-((e-.9)/.9)**2); d=smax(d,-(e+.2),.7)
    d=smin(d,ell(P,(8.2,-32.4,162),(2.5,2.5,2.5)),1.6)                                                 # antenna socket
    d=smax(d,-ell(P,(0,-41,126),(7.4,9,5.2)),1.0); d=smax(d,y+3,1.5); d=smax(d,-ell(P,(0,-44.5,130.0),(1.5,4,3.0)),.5); return d
def eye(P): return ell(P,A(EYE[0])+[-.2,.6,0],A(EYE[1])*[1.05,1.02,1.0],ER)
def mand(P):
    """bone pincers: thick hooked blades with a stepped inner edge"""
    d=chain(P,[(10.4,-36.5,139.4,2.7),(13.2,-39,136,3.6),(14.2,-41.2,131.8,3.5),(13.0,-43.2,127.6,2.5),(10.0,-44.8,124.0,1.35),(6.2,-45.6,121.6,.05)],.4,4); c=chain(P,[(12.6,-39,138,.6),(17.0,-41.5,133.4,.5),(15.6,-44.0,127.4,.4),(10.4,-45.6,123.2,.2)],.4,4); d=smin(d,c,3.4)      # blade with a keel along its outer side
    for a,b,r in(((11.4,-42.3,132.6),(7.9,-43.6,130.6),1.7),((11.4,-43.6,129.0),(8.1,-44.6,127.0),1.4)): d=smin(d,cone(P,a,b,r,.05),.7)                 # barbs on the inner edge
    return d
def fangs(): return [sweep([(x,-42.4+abs(x)*.10,132.8,1.9),(x,-43.0+abs(x)*.1,130.9,1.5),(x*1.02,-43.0,129.0-h,0)],'tooth',8,7,tag=i) for i,(x,h) in enumerate(((2.3,.9),(6.0,-.3)))]
# ---- jointed limbs: every segment is its own hard tube that flares at the joint
def seg(a,b,r0,r1,kind='limb',mid=None,bulge=.10,tag=0,nu=12,off=(0,0,0),flare=.22):
    a,b=A(a,float),A(b,float); t=A([0,.03,.09,.17,.32,.5,.68,.82,.91,.97,1.]); r=(r0+(r1-r0)*t)*(1+bulge*np.sin(np.pi*t))*(1+flare*np.exp(-((t-.93)/.07)**2)+.10*np.exp(-((t-.07)/.06)**2)); r*=1.13 if nu==12 else 1; r[0]=.01; r[-1]=.01; r=np.insert(r,1,r0*.72); r=np.insert(r,-1,r1*.86); t=np.insert(t,1,.004); t=np.insert(t,-1,.996)
    p=a+(b-a)*t[:,None]+A(off)*np.sin(np.pi*t)[:,None]; return sweep(np.c_[p,r],kind,nu,sm=False,tag=tag)
def ball(c,r,tag=0): c=A(c,float); t=np.linspace(0,np.pi,8); return sweep(np.c_[np.stack([c-[0,0,r*np.cos(a)] for a in t]),np.maximum(r*np.sin(t),.01)],'joint',10,sm=False,tag=tag)
def spur(p,d,L,r,kind='spur',tag=0): p,d=A(p,float),nrm(A(d,float)); return sweep([(*(p-d*r*.8),r),(*(p+d*L*.5+A([0,0,.06*L])),r*.62),(*(p+d*L),0)],kind,7,6,tag=tag)
def hook(pts,tag=0): 
    p=smooth(pts,12); s=np.linspace(0,1,12); p[:,3]=pts[0][3]*np.clip(1-s**1.7,0,1)*(1+.15*np.exp(-((s-.1)/.09)**2)); p[-1,3]=0; return sweep(p,'claw',9,sm=False,tag=tag)
def limbs():
    o=[]
    # front pair
    a=P3(541,490,-8); b=P3(430,574,-24); c=P3(384,706,-31); o+=[ball(P3(540,489,-7.5),4.7),seg(a,b,3.0,2.9),spur(P3(428,574,-24),(.35,-.2,1),5.2,2.2),seg(P3(424,572,-24),c,3.1,4.5,bulge=.16)]
    o+=[spur(P3(392,626,-27.5),(1,-.1,.35),2.8,1.0),spur(P3(386,650,-28.5),(1,-.2,.2),2.4,.9),spur(P3(379,694,-31),(1,0,-.1),2.4,1.1),seg(P3(383,708,-31),P3(374,748,-33),3.3,3.2,flare=.1),ball(P3(372,752,-33),3.3)]
    o+=[hook([P3(368,752,-33,2.9),P3(350,775,-35,2.6),P3(345,803,-37,2.1),P3(358,825,-38,1.3),P3(391,840,-38,0)]),hook([P3(388,742,-34,2.2),P3(406,752,-35.5,1.7),P3(417,773,-36.5,1.1),P3(414,797,-37,0)])]
    # middle pair
    a=P3(560,562,-11); b=P3(486,626,-28); c=P3(506,754,-33); o+=[ball(P3(561,561,-11),4.2),seg(a,b,2.7,2.6),ball(b,2.7),spur(P3(480,630,-28),(1,0,.5),2.6,1.3),seg(P3(484,630,-28),c,2.9,3.7,bulge=.14)]
    o+=[spur(P3(489,692,-31),(1,0,-.2),2.0,.9),spur(P3(494,720,-32),(1,0,-.25),2.0,.9),seg(P3(507,752,-33),P3(513,778,-34.5),2.8,2.5,flare=.12),hook([P3(515,776,-34.5,2.3),P3(521,797,-36,1.9),P3(533,817,-37,1.2),P3(549,832,-37.5,0)]),hook([P3(508,776,-34,1.6),P3(505,792,-35.5,1.1),P3(510,810,-36.3,0)])]
    # hind pair
    a=P3(590,641,-9); b=P3(490,783,-17); c=P3(520,958,-21); o+=[ball(P3(589,642,-9.5),4.7),seg(a,b,3.4,3.3),ball(b,3.5),spur(P3(474,795,-17.5),(1,0,-.2),2.4,1.4),seg(P3(484,800,-17.5),c,3.5,4.6,bulge=.12)]
    o+=[spur((A(b)*(1-t)+A(c)*t)+A([-3.2-t*.9,0,0]),(-1,-.2,-.6),L,1.1) for t,L in((.55,2.2),(.72,2.3),(.88,2.6))]
    o.append(ball(P3(519.5,962,-21.4),2.7))
    for y0,y1,r in((960,998,2.6),(996,1024,2.4),(1022,1050,2.5)): o.append(seg(P3(520,y0,-21.5+(y0-960)*-.018),P3(516,y1,-21.5+(y1-960)*-.018),r*.72,r,flare=.35,bulge=.05,nu=10))
    o+=[hook([P3(511,1044,-23,2.0),P3(500,1062,-24.5,1.7),P3(496,1082,-26,1.1),P3(502,1103,-26.6,0)]),hook([P3(520,1044,-23,2.0),P3(530,1062,-24.5,1.7),P3(533,1082,-26,1.1),P3(538,1105,-26.4,0)])]
    return o
def antenna():
    p=[P3(613,303,-33.5,1.7),P3(596,254,-38,1.55),P3(575,211,-40,1.5)]; o=[seg(p[0][:3],p[2][:3],1.55,1.7,kind='limb',off=(-.3,-1.2,0),flare=.28,nu=10)]
    c=smooth([P3(575,211,-40,1),P3(545,187,-41,1),P3(515,171,-41.5,1),P3(484,160,-41,1)],7)
    for i in range(6): o.append(seg(c[i,:3],c[i+1,:3],1.25,1.5 if i<5 else .9,kind='limb',flare=.12,bulge=.03,nu=9))
    o.append(ball(c[6,:3],1.05)); return o
# ---- glass wings: x,z outlines and vein lines
FW=curve(q((548,396),(500,340),(430,262),(372,212),(300,150),(230,102),(168,74),(110,62),(66,64),(42,84),(42,122),(64,166),(100,214),(150,262),(210,308),(280,344),(360,374),(440,394),(520,408)),1.2)
HW=curve(q((532,422),(460,424),(380,426),(290,428),(210,438),(150,458),(112,482),(101,504),(116,526),(160,546),(220,560),(290,564),(350,555),(410,532),(462,498),(505,462),(532,440)),1.2)
VF=[((548,380),(470,302),(380,222),(300,153),(230,107),(176,83)),((540,392),(450,318),(372,268),(330,212),(290,180),(208,152),(90,78)),((372,268),(355,232),(318,190)),((208,152),(174,162),(172,205),(105,206)),((214,154),(150,140),(72,138)),((172,205),(205,212),(272,242)),((278,202),(286,226),(272,244),(280,286),(195,292)),((286,226),(330,262),(392,330),(530,402)),((280,286),(300,300),(330,316),(380,376)),((280,286),(240,284),(200,290)),((300,300),(320,330),(300,352)),((540,398),(440,362),(332,316)),((290,180),(278,202),(286,226))]
VH=[((532,430),(440,432),(340,436),(250,440),(160,460)),((528,436),(430,444),(370,464),(300,466),(276,456),(170,460)),((300,466),(282,486),(230,486),(130,510)),((282,486),(300,498),(285,548)),((370,464),(330,500),(318,512),(345,552)),((520,440),(430,470),(370,520),(362,548)),((230,486),(200,506),(170,540)),((276,456),(270,470),(282,486)),((524,444),(470,470),(410,530)),((250,490),(238,520),(215,556))]
def wy(x,z,hind): t=np.clip((np.asarray(x)-20)/100,0,1); return (12 if hind else 9)+ (10 if hind else 8)*t**1.4+(1.5*np.sin((np.asarray(z)-.5*np.asarray(x))*.16)*SM(0,.3,t))
def wings():
    o=[]
    for i,(ol,vs,h) in enumerate(((FW,VF,False),(HW,VH,True))):
        Y=lambda x,z,h=h:wy(x,z,h); o.append(membrane(ol,Y,'glass',.28,(),1.6,4.2,tag=i))
        for j,v in enumerate(vs[:1]):
            c=curve(q(*v),3.0) if len(v)>2 else A(q(*v)); r=(1.5 if not h else 1.2) if j==0 else .8
            n=max(5,min(len(c),14)); c=smooth(np.c_[c[:,0],np.zeros(len(c)),c[:,1]],n); s=np.linspace(0,1,n); o.append(sweep(np.c_[c[:,0],Y(c[:,0],c[:,2]),c[:,2],r*(1-.62*s)*np.clip((1.03-s)/.45,.12,1)],'vein',6,sm=False,tag=i,flat=.9))
        # rolled margin
        m=ol if len(ol) else ol; c=m[::2]; o.append(sweep(np.c_[c[:,0],Y(c[:,0],c[:,1]),c[:,1],np.full(len(c),.55)],'vein',5,sm=False,tag=i))
        o.append(seg(P3(560,400 if not h else 428,8 if not h else 11),P3(505,356 if not h else 425,10 if not h else 12.5),2.7 if not h else 2.3,1.6,kind='vein',nu=10))
    return o
def build():
    t=sculpt('scut_thorax',thorax,(-1,-26,72),(34,34,164),.5,7200,kind='chitin',dens=lambda v:.6*(np.hypot(v[:,0],v[:,2]-111)<14)); a=sculpt('scut_abdomen',abdomen,(-1,-20,17),(26,44,92),.5,4200,kind='chitin')
    h=sculpt('scut_head',head,(-1,-52,122),(26,4,176),.32,5600,kind='bone',dens=lambda v:.55*SM(-30,-36,v[:,1])); m=sculpt('scut_mand',mand,(4,-52,118),(21,-30,145),.25,1100,sym=False,kind='bone'); e=sculpt('scut_eye',eye,(4,-42,138),(26,-15,166),.4,700,sym=False,kind='eye')
    m['jaw']=1
    return dict(Body=dict(parts=[t],mirror=True,res=1024),Abdomen=dict(parts=[a],mirror=True,res=1024,solo=[sting()]),Skull=dict(parts=[h,e]+fangs(),mirror=True,unique=True,res=1024),Mandibles=dict(parts=[m],mirror=True,res=512),Limbs=dict(parts=limbs()+antenna(),mirror=True,res=1024),Wing=dict(parts=wings(),pair=True,res=1024))
