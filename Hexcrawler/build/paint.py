"""Hand-paint style colour maps. Every texel knows its place on the body, so lines and spots cross UV seams cleanly.
usage: python paint.py body|skull|shell|legF [size]"""
import numpy as np, sys, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, distance_transform_edt as edt
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); W=H+'/../.work/'; TX=H+'/../textures/'
from sdf import *; import skull as K, geo as G
SM=G.SM; nz=G.nz; NAME=dict(body='Body',skull='Skull',shell='Shell',legF='Leg')
rs=np.random.RandomState(4); V3=[gf(rs.rand(48,48,48),1.0,mode='wrap') for _ in range(4)]; V3=[(v-v.mean())/v.std() for v in V3]
def noise(p,s,i=0): return mc(V3[i],(p/s).T%48,order=1,mode='wrap')
def ramp(t,c):
    t=np.clip(t,0,1); x=[a for a,_ in c]; v=A([b for _,b in c],float); return np.stack([np.interp(t,x,v[:,i]) for i in range(3)],-1)
def cel(t,n,soft=.3): q=t*n; f=np.floor(q); return (f+SM(.5-soft,.5+soft,q-f))/n
def mix(a,b,k): return a*(1-k[:,None])+A(b,float)*k[:,None]
SHELL=[(0,(22,29,29)),(.2,(42,53,53)),(.4,(64,78,74)),(.58,(86,102,95)),(.76,(108,126,116)),(.9,(134,151,139)),(1,(160,175,161))]
BELLY=[(0,(34,38,33)),(.25,(70,75,65)),(.5,(98,104,90)),(.75,(122,127,110)),(1,(152,155,134))]
CHEST=[(0,(24,30,29)),(.22,(48,58,55)),(.42,(70,82,75)),(.6,(92,105,95)),(.8,(116,129,115)),(1,(146,157,140))]
NECK=[(0,(17,22,23)),(.3,(34,42,43)),(.6,(54,65,64)),(1,(86,100,96))]
RED=[(0,(56,24,19)),(.3,(106,51,39)),(.55,(155,80,61)),(.8,(187,106,83)),(1,(212,138,112))]
BONE=[(0,(44,38,31)),(.2,(112,101,85)),(.4,(165,154,135)),(.58,(203,194,176)),(.74,(226,219,204)),(.88,(240,235,223)),(1,(250,248,240))]
INK=(17,20,20)
def raster(uv,T,R,AT):
    out=np.zeros((R,R,AT.shape[2]),np.float32); m=np.zeros((R,R),bool)
    for t in range(len(uv)):
        p=uv[t]; x0,y0=np.maximum(np.floor(p.min(0)-.6).astype(int),0); x1,y1=np.minimum(np.ceil(p.max(0)+.6).astype(int),R-1)
        if x1<x0 or y1<y0: continue
        a,b,c=p; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; w0=1-w1-w2; e=.35/max(1,np.sqrt(abs(d))); i=(w0>=-e)&(w1>=-e)&(w2>=-e)
        if i.any(): yy,xx=np.where(i); out[yy+y0,xx+x0]=np.stack([w0,w1,w2],-1)[i]@AT[t]; m[yy+y0,xx+x0]=True
    return out,m
def texels(n,R,probe=False):
    from pack import loops
    V,N,AT,PT,F,UV=loops(n); T=[];L=[];FI=[];k=0
    for fi,f in enumerate(F):
        for j in range(1,len(f)-1): FI.append(fi); T.append((f[0],f[j],f[j+1])); L.append((k,k+j,k+j+1))
        k+=len(f)
    T,L,FI=A(T),A(L),A(FI); at=np.concatenate([V[T],N[T],AT[T],np.repeat(PT[T[:,0]][:,None,None],3,1)],-1); uv=UV[L]*R; o,m=raster(uv,T,R,at); c=np.clip(uv.mean(1).astype(int),0,R-1); ua=np.abs((uv[:,1,0]-uv[:,0,0])*(uv[:,2,1]-uv[:,0,1])-(uv[:,2,0]-uv[:,0,0])*(uv[:,1,1]-uv[:,0,1]))/2; bad=(np.linalg.norm(o[c[:,1],c[:,0],:3]-V[T].mean(1),axis=1)>4)&(2*ua/np.linalg.norm(uv-np.roll(uv,1,axis=1),axis=-1).max(1)>1.5); print(n,'overlapping triangles',bad.sum(),flush=True)
    if probe: return FI[bad]
    assert bad.sum()==0,'uv overlap'; return o,m
def light(N,d=(-.38,-.50,.78),wrap=.35):
    l=nz(A(d,float)); a=(N@l+wrap)/(1+wrap); return np.clip(a,0,1)
def poly2(p,l):
    """distance to a polyline in 2D, and running parameter"""
    l=A(l,float); d=np.full(len(p),1e9)
    for a,b in zip(l[:-1],l[1:]): e=b-a; h=np.clip(((p-a)@e)/(e@e),0,1); d=np.minimum(d,np.linalg.norm(p-a-h[:,None]*e,axis=1))
    return d
def onsurf(d,u,v,N,iu,iv,lo=.22):
    """turn a distance measured in a flat projection into distance along the surface, so lines keep their width on steep flanks"""
    e=.12; g=np.zeros_like(N); g[:,iu]=(d(u+e,v)-d(u-e,v))/(2*e); g[:,iv]=(d(u,v+e)-d(u,v-e))/(2*e); g=nz(g); return d(u,v)/np.maximum(np.sqrt(np.clip(1-(N*g).sum(1)**2,0,1)),lo)
def curve(l,n=6):
    """rounded version of a sketched polyline"""
    from scipy.interpolate import CubicSpline
    l=A(l,float)
    if len(l)<4: return l
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))]; return CubicSpline(s,l)(np.linspace(0,s[-1],n*len(l)))
def strokes(P,N,ax,s=5.,i=0):
    """dry-brush streaks: noise stretched along a direction field"""
    a=nz(A(ax,float) if np.ndim(ax)>1 else np.broadcast_to(A(ax,float),P.shape)); q=sum(noise(P+a*k,s*.33,i) for k in np.linspace(-s,s,7))/7; return np.clip(q*2.0,-1.6,1.6)
# ------------------------------------------------------------------ shell
yz=lambda X,Y:(X/8-108,173-Y/8)
SPOT={10:[(710,325,68,36,-12),(842,346,33,17,15),(725,381,26,13,-18)],11:[(1040,370,44,33,-10),(1036,426,18,11,0)],12:[(1228,292,78,42,-28),(1249,362,23,15,-20)],13:[(1468,222,78,39,-5),(1465,301,28,14,-10)],14:[(1692,248,60,30,12),(1675,313,21,12,8)],15:[(1868,330,49,23,33)]}
def shell(P,N,at,pt,ao):
    s,b,dl=at.T; Y=np.abs(P[:,0]); Q=np.stack([Y,P[:,1],P[:,2]],-1); L=.5*light(N)+.5*light(N*[-1,1,1]); plate=(pt>=10)&(pt<18); lip=(pt>=20); bel=pt==18
    arc=nz(np.cross(N,np.broadcast_to(A([0,1.,0]),N.shape)))*np.sign(P[:,:1]+1e-6)
    t=.30+.44*L+.30*(ao-.55); t=t+.050*noise(Q,9,0)+.045*strokes(Q,N,arc,6,1)
    t=t+.055*np.sin(np.pi*np.clip(s,0,1))-.075*SM(.62,.97,s)                                    # each plate falls off towards the next
    t=t-.12*SM(.55,.95,np.abs(b))+.10*np.exp(-((np.abs(b)-.30-.05*noise(Q,14,2))/.10)**2)*SM(.08,.3,s)*SM(.95,.6,s)
    t=cel(np.clip(t,0,1),7,.36)*.6+np.clip(t,0,1)*.4
    bev=np.exp(-((dl-2.5)/.85)**2)*(.10+.20*SM(.55,.9,np.abs(b))); gro=np.exp(-((dl-4.7)/1.0)**2)*.085; t=t+bev-gro
    col=ramp(t,SHELL); blue=SM(.5,1,np.abs(b))*.5; col=col*(1-blue[:,None]*.35)+col*A([.86,1.0,1.10])*(blue[:,None]*.35)
    for k,l in SPOT.items():
        m=pt==k
        if not m.any(): continue
        p=np.stack([P[m,1],P[m,2]],-1); wob=noise(Q[m],4.2,1)*.10+noise(Q[m],8,3)*.08; c=np.full(m.sum(),9.)
        for X,Yy,rx,ry,ang in l:
            y0,z0=yz(X,Yy); a=np.radians(-ang); u=p-[y0,z0]; e=u@A([np.cos(a),np.sin(a)]); f=u@A([-np.sin(a),np.cos(a)]); c=np.minimum(c,np.hypot(e/(rx/8),f/(ry/8))+wob*(1 if rx>30 else .5))
        in_=SM(1.05,.95,c); rim=np.exp(-((c-1.0)/.07)**2)*.25; sh=.62+.75*(t[m]-.42); sc=ramp(sh,[(0,(96,44,28)),(.35,(143,73,46)),(.62,(182,100,65)),(.85,(202,123,86)),(1,(222,146,110))]); fade=.92 if k<15 else .55
        cm=col[m]; cm=cm*(1-rim[:,None]); cm=cm*(1-(in_*fade)[:,None])+sc*(in_*fade)[:,None]; col[m]=cm
    edge=SM(1.15,.35,dl)*plate; col=mix(col,INK,edge*.88)
    # belly
    t=.40+.30*light(N,(-.2,-.2,.55),.9)+.34*(ao-.5)+.16*np.clip((at[:,2]-1)/7,0,1)+.05*noise(Q,8,0)+.05*strokes(Q,N,arc,6,2); t=t-.10*SM(92,70,P[:,2]); t=cel(np.clip(t,0,1),6,.36)*.6+np.clip(t,0,1)*.4+.10*np.exp(-((at[:,2]-1.9)/.7)**2)
    cb=mix(ramp(t,BELLY),INK,.80*SM(.62,.25,at[:,2])); col=np.where(bel[:,None],cb,col)
    col=np.where(lip[:,None],mix(ramp(np.full(len(P),.10),SHELL),INK,SM(.2,.9,s)*.5),col); return col
# ------------------------------------------------------------------ thorax, neck, hips
bx=lambda u:(A(u,float)-1117)/8.46; bz=lambda v:61-(A(v,float)-348)/8.46
def B(l): l=A(l,float); return np.stack([bx(l[:,0]),bz(l[:,1])],-1)
FRONT=[B(l) for l in ([(1117,205),(1117,160)],[(1117,160),(1165,130),(1205,112),(1300,72),(1370,40)],[(1245,280),(1290,262),(1335,232),(1372,205),(1440,170)],[(1262,410),(1310,402),(1360,385),(1410,368),(1500,330)],[(1117,520),(1160,512),(1212,486),(1248,430),(1262,410)],[(1117,520),(1117,576)])]
FRONT_=[curve(l) for l in FRONT]; KEEL_=curve(B([(1117,576),(1175,560),(1230,540),(1290,523),(1345,503),(1410,464),(1500,414)])); REAR_=curve([(0,40),(12,41.5),(24,47),(36,57),(44,66)])
def body(P,N,at,pt,ao):
    x,y,z=P.T; ax=np.abs(x); Q=np.stack([ax,y,z],-1); L=.5*light(N)+.5*light(N*[-1,1,1]); t=.22+.44*L+.40*(ao-.3)+.055*noise(Q,9,0)+.04*strokes(Q,N,(0,.2,1),5,1); t=t-.10*SM(56,34,z)
    # seams: front plates, radiating seams on the flanks, chevrons behind
    rt=np.abs(y)/(ax+2); lo_=.20*SM(56,46,z); fr=SM(-6,-14,y)*SM(.50,.72,rt-lo_); p=np.stack([ax,z],-1); Na=N*np.stack([np.where(x<0,-1.,1.),*np.ones((2,len(x)))],-1); pl=lambda l:(lambda u,v:poly2(np.stack([u,v],-1),l)); d=np.min([onsurf(pl(l),ax,z,Na,0,2) for l in FRONT_],0)+.10*noise(Q,2.5,1); d=d+(1-fr)*1.1+(fr<=0)*9
    r2=np.hypot(y-G.SIDE[0],z-G.SIDE[1]); an=np.degrees(np.arctan2(z-G.SIDE[1],y-G.SIDE[0])); fl=SM(.66,.48,rt)*SM(16,20,ax); 
    ds=np.full(len(P),9.)
    for a0 in(-160,-118,-72,-28): k=np.radians(((an-a0+180)%360)-180)+.0016*(r2-16)*np.sin(a0); ds=np.where((np.abs(k)<1)&(r2>15.4),np.minimum(ds,np.abs(k)*r2),ds)
    ds=ds+(1-fl)*1.1+(fl<=0)*9; r1=np.hypot(x,z-G.HOLE[1]+1.6); bk=SM(8,16,y)*SM(.50,.72,rt-lo_); ab=np.degrees(np.arctan2(z-61,ax)); db=np.full(len(P),9.)
    for a0 in(28,-14): k=np.radians(ab-a0-.35*(r1-18)); db=np.where(r1>19,np.minimum(db,np.abs(k)*r1),db)
    db=np.where(r1>19,np.minimum(db,onsurf(pl(REAR_),ax,z,Na,0,2)),db); db=db+(1-bk)*1.1+(bk<=0)*9; dk=onsurf(pl(KEEL_),ax,z,Na,0,2)+.10*noise(Q,2,1)+3*SM(-6,-1,y)+9*(y>-1); dd=np.minimum(np.minimum(d,dk),np.minimum(ds,db)+4*SM(-.84,-.95,N[:,2]))
    t=cel(np.clip(t,0,1),6,.36)*.6+np.clip(t,0,1)*.4; t=t+.17*np.exp(-((dd-1.35)/.42)**2)-.035*np.exp(-((dd-3.2)/1.1)**2); t=t+.075*SM(3,8,dd)*SM(118,95,z)
    # collars and bores
    mf=(np.abs(y)>14)&(ax<27); bore=(r1-(G.rf(y)+.0)<1.1)&(ax<20); side=(r2-(G.rs(x))<1.0)&(ax>13); c1=np.where(mf,np.abs(r1-20.7),9); t=t+.13*np.exp(-(c1/.7)**2); col=ramp(t,CHEST); cool=SM(70,38,z)[:,None]; col=col*(1-cool*A([.13,.04,-.04])); col=mix(col,INK,.86*SM(.62,.22,dd))
    k1=np.where(mf&(N[:,1]*np.sign(y)>-.2),SM(19.3,18.8,r1),0); th=np.arctan2(z-61,x); tb=.42-.16*np.sin(th)+.30*(ao-.35)+.05*noise(Q,6,2); ring=ramp(tb,NECK); col=col*(1-k1[:,None])+ring*k1[:,None]; col=mix(col,INK,np.where(mf,.85*np.exp(-((r1-19.2)/.42)**2),0))
    dep=np.clip(1-np.abs(y)/40,0,1); tb=.34-.13*np.sin(th)-.10*dep+.045*noise(P*[1,.2,1],3.5,1); cb=ramp(cel(np.clip(tb,0,1),6,.42),NECK); col=np.where(bore[:,None],cb,col); t2=np.arctan2(z-G.SIDE[1],y); cs=ramp(np.clip(.38-.14*np.sin(t2)+.045*noise(P*[.2,1,1],3.5,1)-.10*np.clip(1-ax/36,0,1),0,1),NECK); col=np.where((side&~bore)[:,None],cs,col)
    ms=ax>24; col=mix(col,INK,np.where(ms,.85*np.exp(-((r2-14.6)/.42)**2),0)); col=col*(1-.45*SM(96,112,z))[:,None]
    # neck rings
    s,phi=at[:,0],at[:,1]; tn=.30+.38*light(N,(-.3,-.35,.8),.5)+.25*(ao-.4)+.04*noise(P,6,0)+.10*np.exp(-((s-.22)/.09)**2)-.10*SM(.6,1,s); cn=mix(ramp(np.clip(tn,0,1),NECK),INK,.85*(SM(.05,-.02,s)+SM(.90,.98,s))); col=np.where(((pt>=1)&(pt<=3))[:,None],cn,col)
    # hip cups
    a=s; th=.42+.36*light(N,(-.1,-.35,.85),.6)+.22*(ao-.4)+.04*noise(P,3,0)+.12*np.exp(-((a-.45)/.10)**2); ch=mix(ramp(cel(np.clip(th,0,1),6,.4),RED),(46,20,16),.8*SM(.82,.97,a)+.7*SM(.17,.08,a)); return np.where((pt==5)[:,None],ch,col)
# ------------------------------------------------------------------ skull
def skull(P,N,at,pt,ao):
    x,y,z=P.T; ax=np.abs(x); Q=np.stack([ax,y,z],-1); Nn=N+.10*np.stack([noise(P,7,i) for i in(0,1,2)],-1); L=light(nz(Nn),(-.42,-.62,.66),.35); L=.6*L+.4*light(nz(Nn*[-1,1,1]),(-.42,-.62,.66),.35)
    t=.305+.52*L+.42*(ao-.70)-.13*SM(-.10,-.55,N[:,2])*SM(9,13,ax)*SM(101,105,z)*SM(116,112,z)+.035*noise(P,11,0)+.018*strokes(P,N,(.2,.3,1),4,1); t=cel(np.clip(t,0,1),8,.30)*.55+np.clip(t,0,1)*.45
    tp=K.D['temp'](y,z)+.18*noise(P,2.2,1); side=SM(12,17,ax)*SM(.15,.4,np.abs(N[:,0])); ins=SM(.3,-.3,tp)*side; t=t-ins*(.145-.075*SM(-2.5,-7,tp+1.6*noise(P,6,2)))
    fr=SM(-68,-76,y)*SM(.0,.2,-N[:,1]); f=lambda d,w:np.exp(-(d/w)**2); X,Z=x,z
    # socket surroundings
    ex=np.where(x>0,-x,x); de=np.where(y>-73,9,K.D['eye'](ex,z)); de=np.minimum(de,np.where(ax>13,K.ORB(y,z),9)); low=SM(118,113,z); t=t-fr*.09*SM(2.4,.2,de)*(de>-.3); t=t-fr*.10*f(de-1.35-.35*low,.24)*low*SM(4,8,ax)
    t=t-fr*SM(.45,.72,-N[:,1])*.18*f(onsurf(K.D['nose'],X,Z,N,0,2)-.1,.55); t=t-.11*SM(2.6,1.9,ax)*0
    br=SM(1.9,3.4,ax)*SM(7.5,4.6,ax)*SM(119.4,117,z)*SM(105,107,z); t=t-fr*.12*br                                   # shaded flanks of the nose
    t=t-fr*.14*np.exp(-((z-89.9)/.9)**2)*SM(7.4,5,ax); up=K.D['lip'](x,z); ab=SM(0,.4,z-(94.8-.011*ax**2)); t=t-fr*.13*ab*SM(1.7,1.1,up)*SM(10.5,8,ax)
    t=t-fr*.13*SM(82.6,80.4,z); col=ramp(t,BONE)
    ln=lambda d,w,k:mc_(d,w,k)
    def mc_(d,w,k): return k*np.exp(-(d/w)**2)
    fc=SM(.12,.38,-N[:,1]); on=lambda d:onsurf(d,X,Z,N,0,2)
    k=np.zeros(len(P)); wv=.12*noise(P,1.6,3)
    k=np.maximum(k,fr*mc_(on(K.D['lip'])*(1+.07*ax),.34,.95)); 
    for d in K.D['crack']: k=np.maximum(k,fr*mc_(on(d)+wv,.17,.90))
    for i,d in enumerate(K.D['frown']): k=np.maximum(k,fr*mc_(d(X,Z),.20,.55*SM(133,126,z)))
    for d in K.D['fold']: k=np.maximum(k,fr*mc_(d(X,Z),.17,.34))
    k=np.maximum(k,fr*SM(6.4,5.6,ax)*SM(.45,.72,-N[:,1])*mc_(on(K.D['nose']),.21,.70)); k=np.maximum(k,SM(3.0,4.2,ax)*SM(9,7.5,ax)*(y<-87)*SM(.92,.75,-N[:,1])*mc_(onsurf(lambda u,v:poly2(np.stack([u,v],-1),curve([(-93.6,108.7),(-91.6,108.1),(-90.3,106.8),(-90.0,105.2),(-90.6,103.8),(-92.2,102.8)])),y,z,N,1,2),.20,.55)); k=np.maximum(k,side*mc_(tp,.24,.80*SM(151,146,z))); k=np.maximum(k,fr*mc_(de-1.35-.35*low,.17,.40)*low*SM(5,9,ax)*0)
    d1=K.D['cheek'](y,z); d2=K.D['cheek2'](y,z); sd=SM(9,13,ax); t_=np.exp(-(np.clip(d1,0,9)/1.5)**2)*sd*SM(.1,.4,np.abs(N[:,0])); col=col*(1-.18*t_)[:,None]; col=mix(col,(46,38,30),np.clip(k,0,1))
    # sockets: near black, faintly warm at the bottom
    depth=K.base(x,y,z); dark=np.maximum.reduce([SM(-.5,-1.7,depth)*SM(.25,-.05,de)*(y<-68),SM(-.4,-1.5,depth)*SM(.45,.05,d1)*sd,SM(-.3,-1.2,depth)*SM(.5,.1,d2)*sd]); g=.5+.5*np.clip((116-z)/6,-1,1); sock=A([66,58,48.])+g[:,None]*A([30,25,18.])+3*noise(P,3,0)[:,None]; sock=np.where((ax>10)[:,None]&(z<110)[:,None],A([72,63,52.]),sock); col=col*(1-dark[:,None])+sock*dark[:,None]
    eg=np.exp(-((de+.05)/.28)**2)*fr*(y<-70); col=mix(col,(40,33,26),.75*eg*(1-dark))
    # horn
    a,b,c=at.T; th=.46+.30*L+.10*np.sin(a*np.pi)-.115*(c>0)+.10*np.exp(-((b-.06)/.05)**2)*(c<0); g=noise(np.stack([b*17,a*3.2,c*3],-1),1.0,2); th=th-.085*np.clip(np.abs(g)*1.5-.55,0,1.2)*SM(.0,.2,b)+.03*g-.10*SM(.72,1,b)+.12*(ao-.7); th=cel(np.clip(th,0,1),8,.32)*.6+np.clip(th,0,1)*.4; ch=ramp(th,BONE); ch=mix(ch,(60,50,40),.55*SM(.45,1.4,g)*SM(.18,.35,b)*SM(.9,.7,b)*SM(.95,.6,a)*.7); return np.where((pt==1)[:,None],ch,col)
# ------------------------------------------------------------------ leg
def leg(P,N,at,pt,ao):
    t0,ph,cap=at.T; ph=np.angle(np.exp(1j*ph)); q=np.cos(ph); r=np.zeros(len(P)); u=np.stack([np.cos(ph)*7,np.sin(ph)*7,t0*40+pt*60],-1); col=np.zeros((len(P),3)); n0,n1=noise(u,8,0),noise(u,3.5,1); st=np.clip(sum(noise(u+A([0,0,k]),2.2,2) for k in np.linspace(-7,7,9))/9*2,-1.5,1.5); ap=np.abs(ph)
    seg=(pt>=30)&(pt<34); w=.16*np.sin(t0*5+pt)+.10*n0
    t=.52+.10*q+.24*(ao-.5)+.05*n0+.05*st; t=t-.24*SM(-.12,-.30,q+w); t=t+.12*np.exp(-((ap-.62-.12*np.sin(t0*3.1))/.20)**2)*SM(.05,.2,t0)*SM(.92,.6,t0)-.045*np.exp(-((ap-.98)/.13)**2); t=t+.07*np.exp(-(ap/.10)**2)*SM(.1,.3,t0)*SM(.9,.7,t0)
    t=t+.075*(np.exp(-((t0-.075)/.022)**2)+np.exp(-((t0-.925)/.022)**2)); t=cel(np.clip(t,0,1),7,.33)*.6+np.clip(t,0,1)*.4; c=ramp(t,SHELL)
    hi=A([[.0,.55],[.42,.55],[.10,.75],[.12,.62]]); s0=np.where(pt==30,0,np.where(pt==31,.42,np.where(pt==32,.10,.12))); s1=np.where(pt==30,.5,np.where(pt==31,.55,np.where(pt==32,.78,.62))); wm=np.clip(s1*SM(.70,.97,t0+.03*n1)+s0*SM(.26,.04,t0+.03*n1),0,1)*(.35+.65*SM(-.35,.3,q)); warm=ramp(np.clip(t+.02,0,1),[(0,(34,24,21)),(.3,(80,56,46)),(.55,(130,92,70)),(.8,(158,118,90)),(1,(182,146,116))]); c=c*(1-(wm*.66)[:,None])+warm*(wm*.66)[:,None]
    e=np.minimum(np.where(pt==30,1,t0),1-t0); c=mix(c,INK,.88*SM(.034,.012,e)); c=np.where((cap>.4)[:,None],A([24,24,23.]),c); col=np.where(seg[:,None],c,col)
    d=(pt>=40)&(pt<44); a=t0; tr=.56+.24*q+.18*(ao-.35)+.04*n1; tr=tr+.10*np.exp(-((a-.45)/.13)**2); c=ramp(cel(np.clip(tr,0,1),6,.4),RED); c=mix(c,(40,17,14),.80*(SM(.24,.14,a)+SM(.76,.86,a))); col=np.where(d[:,None],c,col)
    f=pt==44; tf=.60-.42*SM(.35,1,a)+.10*q*SM(1,.3,a)+.22*(ao-.45)+.05*noise(P,4,0); c=ramp(cel(np.clip(tf,0,1),6,.4),RED); col=np.where(f[:,None],c,col)
    cl=pt>=45; tc=.42+.24*q+.05*n0+.05*st+.16*(ao-.5)+.12*np.exp(-((ap-.55)/.22)**2)*SM(.22,.4,a)*SM(.95,.7,a)-.14*SM(.72,1,a); tc=cel(np.clip(tc,0,1),7,.33)*.6+np.clip(tc,0,1)*.4; c=ramp(tc,SHELL); c=mix(c,INK,.6*SM(.16,.10,a)); col=np.where(cl[:,None],c,col); return col
if __name__=='__main__':
    n=sys.argv[1]; R=int(sys.argv[2]) if len(sys.argv)>2 else 2048; o,m=texels(n,R); q=o[m].astype(float); ao=np.load(W+'ao_'+n+'.npy'); k=R//ao.shape[0]; cv=m[:ao.shape[0]*k,:ao.shape[1]*k].reshape(ao.shape[0],k,ao.shape[1],k).all((1,3)); ii=edt(~cv,return_distances=False,return_indices=True); ao=ao[ii[0],ii[1]]; ao=gf(ao*cv,1.0)/np.maximum(gf(cv*1.,1.0),1e-3)*cv+ao*(~cv); ao=ao[ii[0],ii[1]]; yy,xx=np.where(m); a=mc(ao,[(yy+.5)*1024/R-.5,(xx+.5)*1024/R-.5],order=1,mode='nearest'); f=dict(body=body,skull=skull,shell=shell,legF=leg)[n]
    pt=np.round(q[:,9]); c=np.concatenate([f(q[i:i+400000,:3],nz(q[i:i+400000,3:6]),q[i:i+400000,6:9],pt[i:i+400000],a[i:i+400000]) for i in range(0,len(q),400000)]); im=np.zeros((R,R,3)); im[m]=np.clip(c,0,255)
    ix=edt(~m,return_distances=False,return_indices=True); im=im[ix[0],ix[1]]; os.makedirs(TX,exist_ok=True); Image.fromarray(im[::-1].round().astype(np.uint8)).save(TX+f'Hexcrawler_{NAME[n]}_Color.png',optimize=True); print(n,'painted',round(m.mean(),2))
