"""Aerial Drifter: manta with tentacles. F(cx,cy) turns a pixel of the 4x crop into (x,z)."""
from kit import *
NAME='AerialDrifter'; X0,Z0,K=615.,1080.,4.; CROP=(660,200,4); REFSIZE=(330,280)
F=lambda cx,cy:(abs(cx-X0)/K,(Z0-cy)/K)
def P3(cx,cy,y,*r): x,z=F(cx,cy); return (x,y,z,*r)
q=lambda *p:[F(*a) for a in p]
# --------------------------------------------------------------------------- outline of the whole ray (right half)
LEAD=curve(q((617,43),(662,48),(702,58),(738,80),(772,103),(822,132),(890,164),(970,184),(1040,206),(1100,238),(1155,286),(1196,340)),2.5)
TRAIL=curve(q((1200,352),(1190,359),(1150,346),(1090,338),(1020,356),(934,383)),2.5)
TR2=curve(q((908,402),(862,430),(800,448),(755,468),(724,494)),2.5); FIN=curve(q((724,494),(733,520),(744,548)),2.5); FIN2=curve(q((744,548),(730,556),(712,545),(690,553)),2.5)
OUT=np.concatenate([LEAD,TRAIL,q((898,358)),TR2,FIN[1:],FIN2[1:],q((655,560),(640,600)),[(0,F(615,600)[1])]])
FULL=np.concatenate([OUT,(OUT*[-1,1])[1:-1][::-1]]); D2=poly_sdf(FULL,h=.5); LL=np.concatenate([LEAD,LEAD[1:]*[-1,1]])
from scipy.spatial import cKDTree; LT=cKDTree(dense3(np.c_[LEAD[:,0],0*LEAD[:,0],LEAD[:,1]],1.)[:,[0,2]])                  # an open line: closing it would draw a ridge across the wing
def lead(x,z): return LT.query(np.stack([np.abs(x),z],-1).reshape(-1,2))[0].reshape(x.shape)
def bow(x,z):                                                                      # the wings sweep back towards the tips, the head leans forward
    a=np.abs(x); return 10*SM(20,150,a)*SM(0,1,a/150)+4*SM(30,80,a)-9*SM(215,258,z)+5*SM(150,110,z)
WX=tab([(118,8),(124,8.5),(134,11.5),(142,14.5),(152,19),(163,24),(174,28.5),(186,32.5),(198,36.5),(210,39),(222,39),(234,36),(246,29),(254,20),(259,8)])
YF=tab([(118,-5.5),(124,-6),(134,-8.5),(142,-10.5),(152,-13),(163,-15.5),(174,-18),(186,-20),(198,-21.5),(210,-23),(222,-25),(234,-26),(246,-24),(254,-18),(259,-10)])
YB=tab([(118,8),(124,9),(134,11.5),(142,13.5),(152,16),(163,18.5),(174,20.5),(186,22),(198,22.5),(210,21.5),(222,18),(234,12),(246,4),(254,-3),(259,-8)])
HR=15.0; HZ=(1080-322)/4; HS=.185
def bore(P): return np.hypot(P[...,0],(P[...,2]-HZ-HS*(P[...,1]+20)))-(HR-.03*(P[...,1]+20))
def tailr(z): return np.interp(z,[2,12,25,45,65,85,105,125,140],[0,1.7,2.9,4.0,4.9,6.0,7.6,9.6,12.0])
TB=PI([0,17,40,60,75,100,120,141,300],[-20/K,-3/K,-20/K,-41/K,-42/K,-16/K,2/K,0,0])                       # sideways S of the main tentacle
TY=PI([0,20,50,80,110,141,300],[16,13,3,-1,1.5,1.5,1.5])
def shift(P): return np.stack([TB(P[:,2]),TY(P[:,2])-1.5,0*P[:,2]],-1)
GILL=[((455,232),(466,254),(488,271),(518,278)),((466,274),(480,296),(502,308),(527,312)),((476,306),(492,326),(512,335),(534,335)),((488,338),(504,353),(520,358),(540,356)),((502,368),(516,379),(532,381))]
GC=[curve(q(*[(2*X0-x,y) for x,y in g]),1.) for g in GILL]
def poly_d(x,z,c):
    p=np.stack([x,z],-1); return cKDTree(c).query(p)[0]
def body(P):
    x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x); d2=D2(x,z); L=lead(x,z); yc=bow(x,z); g=np.clip(-d2,0,60)
    # wing: thick rolled leading edge, thin trailing skin, long muscle ridges
    T=.7+3.6*np.exp(-(L/7.5)**2)*SM(0,5,g)+1.5*SM(0,14,g)*np.exp(-np.clip(ax-30,0,200)/45)+.028*g
    rip=.55*np.sin(np.arctan2(z-205,ax-30)*15)*SM(6,26,L)*SM(0,10,g)*SM(36,60,ax)
    w=smax(np.abs(y-yc-3.2*SM(3,16,L)*SM(0,8,g)*SM(36,60,ax)+rip)-T,d2+.8,1.8)
    b=lathe(P,WX,YF,YB,119,258.5,2.1,6); d=smin(w,b,6)
    d=smin(d,cone(P,(16,-4,242),(48,4,226),11,6),7)                                                 # shoulders of the head
    d=smin(d,ell(P,(0,12,205),(17,15,42),rot(-5,0,0)),6)                                               # spine hump
    t=np.hypot(x,(y-1.5)/.84)-tailr(np.clip(z,2,140)); d=smin(d,smax(t*.9,z-158,8),5)
    # pelvic fin folds
    d=smin(d,cone(P,(13,1,150),(25,2,134),5.5,1.2),5)
    # mouth hollow under the upper jaw
    d=smax(d,-ell(P,(0,-27,218),(14,7.5,8.5)),3)
    for c in GC: k=poly_d(x,z,c); d=d+.75*np.exp(-(k/.7)**2)*(y<2)-.18*np.exp(-((k-2.2)/1.2)**2)*(y<2)
    # dorsal pits
    for px,pz,pr in((34,232,3.2),(52,222,1.9),(24,246,2.0),(70,213,1.6)): d=smax(d,-ell(P,(px,bowf(px,pz)+7,pz),(pr,3.4,pr)),1.2)
    rr=np.hypot(x,z-HZ-HS*(y+20)); d=d-1.0*np.exp(-((rr-HR-3)/2.2)**2)*(np.abs(y)>8); return smax(d,-bore(P),1.3)
def bowf(a,b): return float(bow(A([a],float),A([b],float))[0])
# --------------------------------------------------------------------------- bone mask
MASK=np.concatenate([curve(q((615,73),(645,71),(672,62),(692,52)),1.5),curve(q((692,52),(714,60),(728,78),(744,98),(768,118),(791,138)),1.5)[1:],curve(q((791,138),(778,152),(752,158),(736,170),(712,184),(692,182)),1.5)[1:],curve(q((692,182),(664,174),(640,170),(615,170)),1.5)[1:]]); MASK[0,0]=0; MASK[-1,0]=0
MF=np.concatenate([MASK,(MASK*[-1,1])[1:-1][::-1]]); M2=poly_sdf(MF,h=.25,pad=12)
def face(x,z):                                                                      # surface of the mask: a shield wrapped round the snout
    a=np.abs(x); y=-31.5+.0068*a**2+.0000009*a**4+.018*np.clip(z-240,0,40)**2; y=y-4.2*np.exp(-((a-17.5)/8)**2-((z-228)/6)**2)            # canine roots
    y=y-2.6*np.exp(-(a/6.5)**2)*SM(250,232,z)-2.0*np.exp(-((z-246+.22*a)/4.5)**2)*SM(34,22,a)*SM(4,12,a)-1.8*np.exp(-((z-229-.10*(a-34))/3.2)**2)*SM(20,30,a)
    return y
def eyeS(P):
    x,y,z=P[...,0],P[...,1],P[...,2]; t=np.radians(23); u=(x-18.8)*np.cos(t)+(z-237.2)*np.sin(t); v=-(x-18.8)*np.sin(t)+(z-237.2)*np.cos(t); w=(u/9.4)*(1+.10*u/9.4); up=v-3.0*(1-w*w); lo=-v-5.0*(1-w*w); return smax(up,lo,.5)*.85
def mask(P):
    x,y,z=P[...,0],P[...,1],P[...,2]; m=M2(x,z); f=face(x,z); th=2.6; edge=2.4*np.exp(-np.clip(-m,0,20)/2.2); d=smax(np.abs(y-f-th-edge*.8)-th,m,1.6); 
    s=eyeS(P); d=d-.8*np.exp(-((s-1.1)/1.0)**2); d=smax(d,-s,.7); return d*.85
def pits(): return ell
def canine(): 
    p=smooth([P3(683,164,-31.5,4.6),P3(691,189,-35.5,5.0),P3(687,212,-37,3.8),P3(674,231,-36,2.0),P3(657,245,-34,0)],15); s=np.linspace(0,1,15); p[:,3]=5.0*np.clip(1-s**2.0,0,1)*(.86+.2*np.exp(-((s-.22)/.18)**2)); p[-1,3]=0; return sweep(p,'fang',12,sm=False)
def teeth():
    o=[]
    for i,(x,L,r) in enumerate(((2.2,6.2,1.95),(6.0,6.9,2.05),(10.0,8.4,2.35))): y=float(face(A([x]),A([226.]))[0])+2.2; o.append(sweep([(x*.97,y+.4,228,r*.8),(x,y-.3,225.2,r*1.05),(x*1.02,y-.5,222.6,r*.95),(x*1.03,y-.1,228-L-1.2,0)],'fang',9,9,tag=1+i))
    return o
def tentacle(pts,r0,tag): 
    n=22; p=smooth([(*a,1) for a in pts],n); s=np.linspace(0,1,n); p[:,3]=r0*(1-s)**.72; p[-1,3]=0; return sweep(p,'tent',10,sm=False,tag=tag)
def P3s(cx,cy,y): return ((cx-X0)/K,y,(Z0-cy)/K)
def tentacles():
    return [tentacle([P3s(560,470,0),P3s(556,535,-3),P3s(545,590,-5),P3s(512,645,-5),P3s(488,702,-3),P3s(488,752,0),P3s(507,811,4)],4.2,1),
     tentacle([P3s(672,470,0),P3s(676,540,-3),P3s(690,600,-5),P3s(714,652,-5),P3s(725,700,-3),P3s(722,738,0),P3s(704,769,3)],4.1,2),
     tentacle([P3s(634,560,7),P3s(610,670,10),P3s(628,752,12),P3s(662,818,13),P3s(681,868,14),P3s(682,910,16),P3s(665,957,19)],4.3,3)]
def dorsal():
    """two swept fins on the back"""
    return [sweep([(0,bb-3,z,4.2),(0,bb+3,z-2.5,3.6),(0,bb+8,z-7,2.2),(0,bb+11.5,z-13,0)],'fin',10,10,flat=.36,up=(1,0,0),tag=5) for z,bb in((158,17.5),(138,13))]
def build():
    b=sculpt('drif_body',body,(-1,-34,3),(150,42,262),.6,11900,kind='slick',dens=lambda v:.55*(np.hypot(v[:,0],v[:,2]-HZ)<20)*1.+.35*(v[:,2]<125))
    c=A([b['v'][f].mean(0) for f in b['f']]); wg,bd=split(b,c[:,0]>44); bend(bd,shift,2)
    m=sculpt('drif_mask',mask,(-1,-46,217),(49,6,263),.33,6000,kind='bone')
    return dict(Body=dict(parts=[bd],mirror=True,res=1024,bend=True),Tentacles=dict(parts=tentacles()+dorsal(),res=512),Wing=dict(parts=[wg],pair=True,res=1024),Mask=dict(parts=[m,canine()]+teeth(),mirror=True,unique=True,res=1024))
