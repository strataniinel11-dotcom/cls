"""Texture painter. Every texel knows its 3D position, so the sheet's artwork is laid on where a view sees the surface and
hidden areas are painted in the same palette. Also writes tangent-space normal maps from the sculpt.
usage: 08_paint.py views | <group>...  -> textures/Riftshriek_<Group>_{Color,Normal}.png"""
import numpy as np, numba as nb, sys, os, importlib
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, distance_transform_edt as edt, binary_dilation as dil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *; import look
D=os.path.dirname(os.path.abspath(__file__))+'/../'; W=D+'.work/'
NAME=dict(torso='Torso',arm='Arm',leg='Leg',skull='Skull',jaw='Jaw',wing='Wing'); RES=dict(torso=2048,arm=2048,leg=2048,skull=2048,jaw=1024,wing=1024)
SM=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def lerp(a,b,k): return a*(1-k[:,None])+b*k[:,None]
rs=np.random.RandomState(4); V3=[gf(rs.rand(64,64,64),1.0,mode='wrap') for _ in range(3)]; V3=[(v-v.mean())/v.std() for v in V3]
def noise(p,s,i=0): return mc(V3[i],(p/s).reshape(-1,3).T%64,order=1,mode='grid-wrap').reshape(p.shape[:-1])
def ramp(t,stops): t=np.clip(t,0,1); x=[a for a,_ in stops]; c=A([b for _,b in stops],float); return np.stack([np.interp(t,x,c[:,i]) for i in range(3)],-1)
def tri(q): ls=q['ls']; return A([(a,k,k+1) for a,b in zip(ls[:-1],ls[1:]) for k in range(a+1,b-1)]),A([i for i,(a,b) in enumerate(zip(ls[:-1],ls[1:])) for k in range(a+1,b-1)])
# ---------------------------------------------------------------- the sheet, enlarged and cleaned
K=4                                                                       # enlargement
VW=dict(front=(0,1.,1.,(180,60,435,470),lambda P:(307+P[:,0],457.5-P[:,2])),side=(90,1.,1.,(445,60,705,470),lambda P:(615+P[:,1],457.5-P[:,2])),back=(180,1.,1.,(720,60,975,470),lambda P:(847-P[:,0],457.5-P[:,2])),
 cskull=(0,2.1,2.1,(100,497,240,725),lambda P:(168.33+P[:,0]*2.12,505+(387.5-P[:,2])*2.14)),cside=(90,1.9,1.9,(300,512,526,705),lambda P:(309+(P[:,1]+162.5)*1.93,678.33-(P[:,2]-301)*1.93)),cchest=(0,2.,2.,(1076,521,1292,702),lambda P:(1184+P[:,0]*2.,616.3-(P[:,2]-271)*2.)))
def shock(a,n=9):
    """sharpens enlarged artwork into clean painted edges"""
    for i in range(n):
        b=gf(a,(1.3,1.3,0)); l=b.mean(-1); gy,gx=np.gradient(l); gyy,gyx=np.gradient(gy); gxy,gxx=np.gradient(gx); e=gx*gx*gxx+2*gx*gy*gxy+gy*gy*gyy; s=np.tanh(e*3)[...,None]
        up=np.roll(a,1,0)-a; dn=np.roll(a,-1,0)-a; lf=np.roll(a,1,1)-a; rt=np.roll(a,-1,1)-a; mx=np.maximum.reduce([up,dn,lf,rt,0*a]); mn=np.minimum.reduce([up,dn,lf,rt,0*a]); a=a+.28*np.where(s>0,mn*s,-mx*s)
        a=a+.05*(up+dn+lf+rt)
    return a
def views():
    M=[]
    for g in NAME:
        q=np.load(W+f'low_{g}.npz'); T,_=tri(q); t=q['lv'][T]; M.append((q['v'],t))
        if g in('arm','leg','wing'): M.append((q['v']*[-1,1,1],t))
    V=[];T=[];o=0
    for v,t in M: V.append(v);T.append(t+o);o+=len(v)
    nb_=sum(len(t) for t in T[:5]); V,T=np.concatenate(V),np.concatenate(T).astype(np.int64); im=Image.open(D+'ref/sheet.jpg').convert('RGB'); out={}
    for n,(az,_,_,(a,b,c,d),f) in VW.items():
        r,u,dv=look.cam(az,0); x,y=f(V); S=np.stack([(x-a)*K,(y-b)*K,-(V@dv)],-1).astype(float); zb,_,_=look.zras(S,T[:nb_] if n=='cchest' else T,(d-b)*K,(c-a)*K)
        p=im.crop((a,b,c,d)); big=A(p.resize(((c-a)*K,(d-b)*K),Image.BICUBIC)).astype(float); lo=A(p).astype(float); sat=lo.max(-1)-lo.min(-1); bgd=(np.abs(lo-221).max(-1)<13)&(sat<9)|(lo.min(-1)>236)
        if n in('front','side','back'): bgd=A(Image.open(D+f'ref/{n}.png'))[...,3]<128
        elif n=='cchest': pass
        big=shock(big); e=edt(~bgd if n!='cchest' else np.pad(~bgd,0)); w=A(Image.fromarray(np.clip((e-1.3)/1.6,0,1).astype('f')).resize(((c-a)*K,(d-b)*K),Image.BILINEAR)); out[n+'_c']=big.astype('f'); out[n+'_z']=zb.astype('f'); out[n+'_w']=w
        Image.fromarray(np.clip(big,0,255).astype('uint8')).save(W+f'v_{n}.png')
    np.savez(W+'views.npz',**out); print('views ok')
Z=None
def proj(n,P,N,lo=.30,hi=.75,tol=2.2,mir=True):
    """colour and weight of view n at the points; the figure is symmetric, so both halves of front/back are averaged"""
    global Z
    if Z is None: z=np.load(W+'views.npz'); Z={k:z[k] for k in z.files}
    az,_,_,(a,b,c,d),f=VW[n]; r,u,dv=look.cam(az,0); acc=np.zeros(P.shape); wt=np.zeros(len(P))
    for s in((1,-1) if mir and az!=90 else (1,)):
        p=P*[s,1,1]; nn=N*[s,1,1]
        if az==90: g=np.sign(P[:,0]+1e-9); p=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],-1); nn=np.stack([N[:,0]*g,N[:,1],N[:,2]],-1)
        x,y=f(p); q=[(y-b)*K-.5,(x-a)*K-.5]; vis=sum((-(p@dv)<mc(Z[n+'_z'],[q[0]+R_*np.sin(t_),q[1]+R_*np.cos(t_)],order=0,mode='nearest')+tol+R_*.12).astype(float) for R_ in(0,4,8) for t_ in np.arange(6)*np.pi/3)/18; w=mc(Z[n+'_w'],q,order=1,mode='constant')*SM(lo,hi,nn@dv)*SM(.55,.98,vis); acc+=np.stack([mc(Z[n+'_c'][...,i],q,order=1,mode='nearest') for i in range(3)],-1)*w[:,None]; wt+=w
    return acc/np.maximum(wt,1e-5)[:,None],np.clip(wt,0,1)
SKIN=[(0,(26,22,31)),(.14,(46,39,52)),(.30,(64,55,69)),(.47,(82,71,86)),(.63,(98,86,100)),(.8,(116,102,114)),(1,(142,127,136))]
BONE=[(0,(34,27,24)),(.16,(78,65,55)),(.34,(134,117,98)),(.52,(180,164,139)),(.70,(211,198,172)),(.86,(231,221,199)),(1,(246,240,224))]
def unramp(c,R): l=[A(b)@[.3,.59,.11] for _,b in R]; return np.interp(c@[.3,.59,.11],l,[a for a,_ in R])
def soft(t,n=6,s=.36): q=t*n; f=np.floor(q); return (f+SM(.5-s,.5+s,q-f))/n
def curv(S,P,h): e=np.eye(3)*h; return (sum(S(P+e[i]).astype(float)+S(P-e[i]) for i in range(3))-6*S(P))/h
def match(t,ref,w):
    """give the free-painted tone the same spread as the sheet's own shading"""
    k=w>.8
    if k.sum()<500: return t
    a,b=np.percentile(t[k],[5,30,50,70,95]),np.percentile(ref[k],[5,30,50,70,95]); return np.interp(t,np.r_[a[0]-.3,a,a[-1]+.3],np.r_[b[0]-.10,b,b[-1]+.10])
def skin(g,P,N,ao):
    B=importlib.import_module('02_body'); S=B.BODY; lig=nrm(A([.12,-.50,.86])); Q=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],-1); NQ=np.stack([N[:,0]*np.sign(P[:,0]+1e-9),N[:,1],N[:,2]],-1)
    c1=np.clip(curv(S,Q,1.1),-1,1); c2=np.clip(curv(S,Q,2.8),-1.5,1.5); ax=dict(torso=A([.25,0,1.]),arm=A([.35,-.45,-1.]),leg=A([.1,.2,-1.]))[g]; ax=nrm(ax-NQ*(NQ@ax)[:,None]); st=sum(noise(Q+ax*s,1.7,1) for s in np.linspace(-7,7,11))/4.2
    t=.46+.17*(NQ@lig)+.36*(ao-.72)+.10*c1+.13*c2+.055*st+.035*noise(Q,9,0)
    acc=np.zeros(P.shape); wt=np.zeros(len(P))
    for n,k,lo,hi in(('front',1.,.38,.8),('side',.9,.40,.82),('back',1.,.38,.8)):
        c,w=proj(n,P,N,lo,hi); w=w*k*SM(200,165,c.max(-1)); w=w*SM(26,14,np.abs(c[:,0]-c[:,2]))*SM(15,7,c[:,0]-c[:,2]);
        if g=='torso' and n=='front': w=w*(1-SM(0,4,15+(P[:,2]-286)*.62-np.abs(P[:,0]))*SM(279,283,P[:,2]))      # the drawn jaw hangs in front of the chest here;
        c=c; acc+=c*w[:,None]; wt+=w
    if g=='torso':
        c,w=proj('cchest',P,N,.35,.75,mir=False); x,z=np.abs(P[:,0]),P[:,2]; w=w*SM(54,46,x)*SM(17.,18.5,np.hypot(x,z-271))*SM(230,238,z)*SM(317,309,z)*SM(200,165,c.max(-1))*2.2; acc+=c*w[:,None]; wt+=w
    C=acc/np.maximum(wt,1e-4)[:,None]; w=np.clip(wt,0,1); tp=unramp(C,SKIN); t=match(t,tp,w); t=t+.05*np.clip(c1,-1,1)*w; crease=SM(.22,.62,-c1)*.0
    T=np.clip(tp*w*.86+t*(1-w*.86),0,1); col=ramp(soft(T)*.45+T*.55,SKIN); tint=np.clip(C/np.maximum(C@[.3,.59,.11],8)[:,None],.8,1.25); tb=col/np.maximum(col@[.3,.59,.11],8)[:,None]; col=col*(1+.55*w[:,None]*(tint/tb-1))
    ink=SM(.30,.95,-curv(S,Q,2.0)*.85)*.55; col=lerp(col,np.tile(A([24,20,28.]),(len(P),1)),ink)
    if g=='torso':
        rr=np.hypot(P[:,0],P[:,2]-271); y=P[:,1]; f=importlib.import_module('02_body').HOLE[2]
        bore=SM(f+1.3,f+.5,rr)*SM(-.35,-.05,-(np.abs(N[:,1])-.6)); dep=np.clip(1-np.abs(y+6)/42,0,1); tb=.20-.12*dep+.05*noise(P*[1,.2,1],3,1); col=lerp(col,ramp(tb,SKIN),bore)
        th=np.degrees(np.arctan2(P[:,2]-271,P[:,0])); df=lambda a: np.abs((th-a+180)%360-180); Rr=15.3+.35*noise(P,2.6,2)
        for a_,l_,w_ in((71,3.2,9),(131,4.6,8),(179,5.8,9),(202,2.6,8),(240,4.2,9),(268,5.6,10),(304,4.8,9),(3,5.2,9),(38,1.8,8)): Rr=Rr+l_*np.clip(1-df(a_)/w_,0,1)**1.9                  # the torn edge, spike by spike from the chest callout
        fr_=(y<-28); rim=SM(.45,-.25,rr-Rr)*fr_*SM(f+.2,f+.9,rr); lip=SM(1.5,.5,rr-Rr)*SM(-.1,.45,rr-Rr)*fr_; col=lerp(col,ramp(.15+.07*np.clip(N[:,2],-1,1)+.03*noise(P,2,1),SKIN),rim*.92); col=lerp(col,col*1.22+6,lip*.55); dk=SM(-92,-98,y)*SM(340,336,P[:,2]); mouth=np.maximum(SM(-82,-93,y),dk)*(P[:,2]<352); col=lerp(col,np.tile(A([34,26,30.]),(len(P),1)),mouth*.8)
    if g in('arm','leg'):
        J=[j for _,j in(B.FING if g=='arm' else B.TOES)]
        for a,b,c,tip in J:                                                      # nail bed: a dark cuticle where the claw leaves the finger
            c_,b_=A(c[:3],float),A(b[:3],float); d=nrm(c_-b_); h=(P-c_)@d; near=np.linalg.norm(P-c_,axis=1)<c[3]*1.6; col=lerp(col,col*.45,near*np.exp(-((h-c[3]*.55)/.7)**2)*.8)
    return col
def horn(P,N,ao,att,dark=0.,warm=1.):
    lig=nrm(A([.2,-.55,.8])); s,u=att[:,0],att[:,1]; n=N.copy(); n[:,0]*=np.sign(P[:,0]+1e-9); t=.70+.22*(n@lig)+.14*(ao-.7)+.06*noise(P*[1,1,.6],1.2,1)+.05*np.cos(u*2*np.pi*3)-.34*SM(.30,.10,s)-.10*SM(.7,1,s)-dark; t=soft(np.clip(t,0,1),5,.38)*.6+np.clip(t,0,1)*.4
    return ramp(t,[(0,(48,38,34)),(.25,(98,84,72)),(.5,(150,135,116)),(.72,(190,176,152)),(.88,(214,203,180)),(1,(234,226,206))])
def bone(g,P,N,ao):
    S3=importlib.import_module('03_skull'); S=S3.SKULL if g=='skull' else S3.JAW; Q=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],-1); NQ=np.stack([N[:,0]*np.sign(P[:,0]+1e-9),N[:,1],N[:,2]],-1); L=S3.loc(Q) if g=='skull' else Q
    c1=np.clip(curv(S,L,.8),-1,1); c2=np.clip(curv(S,L,2.2),-1.5,1.5); t=.68+.13*(NQ@nrm(A([.1,-.5,.86])))+.42*(ao-.80)+.10*c1+.10*c2+.03*noise(Q,7,0)+.02*noise(Q,2.2,1)
    acc=np.zeros(P.shape); wt=np.zeros(len(P))
    for n,k,lo,hi in(('cskull',1.,.42,.80),('cside',1.,.42,.80),('back',.8,.3,.7)):
        Pp=P if g=='skull' else np.c_[P[:,0],S3.opn(P[:,1:],-S3.JA)]; c,w=proj(n,Pp if n=='cside' else P,N,lo,hi,1.6 if g=='skull' else 3.2,mir=False); w=w*k*SM(-4,6,c[:,0]-c[:,2])
        if g=='skull' and n!='back':                                           # keep the drawn hollows where the sculpted hollows are
            pass
        acc+=c*w[:,None]; wt+=w
    C=acc/np.maximum(wt,1e-4)[:,None]; w=np.clip(wt,0,1); tp=unramp(C,BONE); t=match(t,tp,w); w=w*(1-.75*SM(.18,.40,np.abs(tp-t))*(tp<t)); T=np.clip(tp*w*.8+t*(1-w*.8),0,1); col=ramp(soft(T,7)*.4+T*.6,BONE)
    col=lerp(col,np.tile(A([52,41,36.]),(len(P),1)),SM(.35,.95,-c1)*.6)
    yy_=0; over=lambda c,a: lerp(col,np.tile(A(c,float),(len(P),1)),np.clip(a,0,1))
    if g=='skull':
        dep=S3.FULL(L); hole=SM(-.3,-1.2,dep); col=lerp(col,ramp(.36-.34*SM(-.6,-5.5,dep)+.05*noise(Q,2.5,1),BONE),hole*.93)                  # sockets and nostrils darken with depth
        # hairline cracks, traced from the callouts
        cr=[(('f',[(237,30),(238,58),(230,78),(243,104),(245,120),(232,146),(233,170),(237,192)]),.20,.9),(('f',[(245,120),(265,97)]),.15,.8),(('f',[(236,262),(235,300),(237,340),(234,390),(235,440)]),.15,.6),(('s',[(1113,87),(1128,104),(1120,126),(1140,130),(1152,141),(1164,138)]),.19,.85),(('s',[(1120,126),(1100,130)]),.15,.6),(('s',[(985,122),(965,142),(945,165),(925,182)]),.15,.6),(('s',[(1150,232),(1158,212),(1166,200)]),.15,.6)]
        for (k,p),wd,am in cr:
            if k=='f': X=np.stack([235+P[:,0]*6.36,30+(387.5-P[:,2])*6.42],-1)/6.4; vis=SM(.15,.45,-N[:,1])
            else: X=np.stack([657+(P[:,1]+162.5)*5.79,550-(P[:,2]-301)*5.79],-1)/5.79; vis=SM(.15,.4,NQ[:,0])*(1 if p[0][0]!=985 else P[:,0]>0)
            p=A(p,float)/(6.4 if k=='f' else 5.79); d=np.full(len(P),1e9); L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; X=X+.35*np.stack([noise(P,2.2,0),noise(P,2.2,1)],-1); tp_=np.ones(len(P))
            for i_,(a,b) in enumerate(zip(p[:-1],p[1:])): h=np.clip(((X-a)@(b-a))/((b-a)@(b-a)),0,1); dd=np.linalg.norm(X-a-h[:,None]*(b-a),axis=1); u_=(L_[i_]+h*(L_[i_+1]-L_[i_]))/L_[-1]; tp_=np.where(dd<d,.35+.65*np.minimum(1,2.5*(1-u_)),tp_); d=np.minimum(d,dd)
            wd=wd*tp_*(1+.3*noise(P,1.1,2)); col=over((50,38,33),SM(wd+.05,wd*.3,d)*am*vis); hl=SM(wd*2.6,wd*1.2,d)*SM(wd*.8,wd*1.2,d)*vis*.25; col=over((240,232,212),hl)
    else: inn=np.maximum(SM(.2,.7,-NQ[:,0]),SM(.5,.8,N[:,2])*SM(5.5,4,Q[:,0])*SM(-141,-138,Q[:,1])); col=lerp(col,ramp(.30+.05*noise(Q,4,0)+.25*(ao-.6),BONE),inn*.88)
    under=SM(.35,.85,-N[:,2])*SM(.9,.5,ao)*.55; return lerp(col,col*[.52,.46,.44],under)
def wingp(P,N,ao,att,kind,fr):
    db=att[:,0]; f=(-N[:,1])>0; t=.44-.20*SM(4,0,db)+.10*noise(P*[1,.3,.35],2.6,1)*.5+.06*noise(P,6,0)-.12*SM(345,325,P[:,2])*0; mem=ramp(np.clip(t,0,1),[(0,(36,29,37)),(.25,(60,49,58)),(.5,(88,73,78)),(.75,(108,90,92)),(1,(128,108,108))]); t2=.42+.22*(N@nrm(A([.1,-.4,.9])))+.3*(ao-.7)+.05*noise(P,2,1); bn=ramp(np.clip(t2,0,1),SKIN)
    col=np.where((kind==5)[:,None],mem,bn); acc=np.zeros(P.shape); wt=np.zeros(len(P))
    for n in('front','back'): c,w=proj(n,P,N,.10,.45,3.2); w=w*SM(200,165,c.max(-1)); acc+=c*w[:,None]; wt+=w
    C=acc/np.maximum(wt,1e-4)[:,None]; w=np.clip(wt,0,1)*np.where(kind==5,.72,.45); return lerp(col,C,w)
def paint(g):
    q=np.load(W+f'low_{g}.npz'); T,Fi=tri(q); R=RES[g]; uv=q['uv'].copy(); uv[:,1]=1-uv[:,1]; lv=q['lv']; at=np.concatenate([q['v'][lv],q['n'][lv],q['att'][lv],q['tan'],q['sgn'][:,None]],1)
    S=np.c_[uv*R,np.zeros(len(uv))]; _,ti,Bc=look.zras(S,T.astype(np.int64),R,R); m=ti>=0; t=T[ti[m]]; b=Bc[m]; w=np.stack([1-b.sum(1),b[:,0],b[:,1]],-1)[...,None]; X=(at[t]*w).sum(1); kind=q['kind'][Fi[ti[m]]]; P,N,att,tg=X[:,:3],nrm(X[:,3:6]),X[:,6:9],X[:,9:12]; sg=np.sign(X[:,12])
    a=np.load(W+f'ao_{g}.npy')[::-1]; yy,xx=np.where(m); ao=mc(gf(a,.8),[(yy+.5)*a.shape[0]/R-.5,(xx+.5)*a.shape[1]/R-.5],order=1,mode='nearest'); col=np.full(P.shape,128.); H=N.copy(); s=np.isin(kind,(0,)); 
    if s.any(): B=importlib.import_module('02_body').BODY; p=B.snap(P[s],3); H[s]=B.grad(p,.65); col[s]=skin(g,p,H[s],ao[s])
    s=kind==10
    if s.any():
        K3=importlib.import_module('03_skull')
        if g=='skull': l=K3.SKULL.snap(K3.loc(P[s]),3); H[s]=K3.SKULL.grad(l,.35)@K3.M; p=K3.wor(l)
        else: p=K3.JAW.snap(P[s],3); H[s]=K3.JAW.grad(p,.35)
        col[s]=bone(g,p,H[s],ao[s])
    s=(kind==3); col[s]=horn(P[s],N[s],ao[s],att[s],.24 if g=='wing' else .03) if s.any() else col[s]; s=(kind==4); 
    if s.any(): col[s]=horn(P[s],N[s],ao[s],att[s],-.10)*[1.02,1.0,.97]
    s=kind==2
    if s.any(): r=att[s][:,0]; t_=.40+.20*np.abs(N[s][:,0])*0+.24*(N[s]@nrm(A([.5,.1,.8])))+.2*(ao[s]-.7)+.30*SM(.35,.95,r)+.05*noise(P[s],1.5,1); col[s]=ramp(soft(np.clip(t_,0,1),5)*.5+np.clip(t_,0,1)*.5,SKIN)
    s=np.isin(kind,(1,5)); col[s]=wingp(P[s],N[s],ao[s],att[s],kind[s],0) if s.any() else col[s]
    img=np.zeros((R,R,3)); img[m]=col; i=edt(~m,return_distances=False,return_indices=True); os.makedirs(D+'textures',exist_ok=True); Image.fromarray(np.clip(img[i[0],i[1]]+.5,0,255).astype('uint8')).save(D+f'textures/Riftshriek_{NAME[g]}_Color.png')
    # normal map: sculpt normal plus fine skin grain, in the mesh's own tangent frame
    sk=kind==0; eps=.35; hf=lambda p: .05*noise(p,1.5,0)+.045*noise(p*[1,1,.45],2.6,1); g3=np.zeros_like(P)
    if sk.any(): e=np.eye(3)*eps; g3[sk]=np.stack([(hf(P[sk]+e[j])-hf(P[sk]-e[j]))/(2*eps) for j in range(3)],-1)
    H=nrm(H-(g3-H*(g3*H).sum(-1,keepdims=True))); H=np.where(((H*N).sum(-1)<.2)[:,None],N,H); tg=nrm(tg-N*(tg*N).sum(-1,keepdims=True)); bt=np.cross(N,tg)*sg[:,None]; n=nrm(np.stack([(H*tg).sum(-1),(H*bt).sum(-1),(H*N).sum(-1)],-1)); img=np.zeros((R,R,3)); img[...,2]=1; img[m]=n; img=img[i[0],i[1]]; Image.fromarray(np.clip((img*.5+.5)*255+.5,0,255).astype('uint8')).save(D+f'textures/Riftshriek_{NAME[g]}_Normal.png'); print(g,'texels %.2f'%m.mean(),'sheet art covers',flush=True)
if __name__=='__main__':
    views() if sys.argv[1]=='views' else [paint(g) for g in sys.argv[1:]]
