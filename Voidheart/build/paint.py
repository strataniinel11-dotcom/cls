"""Texture painter. Every texel knows its 3D position, so the sheet's artwork is laid on where a view sees the surface and
hidden areas are painted in the same palette. Also writes tangent-space normal maps from the sculpt and the hair strands.
usage: paint.py views | <group>...  -> textures/Voidheart_<Group>_{Color,Normal}.png"""
import numpy as np, sys, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, distance_transform_edt as edt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *; import look, body, mask as MK, furmass as fm, parts as PT; from groups import *
D=os.path.dirname(os.path.abspath(__file__))+'/../'; W=D+'.work/'; SM=fm.SM; HX,HZ,HR=body.HOLE
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def lerp(a,b,k): return a*(1-k[:,None])+b*k[:,None]
rs=np.random.RandomState(4); V3=[gf(rs.rand(64,64,64),1.0,mode='wrap') for _ in range(3)]; V3=[(v-v.mean())/v.std() for v in V3]
def noise(p,s,i=0): return mc(V3[i],(p/s).reshape(-1,3).T%64,order=1,mode='grid-wrap').reshape(p.shape[:-1])
def ramp(t,stops): t=np.clip(t,0,1); x=[a for a,_ in stops]; c=A([b for _,b in stops],float); return np.stack([np.interp(t,x,c[:,i]) for i in range(3)],-1)
def tri(q): ls=q['ls']; return A([(a,k,k+1) for a,b in zip(ls[:-1],ls[1:]) for k in range(a+1,b-1)]),A([i for i,(a,b) in enumerate(zip(ls[:-1],ls[1:])) for k in range(a+1,b-1)])
K=4
VW=dict(front=(0,(110,85,445,497),lambda P:(278.5+P[:,0],493-P[:,2])),side=(90,(440,85,665,497),lambda P:(580+P[:,1],493-P[:,2])),back=(180,(655,85,995,497),lambda P:(826-P[:,0],493-P[:,2])),
 cmask=(0,(52,527,266,729),lambda P:(158.875+P[:,0]*1.69,533+(392-P[:,2])*1.71)),cside=(90,(320,527,522,729),lambda P:(335.75+(P[:,1]+127.5)*1.75,530.5+(392.5-P[:,2])*1.71)),cchest=(0,(1078,528,1291,729),lambda P:(1185+P[:,0]*1.76,617.7-(P[:,2]-HZ)*1.76)))
def shock(a,n=9):
    """sharpens enlarged artwork into clean painted edges"""
    for i in range(n):
        b=gf(a,(1.3,1.3,0)); l=b.mean(-1); gy,gx=np.gradient(l); gyy,gyx=np.gradient(gy); gxy,gxx=np.gradient(gx); e=gx*gx*gxx+2*gx*gy*gxy+gy*gy*gyy; s=np.tanh(e*3)[...,None]
        up=np.roll(a,1,0)-a; dn=np.roll(a,-1,0)-a; lf=np.roll(a,1,1)-a; rt=np.roll(a,-1,1)-a; mx=np.maximum.reduce([up,dn,lf,rt,0*a]); mn=np.minimum.reduce([up,dn,lf,rt,0*a]); a=a+.28*np.where(s>0,mn*s,-mx*s); a=a+.05*(up+dn+lf+rt)
    return a
def views():
    M={}
    for g in NAME:
        q=np.load(W+f'low_{g}.npz'); T,_=tri(q); t=q['lv'][T]; M[g]=[(q['v'],t)]+([(q['v']*[-1,1,1],t)] if g in SYM else [])
    def cat(gs):
        V=[];T=[];o=0
        for g in gs:
            for v,t in M[g]: V.append(v);T.append(t+o);o+=len(v)
        return np.concatenate(V),np.concatenate(T).astype(np.int64)
    im=Image.open(D+'ref/sheet.png').convert('RGB'); out={}
    for n,(az,(a,b,c,d),f) in VW.items():
        V,T=cat(('torso','arm','leg') if n=='cchest' else NAME); r,u,dv=look.cam(az,0); x,y=f(V); S=np.stack([(x-a)*K,(y-b)*K,-(V@dv)],-1).astype(float); zb,_,_=look.zras(S,T,(d-b)*K,(c-a)*K); p=im.crop((a,b,c,d)); big=shock(A(p.resize(((c-a)*K,(d-b)*K),Image.BICUBIC)).astype(float)); lo=A(p).astype(float); bg=(np.abs(lo-222).max(-1)<14)&(lo.max(-1)-lo.min(-1)<9)|(lo.min(-1)>238)
        if n in('front','side','back'): m=A(Image.open(D+f'ref/{n}.png'))[...,3]<128; bg=np.ones_like(bg); bg[:m.shape[0],:m.shape[1]]=m[:bg.shape[0],:bg.shape[1]]
        else:
            from scipy.ndimage import label; l,k=label(bg); sz=np.bincount(l.ravel()); bg=bg&(sz[l]>400)                       # only the paper around the drawing, not pale bone
        w=A(Image.fromarray(np.clip((edt(~bg)-1.3)/1.6,0,1).astype('f')).resize(((c-a)*K,(d-b)*K),Image.BILINEAR)); out[n+'_c']=big.astype('f'); out[n+'_z']=zb.astype('f'); out[n+'_w']=w; Image.fromarray(np.clip(big*np.clip(w,.3,1)[...,None],0,255).astype('uint8')).save(W+f'v_{n}.png')
    np.savez(W+'views.npz',**out); print('views ok')
Z=None
def proj(n,P,N,lo=.30,hi=.75,tol=2.2,mir=True,blur=0):
    """colour and weight of view n at the points; the figure is symmetric, so both halves of front and back are averaged"""
    global Z
    if Z is None: z=np.load(W+'views.npz'); Z={k:z[k] for k in z.files}
    key=n+'_c'
    if blur:
        key=f'{n}_c{blur}'
        if key not in Z: ww=Z[n+'_w'][...,None]; Z[key]=gf(Z[n+'_c']*ww,(blur*K,blur*K,0))/np.maximum(gf(ww,(blur*K,blur*K,0)),1e-3)
    az,(a,b,c,d),f=VW[n]; r,u,dv=look.cam(az,0); acc=np.zeros(P.shape); wt=np.zeros(len(P))
    for s in((1,-1) if mir and az!=90 else (1,)):
        p=P*[s,1,1]; nn=N*[s,1,1]
        if az==90: g=np.sign(P[:,0]+1e-9); p=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],-1); nn=np.stack([N[:,0]*g,N[:,1],N[:,2]],-1)
        x,y=f(p); q=[(y-b)*K-.5,(x-a)*K-.5]; vis=sum((-(p@dv)<mc(Z[n+'_z'],[q[0]+R_*np.sin(t_),q[1]+R_*np.cos(t_)],order=0,mode='nearest')+tol+R_*.12).astype(float) for R_ in(0,4,8) for t_ in np.arange(6)*np.pi/3)/18
        w=mc(Z[n+'_w'],q,order=1,mode='constant')*SM(lo,hi,nn@dv)*SM(.55,.98,vis); acc+=np.stack([mc(Z[key][...,i],q,order=1,mode='nearest') for i in range(3)],-1)*w[:,None]; wt+=w
    return acc/np.maximum(wt,1e-5)[:,None],np.clip(wt,0,1)
SKIN=[(0,(15,18,25)),(.13,(38,42,52)),(.28,(54,61,71)),(.44,(68,77,86)),(.60,(82,92,101)),(.77,(98,109,117)),(1,(122,133,141))]
FUR=[(0,(30,20,17)),(.15,(52,38,32)),(.32,(74,56,46)),(.5,(93,73,60)),(.68,(110,89,72)),(.84,(126,103,85)),(1,(148,123,103))]
BONE=[(0,(36,28,34)),(.14,(82,70,80)),(.30,(128,113,124)),(.46,(160,143,156)),(.62,(190,174,187)),(.78,(212,199,207)),(.9,(226,216,218)),(1,(240,234,232))]
GUM=[(0,(18,13,16)),(.4,(38,31,34)),(.75,(56,47,49)),(1,(78,68,69))]
LU=A([.3,.59,.11])
def unramp(c,R): return np.interp(c@LU,[A(b)@LU for _,b in R],[a for a,_ in R])
def soft(t,n=6,s=.36): q=t*n; f=np.floor(q); return (f+SM(.5-s,.5+s,q-f))/n
def curv(S,P,h): e=np.eye(3)*h; return (sum(S(P+e[i]).astype(float)+S(P-e[i]) for i in range(3))-6*S(P))/h
def match(t,ref,w):
    """give the free-painted tone the same spread as the sheet's own shading"""
    k=w>.8
    if k.sum()<500: return t
    a,b=np.percentile(t[k],[5,30,50,70,95]),np.percentile(ref[k],[5,30,50,70,95]); return np.interp(t,np.r_[a[0]-.3,a,a[-1]+.3],np.r_[b[0]-.10,b,b[-1]+.10])
def fold(P,N): s=np.sign(P[:,0]+1e-9); return P*np.c_[s,np.ones((len(P),2))],N*np.c_[s,np.ones((len(P),2))]
def skin(g,P,N,ao,tuft=None):
    S=body.BODY; Q,NQ=fold(P,N); lig=nrm(A([.12,-.40,.90])); c1=np.clip(curv(S,Q,1.1),-1,1); c2=np.clip(curv(S,Q,3.4),-1.5,1.5); ax=dict(torso=A([.3,0,1.]),arm=A([.25,-.35,-1.]),leg=A([.1,.1,-1.]))[g]; ax=nrm(ax-NQ*(NQ@ax)[:,None]); st=sum(noise(Q+ax*s,2.2,1) for s in np.linspace(-10,10,11))/4.4
    t=.46+.17*(NQ@lig)+.34*(ao-.72)+.08*c1+.13*c2+.05*st+.03*noise(Q,12,0); acc=np.zeros(P.shape); wt=np.zeros(len(P))
    for n,k,lo,hi in(('front',1.,.36,.8),('side',.9,.42,.84),('back',1.,.36,.8)):
        c,w=proj(n,P,N,lo,hi); w=w*k*SM(-3,5,c[:,2]-c[:,0])*SM(165,150,c.max(-1))
        if n=='side' and g=='torso': w=w*np.maximum(SM(24,34,P[:,1]),SM(-46,-54,P[:,1]))                  # the drawn arm hangs in front of the flank
        if n=='side' and g=='leg': w=w*np.maximum(SM(-10,2,P[:,1]),SM(62,54,P[:,2]))
        if n=='front' and g=='torso': w=w*SM(HR+9,HR+12,np.hypot(P[:,0],P[:,2]-HZ))
        acc+=c*w[:,None]; wt+=w
    if g=='torso':
        c,w=proj('cchest',P,N,.35,.75,mir=False); x,z=np.abs(P[:,0]),P[:,2]; w=w*SM(60,38,x)*SM(HR+7,HR+9.5,np.hypot(x,z-HZ))*SM(202,228,z)*SM(302,284,z)*SM(165,150,c.max(-1))*SM(-3,4,c[:,2]-c[:,0])*2.; acc+=c*w[:,None]; wt+=w
    C=acc/np.maximum(wt,1e-4)[:,None]; w=np.clip(wt,0,1); tp=unramp(C,SKIN); t=match(t,tp,w); t=t+.04*c1*w; T=np.clip(tp*w*.88+t*(1-w*.88),0,1); col=ramp(soft(T)*.4+T*.6,SKIN); tint=np.clip(C/np.maximum(C@LU,8)[:,None],.8,1.25); tb=col/np.maximum(col@LU,8)[:,None]; col=col*(1+.5*w[:,None]*(tint/tb-1))
    ink=SM(.30,.95,-curv(S,Q,2.0)*.85)*.5; col=lerp(col,np.tile(A([20,23,31.]),(len(P),1)),ink); x,y,z=P.T
    if g=='torso':
        rr=np.hypot(x,z-HZ); bore=SM(HR+1.6,HR+.3,rr)*SM(-88,-84,y); dep=SM(-52,40,y); col=lerp(col,ramp(.13-.06*dep+.035*noise(P*[1,.25,1],3,1)+.05*NQ[:,2],SKIN),bore)
        # the torn edge, spike by spike from the chest close-up
        th=np.degrees(np.arctan2(z-HZ,x)); df=lambda a: np.abs((th-a+540)%360-180); Rr=17.4+.25*noise(P,2.6,2)
        for a_,l_,w_ in SPIKES: Rr=np.maximum(Rr,17.4+(l_-17.4)*np.clip(1-df(a_)/w_,0,1)**1.6)
        fr_=(y<-18); rim=SM(.45,-.25,rr-Rr)*fr_*SM(HR+.2,HR+1.,rr); lip=SM(1.6,.5,rr-Rr)*SM(-.1,.45,rr-Rr)*fr_; col=lerp(col,ramp(.12+.05*np.clip(N[:,2],-1,1)+.03*noise(P,2,1),SKIN),rim*.95); col=lerp(col,col*1.25+6,lip*.55)
        hd=SM(-50,-60,y)*np.maximum(SM(374,369,z),SM(-.62,-.35,N[:,1]))*SM(296,302,z); col=lerp(col,ramp(.10+.06*noise(P,3,0),FUR),hd)                      # what shows of the head behind the mask is in deep fur shadow
    if g in('arm','leg'):
        for _,j in(body.FING if g=='arm' else body.TOES):                       # nail bed
            b_,c_=A(j[1][:3],float),A(j[2][:3],float); d=nrm(c_-b_); h=(P-c_)@d; near=np.linalg.norm(P-c_,axis=1)<j[2][3]*1.7; col=lerp(col,col*.42,near*np.exp(-((h-j[2][3]*.45)/.9)**2)*.8)
    return col
SPIKES=((9,22.6,17),(41,21.6,16),(69,19.6,14),(115,19.4,12),(134,20.8,15),(171,23.5,18),(203,23.1,17),(235,22.6,17),(270,25.2,19),(307,22.4,18),(335,22.6,16))
def horn(P,N,ao,att):
    n=N.copy(); n[:,0]*=np.sign(P[:,0]+1e-9); s=att[:,0]; t=.42+.26*(n@nrm(A([.2,-.45,.85])))+.22*(ao-.7)+.05*noise(P*[1,1,.5],1.6,1)-.20*SM(.35,.12,s)+.10*SM(.4,.8,s); t=np.clip(t,0,1); t=soft(t,5,.38)*.5+t*.5
    return ramp(t,[(0,(17,16,20)),(.3,(36,36,42)),(.55,(56,56,62)),(.8,(80,79,84)),(1,(112,110,112))])
def tooth(P,N,ao,att):
    n=N.copy(); n[:,0]*=np.sign(P[:,0]+1e-9); s=np.clip(att[:,0],0,1); t=.80+.16*(n@nrm(A([.12,-.62,.77])))+.30*(ao-.75)-.34*SM(.72,.95,s)-.10*SM(.10,0,s)+.03*noise(P*[1,1,.35],1.8,1); return ramp(np.clip(t,0,1),BONE)*[1.,.995,.985]
def bone(g,P,N,ao):
    S=MK.SKULL if g=='mask' else MK.JAW; Q,NQ=fold(P,N); c1=np.clip(curv(S,Q,.8),-1,1); c2=np.clip(curv(S,Q,2.6),-1.5,1.5); x,y,z=Q.T; side=SM(.45,.80,NQ[:,0]); t=.80+.10*(NQ@nrm(A([.0,-.6,.8])))+.40*(ao-.82)+.07*c1+.10*c2-.06*side+.02*noise(Q,7,0)
    acc=np.zeros(P.shape); wt=np.zeros(len(P))
    for n,k,lo,hi in(('cmask',1.,.40,.78),('cside',.55,.45,.82),('back',.7,.3,.7)):
        c,w=proj(n,P,N,lo,hi,1.8 if g=='mask' else 2.6,mir=n=='cmask',blur=.5 if n!='cside' else 1.3); w=w*k*SM(-1,5,c[:,2]-c[:,1])*SM(108,140,c@LU); acc+=c*w[:,None]; wt+=w
    C=acc/np.maximum(wt,1e-4)[:,None]; w=np.clip(wt,0,1); w=w*w*(3-2*w); tp=unramp(C,BONE); t=match(t,tp,w); T=np.clip(tp*w*.8+t*(1-w*.8),0,1); T=np.clip(T+.055+.05*side*(1-T),0,1); T=np.where((g=='jaw')&(z<302),lerp(T[:,None],np.maximum(T,.84)[:,None],SM(14,8,x)*SM(.3,.6,-N[:,1]))[:,0],T); col=ramp(soft(T,7)*.35+T*.65,BONE); tint=np.clip(C/np.maximum(C@LU,8)[:,None],.85,1.2); tb=col/np.maximum(col@LU,8)[:,None]; col=col*(1+.85*w[:,None]*(tint/tb-1)); over=lambda c,a,k: lerp(c,np.tile(A(k,float),(len(P),1)),np.clip(a,0,1)); col=over(col,SM(.4,1.,-c1)*.45,(70,56,68))
    if g=='mask':
        fr_=SM(.10,.35,-N[:,1]); hl=MK.hollow(Q); inh=SM(.5,-.4,hl)*(N[:,1]<.6); col=lerp(col,ramp(np.clip(.56+.25*(ao-.7)+.12*SM(-100,-84,y)+.02*noise(Q,4,0),0,1),BONE),inh*.92); hd2=MK.HOL(Q); col=over(col,np.exp(-(hd2/.5)**2)*SM(24,27,x)*(z<374)*.55*SM(-80,-84,y),(96,78,94))
        from scipy.interpolate import CubicSpline as CS; from scipy.spatial import cKDTree as KD
        p=CS(np.arange(len(MK.SEAM)),A(MK.SEAM,float))(np.linspace(0,len(MK.SEAM)-1,600)); u_,k_=KD(p).query(np.stack([x,z],-1)); wd=.36*np.interp(k_,[0,120,450,599],[.5,1,1,.4]); col=over(col,SM(wd*1.5,wd*.3,u_)*.6*fr_*(y<-100),(122,104,118))
        dep=MK.FULL(Q); hole=SM(-.5,-1.5,dep)*(1-inh); inner=SM(-92,-88,y)*0; back=SM(.0,.5,N[:,1])*SM(-.8,-2.,dep); col=lerp(col,ramp(.42-.30*SM(-2,-14,dep)+.05*noise(Q,3,1),BONE),hole*.9)
        e_=(Q-MK.EYE); r_=np.minimum(*[np.linalg.norm(e_-(e_@en)[:,None]*en,axis=1) for en in(MK.EN,MK.EF)])/7.3; sock=hole*(r_<1.25)*(y<-96)*(x<27); col=over(col,sock,(17,14,17)); rim=SM(1.32,1.02,r_)*(y<-98)*(1-sock)*fr_; col=over(col,rim*.35,(80,64,76)); nos=hole*(x<7)*(z>322)*(z<339)*(y<-116); col=over(col,nos,(22,16,20))
    # the black gum that shows between bone and teeth
    G=S.g; B=S.b; gm=SM(.45,-.05,G(Q)-B(Q)); tone=.42+.25*(NQ@nrm(A([0,-.5,.8])))+.4*(ao-.6)+.06*noise(Q,2.4,1); col=lerp(col,ramp(tone,GUM),gm); edge=np.exp(-((G(Q)-B(Q))/.55)**2)*.5; return over(col,edge,(24,17,21))
def furp(g,P,N,ao,att,kind):
    lk=kind==2; und=lk&(att[:,1]>5); al=np.where(lk,att[:,0],.5); ac=np.where(und,att[:,1]-10,att[:,1])*lk; sd=att[:,2]; Q,NQ=fold(P,N)
    d=PT.flow(P) if g=='mane' else np.tile(nrm(A([8.,-32,-88])),(len(P),1)); d=nrm(d-N*(d*N).sum(1)[:,None]); jit=sd[:,None]*A([31.,17,53])*lk[:,None]; st=lambda s,L,i:sum(noise(P+d*k+jit,s,i) for k in np.linspace(-L,L,11))/3.6; s1,s2,s0=st(.62,4.5,0),st(1.4,7,1),st(.36,3,2)
    acc=np.zeros(P.shape); wt=np.zeros(len(P))
    for n,lo,hi in(('front',.2,.6),('side',.2,.6),('back',.2,.6)): c,w=proj(n,P,N,lo,hi,5.,blur=2.2); w=w*SM(4,12,c[:,0]-c[:,2]); acc+=c*w[:,None]; wt+=w
    C=acc/np.maximum(wt,1e-4)[:,None]; w=np.clip(wt,0,1); tp=unramp(C,FUR); own=.47+.13*(NQ@nrm(A([.1,-.25,.95]))); base=tp*w+own*(1-w)
    aw=np.clip((ao-.15)/.5,0,1); t=base-.05+.16*(aw-.75)+.030*s1+.036*s2+.014*s0+np.where(lk,.13*np.interp(al,[0,.2,.55,.85,1],[-1.2,-.5,.35,.45,.2])+.07*(np.modf(sd*7.13)[0]-.5)-.20*SM(.70,1.,np.abs(ac))*SM(.10,.35,al)+.05*np.exp(-(ac/.4)**2)*SM(.2,.6,al),-.13); t=np.where(und,np.maximum(t*(.95 if g=='cuff' else .8),(.36 if g=='cuff' else .25)+.05*s2),t); t=np.clip(t,0,1); col=ramp(soft(t,7)*.35+t*.65,FUR); h=.11*s1+.10*s2+.04*s0
    if g=='cuff':                                                                # the hair thins out into the skin on the inner forearm
        r=fm.CUFF.c(P); f=np.maximum(SM(-9,1,r+1.6*s2),0)*(~lk)+SM(-4,6,r+2*s2)*lk*SM(.5,.0,al); inn=SM(8,-12,Q[:,1])*SM(136,146,P[:,2]); sk,ws=proj('front',P,N,.2,.6,5.); sk=ramp(np.clip(.42+.2*(NQ@nrm(A([.1,-.4,.9])))+.3*(ao-.75)+.05*s2,0,1),SKIN); col=lerp(col,sk,np.clip(f*inn,0,1)*.92)
    return col,h
def paint(g):
    q=np.load(W+f'low_{g}.npz'); T,Fi=tri(q); R=RES[g]; uv=q['uv'].copy(); uv[:,1]=1-uv[:,1]; lv=q['lv']; at=np.concatenate([q['v'][lv],q['n'][lv],q['att'][lv],q['tan'],q['sgn'][:,None]],1)
    S=np.c_[uv*R,np.zeros(len(uv))]; _,ti,Bc=look.zras(S,T.astype(np.int64),R,R); m=ti>=0; t=T[ti[m]]; b=Bc[m]; w=np.stack([1-b.sum(1),b[:,0],b[:,1]],-1)[...,None]; X=(at[t]*w).sum(1); kind=q['kind'][Fi[ti[m]]]; P,N,att,tg=X[:,:3],nrm(X[:,3:6]),X[:,6:9],X[:,9:12]; sg=np.sign(X[:,12])
    a=np.load(W+f'ao_{g}.npy')[::-1]; yy,xx=np.where(m); ao=mc(gf(a,.8),[(yy+.5)*a.shape[0]/R-.5,(xx+.5)*a.shape[1]/R-.5],order=1,mode='nearest'); col=np.full(P.shape,128.); H=N.copy(); hh=np.zeros(len(P)); s=np.isin(kind,(0,6))
    if s.any():
        k0=kind==0; p=P.copy(); p[k0]=body.BODY.snap(P[k0],3); H[k0]=body.BODY.grad(p[k0],.65); col[s]=skin(g,p[s],H[s],ao[s])
        k6=kind==6
        if k6.any(): u=att[k6]; col[k6]=col[k6]*(1-.35*SM(.4,1,np.abs(np.where(u[:,1]>5,1.4,u[:,1])))*SM(.35,.7,u[:,0]))[:,None]
    s=kind==10
    if s.any(): J=MK.SKULL if g=='mask' else MK.JAW; p=J.snap(P[s],3); H[s]=J.grad(p,.6); col[s]=bone(g,p,H[s],ao[s])
    for k_,f in((3,horn),(4,tooth)):
        s=kind==k_
        if s.any(): col[s]=f(P[s],N[s],ao[s],att[s])
    if g=='eyes': col[:]=ramp(.35+.65*np.sin(np.pi*np.clip(att[:,0],0,1)),[(0,(214,170,40)),(.5,(248,222,70)),(1,(255,246,150))])
    if g in('mane','cuff'): col,hh=furp(g,P,N,ao,att,kind)
    img=np.zeros((R,R,3)); img[m]=col; i=edt(~m,return_distances=False,return_indices=True); os.makedirs(D+'textures',exist_ok=True); Image.fromarray(np.clip(img[i[0],i[1]]+.5,0,255).astype('uint8')).save(D+f'textures/Voidheart_{NAME[g]}_Color.png')
    # normal map: sculpt normal plus fine grain or hair strands, in the mesh's own tangent frame
    sk=np.isin(kind,(0,6)); eps=.35; hf=lambda p: .05*noise(p,1.7,0)+.045*noise(p*[1,1,.45],3.0,1); g3=np.zeros_like(P)
    if sk.any(): e=np.eye(3)*eps; g3[sk]=np.stack([(hf(P[sk]+e[j])-hf(P[sk]-e[j]))/(2*eps) for j in range(3)],-1)
    H=nrm(H-(g3-H*(g3*H).sum(-1,keepdims=True))); H=np.where(((H*N).sum(-1)<.2)[:,None],N,H); tg=nrm(tg-N*(tg*N).sum(-1,keepdims=True)); bt=np.cross(N,tg)*sg[:,None]; n=nrm(np.stack([(H*tg).sum(-1),(H*bt).sum(-1),(H*N).sum(-1)],-1))
    if hh.any(): hi=np.zeros((R,R)); hi[m]=hh; hi=hi[i[0],i[1]]; gy,gx=np.gradient(gf(hi,.6)); n=nrm(np.stack([-gx[m]*2.6,gy[m]*2.6,np.ones(len(P))],-1))
    img=np.zeros((R,R,3)); img[...,2]=1; img[m]=n; img=img[i[0],i[1]]; Image.fromarray(np.clip((img*.5+.5)*255+.5,0,255).astype('uint8')).save(D+f'textures/Voidheart_{NAME[g]}_Normal.png'); print(g,'texels %.2f'%m.mean(),flush=True)
if __name__=='__main__':
    views() if sys.argv[1]=='views' else [paint(g) for g in sys.argv[1:]]
