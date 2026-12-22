"""Hand-paint style texture painter: every texel knows its 3D position, so strokes cross UV seams cleanly.
usage: 07_paint.py group...  -> textures/Luremaw_<Group>_Color.png"""
import numpy as np, sys, os, importlib
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, distance_transform_edt as edt
from scipy.spatial import cKDTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *
D=os.path.dirname(os.path.abspath(__file__))+'/../'; W=D+'.work/'
S2=importlib.import_module('02_sculpt')
NAME=dict(torso='Body',arm='Arm',leg='Leg',hand='Hand',foot='Foot',mask='Mask',teeth='Teeth',eyes='Eyes',lure='Lure')
RES=dict(torso=2048,arm=1024,leg=1024,hand=1024,foot=1024,mask=2048,teeth=1024,eyes=256,lure=1024)
SM=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def tri(q):
    lv,ls=q['lv'],q['ls']; T=[];F=[]
    for i,(a,b) in enumerate(zip(ls[:-1],ls[1:])):
        for k in range(a+1,b-1): T.append((a,k,k+1)); F.append(i)
    return A(T),A(F)
def raster(uv,T,R,attrs,depth=None):
    """barycentric rasteriser. uv in pixels (T,3,2); attrs (T,3,k); optional depth test (smaller wins)"""
    H,Wd=R; k=attrs.shape[2]; out=np.zeros((H,Wd,k),np.float32); m=np.zeros((H,Wd),bool); zb=np.full((H,Wd),1e9,np.float32)
    for t in range(len(uv)):
        p=uv[t]; x0,y0=np.floor(p.min(0)-.6).astype(int); x1,y1=np.ceil(p.max(0)+.6).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,Wd-1),min(y1,H-1)
        if x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); a,b,c=p; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; w0=1-w1-w2
        e=0.02 if depth is not None else .35/max(1,np.sqrt(abs(d))); i=(w0>=-e)&(w1>=-e)&(w2>=-e)
        if not i.any(): continue
        B=np.stack([w0,w1,w2],-1)[i]; val=B@attrs[t]; yy,xx=np.where(i); yy+=y0; xx+=x0
        if depth is not None:
            z=B@depth[t]; ok=z<zb[yy,xx]; yy,xx,val,z=yy[ok],xx[ok],val[ok],z[ok]; zb[yy,xx]=z
        out[yy,xx]=val; m[yy,xx]=True
    return out,m,zb
rs=np.random.RandomState(11); V3=[gf(rs.rand(64,64,64),1.0,mode='wrap') for _ in range(3)]; V3=[(v-v.mean())/v.std() for v in V3]
def noise(p,s,i=0): return mc(V3[i],(p/s*1.).reshape(-1,3).T%64,order=1,mode='wrap').reshape(p.shape[:-1])
def ramp(t,stops):
    t=np.clip(t,0,1); x=[a for a,_ in stops]; c=A([b for _,b in stops],float); return np.stack([np.interp(t,x,c[:,i]) for i in range(3)],-1)
def cel(t,n=6,soft=.35):                               # soft posterise: flat painted planes with short blends
    q=t*n; f=np.floor(q); r=q-f; return (f+SM(.5-soft,.5+soft,r))/n
# ---------------------------------------------------------------- reference projection with depth test
VIEW=None
def views():
    global VIEW
    if VIEW: return VIEW
    c=W+'views.npz'; Q={}
    if os.path.exists(c): z=np.load(c); Q={n:(z[n+'_z'],z[n+'_c'],z[n+'_m']) for n in('front','side','back')}
    else:
        G=[]
        for g in('torso','arm','leg','hand','foot','mask','lure'):
            q=np.load(W+'low_'+g+'.npz'); T,_=tri(q); P=q['v'][q['lv'][T]]; G.append(P)
            if g in('arm','leg','hand','foot'): G.append(P*[-1,1,1])
        P=np.concatenate(G)
        for n,ax,sg,col,dax,ds in(('front',0,1,159.5,1,1),('side',1,1,179.,0,-1),('back',0,-1,158.5,1,-1)):
            im=A(Image.open(D+f'ref/{n}.png').convert('RGBA')).astype(np.float32); h,w=im.shape[:2]; S=2
            uv=np.stack([(col+sg*P[...,ax]+.5)*S,(389-P[...,2]+.5)*S],-1); _,m,z=raster(uv,None,(h*S,w*S),np.zeros((len(P),3,1)),P[...,dax]*ds)
            a=im[...,3]>0; core=edt(a)>2.2
            # ink removal: the darkest thin lines are replaced by their neighbourhood before blurring
            L=im[...,:3].mean(-1); loc=gf(np.where(core,L,0),3)/np.maximum(gf(core*1.,3),1e-3); keep=core&(L>loc*.70)
            num=np.stack([gf(np.where(keep,im[...,i],0),1.15) for i in range(3)],-1); den=gf(keep*1.,1.15)[...,None]; Q[n]=(z,num/np.maximum(den,1e-3),gf(keep*1.,1.6))
        np.savez(c,**{n+k:v for n,q in Q.items() for k,v in zip(('_z','_c','_m'),q)})
    VIEW=Q; return Q
def project(P,N,mirror=True):
    """colour and confidence seen from the sheet; symmetric groups average both sides"""
    acc=np.zeros(P.shape); wt=np.zeros(P.shape[0])
    for n,ax,sg,col,dax,ds,nv in(('front',0,1,159.5,1,1,A([0,-1,0])),('side',1,1,179.,0,-1,A([1,0,0])),('back',0,-1,158.5,1,-1,A([0,1,0]))):
        z,c,m=views()[n]
        for s in((1,-1) if mirror and n!='side' else (1,)):
            p=P*[s,1,1] if n!='side' else np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],-1); nn=N*[s,1,1] if n!='side' else np.stack([N[:,0]*np.sign(P[:,0]),N[:,1],N[:,2]],-1)
            u=col+sg*p[:,ax]; v=389-p[:,2]; vis=mc(z,[v*2+.5,u*2+.5],order=0,mode='nearest'); ok=(p[:,dax]*ds<vis+3.0)
            w=SM(.30,.80,nn@nv)*ok*mc(m,[v,u],order=1,mode='constant'); col_=np.stack([mc(c[...,i],[v,u],order=1,mode='nearest') for i in range(3)],-1); acc+=col_*w[:,None]; wt+=w
    return acc/np.maximum(wt,1e-4)[:,None],np.clip(wt,0,1)
# ---------------------------------------------------------------- fur
FUR=[(0,(30,28,19)),(.16,(45,42,29)),(.32,(60,56,40)),(.5,(77,73,51)),(.66,(91,87,60)),(.82,(108,104,71)),(1,(132,128,90))]
def furpaint(P,N,att,kind,ao,flow,sgn,dens):
    d=flow(P); d=nrm(d-N*(d*N).sum(-1,keepdims=True)); b=np.cross(N,d)
    lig=nrm(A([-.25,-.55,.8])); l=np.clip(N@lig,-1,1); lx=np.clip((N*[-1,1,1])@lig,-1,1); l=.5*(l+lx) if sgn else l
    t=.45+.20*l+.24*(ao-.62)+.05*noise(P,13,0)
    # painted locks: leaf strokes laid like shingles along the fur flow
    r=np.random.RandomState(5); k=r.choice(len(P),min(dens,len(P)),replace=False); c=P[k]; dc=d[k]; bc=b[k]; L=r.uniform(13,27,len(k)); w=r.uniform(1.6,3.9,len(k)); q=r.uniform(-1,1,len(k)); lean=r.uniform(-.18,.18,len(k))
    patch=noise(c,17,1); amp=np.where(q>0,.35+1.25*np.clip(patch,0,1.5),.7)*.125; q=np.sign(q)*(.35+.65*np.abs(q)); best=np.full(len(P),-1.); add=np.zeros(len(P))
    dist,idx=cKDTree(c+dc*L[:,None]*.5).query(P,k=9,workers=4)
    for j in range(9):
        i=idx[:,j]; v=P-c[i]; a=(v*dc[i]).sum(-1)/L[i]; e=(v*bc[i]).sum(-1)-lean[i]*a*L[i]; h=np.abs((v*N).sum(-1))<6
        hw=w[i]*np.clip(1-a,0,1)**.8*SM(-.02,.3,a)**.5; ins=SM(0,.45,hw-np.abs(e))*(a>0)*(a<1)*h; val=q[i]*amp[i]*ins*SM(0,.55,a)
        pr=(i*7919%1000)/1000.; up=(pr>best)&(ins>.05); add=np.where(up,add*(1-ins)+val,add); best=np.where(up,pr,best)
    t=t+add
    # fine bristle streaks: noise smeared along the flow
    st=np.zeros(len(P)); 
    for s in np.linspace(-7,7,9): st+=noise(P+d*s,1.55,2)
    t=t+.011*st/3
    return t,d
def fur(g,P,N,att,kind,ao):
    f4=importlib.import_module('04_parts'); flow=dict(torso=f4.flow_t,arm=f4.flow_a,leg=f4.flow_l)[g]
    t,d=furpaint(P,N,att,kind,ao,flow,g=='torso',dict(torso=5200,arm=1500,leg=1100)[g])
    hem=kind==1; s,u=att[:,0],att[:,1]
    t=t+np.where(hem,.07*SM(.55,.92,s)*u,0)+np.where(kind==2,.05*SM(.4,.9,s),0)
    C,wt=project(P,N,True); lum=C@[.299,.587,.114]; tp=np.interp(lum,[26,43,57,73,87,103,127],[0,.16,.32,.5,.66,.82,1]); wt=wt*(C[:,0]<C[:,1]+14)*(lum<128)      # ignore skin bleeding in
    t=t+(tp-.45)*.85*wt
    # contact shade that a lifted tip throws on the fur below it
    tips=(kind==1)&(s>.8)&(s<1.02)&(u>.3)
    if tips.any():
        b=np.where(kind==0)[0]; tr=cKDTree(P[tips]); dd,ii=tr.query(P[b]-[0,0,-1.6],k=1,distance_upper_bound=6,workers=4); ok=np.isfinite(dd); t[b[ok]]-=.17*np.exp(-(dd[ok]/2.4)**2)*u[tips][ii[ok]]
    # level against the sheet, view by view
    fx=SM(.55,.9,np.abs(N[:,0])); by=SM(.35,.8,N[:,1]); t=t-dict(torso=.055,arm=.04,leg=.0)[g]-(.11 if g=='torso' else 0)*fx+dict(torso=.06,arm=.05,leg=.15)[g]*by
    t=cel(np.clip(t,0,1),7,.42)*.55+np.clip(t,0,1)*.45
    ink=np.where(hem,SM(.95,1.0,s)*SM(-.25,.45,u)*np.where(att[:,1]>=0,1,1),0)*.55; t=t*(1-ink)+.02*ink
    # ink creases where masses meet, as drawn on the sheet
    Q=np.stack([np.abs(P[:,0]) if g=='torso' else P[:,0],P[:,1],P[:,2]],-1); near=[S2.arm,S2.leg] if g=='torso' else [S2.torso_cut]
    for f in near:
        k=np.abs(f(Q)); zc=P[:,2] if g!='arm' else np.full(len(P),0.); k=k+.5*noise(P,5,0); cr=np.exp(-(k/.75)**2)*(kind==0)*.8*(1-.75*SM(200,232,P[:,2])); sh=np.exp(-(np.clip(k,0,None)/5.5)**1.3)*.13; t=(t-sh)*(1-cr)+.03*cr
    col=ramp(t,FUR); col=col*(1-.10*(1-ao)[:,None]*[.2,.5,.7])
    if g=='torso':
        rr=np.hypot(P[:,0],P[:,2]-142); m=(kind==0)&(rr-S2.hole_r(P[:,1])<1.5)&(rr<37.5); th=np.arctan2(P[:,2]-142,P[:,0]); dep=1-np.clip(np.abs(P[:,1]-6)/50,0,1)
        lb=.42-.38*np.sin(th)-.22*dep+.05*noise(P*[1,.15,1],3.5,1); bore=ramp(cel(lb,5,.45),[(0,(34,33,27)),(.35,(52,50,42)),(.7,(76,73,62)),(1,(100,95,81))]); k=SM(1.5,.9,rr-S2.hole_r(P[:,1]))*m; col=col*(1-k[:,None])+bore*k[:,None]
        rim=np.exp(-((rr-S2.hole_r(P[:,1])-1.5)/.75)**2)*(rr<39)*(kind==0); col=col*(1-.8*rim[:,None])+A([14,12,8])*.8*rim[:,None]
        lip=np.exp(-((rr-40)/2.4)**2)*(kind==0)*SM(.25,-.6,np.sin(th))*(np.abs(N[:,1])>.35); col=col*(1+.16*lip[:,None])
    return col
# ---------------------------------------------------------------- red skin and claws
SKIN=[(0,(58,18,19)),(.18,(92,38,37)),(.36,(122,56,51)),(.54,(150,74,65)),(.72,(170,90,77)),(.88,(186,107,92)),(1,(203,130,113))]
CLAW=[(0,(38,14,16)),(.3,(66,32,34)),(.6,(96,52,52)),(.82,(122,74,72)),(1,(152,104,100))]
def segd(P,a,b):
    a,b=A(a,float),A(b,float); h=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(P-a-h[:,None]*(b-a),axis=1),h
def skin(g,P,N,att,kind,ao):
    f=S2.hand if g=='hand' else S2.foot; J=[j for _,j in(S2.FING if g=='hand' else S2.TOES)]; cl=kind==3
    lig=nrm(A([-.15,-.5,.75]) if g=='foot' else A([.35,-.6,.45])); l=N@lig; e=np.eye(3)*1.7
    cv=sum(f(P+e[i])+f(P-e[i]) for i in range(3))-6*f(P); cv=np.clip(cv/2.2,-1,1)                                           # bony ridges catch light, creases go dark
    ax=nrm(A([0,0,-1.])); st=sum(noise(P*[1,1,.13]+[0,0,s*.0],2.6+s,s) for s in range(3))/3
    t=.50+.19*l+.26*(ao-.72)+.20*np.where(cv>0,cv,cv*.8)+.055*st+.035*noise(P,7,1)
    if g=='hand':
        for j in J:                                                     # flat planes: the last finger bone turns away from the light
            a_,b_,c_=[A(q[:3],float) for q in j[:3]]; h_=(P-b_)@nrm(c_-a_); nr_=segd(P,b_,c_)[0]<j[1][3]*1.5; t-=.20*nr_*SM(-.5,.3,h_)*(1-.5*SM(.3,.9,-N[:,1])*0); t+=.10*nr_*np.exp(-((h_+1.4)/.7)**2)
        t-=.20*SM(.30,.46,N[:,1])*SM(84,96,P[:,2]); t-=.10*SM(92,70,P[:,2]); t+=.05*SM(118,150,P[:,2])-.16*SM(146,158,P[:,2])
    else: t-=.12*SM(-18,-50,P[:,1]); t-=.18*SM(18,30,P[:,2])*1.; t-=.12*SM(4,-1,P[:,2])
    C,wt=project(P,N,True); ok=C[:,0]>C[:,1]+28; tp=np.interp(C@[.299,.587,.114],[30,54,75,96,113,130,152],[0,.18,.36,.54,.72,.88,1]); t=t+(tp-.5)*.40*wt*ok
    t=t-.055+.13*SM(.3,.8,N[:,1]); t=np.clip(t,0,1); t=cel(t,6,.36)*.7+t*.3; col=ramp(t,SKIN); ink=np.zeros(len(P))
    for j in J:
        a,b,c,tip=[A(q[:3],float) for q in j]; r=j[2][3]
        # nail bed line where the claw leaves the finger, knuckle creases above each joint
        ax=nrm(tip-c); q=P-c; h=q@nrm(c-b); near=np.linalg.norm(q,axis=1)<r*1.7; ink=np.maximum(ink,near*np.exp(-((h-r*.42)/.55)**2)*.85*(~cl))
        ax=nrm(c-a); q=P-b; h=q@ax; near=np.linalg.norm(q,axis=1)<j[1][3]*1.35; back=SM(.1,.6,N@nrm((A([1,-.2,.15]) if g=='hand' else A([0,-.35,1])))); wv=.6*noise(P,3.2,2)
        for o,w in(((-.2,.8),) if g=='hand' else ((-1.6,.6),)): ink=np.maximum(ink,near*back*np.exp(-((h-o+wv*.5)/.38)**2)*w*.7*(~cl))
        if g=='hand':
            dd,hh=segd(P,a+[6,0,4],A([137,-13+.25*(a[1]+20),114])); col=col+(np.exp(-(dd/3.0)**2)*SM(1,.75,hh)*11*(N[:,0]>.2))[:,None]*A([1,.75,.65])
    if g=='foot':
        for p,q in(((48,2,30),(60,-10,24)),((60,-10,24),(70,-14,22)),((56,-7,25),(57,-20,21)),((40,24,20),(33,20,13))):
            dd,_=segd(P,p,q); ink=np.maximum(ink,np.exp(-((dd+.7*noise(P,3,1)-4.2)/.45)**2)*.0+np.exp(-(np.hypot(P[:,0]-p[0]-(q[0]-p[0])*_,P[:,1]-p[1]-(q[1]-p[1])*_)/.55)**2)*.55*(N[:,2]>.2))
    col=col*(1-ink[:,None])+A([48,14,16])*ink[:,None]
    s=att[:,0]; u=att[:,1]; tc=.50+.20*l+.32*np.exp(-(((u-.27)%1)/.09)**2)*0+.18*(ao-.6)+.07*noise(P*[1,1,.4],1.6,2)-.10*SM(.5,1,s)-.35*SM(.22,.08,s)+.20*np.exp(-((N@nrm(lig+A([0,0,.2]))-.86)/.12)**2)
    cc=ramp(cel(np.clip(tc,0,1),5,.38)*.7+np.clip(tc,0,1)*.3,CLAW); return np.where(cl[:,None],cc,col)
# ---------------------------------------------------------------- mask, teeth, eyes: registered to the front callout
MK=None
def callout():
    im=A(Image.open(D+'ref/mask.png').convert('RGBA')).astype(np.float32); return im
def cs(im,x,z,blur=0,keep=None):
    a=im[...,:3]; k=(np.ones(im.shape[:2]) if keep is None else keep.astype(float))
    if blur: a=np.stack([gf(a[...,i]*k,blur) for i in range(3)],-1)/np.maximum(gf(k,blur),1e-3)[...,None]
    u=x*1.504+99.8; v=11+(326-z)*1.554; return np.stack([mc(a[...,i],[v,u],order=1,mode='nearest') for i in range(3)],-1)
def mask(P,N,att,kind,ao):
    MK=importlib.import_module('03_mask'); x,y,z=P.T; F=lambda M:MK.fmap(M,x,z); m=dict(np.load(W+'mask_maps.npz')); im=callout()
    # bone areas of the callout with every ink feature masked out
    h,w=im.shape[:2]; Xc,Zc=np.meshgrid((np.arange(w)-99.8)/1.504,326-(np.arange(h)-11)/1.554); G=lambda M:MK.fmap(M,Xc,Zc)
    bone=(im[...,3]>0)&(edt(im[...,3]>0)>4.5)&(G(m['dE'])>.9)&(G(m['dL'])>.9)&(G(m['pit'])>.8)&(G(m['dN'])>.7)&(G(m['crack'])<.05)&(G(m['temple'])>.8)&(G(m['furrow'])>.8)&(np.abs(Zc-326)>2)
    hw=MK.HW(np.clip(z,187,326)); sx=np.clip(x/np.maximum(hw,1),-1,1); xc=np.clip(sx,-.90,.90)*hw; zc=np.clip(z,190.5,322)
    base=cs(im,xc,zc,1.5,bone)
    side=SM(.80,1.0,np.abs(sx)); lit=N@nrm(A([-.2,-.7,.65])); tn=.76+.20*lit+.35*(ao-.85)+.025*noise(P,6,1)+.018*noise(P,2.2,2)
    proc=ramp(cel(np.clip(tn,0,1),6,.45)*.6+np.clip(tn,0,1)*.4,[(0,(120,104,96)),(.3,(163,148,137)),(.55,(203,192,176)),(.75,(229,221,204)),(.9,(241,234,217)),(1,(250,244,231))])
    k=(.62*(1-side))[:,None]; col=base*k+proc*(1-k); col=col*(1-.10*side[:,None]*[.7,.9,1.]); col=col*(1-.07*SM(.80,.97,np.abs(sx))[:,None]*[.8,.95,1.05]); ck=SM(.62,.88,np.abs(sx)); shd=.65*ck*(np.exp(-((z-243)/7)**2)*.17+np.exp(-((z-284)/14)**2)*.12)+.10*ck*SM(216,200,z); col=col*(1-shd[:,None]*[.9,1.05,1.12]); rm=np.exp(-((1-np.abs(att[:,2]*0+sx))/.004)**2)*0
    g2=lambda d,w:np.exp(-(d/w)**2)
    def over(c,a): nonlocal col; a=np.clip(a,0,1)[:,None]; col=col*(1-a)+A(c,float)*a
    INK=(44,30,26)
    over((150,132,122),.55*g2(F(m['temple']),1.5)); over(INK,.80*g2(F(m['temple']),.30)*SM(320,300,z)); over((150,130,120),.6*g2(F(m['furrow']),1.3)); over(INK,.78*g2(F(m['furrow']),.30))
    over((165,150,136),.8*SM(.0,.35,F(m['crack']))); over((52,38,32),SM(.25,.8,F(m['crack'])))
    over(INK,.85*SM(1.9,.9,MK.YR(np.clip(z,187,326))-y)*(np.abs(sx)>.8))
    d=F(m['dN']); over((150,128,118),.5*SM(1.4,0,d)); over((26,16,15),SM(.15,-.2,d))
    d=F(m['dE']); over((168,150,138),.55*SM(1.8,.2,d)); over((40,22,20),SM(.22,-.12,d)); di=F(m['dI']); over((92,30,34),.9*SM(.9,0,di)*SM(0,-.6,d))
    d=F(m['pit']); over((176,162,148),.6*g2(d-.6,.45)); over((40,34,30),.0*d); over((32,28,24),SM(.35,.0,d)); 
    for u,v in[(836,773),(961,738),(1047,685)]:
        x0,z0=MK.cx(u),MK.cz(v); q=np.hypot(np.abs(x)-x0,z-z0); over((74,68,61),.85*SM(-.25,-1.1,d)*SM(-3.0,2.2,-(z-z0)+.5*(np.abs(x)-x0)*-1)*(q<8))
    dL,dM=F(m['dL']),F(m['dM']); lip=SM(.15,-.12,dL); band=np.clip(np.minimum(-dL,dM)/2.6,0,1); up=N@nrm(A([0,-.45,.9])); tl=.36+.42*up*.8+.20*band+.30*(ao-.8)+.03*noise(P,2.5,0)
    lr=cs(im,np.clip(sx,-.93,.93)*hw,z,.7); lc=ramp(cel(np.clip(tl,0,1),5,.4),[(0,(104,50,50)),(.3,(140,74,72)),(.55,(166,94,90)),(.8,(190,117,111)),(1,(214,150,141))]); 
    a=lip[:,None]; col=col*(1-a)+lc*a
    over((70,28,28),.92*g2(dL,.42)); over((60,22,22),.95*g2(dM-.05,.42)*(dL<1)); mo=SM(.05,-.35,dM); dk=SM(0,-6,dM); a=mo[:,None]; col=col*(1-a)+(A([52,26,24])*(1-dk[:,None])+A([24,11,11])*dk[:,None])*a
    return col
def teeth(P,N,att,kind,ao):
    MKm=importlib.import_module('03_mask'); im=callout(); x,z=P[:,0],P[:,2]; s,u=att[:,0],att[:,1]; row=(att[:,2].astype(int)%10)<5
    m=dict(np.load(W+'mask_maps.npz')); h,w=im.shape[:2]; Xc,Zc=np.meshgrid((np.arange(w)-99.8)/1.504,326-(np.arange(h)-11)/1.554); keep=(MKm.fmap(m['dM'],Xc,Zc)<-1.2)&(im[...,:3].mean(-1)>150)
    c=cs(im,np.clip(x,-34,34),np.clip(z,207,238),1.3,keep); e=np.minimum(np.minimum(u,1-u),.5); gum=np.where(row,1-s,s)
    t=.86+.10*(N@nrm(A([-.2,-.8,.5])))-.10*np.abs(x)/40+.02*noise(P*[1,1,.25],1.8,1); p=ramp(np.clip(t,0,1),[(0,(110,96,86)),(.5,(190,178,160)),(.8,(232,225,208)),(1,(250,246,234))])
    col=.45*c+.55*p; col*= (1-.55*SM(.055,.0,e)-.18*SM(.75,1.,s if False else np.abs(2*s-1))*.6)[:,None]; col*=(1-.35*SM(24,42,np.abs(x)))[:,None]
    dM=MKm.fmap(m['dM'],x,z); col*=(1-.45*SM(-2.6,-.2,dM))[:,None]; return col*[1,.985,.965]
def eyes(P,N,att,kind,ao):
    s=att[:,0]; t=.52+.55*(N@nrm(A([-.15,-.5,.85]))-.55)-.62*SM(.62,1.02,s)+.05*noise(P*[.5,1,2],2.,1)
    return ramp(np.clip(cel(np.clip(t,0,1),6,.45),0,1),[(0,(70,22,26)),(.3,(132,48,54)),(.55,(182,74,80)),(.78,(206,98,102)),(1,(234,150,148))])
def lure(P,N,att,kind,ao):
    s,u=att[:,0],att[:,1]; l=N@nrm(A([.3,-.35,.85])); col=np.zeros(P.shape)
    t=.42+.26*l+.2*(ao-.75)+.05*noise(P*[1,.3,.3],2.4,0)+.03*noise(P*[1,.5,.5],1.1,2)+.06*SM(.2,.9,s); st=ramp(cel(np.clip(t,0,1),6,.4)*.7+np.clip(t,0,1)*.3,[(0,(40,36,26)),(.3,(72,66,48)),(.55,(100,93,70)),(.8,(124,117,90)),(1,(152,145,116))])
    for z0 in(364.3,372.6): pass
    col=np.where(((kind==6)|(kind==7))[:,None],st,col); r=kind==7; col[r]=col[r]*[.86,.84,.80]
    t=.40+.34*(N@nrm(A([-.4,-.5,.5])))+.35*(ao-.6); col=np.where((kind==8)[:,None],ramp(cel(np.clip(t,0,1),4,.4),[(0,(26,12,13)),(.35,(52,30,31)),(.65,(82,56,56)),(1,(120,92,91))]),col)
    e=np.abs(2*((u*2)%1)-1); t=.80+.14*(N@nrm(A([-.3,-.7,.4])))+.05*noise(P*[1,1,.12],1.4,1)-.25*SM(.6,1,e); rb=ramp(np.clip(t,0,1),[(0,(110,96,92)),(.4,(168,158,150)),(.75,(214,208,200)),(1,(240,237,232))]); pk=(SM(303,322,P[:,2])*.75)[:,None]; rb=rb*(1-pk)+A([158,92,94])*pk
    v=(np.exp(-((e-.45)/.05)**2)*.28*SM(322,300,P[:,2]))[:,None]; rb=rb*(1-v)+A([120,104,100])*v; col=np.where((kind==9)[:,None],rb,col)
    t=.62+.24*(N@nrm(A([-.4,-.6,.5])))+.06*noise(P,1.5,1); tg=ramp(np.clip(t,0,1),[(0,(110,90,74)),(.5,(168,146,122)),(.8,(200,178,152)),(1,(224,206,184))]); tg*=(1-.45*np.exp(-((P[:,2]-279.4)/.32)**2)-.35*np.exp(-((np.hypot(N[:,0]*3,P[:,2]-276.2)-.9)/.22)**2))[:,None]; col=np.where((kind==10)[:,None],tg,col); return col
def paint(g):
    q=np.load(W+'low_'+g+'.npz'); T,Fi=tri(q); R=RES[g]; uv=q['uv'][T].copy(); uv[...,1]=1-uv[...,1]; lv=q['lv'][T]; kd=np.repeat(q['kind'][Fi][:,None],3,1)[...,None]
    at=np.concatenate([q['v'][lv],q['n'][lv],q['att'][lv],kd],-1); o,m,_=raster(uv*R,T,(R,R),at); X=o[m].astype(np.float64); P,N,att,kind=X[:,:3],nrm(X[:,3:6]),X[:,6:9],np.round(X[:,9]).astype(int)
    f=W+f'ao_{g}.npy'; ao=np.load(f)[::-1] if os.path.exists(f) else np.ones((8,8)); yy,xx=np.where(m); ao=mc(ao,[(yy+.5)*ao.shape[0]/R-.5,(xx+.5)*ao.shape[1]/R-.5],order=1,mode='nearest')
    if g in('torso','arm','leg'):
        h=(kind==1)|(kind==2); ao[h]=ao[~h][cKDTree(P[~h]).query(P[h],k=1,workers=4)[1]]
    c=fur(g,P,N,att,kind,ao) if g in('torso','arm','leg') else skin(g,P,N,att,kind,ao) if g in('hand','foot') else globals()[g](P,N,att,kind,ao)
    img=np.zeros((R,R,3)); img[m]=c; i=edt(~m,return_distances=False,return_indices=True); img=img[i[0],i[1]]
    os.makedirs(D+'textures',exist_ok=True); Image.fromarray(np.clip(img+.5,0,255).astype('uint8')).save(D+f'textures/Luremaw_{NAME[g]}_Color.png',optimize=False); print(g,m.mean().round(2),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='views': views()
    else: [paint(g) for g in sys.argv[1:]]
