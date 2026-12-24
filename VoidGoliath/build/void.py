"""VOID GOLIATH, measured from the sheet. Sheet pixels, ground z=0, front=-y, +x = the creature's left. 17 px = 1 stud (the player on the sheet is 85 px = 5 studs)."""
from lib import *
NAME='VoidGoliath'
def tab(*l): z=A([a[0] for a in l],float); o=np.argsort(z); v=A([a[1:] for a in l],float)[o]; f=[PI(z[o],v[:,i]) for i in range(v.shape[1])]; lo,hi=z.min(),z.max(); return lambda q:[g(np.clip(q,lo,hi)) for g in f]
def steep(f,e=.6):
    """correct a radial distance where the form flares or closes over"""
    def g(P): u=P.copy(); u[:,2]+=e; w=P.copy(); w[:,2]-=e; s=(f(u)-f(w))/(2*e); return f(P)/np.sqrt(1+np.minimum(s*s,9))
    return g
# ---------------------------------------------------------------- cloak
#            z    half width, front, back (edges read off the front and side view)
CP=tab((370,16,16,18),(366,24,24,24),(361,37,29,29),(354,50,35,33.5),(347,56,38.5,35.5),(340,59.2,41,37.5),(333,61,42.5,39.5),(319,63,45,43),(298,65.5,47,47),(277,68.6,48.6,49.5),(256,71.5,50,51.5),(235,74.6,50.6,54),(214,77.6,51.5,58),(193,81.6,53,63),(172,86.6,55,69),(151,91.6,58,77),(130,97.6,61,85),(109,105.5,64,95),(88,113.7,68.4,107),(67,123.4,73.4,121),(53,129.6,76.5,131.5),(39,134.5,80,141),(20,139,83,151))
YC=lambda z:20*SM(260,40,z)
T1,T2=np.radians(39.),np.radians(137.)                       # where the front and the back panel end
def polar(P):
    """angle round the cloak (0 front, 90 side, 180 back) measured on its own cross section, and the section size"""
    x,y,z=P.T; a,f,b=CP(z); c=YC(z); q=y-c; d=np.where(q<0,f+c,b-c); return np.arctan2(np.abs(x)/a,-q/d),a,d,q
RISE=PI(np.radians([0,12,28,38,43,51,60,70,82,92,104,120,134,140,156,180]),[24.5,26.5,36.5,40.5,36,28.5,28,32.5,38,40,36,28,38,40,27.5,24])   # height of the hem, waving up and down
G2=lambda d,w:np.exp(-np.clip(np.abs(d)/w,0,6)**2)
SWAG=[(38,268),(31,238),(17,217.5),(6,210),(0,208.5)]; RAY=[(35.5,258),(40,225),(45,190)]
_L={}
def line(p,l,k=4,pad=30):
    """distance to a rounded sketch line, from a table made once"""
    key=tuple(map(tuple,l))
    if key not in _L: c=curve(l); lo=c.min(0)-pad; n=np.ceil((c.max(0)+pad-lo)*k).astype(int)+1; g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])/k for i in(0,1)],indexing='ij'),-1); _L[key]=(lo,k,poly2(g.reshape(-1,2),c).reshape(n).astype(np.float32),c)
    lo,k,g,c=_L[key]; return mc(g,((p-lo)*k).T,order=1,mode='nearest')
def drape(P,t,inner=False):
    x,y,z=P.T; A_=SM(205,55,z)**1.25; r=60+.55*(200-np.clip(z,30,200)); o=0*z
    for tc,sg in((T1,1),(T2,-1)):
        u=(t-tc)*r*sg                                          # u<0 lies on the front or back panel, which laps over the side
        o+=A_*(4.6*G2(u+11,9)+2.2*G2(u-15,9)-(12.5*G2(u-1.5,8.5) if inner else 11.0*G2(u-1.5,3.6)))      # both panels roll in to a deep valley; the lining stays clear of it
    B=SM(235,70,z); k=np.minimum(t,np.pi-t); o+=B*(2.6*G2(np.degrees(k)-14,5.5)-2.0*G2(np.degrees(k)-24,5)-1.0*G2(np.degrees(k),6)); o+=B*(2.4*G2(np.degrees(t)-72,7)-2.6*G2(np.degrees(t)-88,6.5)+2.4*G2(np.degrees(t)-103,7)-1.6*G2(np.degrees(t)-59,5)-1.6*G2(np.degrees(t)-119,5))
    p=np.stack([np.abs(x),z],-1); w=np.abs(np.cos(t))**.6; s=line(p,SWAG); ins=SM(6,-2,np.where((np.abs(x)<36)&(z>206),0,20)+0*z); o+=w*(1.0*G2(s,5)-.6*G2(line(p,[(0,222),(10,226),(20,238)]),8)); o+=w*.7*G2(line(p,RAY),5.5)*SM(180,215,z)
    o+=1.4*w*G2(np.hypot(x,z-284)-36.5,2.2); o+=.6*np.sin(t)**6*G2(np.hypot((y-8)/18.5,(z-308.5)/35)*22-24,2.4)      # soft lips round the openings
    return o
def shell(P,inner=False):
    t,a,d,q=polar(P); bx=SM(235,275,P[:,2])*SM(365,345,P[:,2]); p=np.where(q<0,2.2+.25*bx,2.35+.75*bx); x=np.abs(P[:,0]); r=np.hypot(x,q); rho=((x/a)**p+(np.abs(q)/d)**p)**(1/p); return r*(1-1/np.maximum(rho,.05))*.94-drape(P,t,inner)
sh=steep(shell); si=steep(lambda P:shell(P,True))
outer=boxed(lambda P:smax(smax(sh(P),P[:,2]-368,4),RISE(polar(P)[0])-P[:,2],1.4),(0,-86,20),(144,152,370),8)
cave=lambda P:smax(si(P)+3.7,P[:,2]-214,16); cave.lo=A([-1e3]*3); cave.hi=A([1e3]*3)
def bore(P):
    x,y,z=P.T; r=26+8.2*SM(10,36,np.abs(y-3)); return (np.hypot(x,z-284)-r)*.95
bore.lo=A([-1e3]*3); bore.hi=A([1e3]*3)
def arm(P):
    x=np.abs(P[:,0]); k=.80+.20*SM(38,62,x); e=np.hypot((P[:,1]-8)/18.2,(P[:,2]-308.5)/34.6)/k; return smax((e-1)*18,38-x,7)
arm.lo=A([-1e3]*3); arm.hi=A([1e3]*3)
cl=[Part('cloak',outer,'cloth',k=0),Part('cave',cave,'dark',k=.8,op='-'),Part('bore',bore,'dark',k=1.6,op='-'),Part('side',arm,'dark',k=1.6,op='-')]
# ---------------------------------------------------------------- hood and collar
HP=tab((438.6,2,-16,-9),(437.8,6.5,-22.5,-4),(436.2,10.8,-29,.2),(434,14,-34.5,4),(431,17,-38,8),(427.5,20,-39,12.2),(424,22.4,-38,15.4),(417,24.8,-35,17),(410,26,-32,18),(403,27,-29,19.5),(396,28,-27,20.6),(389,29.4,-26.5,22.4),(382,31.4,-27.5,25.6),(375,33.6,-29,28.6),(368,35.4,-32,30.5),(361,35,-35,31.5),(352,33,-37,31),(343,29,-36,29))
def fold(p,l,w):
    """soft crease that dies out towards both ends"""
    c=curve(l); e=np.minimum(np.linalg.norm(p-c[0],axis=1),np.linalg.norm(p-c[-1],axis=1)) if abs(c[0][0])>1 else np.linalg.norm(p-c[-1],axis=1); return G2(line(p,l),w)*SM(0,24,e)
def hoodr(P,off=0.):
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; w,f,b=HP(z); c=(f+b)/2+2; d=np.where(y<c,c-f,b-c); q=y-c; p=np.where(q<0,2.5+1.3*SM(394,376,z),2.3); rho=((x/w)**p+(np.abs(q)/d)**p)**(1/p); o=0*z
    # hanging folds: from the cheek of the hood back and down, and a slack V over the nape
    m=SM(-22,-8,y); pp=np.stack([y,z],-1); o+=m*(1.5*fold(pp,[(-20,366),(-10,377),(2,388),(9,403)],2.6)-1.2*fold(pp,[(-17,372),(-7,384),(2,397)],2.4)-1.3*fold(pp,[(-12,364),(0,372),(12,380),(20,392)],2.6))
    n=SM(8,18,y); px=np.stack([x,z],-1); o+=n*(1.8*fold(px,[(0,371),(9,374),(19,383),(24,394)],2.6)-1.5*fold(px,[(0,376),(9,380),(18,391)],2.5)+1.2*fold(px,[(0,381.5),(7,386),(13,396)],2.4)-1.4*fold(px,[(0,366.5),(12,369),(24,376)],2.4))
    return np.hypot(x,q)*(1-1/np.maximum(rho,.05))*.96-o-off
hs=steep(hoodr); hood=boxed(lambda P:smax(smax(hs(P),P[:,2]-438.2,1.5),346-P[:,2],4),(0,-41,344),(38,33,440),8)
Q_=lambda u,v:((441-u)*.190,404.3-(v-211)*.190)                                    # the head close up on the sheet
def QZ(*l): return [Q_(*q) for q in l]
OP=M2(QZ((441,69),(420,79),(395,95.5),(368,122),(352,152),(344,200),(336,262),(327,320),(324,362),(338,392),(372,428),(410,462),(441,486),(480,455),(480,69)),blur=2.2)
def mouth(P): x=np.abs(P[:,0]); return smax(smax(OP(x,P[:,2]),P[:,1]+6,3),hoodr(P)+2.8 if False else -(P[:,1]+75),1)
mouth.lo=A([-1e3]*3); mouth.hi=A([1e3]*3)
def edge(u,v,r):                                                                    # the rolled seam follows the cut edge over the hood
    x,z=Q_(u,v); ys=np.linspace(-46,-6,400); d=hood(np.c_[np.full(400,x),ys,np.full(400,z)]); i=np.argmax(d<0); return (x,ys[i]+.6,z,r)
RIMP=[edge(u,v,r) for u,v,r in((441,69.5,1.5),(419,77,1.5),(393,92,1.55),(366,119,1.6),(349.5,152,1.7),(341,205,1.8),(333,262,1.9),(324,320,2.1))]+[(22.6,-28.5,376,2.4),(20.5,-32,369.5,2.7),(14.5,-36,361.5,2.9),(7,-38.6,355,2.8),(0,-39.6,350.6,2.6)]
ho=[Part('hood',hood,'cloth',k=0),
 Part('hollow',mouth,'dark',k=.9,op='-'),
 Part('seam',tube(RIMP),'cloth',k=1.4),
 Part('lapel',tube([(26,-1,394,.4),(29.2,-9,385,1.2),(30.6,-16.5,375.5,2.5),(27.5,-25,365,4.2),(19.5,-31.5,356.5,4.3),(9,-35.2,349.8,3.9),(0,-36,347,3.6),(-9,-35.2,349.8,3.9)]),'cloth',k=2.2),
 Part('collar',tube([(-12,-30.2,344.6,6.7),(0,-31.8,342.8,6.7),(12,-30.2,344.6,6.7),(23,-23.5,350.6,6.8),(30.2,-9,357.4,6.4),(31.5,5,360.4,6.0),(27.5,18,359.8,6.2),(16,26.5,356.8,6.6),(0,29.2,354.8,6.8),(-16,26.5,356.8,6.6)]),'cloth',k=.9),
 Part('collar2',tube([(-14,-31.5,351.8,2.4),(0,-33.8,348.8,2.4),(14,-31.5,351.8,2.4),(26,-21.5,359,2.5),(32,-6,364.6,2.3),(32.4,6,366.4,2.2),(27.5,20,364.6,2.4),(15,29,361.4,2.5),(0,31.5,359.8,2.5),(-15,29,361.4,2.5)]),'cloth',k=1.0)]
SP=[('spikeF',(19.6,-35.8,347.3),(35.2,-48.5,331.3)),('spikeS',(32,-14,357.4),(64.8,-19.5,368.6)),('spikeB',(30,14.5,362),(55.6,30.5,379.2)),('spikeC',(24.5,24.5,360.4),(46,47,364)),('spikeN',(13.6,31.4,357.4),(27.4,50.5,342.4))]
def spike(a,b):
    a,b=A(a,float),A(b,float); t=nrm(b-a); s=A([0,.10,.45,.75,1.])[:,None]; c=a-t*5+(b-a+t*5)*s; return tube(np.c_[c,[2.5,3.05,2.25,1.2,.12]])
sp=[Part(n,spike(a,b),'horn',k=0) for n,a,b in SP]
# ---------------------------------------------------------------- skull
YF=PI([355,364,370,376,383,388,392,398,402,405,409,416,426,434],[-41.5,-43,-42.4,-43.2,-43.8,-43.2,-42.4,-42.6,-43.2,-45.0,-44.6,-43,-38.5,-31])
def fr(x,z,o=0.): z=np.clip(A(z,float),355,434); K=.0235+.012*SM(394,386,z); return YF(z)+K*np.minimum(np.abs(x),21)**2.2+o
fp=lambda x,z,o=0.:float(fr(A(x),A(z)))+o
SIL=M2(QZ((443,50),(400,62),(366,98),(349,146),(343,190),(336,222),(334,240),(339,259),(353,269),(370,277),(373,300),(387,312),(402,325),(420,334),(441,337),(500,337),(500,50)),blur=2.5)
EYE=M2(clo(QZ((362,214),(368,201),(384,193.5),(403,195),(416.5,206),(417,217),(406,226),(386,229),(369,225))),k=16); RIM=M2(clo(QZ((354,214),(361,194),(384,184),(410,186),(425,205),(424,224),(408,236),(384,239),(361,231))),k=14)
def arc(l): return tube([(Q_(u,v)[0],fp(*Q_(u,v),o),Q_(u,v)[1],r) for u,v,r,o in l])
AR=[arc([(352,206,1.3,.9),(362,188,1.6,.9),(388,178,1.7,.9),(414,183,1.5,.7),(428,192,1.1,.4)]),arc([(341,238,2.0,.9),(352,250,2.6,.8),(372,252,2.2,.8),(392,246,1.8,.9),(412,240,1.6,.9)]),arc([(398,300,1.5,1.0),(420,312,1.6,1.0),(440,316,1.7,1.0)])]
CUTS=[arc([(380,266,1.9,-1.35),(394,274,1.9,-1.45),(404,284,1.5,-1.2)])]
def skul(Q):
    x,y,z=Q.T; f=fr(x,z); d=smax(SIL(x,z),(f-y)*.82,2.2); d=smax(d,y+9,2)
    d=smax(d,-smax(RIM(x,z),y-(f+1.7),.8),1.1)
    for a in AR: d=smin(d,a(Q),1.7)
    for a in CUTS: d=smax(d,-a(Q),1.6)
    return d
skf=boxed(skul,(0,-49,379),(21.5,-8,436)); eye=boxed(lambda Q:np.maximum(EYE(Q[:,0],Q[:,2])+.55,Q[:,1]-(fr(Q[:,0],Q[:,2])+10)),(0,-60,398),(16,0,410),3)
NP=[(0,-36,399,7.0),(0,-44.5,397,6.5),(0,-50,395.4,5.7),(0,-62,392.2,4.35),(0,-78.7,386.5,2.55),(0,-90,382.6,1.25),(0,-98.4,379.8,.13)]
nos=facet(NP,(0,-.29,.957)); NX=tab(*[(p[1],p[3]) for p in NP])
def nosx(Q,n0=tube(NP),n1=facet(NP,(0,-.29,.957))):
    """the long nose: a narrow keel above, fuller below, like a beak seen from the front"""
    U=Q.copy(); g=.74+.16*SM(-50,-66,Q[:,1])+.10*SM(1.5,-3,Q[:,2]-np.interp(Q[:,1],[p[1] for p in NP][::-1],[p[2] for p in NP][::-1])); U[:,0]=Q[:,0]/g; return (.45*n0(U)+.55*n1(U))*.80
nos=boxed(nosx,(0,-99,378),(8,-28,407))
def turn(x,z=383):
    """how far the bone has turned away from the front at x, in degrees"""
    return float(np.degrees(np.arctan((fr(A(x+.2),A(z))-fr(A(x-.2),A(z)))/.4)))
def peg(x,y,z0,z1,w,tn,ro=.45):
    """one tooth: flat faced, square at the bite z1, rounded to an arch at the gum z0"""
    g=np.radians(tn); R=np.stack([(np.cos(g),np.sin(g),0),(np.sin(g),-np.cos(g),0),(0,0,1)],-1); m=A([x,y,(z0+z1)/2]); h=abs(z1-z0)/2; s=np.sign(z1-z0)
    def f(P):
        q=(P-m)@R; v=q[:,2]*s; r=np.where(v<0,w*.96,ro); wd=w*(1-.10*SM(0,-h,v)); a=np.stack([np.abs(q[:,0])-wd+r,np.abs(v)-h+r],-1); d=np.linalg.norm(np.maximum(a,0),axis=1)+np.minimum(a.max(1),0)-r; return smax(d,np.abs(q[:,1])-1.05+.18*(q[:,0]/w)**2,.45)
    return boxed(f,m-h-2,m+h+2)
he=[Part('skull',skf,'bone','Head',k=0),Part('eye',eye,'dark',k=.5,op='-'),Part('nose',nos,'nose','Head',k=1.5),Part('bridge',tube([(0,-42.6,409.5,1.2),(0,-46.5,405.6,1.7),(0,-51,401,2.0)]),'nose','Head',k=2.4),Part('wing',tube([(4.6,-42.8,396.6,1.7),(4.9,-46,394.4,2.0),(3.6,-52,392.2,1.9),(1.6,-62,389.6,1.5)]),'nose','Head',k=2.2)]
UT=((1.2,385.0,378.9,1.24,3),(3.6,385.7,379.7,1.24,9),(5.95,387.0,380.8,1.22,16),(8.2,387.8,382.0,1.10,26),(10.2,388.6,383.3,.98,40),(11.95,389.3,384.8,.80,54))      # upper teeth: x, gum, bite, half width
for i,(x,zt,zb,w,tn) in enumerate(UT):
    he+=[Part(f'tu{i}',peg(x,fp(x,386,.42),zt,zb,w*1.0/np.cos(np.radians(turn(x))),turn(x)),'tooth','Head',k=.12)]
he+=[Part('gullet',E_((0,-25,381),(12.2,14.5,10)),'dark','Head',k=.2)]
JS=M2(QZ((373,262),(360,276),(357,292),(360,331),(364,353),(382,380),(402,405),(419,423.5),(441,424.5),(500,424.5),(500,360),(441,360),(421,357),(401,343),(389,322),(382,298),(383,272)),blur=1.8)
yj=lambda x,z:fr(x,np.minimum(z,383.))+.1
def jaw(Q):
    x,y,z=Q.T; f=yj(x,z); d=smax(JS(x,z),(f-y)*.82,1.5); d=smax(d,y-f-5.5,1.4); d=smin(d,tube([(3.4,-42.4,366.2,1.5),(0,-42.9,366.2,1.6)],0)(Q),3.); return smax(d,-tube([(7.4,fp(7.4,370,-1.6),371,1.7),(5.2,-43.6,370,1.3)],0)(Q),2.)
ja=[Part('jaw',boxed(jaw,(0,-47,362),(17,-18,397)),'bone','Jaw',k=0)]
LT=((1.35,378.6,373.3,1.33,3),(3.95,379.3,373.7,1.30,9),(6.4,380.5,375.2,1.24,18),(8.65,381.8,377.2,1.06,30),(10.6,383.1,379.2,.92,44))
for i,(x,zt,zb,w,tn) in enumerate(LT):
    ja+=[Part(f'tl{i}',peg(x,fp(x,383,.55),zb,zt,w/np.cos(np.radians(turn(x))),turn(x)),'tooth','Jaw',k=.12)]
# ---------------------------------------------------------------- legs and feet
fe=[Part('shin',tube([(38,0,212,17),(40,-4,165,17),(43,-6,118,14.5),(45.5,2,75,12.5),(46.5,7,45,12.6),(46.5,7,28,14)]),'skin',k=0),Part('calf',mus((41,8,120),(46,12,62),10,8),'skin',k=3),
 Part('heel',tube([(45.5,8,26,13.6),(43.6,12.5,13,13.2),(42.5,12.5,11.6,11.9)]),'skin',k=4),Part('instep',tube([(47,2,30,13),(52,-10,19.5,13.0),(57.5,-21,12.5,11.6)]),'skin',k=4),Part('sole',tube([(44,8,9.6,10),(58,-19,9.6,10)]),'skin',k=4),*[Part(f'tend{i}',tube(l_),"skin",k=1.6) for i,l_ in enumerate(([(45,-6.5,31,2.2),(47.5,-17,22.5,2.6),(49.4,-28,19,2.6)],[(49.5,-7,31,2.2),(57,-17.5,23.5,2.7),(64.6,-29.5,20,2.7)],[(55.5,-2.5,30,2.2),(65,-9.5,22.5,2.6),(74.5,-18,18.6,2.6)]))],Part('ank',E_((58.6,6,26),(3.2,4,4)),'skin',k=2.5)]
TOE=[((48,-17,11,8.2),(49.4,-30,13,7.4),(50.8,-39,10.4,6.2),(52,-59,-.3)),((59.5,-18,12,8.4),(65.4,-31,14,7.6),(69,-40,11.2,6.4),(73.5,-60,-.3)),((64,-9,11,8),(75.5,-19,13,7.2),(80.5,-27,10.6,6.0),(89.5,-42.5,-.3))]
for i,(a,b,c_,t_) in enumerate(TOE):
    v=nrm(A(c_[:3])-A(b[:3])); fe+=[Part(f'toe{i}',tube([a,b,c_]),'skin',k=1.6),Part(f'knuck{i}',E_(A(b[:3])+[0,0,2.0],(6.2,5.6,5.6)),'skin',k=1.4),Part(f'cuff{i}',E_(A(c_[:3])+v*1.2+[0,0,.3],(6.3,3.2,6.3),frame((0,0,1),v)),'skin',k=1.),Part(f'claw{i}',claw(A(c_[:3])-v*1.5+[0,0,.4],t_,5.3,(v[0]*4.0,v[1]*4.0,6.2)),'claw',k=.25)]
G=[Group('Cloak',cl,.95,9850,floor=False,care=lambda v:(np.abs(np.hypot(v[:,0],v[:,2]-284)-30)<7.5)&(np.abs(v[:,1])>22)|(np.abs(np.hypot((v[:,1]-8)/18.4,(v[:,2]-308.5)/34.8)-1)<.12)&(np.abs(v[:,0])>50)),Group('Hood',ho,.5,7600,floor=False),Group('Spikes',sp,.36,1500,floor=False),Group('Skull',he,.34,9000,floor=False),Group('Jaw',ja,.26,3200,floor=False),Group('Feet',fe,.62,5200)]
VIEWS=[(0,(100,95,400,560),249,546),(30,(1005,95,1305,560),1147,546),(90,(400,95,700,560),522,546),(180,(693,95,993,560),843,546),(0,(38,570,258,737),147,1349.2,0,.5703),(52,(300,570,524,737),445,1349.2,0,.5703)]
