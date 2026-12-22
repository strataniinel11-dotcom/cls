"""Authored low-poly parts with their own UV charts: teeth, eyes, claws, lure, and every fur clump."""
import numpy as np, os, sys, pickle, importlib
sys.path.insert(0,os.path.dirname(__file__)); from sdf import *
S2=importlib.import_module('02_sculpt'); MK=importlib.import_module('03_mask')
W=os.path.dirname(__file__)+'/../.work/'
rng=np.random.default_rng(7)
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def patch(P,close_u=False):
    """grid (n,m,3) -> verts, quads, uv in 0..1"""
    n,m=P.shape[:2]; i=np.arange(n*m).reshape(n,m); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    uv=np.stack(np.meshgrid(np.linspace(0,1,m),np.linspace(0,1,n)),-1).reshape(-1,2); return dict(v=P.reshape(-1,3),q=q,uv=uv)
def tube(C,R,k=8,tw=0,sx=1,cap=True,up=(1,0,0)):
    """swept tube along points C with radii R; seam vertex duplicated for UVs"""
    C=A(C,float); R=A(R,float); T=nrm(np.gradient(C,axis=0)); u=A(up,float); P=[]
    for c,t,r,i in zip(C,T,R,range(len(C))):
        a=nrm(u-t*(u@t)); b=np.cross(t,a); u=a; th=np.linspace(0,2*np.pi,k+1)+tw*i
        P.append(c+r*(np.cos(th)[:,None]*a*sx+np.sin(th)[:,None]*b))
    return patch(A(P)[:, ::-1])
def spline(p,n):
    from scipy.interpolate import PchipInterpolator as PI
    p=A(p,float); t=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))]); return PI(t/t[-1],p)(np.linspace(0,1,n))
OUT={}
# ---------------------------------------------------------------- teeth
from scipy.interpolate import PchipInterpolator as PI
Xb_u=MK.cx([600,712,801,874,925,966]); Xb_l=MK.cx([600,703,794,862,908,944])
mid=PI(MK.cx([600,712,801,874,925,975]),MK.cz([1038,1030,1009,988,971,952])); mid=(lambda f:(lambda x:f(np.clip(np.abs(x),0,41))))(mid)
def lipz(p):
    q=MK.smooth(p,10,False); o=np.argsort(q[:,0]); return lambda x: np.interp(np.abs(x),q[o,0],q[o,1])
upz,dnz=lipz(MK.LIP_IN_U),lipz(MK.LIP_IN_D)
teeth=[]
for s in(1,-1):
    for row,Xb in(('u',Xb_u),('l',Xb_l)):
        for i in range(5):
            a,b=Xb[i]+(.0 if i==0 else .07),Xb[i+1]-.07; a+= .06 if i==0 else 0
            g=np.linspace(-1,1,8); e=np.sign(g)*np.abs(g)**.72; U,V=np.meshgrid(e,e)
            x=(a+b)/2+(b-a)/2*U; xm=x
            if row=='u': z0=mid(xm)+.14; z1=np.minimum(upz(xm)+2.2,z0+17)
            else: z1=mid(xm)+.3; z0=dnz(xm)-2.2
            z=z0+(z1-z0)*(V+1)/2
            # corner rounding on the biting edge
            edge=(V<0 if row=='u' else V>0); rr=np.clip((np.abs(U)-.62)/.38,0,1)**2*np.clip((np.abs(V)-.62)/.38,0,1); z=z+np.where(edge,rr*(.9 if row=='u' else -.9),0)
            dome=np.sqrt(np.clip(1-np.abs(U)**6,0,1))*np.sqrt(np.clip(1-(np.abs(V))**7,0,1))
            y=MK.base_y(x,z)+1.9-2.4*dome+(0 if row=='u' else .5)
            P=np.stack([x*s,y,z],-1); P=P if s>0 else P[:,::-1]; p=patch(P); p['kind']='tooth'; p['row']=row; teeth.append(p)
OUT['teeth']=teeth
# ---------------------------------------------------------------- eyes (separate so they can glow)
eyes=[]; loop=MK.smooth(MK.IRIS,4); c=loop.mean(0)
for s in(1,-1):
    r=np.linspace(0,1,7)[:,None,None]; L=np.concatenate([loop,loop[:1]]); Q=c+(L-c)*r
    x,z=Q[...,0],Q[...,1]; y=MK.base_y(x,z)+5.6-2.6*np.sqrt(np.clip(1-r[...,0]**2.4,0,1))
    P=np.stack([x*s,y,z],-1); P=P[:, ::-1] if s>0 else P
    p=patch(P); p['kind']='eye'; p['rad']=np.broadcast_to(r[...,0],x.shape).ravel().copy(); eyes.append(p)
OUT['eyes']=eyes
# ---------------------------------------------------------------- claws
def claw(base,tip,prev,r,flat=.82,bulge=.16,drop=(0,0,0)):
    b,t,pv=A(base,float),A(tip,float),A(prev,float); d0=nrm(b-pv); L=np.linalg.norm(t-b); st=b-d0*r*.75
    c1=b+d0*L*.42+A(drop,float); s=np.linspace(0,1,9)[:,None]; C=(1-s)**2*st+2*(1-s)*s*c1+s*s*t
    s=s[:,0]; R=r*1.06*np.where(s<.18,.86+.14*np.sin(s/.18*np.pi/2),(1-((s-.18)/.82)**1.45)); R[-1]=.02
    p=tube(C,R,10,sx=flat); p['kind']='claw'; return p
OUT['claws_hand']=[claw(j[2][:3],j[3][:3],j[1][:3],j[2][3]) for _,j in S2.FING]
OUT['claws_foot']=[claw(j[2][:3],A(j[3][:3])+[0,0,-1.6],j[1][:3],j[2][3]*1.04,.94,drop=(0,0,2.4)) for _,j in S2.TOES]
# ---------------------------------------------------------------- lure
C=spline([(0,-57,312,8.4),(0,-68,330,7.7),(0,-75.5,340,7.0),(0,-82.5,350,6.3),(0,-92.5,364,5.4),(0,-109,371.2,4.9),(0,-123.5,373.8,4.5),(0,-139,369.6,4.1),(0,-151,361.5,3.6),(0,-158.5,354,2.9),(0,-160,352,2.4)],26)
C=np.concatenate([C,[[0,-160.4,351.3,1.6],[0,-160.5,351,.05]]]); st=tube(C[:,:3],C[:,3],12); st['kind']='stalk'
RC=A([0,-161,350.6]); a=np.linspace(0,2*np.pi,17); ring=tube(np.stack([0*a,RC[1]+4.3*np.cos(a),RC[2]+4.3*np.sin(a)],-1),0*a+1.75,8); 
ring['kind']='ring'
turns=7; a=np.linspace(0,2*np.pi*turns,turns*9+1); z=np.linspace(346.2,323.6,len(a)); rr=2.75+.25*np.sin(a*.37)
coil=tube(np.stack([rr*np.cos(a),-161+rr*np.sin(a),z],-1),0*a+1.72,6,up=(0,0,1)); coil['kind']='wrap'
core=tube([(0,-161,348),(0,-161,335),(0,-161,321.5)],[1.6,2.6,1.2],8); core['kind']='wrap'
def ribbon(pts,kind,jag=False,n=15):
    """pts: x,y,z,halfwidth,twist deg"""
    p=spline(pts,n); T=nrm(np.gradient(p[:,:3],axis=0)); G=[]
    for i in range(n):
        th=np.radians(p[i,4]); w=A([np.cos(th),np.sin(th),0]); w=nrm(w-T[i]*(w@T[i])); nn=np.cross(T[i],w); hw=p[i,3]
        row=[]
        for u,t_ in[(-1,0),(-.5,.42),(0,.55),(.5,.42),(1,0),(.5,-.42),(0,-.55),(-.5,-.42),(-1,0)]:
            q=p[i,:3]+w*u*hw+nn*(t_-.35*u*u*hw*.25)
            if jag and i==n-1: q=q+T[i]*(3.0*u*1.0+1.2*(abs(u)==.5))
            row.append(q)
        G.append(row)
    o=patch(A(G)); o['kind']=kind; return o
rA=ribbon([(0,-161,323.5,.9,45),(-1.9,-163.2,315,2.38,45),(-4.4,-167.2,304,3.62,42),(-5.6,-169.8,293,3.88,48),(-4.4,-169.6,283,3.25,60),(-3.4,-168.6,277,3.00,62)],'ribbon')
rB=ribbon([(0,-161,323.5,.9,45),(2.0,-158.6,315,2.38,45),(4.6,-154.2,304,3.62,42),(5.9,-151.4,293,4.00,48),(4.4,-152.2,282,3.38,52),(2.6,-154.4,273.5,1.5,55)],'ribbon',True)
tc=A([-3.3,-168.5,274.3]); 
tag=tube(tc+A([[.1,-.2,7.2],[.1,-.2,7.0],[0,0,6],[0,0,2],[0,0,-3],[0,.1,-5.6],[0,.1,-6.9],[0,.1,-7.1]]),[.2,2.3,2.9,3.05,3.05,2.8,1.9,.1],12,up=(.47,.88,0)); 
v=tag['v']-tc; f=A([-.88,.47,0]); v-=np.outer(v@f,f)*.42; tag['v']=v+tc; tag['kind']='tag'
OUT['lure']=[st,ring,core,coil,rA,rB,tag]
# ---------------------------------------------------------------- fur clumps
def grad(f,p,h=.7):
    e=np.eye(3)*h; return nrm(np.stack([f(p+e[i])-f(p-e[i]) for i in range(3)],-1))
def snap(f,p,it=5):
    for _ in range(it): p=p-grad(f,p)*np.clip(f(p),-6,6)[...,None]*.9
    return p
def tuft(f,flow,tip,L,w,lift,bend=0.,thick=.36,sink=.2,n=7,follow=.75):
    """clump whose spine crawls up the surface from its tip; root sunk and normals borrowed from the body"""
    tip=snap(f,A(tip,float)[None]); P=[tip[0]]; p=tip; ds=L/(n-1)
    for i in range(n-1):
        g=grad(f,p); d=flow(p); d=nrm(d-g*(d*g).sum(-1,keepdims=True)); p=snap(f,p-d*ds,2); P.append(p[0])
    P=A(P)[::-1]; N=grad(f,P); T=nrm(np.gradient(P,axis=0)); B=nrm(np.cross(N,T)); s=np.linspace(0,1,n)
    # tail leaves the surface along the tangent of the body of the clump
    em=np.minimum(thick*w,2.6); c=P+N*(lift*s**2.1-(sink+em*1.15)*np.clip(1-s/.62,0,1)**.8)[:,None]+B*(bend*(s**2-.0))[:,None]
    wd=w*np.clip(1-np.clip((s-.22)/.78,0,1)**1.35,0,1); wd[-1]=.05
    th=np.minimum(thick*w,2.6)*(1-np.clip((s-.45)/.55,0,1)**1.7*.98)
    sec=[(-1,-.25),(-.55,.72),(.12,1.),(.62,.62),(1,-.25),(0,-.7),(-1,-.25)]
    G=A([[c[i]+B[i]*u*wd[i]+N[i]*h*th[i] for u,h in sec] for i in range(n)])
    o=patch(G); o['kind']='tuft'; o['bn']=np.repeat(N,len(sec),0); o['s']=np.repeat(s,len(sec)); o['u']=np.tile([a for a,_ in sec],n); o['root']=P[0]; o['L']=L; o['w']=w
    return o
def ray(f,c,phi,z,rmax=140):
    """outermost surface point at angle phi (0=front -Y, 90=+X) round axis c at height z"""
    d=A([np.sin(phi),-np.cos(phi),0]); r=np.linspace(0,rmax,281); v=f(A([c[0],c[1],z])+r[:,None]*d); k=np.where(v<0)[0]
    return None if len(k)==0 else A([c[0],c[1],z])+r[k[-1]]*d
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
CROWN=A([0,-58,331])
def flow_t(p):
    h=S(262,318,p[...,2])[...,None]; c=nrm(p-CROWN); dn=nrm(np.stack([p[...,0]*.0035,np.where(p[...,1]>0,.12,0.),-1+0*p[...,0]],-1)); return nrm(c*h*1.2+dn*(1-h*.85))
def flow_a(p): return nrm(np.stack([.42-.004*(230-p[...,2]).clip(0,90),0*p[...,0]+.05,-1+0*p[...,0]],-1))
def flow_l(p): return nrm(np.stack([.03+0*p[...,0],0*p[...,0]+.03,-1+0*p[...,0]],-1))
def march(f,flow,P,ds,n):
    """crawl n steps up the surface against the fur flow, vectorised over start points"""
    out=[P]; p=P
    for _ in range(n):
        g=grad(f,p); d=flow(p); d=nrm(d-g*(d*g).sum(-1,keepdims=True)); p=snap(f,p-d*np.asarray(ds)[:,None],2); out.append(p)
    return A(out)[::-1]                                  # top ... bottom
def hem(f,flow,cen,zt,ph0,ph1,width,L,lift,rmean=70,lean=.25,closed=False,cover=1.7,jit=.28,under=-1.2,bow=.9,fade=1.6,ampl=(.55,1.15)):
    """continuous strip of fur that lies flush at the top and breaks into uneven leaning points at the bottom"""
    nT=max(int(round(abs(np.radians(ph1-ph0))*rmean/width)),2); dp=(ph1-ph0)/nT
    amp=rng.uniform(*ampl,nT); amp[::2]=np.maximum(amp[::2],.9); amp[1::3]*=.72; c0=rng.uniform(-jit,jit,nT+1)
    if closed: c0[-1]=c0[0]
    else: c0[0]=c0[-1]=0
    ln=lean*np.sign(rng.uniform(-1,1.6,nT))*rng.uniform(.4,1.2,nT)
    edge=ph0+dp*(np.arange(nT+1)+c0); K=[]                    # (phi, tipness 0..1, amplitude, end fade)
    for i in range(nT):
        a,b=edge[i],edge[i+1]; e=1. if closed else min(1,(min(i,nT-1-i)+.7)/fade); q=amp[i]*(.45+.55*e)
        t=(a+b)/2+(b-a)*ln[i]*.5
        K+= [(a,0,q,e),(a+(t-a)*.55,.36,q,e),(a+(t-a)*.86,.74,q,e),(t,1,q,e),(t+(b-t)*.2,.66,q,e),(t+(b-t)*.52,.27,q,e)]
    K.append((edge[-1],0,amp[0] if closed else amp[-1],1. if closed else .4)); C=[]
    for ph,tp,q,e in K:
        z0=zt(ph%360) if callable(zt) else zt; z=z0+L*.92; p=ray(f,cen(z),np.radians(ph),z)
        if p is None: print('hem miss',ph,z); return []
        C.append(p)
    C=A(C); tp=A([k[1] for k in K]); q=A([k[2] for k in K]); e=A([k[3] for k in K]); n=6
    for _ in range(6):                                          # tips run down the fur flow from the valley line, so neighbouring columns never cross
        g=grad(f,C); d=flow(C); d=nrm(d-g*(d*g).sum(-1,keepdims=True)); C=snap(f,C+d*(L*.92*tp*q/6)[:,None],2)
    tot=L*(cover-(1-tp*q)*.92); Sg=march(f,flow,C,tot/(n-1),n-1); nr=grad(f,Sg.reshape(-1,3)).reshape(Sg.shape)
    s=np.linspace(0,1,n)[:,None]; off=-1.2*(1-s)**1.2+(.45+bow*np.sqrt(tp)*np.sin(np.pi*s*.8))*s**.8+(lift*q*e*tp**1.3)*s**2.4-(1-tp)*(.12+1.1*(1-np.minimum(e,1)))*s**3
    G=Sg+nr*off[...,None]; T=nrm(Sg[-1]-Sg[-2])
    lo=G[-1]-T*(1.0+1.6*tp)[:,None]-nr[-1]*(.7+.25*lift*q*e*tp**1.3)[:,None]      # turned-under edge gives thickness
    k=2; bk=Sg[-1-k]*.75+Sg[-k]*.25+nr[-1-k]*under                               # and a closed underside running back into the body
    G=np.concatenate([G,lo[None],bk[None]]); Nb=np.concatenate([nr,nr[-1:],nr[-1:]]); G=G[:, ::-1]; Nb=Nb[:, ::-1]
    m=G.shape[1]; o=patch(G); o['kind']='hem'; o['bn']=Nb.reshape(-1,3); ss=np.r_[np.linspace(0,1,n),1.03,1.06]; o['s']=np.repeat(ss,m); o['u']=np.tile(tp[::-1],n+2)
    o['W']=abs(np.radians(ph1-ph0))*rmean; o['L']=L*cover; return [o]
tor=S2.torso_cut; ct=lambda z:A([0,4 if z<285 else -12,0]); F=[]
# crown crest and the back mantle; heights are the clump tips along the side-view outline
for x,y,z,L,w,l in[(0,-17,334,24,9.5,6.5),(4,-5,333,22,8,4),(-5,7,331,24,8,4),(4,25,325,25,7.5,5.5),(-12,21,325,22,7,4.5),(17,18,324,21,6.5,4),(-26,14,319,20,6.5,3.5),(30,10,319,20,6.5,3.5)]: F.append(tuft(tor,flow_t,(x,y,z),L,w,l,rng.uniform(-2,2)))
# the big locks that break the outline of the back, tips read off the side view
for x,z,L,w,l in[(0,300,30,9,9),(-9,296,26,7.5,5),(8,293,26,7.5,5),(1,268,30,9,8),(-10,263,26,8,5),(11,265,27,8,5),(0,219,32,10,7),(12,224,27,8,4.5),(-12,226,27,8,4.5),(0,190,30,9,8.5),(-11,196,25,8,5),(11,194,25,8,5),(0,78,22,8,6)]:
    F.append(tuft(tor,flow_t,ray(tor,ct(z),np.radians(180),z) if x==0 or abs(z-142)<45 and abs(x)<1 else ray(tor,ct(z)+A([x,0,0]),np.radians(180),z),L,w,l,rng.uniform(-1.5,1.5)))
hood=lambda hi,lo:(lambda ph: lo+(hi-lo)*S(60,175,ph if ph<=180 else 360-ph))
wav=lambda f,a,k,p0=0:(lambda ph:f(ph)+a*np.sin(np.radians(ph*k)+p0))
F+=hem(tor,flow_t,ct,wav(hood(299,307),2,5),66,150,17,17,6.2,rmean=58,fade=2.2,cover=1.45)
F+=hem(tor,flow_t,ct,wav(hood(299,307),2,5),210,294,17,17,6.2,rmean=58,fade=2.2,cover=1.45)
F+=hem(tor,flow_t,ct,wav(lambda p:303,4,9),150,210,17,24,4.2,rmean=52,fade=1.5)
F+=hem(tor,flow_t,ct,wav(hood(281,287),3,7,1),66,144,18,27,6.4,rmean=70,fade=2)
F+=hem(tor,flow_t,ct,wav(hood(281,287),3,7,1),216,294,18,27,6.4,rmean=70,fade=2)
F+=hem(tor,flow_t,ct,wav(lambda p:278,5,8),150,210,19,27,3.4,rmean=66,fade=1.5)
F+=hem(tor,flow_t,ct,wav(hood(258,258),6,8,2),84,276,20,29,5.0,rmean=76)
F+=hem(tor,flow_t,ct,wav(hood(234,235),8,8,.5),132,222,20,30,2.8,rmean=76,fade=2)
F+=hem(tor,flow_t,ct,wav(hood(209,209),9,7,1.5),98,262,22,31,4.4,rmean=76,fade=2.2)
for a,b in((84,118),(242,276)): F+=hem(tor,flow_t,ct,wav(hood(181,190),4,7,0),a,b,20,22,4.2,rmean=74,fade=1.6)
for a,b in((58,124),(236,302)):
    F+=hem(tor,flow_t,ct,142,a+(14 if a<100 else 0),b-(14 if a>100 else 0),17,19,3.6,rmean=74)

for a,b in((112,138),(222,248)): F+=hem(tor,flow_t,ct,103,a,b,16,17,5,rmean=66,fade=1)
F+=hem(tor,flow_t,ct,86,140,220,16,14,3.6,rmean=60); F+=hem(tor,flow_t,ct,wav(hood(76,74),1,9),96,264,15,12,4.6,rmean=52)
# belly point
for x,z,L,w in[(0,62,17,5.6),(-7,63.5,15,5),(7.5,63.5,15,5),(-14,66,14,4.6),(14.5,66,14,4.6),(-21,69,13,4.4),(21,69,13,4.4),(-3.5,64,12,4),(4,64,12,4)]:
    for y in(-9,8): F.append(tuft(tor,lambda p:nrm(np.stack([-p[...,0]*.03,-(p[...,1])*.012,-1+0*p[...,0]],-1)),(x+rng.uniform(-1,1),y,z),L,w,1.8,rng.uniform(-1,1)))
# front: pec hem over the belly, and the ruff that frames the mask
for a,b in(): F+=hem(tor,flow_t,ct,lambda p:172+10*S(35,72,min(p,360-p)),a,b,15,17,2.4,rmean=70)
for a,b in(): F+=hem(tor,flow_t,ct,212,a,b,22,22,2.0,rmean=74)
OUT['torso']=F
# arm: axis drifts outward toward the cuff
ca=lambda z:A([np.interp(z,[130,168,200,240,275],[114.5,112,100,84,80]),np.interp(z,[130,168,200,240],[4,11,7,3]),0]); G=[]; f=S2.arm
G+=hem(f,flow_a,ca,249,60,146,14,22,4.2,rmean=32); G+=hem(f,flow_a,ca,229,60,160,14,24,4.2,rmean=33)
G+=hem(f,flow_a,ca,lambda p:208+4*np.sin(np.radians(p*3)),66,150,16,24,2.6,rmean=32,fade=2); G+=hem(f,flow_a,ca,lambda p:177+4*np.cos(np.radians(p-90)),56,186,16,20,4.6,rmean=33)
cuff=lambda p:np.interp(p%360,[0,60,95,150,200,270,310,360],[136.5,138,143,131,127,130.5,133,136.5])
def cufff(P):
    d=ell(P,(112,11,167),(30.5,32,34),rot(-8,-10,0)); return smin(d,cone(P,(113,8,158),(114.5,3,118),29.8,25.5),5)
G+=hem(cufff,flow_a,ca,lambda p:cuff(p)-2,0,360,15.5,23,1.8,rmean=28,closed=True,cover=1.8,under=-3.5,ampl=(.7,1.15))
OUT['arm']=G
cl=lambda z:A([np.interp(z,[25,50,82],[54.5,56,54]),np.interp(z,[25,50,82],[8,1,-4]),0]); G=[]; f=S2.leg
G+=hem(f,flow_l,cl,70,64,176,16,19,3.4,rmean=36); G+=hem(f,flow_l,cl,46,52,190,15,16,3.4,rmean=30)
def legc(P): return cone(P,(54.5,3,50),(54.5,10,8),25.8,23.8)
G+=hem(legc,flow_l,cl,lambda p:22.2+1.2*np.sin(np.radians(p*4)),0,360,9.5,11.5,1.0,rmean=24,closed=True,cover=2.3,under=-3.5,bow=.5)
OUT['leg']=G
pickle.dump(OUT,open(W+'parts.pkl','wb'))
for k,v in OUT.items(): print(k,len(v),'tris',sum(2*len(p['q']) for p in v))
