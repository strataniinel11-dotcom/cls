"""Texture painter. Every texel knows its 3D position, so the sheet's artwork is laid on wherever a view sees the surface and the
hidden areas are painted by hand-made rules in the same palette. Also writes tangent-space normal maps (fine folds, bone sculpt, fur strands).
usage: paint.py views | <group>...  -> textures/CryptEmperor_<Group>_{Color,Normal}.png"""
import numpy as np, sys, os, pickle
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
from scipy.ndimage import distance_transform_edt as edt
from low_names import NAME,RES
T_='textures/CryptEmperor_'; G=list(NAME)
def lerp(a,b,k): return a*(1-np.asarray(k)[:,None])+np.asarray(b,float)*np.asarray(k)[:,None]
def ramp(t,stops): t=np.clip(t,0,1); x=[a for a,_ in stops]; c=A([b for _,b in stops],float); return np.stack([np.interp(t,x,c[:,i]) for i in range(3)],-1)
LUM=A([.3,.59,.11])
def unramp(c,R): l=[A(b)@LUM for _,b in R]; return np.interp(c@LUM,l,[a for a,_ in R])
def soft(t,n=6,s=.36): q=t*n; f=np.floor(q); return (f+SM(.5-s,.5+s,q-f))/n
def shock(a,n=9):
    """sharpens enlarged artwork into clean painted edges"""
    for i in range(n):
        b=gf(a,(1.3,1.3,0)); l=b.mean(-1); gy,gx=np.gradient(l); gyy,_=np.gradient(gy); gxy,gxx=np.gradient(gx); e=gx*gx*gxx+2*gx*gy*gxy+gy*gy*gyy; s=np.tanh(e*3)[...,None]
        up=np.roll(a,1,0)-a; dn=np.roll(a,-1,0)-a; lf=np.roll(a,1,1)-a; rt=np.roll(a,-1,1)-a; mx=np.maximum.reduce([up,dn,lf,rt,0*a]); mn=np.minimum.reduce([up,dn,lf,rt,0*a]); a=a+.28*np.where(s>0,mn*s,-mx*s); a=a+.05*(up+dn+lf+rt)
    return a
# ---------------------------------------------------------------- views of the sheet: azimuth, crop, world -> sheet pixel
K=4; _t=lambda az: cam(az)[0]
CZ=lambda z: np.interp(-z,[-330,-273.6,-257.8,-198,-150],[564.2-56.4*1.93,564.2,594.9,699,699+48*1.74])
VW=dict(front=(0,(95,88,412,522),lambda P:(251+P[:,0],502.5-P[:,2])),side=(90,(385,88,682,522),lambda P:(516+P[:,1],502.5-P[:,2])),back=(180,(714,88,986,522),lambda P:(842-P[:,0],502.5-P[:,2])),tq=(32,(990,88,1312,522),lambda P:(1141+P@_t(32),502.5-P[:,2])),
 cskull=(0,(60,528,245,728),lambda P:(151.7+P[:,0]*2.49,719-(P[:,2]-290)*2.533)),cside=(90,(340,532,524,728),lambda P:(409.7+P[:,1]*2.55,715.7-(P[:,2]-290)*2.5)),
 cchest=(0,(1081,539,1304,729),lambda P:(1192+P[:,0]*1.9,CZ(P[:,2]))),caxe=(34.216,(846,536,1030,716),lambda P:(P[:,0]*1.385-P[:,2]*.635+1066.9,-P[:,0]*.822-P[:,2]*1.14+1062.7)))
def classes(a):
    mx,mn=a.max(-1),a.min(-1); rb=a[...,0]-a[...,2]; rg=a[...,0]-a[...,1]; gb=a[...,1]-a[...,2]; bg=(mn>196)&(mx-mn<14)
    return dict(cloth=(mx<112)&(np.abs(rb)<22)&(rg<14),fur=(mx<122)&(rb<34)&(rg<16),red=(rg>28)&(rb>28)|(mx<60)&(rg>7),gold=((rb>30)&(rg<.62*rb)&~bg)|(mx<62)&(rb>14),bone=(rb>7)&~bg&(rg<30),steel=(mx-mn<26)&~bg)
def whole():
    V=[];T=[];o=0
    for g in G:
        q=np.load(W+f'low_{g}.npz'); V.append(q['v']); T.append(q['f']+o); o+=len(q['v'])
        if g=='leg': V.append(q['v']*[-1,1,1]+[9,0,0]); T.append(q['f']+o); o+=len(q['v'])
    return np.concatenate(V),np.concatenate(T).astype(np.int64)
def views():
    V,T=whole(); im=Image.open(D+'ref/sheet.jpg').convert('RGB'); out={}
    for n,(az,(a,b,c,d),f) in VW.items():
        r,u,dv=cam(az); x,y=f(V); S=np.stack([(x-a)*K,(y-b)*K,-(V@dv)],-1).astype(float); zb,_,_=zras(S,T,(d-b)*K,(c-a)*K); p=im.crop((a,b,c,d)); up=lambda m: A(Image.fromarray(m.astype('f')).resize(((c-a)*K,(d-b)*K),Image.BILINEAR)); lo=A(p).astype(float)
        out[n+'_c']=shock(A(p.resize(((c-a)*K,(d-b)*K),Image.BICUBIC)).astype(float)).astype('f'); out[n+'_z']=zb.astype('f')
        C_=classes(lo); from scipy.ndimage import binary_opening as bo, grey_closing as gc; far=edt(~bo(C_['red']&(lo.max(-1)>75)|C_['gold']&(lo.max(-1)>75),iterations=1))
        L_=out[n+'_c'].max(-1); cl=gf(gc(L_,size=(13,13)),1.5); out[n+'_k']=np.clip(1+.8*(cl/np.maximum(L_,6)-1),1,4).astype('f')          # lifts thin ink lines out of the cloth: the painter draws its own along the real edges
        for k,m in C_.items():
            m=~__import__('scipy.ndimage',fromlist=['x']).binary_opening(~m,iterations=0) if 0 else m; e=edt(m); s=dict(cloth=(1.6,1.6),fur=(1.4,1.6),red=(.6,1.2),gold=(.3,1.),bone=(.6,1.2),steel=(.8,1.2))[k]; out[f'{n}_{k}']=up(np.clip((e-s[0])/s[1],0,1)*(np.clip((far-3.)/2.,0,1) if k=='cloth' else 1))
        Image.fromarray(np.clip(out[n+'_c'],0,255).astype('uint8')).save(W+f'v_{n}.png')
    np.savez(W+'views.npz',**out); print('views ok')
Z=None
def proj(n,P,N,cls,lo=.30,hi=.75,tol=2.0,blur=0,mirror=False,novis=False):
    """colour and weight of view n at the points; cls = which painted material may be used"""
    global Z
    if Z is None: Z=np.load(W+'views.npz')
    if (n,'z') not in CH: CH[(n,'z')]=Z[n+'_z']; CH[(n,'c')]=Z[n+'_c'].astype('f')
    if (n,cls) not in CH: CH[(n,cls)]=Z[f'{n}_{cls}']
    c=CH[(n,'c')]
    if cls=='cloth':
        if (n,'ck') not in CH: CH[(n,'ck')]=c*Z[n+'_k'][...,None]
        c=CH[(n,'ck')]
    if blur:
        if (n,cls,blur) not in CH: m=CH[(n,cls)]; w=gf(m,blur*K)+1e-3; CH[(n,cls,blur)]=np.stack([gf(c[...,i]*m,blur*K)/w for i in range(3)],-1)
        c=CH[(n,cls,blur)]
    az,(a,b,c1,d1),f=VW[n]; r,u,dv=cam(az); x,y=f(P); q=[(y-b)*K-.5,(x-a)*K-.5]; w=mc(CH[(n,cls)],q,order=1,mode='constant')*SM(lo,hi,np.abs(N@dv) if novis else N@dv)
    if not novis: vis=sum((-(P@dv)<mc(CH[(n,'z')],[q[0]+R_*np.sin(t_),q[1]+R_*np.cos(t_)],order=0,mode='nearest')+tol+R_*.14).astype(float) for R_ in(0,4,8) for t_ in np.arange(6)*np.pi/3)/18; w=w*SM(.55,.98,vis)
    return np.stack([mc(c[...,i],q,order=1,mode='nearest') for i in range(3)],-1),w
CH={}
def gather(L,P,N,cls,**k):
    """several views: the one that faces the surface best wins softly"""
    acc=np.zeros(P.shape); wt=np.zeros(len(P)); cov=np.zeros(len(P))
    for n,pr,lo,hi,mask in L: c,w=proj(n,P,N,cls,lo,hi,**k); w=w*mask; q=pr*w**2; acc+=c*q[:,None]; wt+=q; cov=np.maximum(cov,w)
    return acc/np.maximum(wt,1e-6)[:,None],cov
def match(t,ref,w,m=.10):
    """give the free-painted tone the same spread as the sheet's own shading"""
    k=w>.8
    if k.sum()<500: return t
    a,b=np.percentile(t[k],[5,30,50,70,95]),np.percentile(ref[k],[5,30,50,70,95]); a=np.maximum.accumulate(a+np.arange(5)*1e-5); return np.interp(t,np.r_[a[0]-.3,a,a[-1]+.3],np.r_[b[0]-m,b,b[-1]+m])
CLOTH=[(0,(10,9,10)),(.10,(21,21,23)),(.28,(36,36,38)),(.52,(52,52,54)),(.72,(62,62,63)),(.88,(75,74,74)),(1,(94,91,87))]
FUR=[(0,(10,9,10)),(.12,(23,22,23)),(.28,(35,34,35)),(.48,(47,45,45)),(.66,(60,57,55)),(.84,(77,72,68)),(1,(106,98,92))]
BONE=[(0,(38,30,22)),(.10,(60,50,37)),(.24,(98,85,70)),(.42,(138,124,105)),(.60,(174,160,139)),(.76,(203,192,171)),(.89,(226,217,197)),(1,(244,238,221))]
GOLD=[(0,(38,22,6)),(.14,(66,44,16)),(.30,(106,78,38)),(.48,(150,114,58)),(.64,(188,150,82)),(.80,(219,184,112)),(.92,(243,220,156)),(1,(255,246,206))]
RED=[(0,(38,6,7)),(.12,(60,13,14)),(.30,(86,29,30)),(.52,(116,44,44)),(.74,(143,57,57)),(.90,(161,74,72)),(1,(184,96,92))]
STEEL=[(0,(14,14,16)),(.14,(34,34,37)),(.34,(58,58,62)),(.52,(78,78,82)),(.68,(108,109,113)),(.84,(156,157,162)),(1,(214,215,219))]
LEATH=[(0,(28,16,8)),(.2,(56,38,24)),(.45,(92,68,46)),(.68,(122,93,66)),(.86,(148,118,88)),(1,(178,148,116))]
LIT=nrm(A([-.38,-.50,.78]))
def side_light(N): return N@LIT*.75+(N@nrm(A([.1,-.8,.6])))*.25
def tone(C,w,t,R,k=.88,ks=.4,n=6):
    """sheet tone where covered, painted tone elsewhere, in one palette; keeps a little of the sheet's own hue"""
    tp=unramp(C,R); t=match(t,tp,w); W_=w*k; T=np.clip(tp*W_+t*(1-W_),0,1); col=ramp(soft(T,n)*ks+T*(1-ks),R); tint=C/np.maximum(C@LUM,8)[:,None]; tb=col/np.maximum(col@LUM,8)[:,None]; return col*(1+.6*w[:,None]*(np.clip(tint/np.maximum(tb,.05),.75,1.3)-1)),T
# ---------------------------------------------------------------- cloth
def cloth_paint(X,red=False):
    P,N,H,ao,at,nm=X['P'],X['N'],X['H'],X['ao'],X['att'],X['nm']; u,v,ed,sd=at[:,0],at[:,1],X['ed'],at[:,3]; ins=sd==1; ring=np.isin(nm,('sleeveL','sleeveR')); hor=np.isin(nm,('cowl','wrapA','wrapB','belt'))
    F2=np.stack([u,v,X['pi']*37.],-1); al=np.where(hor[:,None],F2[:,[1,0,2]],F2)                                  # brush strokes follow the hang of the cloth
    st=noise(al/[1.7,30,1],1.,0)*.55+noise(al/[3.6,60,1],1.,1)*.7+noise(al/[.8,16,1],1.,2)*.35; blot=noise(P,13.,1)
    ins=ins&(nm!='sidetail'); bn=X['bend']; t=.50+.26*side_light(H)+.20*(ao-.62)+.085*st+.05*blot+.16*np.clip(bn*2.2,-1,1)
    if red: hems=[(n,pr,lo,hi,np.ones(len(P))) for n,pr,lo,hi in(('front',1.,.35,.75),('cchest',1.3,.4,.8),('side',.8,.4,.8),('back',.9,.4,.8),('tq',.35,.5,.85))]; cls='red'; R=RED
    else: hems=[(n,pr,lo,hi,np.ones(len(P))*(1. if n!='tq' else SM(.97,.80,np.maximum(np.abs(N[:,1]),np.abs(N[:,0]))))) for n,pr,lo,hi in(('front',1.,.42,.80),('cchest',1.2,.45,.8),('side',.8,.48,.86),('back',1.,.40,.80),('tq',.4,.5,.85))]; cls='cloth'; R=CLOTH
    hk=SM(10,14,np.hypot(P[:,0]-24.6,P[:,2]-190)); hems=[(n,pr,lo,hi,m*(hk if n!='back' else 1)*np.where((nm=='skirt')&(n!='back')&(P[:,1]<0),SM(180,160,P[:,2]),1)*(np.where(nm=='cowl',SM(287,274,P[:,2]),1) if n!='back' else 1)*((P[:,2]>200)*1 if n=='cchest' and not red else (P[:,2]>187) if n=='cchest' else 1)) for n,pr,lo,hi,m in hems]; C,w=gather(hems,P,N,cls,tol=2.4); w=w*~ins*(sd!=2); col,T=tone(C,w*1.,t,R,.80 if not red else .72,.35)
    if ins.any():                                                             # the inside of coat, sleeves and robe stays in shadow
        ti=.24+.10*side_light(H)+.22*(ao-.5)+.05*st; col[ins]=ramp(np.clip(ti[ins]*(.62-.25*SM(180,215,P[ins,2]) if not red else .75),0,1),R)*([.98,.98,1.01] if not red else [.8,.7,.7])
    # raw torn edge: a dark drawn line, a worn lighter thread just inside it
    j=noise(F2,2.1,1)*.18; e=ed+j; nohem=((nm=='coat')&(P[:,2]>268))|(ring&(v<20))|((nm=='skirt')&(P[:,2]>195)); worn=SM(.75,1.2,e)*SM(2.6,1.3,e)*~nohem*(.5+.5*np.clip(noise(F2,1.3,0),-1,1)); col=lerp(col,col*1.28+5,np.clip(worn*.55,0,1)); ink=SM(.95,.45,e)*~nohem*np.where(ins,.6,.88); col=lerp(col,np.tile(A([9,8,9.] if not red else [34,6,7.]),(len(P),1)),ink)
    low=SM(120,20,P[:,2])*.10 if not red else 0*u; col=col*(1-low)[:,None]*(1-.0*ed)[:,None]
    if not red: col=lerp(col,col*[.95,.97,1.05],SM(110,30,P[:,2])*.8)          # hems drift to a cold blue black
    X['h']=.055*noise(al/[.55,7,1],1.,2)+.03*noise(F2,.8,0); return col
# ---------------------------------------------------------------- fur
def fur_paint(X):
    P,N,ao,at,nm,uvp=X['P'],X['N'],X['ao'],X['att'],X['nm'],X['uvp']; lock=(at[:,2]>0)&(at[:,2]<1.0001)&(at[:,3]>=7)|((at[:,3]>=7)&(at[:,2]!=9)); under=at[:,3]>=7.5; shell_=nm=='mantle'; al=at[:,0]; ac=at[:,1]; sd=at[:,2]
    # strands: thin along the across direction, long along the growth
    q=np.where(lock[:,None],np.stack([ac*1.9+sd*311,al*2.2+sd*97,sd*53],-1),np.where(shell_[:,None],np.stack([at[:,0]/1.2,at[:,1]/9,0*al],-1),np.stack([at[:,0]*230/1.2,at[:,1]*60/9,0*al+5],-1)))
    s1=noise(q*[1.7,1.2,1],1.,0); s2=noise(q*[3.6,1.4,1],1.,1); s0=noise(q*[.7,.8,1],1.,2); big=noise(P,9.,0)
    t=np.where(lock,.38+.11*np.interp(al,[0,.25,.6,.9,1],[0,.5,1,.8,.5])+.02*(np.modf(sd*7.13)[0]*2-1),.46)+.10*s1+.13*s2+.05*s0+.13*big+.13*side_light(N)+.14*(ao-.5)
    C,w=gather([('front',1.,.25,.7,1.),('side',1.,.3,.75,1.),('back',1.,.3,.7,1.),('tq',.4,.4,.8,1.)],P,N,'fur',tol=5.,blur=1.6); tp=unramp(C,FUR); base=match(t,tp,w,.14); t=base+.75*w*(tp-np.median(tp[w>.5]) if (w>.5).any() else 0)*.9
    back=shell_*SM(.55,.9,N[:,1])
    if shell_.any(): C2,w2=gather([('back',1.,.3,.7,1.)],P,N,'fur',tol=2.5); t2=unramp(C2,FUR); k=w2*back*.75; t=t*(1-k)+t2*k                                   # smooth hide with the drawn drape at the back
    col=ramp(soft(np.clip(t,0,1),7)*.3+np.clip(t,0,1)*.7,FUR); col=np.where(under[:,None],col*.45,col); ed=np.where(shell_&(sd<30),sd,9.)*1.
    if shell_.any(): e=X['ed']; m=shell_&(at[:,3]!=1); col=lerp(col,np.tile(A([10,9,10.]),(len(P),1)),m*SM(.9,.4,e)*.8); col=np.where((shell_&(at[:,3]==1))[:,None],col*.4,col)
    tipk=lock*SM(.93,1.,al)*.0; col=lerp(col,col*.5,tipk); X['h']=np.where(lock,.16,.20)*(s1*.8+s2*.55); return col
# ---------------------------------------------------------------- metals
def gold_paint(g,X):
    P,N,ao,at,nm=X['P'],X['N'],X['ao'],X['att'],X['nm']; up=N[:,2]; l=side_light(N); band=.5+.5*np.cos(4.2*(up-.45)); wear=noise(P,1.5,0)*.045+noise(P,5,1)*.05; sc=np.clip(noise(P*[1,1,3.],.9,2)-1.6,0,1)*.25
    t=.40+.26*l+.14*band*np.clip(l+.4,0,1)+.34*(ao-.60)+wear-sc
    if g=='crown':
        cr=nm=='crown'; inn=cr&(at[:,3]==1); e=X['ed']; th=np.arctan2(P[:,0],-(P[:,1]-.7)); sd_=(th+np.pi/8)%(np.pi/4)-np.pi/8; t=t-np.where(cr,.13*np.tanh(sd_*22.5/.18)*SM(343,347,P[:,2]),0); t=t+np.where(cr&~inn,.22*SM(1.25,.55,e)*SM(.1,.5,e)-.12*SM(1.2,2.2,e)*SM(3.6,2.2,e),0)+np.where(nm=='stud',.12*l+.05,0)
        C,w=gather([('cskull',1.,.45,.85,1.),('cside',1.,.45,.85,1.),('back',.6,.4,.8,1.),('tq',.2,.5,.9,1.)],P,N,'gold',tol=1.6,blur=2.2); w=w*np.where(inn,0,1)*SM(.35,1.1,np.where(cr,e,2)); col,T=tone(C,w,t,GOLD,.55,.35,7); col=np.where(inn[:,None],col*[.66,.60,.52],col)
        ink=cr*SM(.42,.16,e)*.75+np.exp(-((P[:,2]-333.0)/.22)**2)*cr*~inn*.7+np.exp(-((P[:,2]-335.25)/.2)**2)*cr*~inn*.6
        th=np.arctan2(P[:,0],-(P[:,1]-.7)); k=np.round(th/(np.pi/4)); d=np.abs(th-k*np.pi/4)*22.5; big=np.where(np.abs(k)<.5,1.35,1.); dia=d/(1.9*big)+np.abs(P[:,2]-340.4)/(2.9*big); ink=ink+cr*~inn*SM(1.32,1.05,dia)*SM(.9,1.0,dia)*.75                # drawn lines round rims and diamonds
        col=lerp(col,np.tile(A([44,26,8.]),(len(P),1)),np.clip(ink,0,1))
    else:
        med=np.isin(nm,('medal','clasp')); star=nm=='star'; r=at[:,2]; t=t+np.where(med,.06,0); C,w=gather([('cchest',1.,.5,.9,1.*(med|star)),('front',.5,.5,.9,1.*(med|star))],P,N,'gold',tol=2.5); w=w*np.where(star,.6,1.); col,T=tone(C,w,t,GOLD,.42,.35,7)
        ink=np.where(nm=='medal',np.exp(-((r-6.62)/.30)**2)*.8+np.exp(-((r-5.32)/.16)**2)*.6,0)+np.where(nm=='clasp',np.exp(-((r-4.45)/.22)**2)*.75,0)+np.where(star,SM(.5,.2,X['ed'])*.7,0); col=lerp(col,np.tile(A([48,28,8.]),(len(P),1)),np.clip(ink,0,1))
        ch=np.isin(nm,('link','hook')); col=np.where(ch[:,None],col*[.93,.88,.80],col)
    X['h']=.03*noise(P,.8,0)+.05*np.minimum(noise(P,2.4,1),0); return col
def axe_paint(X):
    P,N,ao,at,nm=X['P'],X['N'],X['ao'],X['att'],X['nm']; col=np.zeros(P.shape); h=np.zeros(len(P)); l=side_light(N)
    s=np.isin(nm,('bladeU','bladeL'))
    if s.any():
        p,a=P[s],at[s]; d=a[:,2]; C,w=proj('caxe',p,N[s],'steel',.2,.6,novis=True); bev=SM(12.,11.2,d); grit=noise(p,7,0)*.05+noise(p,1.8,1)*.03; tb=.80+.10*np.sin(p[:,0]*.11+p[:,2]*.07+noise(p,14,1))-.10*SM(3,11,d)+grit; tp_=.40+grit-.06*SM(12.,16,d); t=np.where(bev>.5,tb,tp_); c,_=tone(C,w*(a[:,3]<1.5),t,STEEL,.92,.2,7)
        rng=np.random.RandomState(3); sc=np.zeros(len(p)); hl=np.zeros(len(p))
        for i in range(34):                                                       # fine scratches and a few chips
            o=A([rng.uniform(15,110),rng.uniform(280,398)]); an=rng.uniform(-.4,1.2); L=rng.uniform(3,11); q=p[:,[0,2]]-o; x_=q[:,0]*np.cos(an)+q[:,1]*np.sin(an); y_=-q[:,0]*np.sin(an)+q[:,1]*np.cos(an)+.02*x_**2; wd=rng.uniform(.10,.22)*(1-np.clip(np.abs(x_)/L,0,1)); m=np.exp(-(y_/np.maximum(wd,.02))**2)*(np.abs(x_)<L); sc=np.maximum(sc,m); hl=np.maximum(hl,np.exp(-((y_-.28)/.16)**2)*(np.abs(x_)<L*.8))
        c=lerp(c,c*1.22+10,hl*.35); c=lerp(c,c*.45,sc*.6); e=SM(.55,.2,X['ed'][s]); c=lerp(c,np.tile(A([20,20,23.]),(len(p),1)),e*.7); col[s]=c; h[s]=.03*noise(p,1.2,0)-.12*sc+.10*np.minimum(noise(p,4.,1),0)
    s=nm=='shaft'
    if s.any():
        p,n=P[s],N[s]; r=at[s][:,2]; x=at[s][:,0]; t=.30+.24*l[s]+.16*np.exp(-((n@LIT-.72)/.13)**2)+.3*(ao[s]-.65)+.05*noise(p*[1,1,1],2.2,0)+.05*noise(p,8,1)-.0*r; L_=np.sqrt(1+.68**2+.366**2); xx=x/L_; ln=sum(np.exp(-((xx-q)/.22)**2) for q in(34.6,44.2,49.2,78.0,82.2,30.2)); c=ramp(soft(np.clip(t,0,1),6)*.35+np.clip(t,0,1)*.65,STEEL)*[.97,.97,1.0]; col[s]=lerp(c,np.tile(A([13,13,15.]),(len(p),1)),np.clip(ln,0,1)*.75); h[s]=.05*noise(p,1.4,0)
    s=nm=='pommel'
    if s.any(): t=.42+.30*l[s]+.14*np.exp(-((N[s]@LIT-.75)/.14)**2)+.3*(ao[s]-.65)+.05*noise(P[s],2,0)+.05*noise(P[s],5,1); col[s]=ramp(soft(np.clip(t,0,1),7)*.35+np.clip(t,0,1)*.65,GOLD); h[s]=.04*noise(P[s],1.4,0)
    s=nm=='grip'
    if s.any():
        x=at[s][:,0]; an=at[s][:,1]; r=np.maximum(at[s][:,2],5.); PT=11.5; j=.25*noise(P[s],3,0); k=1/np.sqrt(1+(PT/(2*np.pi*6))**2); D1=np.abs(((x+j)/PT+an)%1-.5)*PT*k; D2=np.abs(((x+j)/PT-an)%1-.5)*PT*k; d=np.minimum(D1,D2); body=(r<6.6); cord=SM(.62,.30,d)*body; lip=SM(.62,.85,d)*SM(1.5,.9,d)*body
        t=.58+.24*l[s]+.25*(ao[s]-.6)+.07*noise(P[s]*[1,1,1],1.3,0)+.09*noise(P[s],5,1)+.06*np.where(x*0+1>0,noise(np.stack([x*.25,an*18,0*x],-1),1.,2),0); c=ramp(soft(np.clip(t,0,1),6)*.35+np.clip(t,0,1)*.65,LEATH); c=lerp(c,c*1.18+6,lip*.5); c=lerp(c,np.tile(A([36,21,12.]),(len(x),1)),cord*.92); L_=np.sqrt(1+.68**2+.366**2); xx=x/L_; ln=np.exp(-((xx+60.4)/.25)**2)+np.exp(-((xx+134.1)/.3)**2); col[s]=lerp(c,np.tile(A([26,14,7.]),(len(x),1)),np.clip(ln,0,1)*.8); h[s]=-.35*cord+.10*lip+.05*noise(P[s],.9,1)
    X['h']=h; return col
# ---------------------------------------------------------------- bone
def curv(S,P,h): e=np.eye(3)*h; return (sum(S(P+e[i]).astype(float)+S(P-e[i]) for i in range(3))-6*S(P))/h
def polyl(X,p,wd,P):
    """distance to a hand traced crack, thinner towards its end"""
    p=A(p,float); d=np.full(len(X),1e9); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; tp=np.ones(len(X)); X=X+.16*np.stack([noise(P,1.1,0),noise(P,1.1,1)],-1)
    for i,(a,b) in enumerate(zip(p[:-1],p[1:])): h=np.clip(((X-a)@(b-a))/((b-a)@(b-a)),0,1); dd=np.linalg.norm(X-a-h[:,None]*(b-a),axis=1); u=(L[i]+h*(L[i+1]-L[i]))/L[-1]; tp=np.where(dd<d,.35+.65*np.minimum(1,2.5*(1-u)),tp); d=np.minimum(d,dd)
    wd=wd*tp; return SM(wd+.07,wd*.3,d),SM(wd*3,wd*1.3,d)*SM(wd*.8,wd*1.3,d)
def bone_paint(g,X):
    P,N,H,ao=X['P'],X['N'],X['H'],X['ao']; S=X['S']; limb=g in('armL','armR','leg'); c1=np.clip(curv(S,X['Ps'],1.3 if limb else .7),-1,1); c2=np.clip(curv(S,X['Ps'],2.0),-1.5,1.5); grain=noise(P,6,0)*.030+noise(P,1.7,1)*.022
    t=.70+.15*side_light(H)+.40*(ao-.80)+(.03 if limb else .10)*c1+(.05 if limb else .11)*c2+grain
    ink=SM(.30,.95,-c1)*.62 if not limb else SM(.16,.65,-c1)*.72; ao=np.maximum(ao,.45) if g=='skull' else ao; t=t if g!='skull' else t+.40*(ao-X['ao'])*(P[:,1]>2)
    if g in('skull','jaw'):
        C,w=gather([('cskull',1.,.45,.82,SM(340,336,P[:,2])),('cside',1.,.45,.82,SM(338.5,335.5,P[:,2])*(1-SM(6,12,P[:,1])*SM(327,319,P[:,2])))],P,N,'bone',tol=1.6 if g=='skull' else 2.6); tp=unramp(C,BONE); t=match(t,tp,w); w=w*(1-.75*SM(.16,.36,np.abs(tp-t))*(tp<t)); T=np.clip((tp*w*.8+t*(1-w*.8))-.05,0,1); col=ramp(soft(T,7)*.18+T*.82,BONE)
    else: T=np.clip(t-(.12 if g=='ribs' else .20),0,1); col=ramp(soft(T,7)*.4+T*.6,BONE)*[1.,.985,.955]
    col=lerp(col,np.tile(A([48,38,28.]),(len(P),1)),ink)
    if g=='skull':
        x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; so=np.hypot((x-9.0)/5.9,(z-321.0)/5.2); sock=SM(1.12,.92,so)*SM(-21.5,-18.6,y)*SM(6,2,y); no=SM(1.15,.85,np.hypot(x/np.interp(z,[309,312,320],[3.4,3.4,1.6]),(z-314.2)/5.4))*SM(-24.6,-22.4,y)*SM(4,0,y); k=np.maximum(sock,no); col=lerp(col,ramp(.62+.10*side_light(N),BONE),k); col=lerp(col,ramp(.13-.10*SM(-19,-12,y)+.03*noise(P,2,1),BONE),k*.95)
        inside=SM(-.2,-.8,(P*[0,1,0]).sum(1)*0+1)
        for v,p,wd,am in (('s',[(-1,337),(1,334.6),(4,333.8),(8,334.3),(11.5,333),(13.6,330.4),(15,327.4),(14.2,325.6)],.13,.6),('s',[(16,322.5),(18.5,324.2),(21,323.6),(23.6,325.2)],.12,.55),('b',[(3,336),(1,332),(3.5,328.5),(1.6,325),(4,321)],.13,.7),('b',[(3.5,328.5),(7.5,327)],.10,.6),('b',[(1,332),(-3.6,330.6)],.10,.6)):
            q,vis=(np.stack([P[:,0],z],-1),SM(.15,.45,-N[:,1])) if v=='f' else (np.stack([-P[:,0],z],-1),SM(.1,.4,N[:,1])) if v=='b' else (np.stack([y,z],-1),SM(.15,.4,np.abs(N[:,0]))); a,b=polyl(q,p,wd,P); col=lerp(col,np.tile(A([54,42,31.]),(len(P),1)),a*am*vis); col=lerp(col,np.tile(A([246,240,224.]),(len(P),1)),b*vis*.22); X['h']=X.get('h',0)-.10*a*vis
        inn=SM(20,17,np.hypot(P[:,0],(P[:,1]-1)*.95))*SM(290,296,z)*SM(334,331,z)*(ao<.12); col=lerp(col,col*.4,inn*.8)
    if g in('skull','jaw'):                                                    # teeth are drawn: thin dark lines between them, along the gums and the bite
        import bones; AR=A(bones.ARCH,float); fa=np.r_[[[-AR[0,0],AR[0,1]]],AR,[AR[-1]+(AR[-1]-AR[-2])]]; C_=spl(fa,240); sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C_,axis=0),axis=1))]; from scipy.spatial import cKDTree as KD; d,j=KD(C_).query(np.c_[np.abs(P[:,0]),P[:,1]]); s_=sl[j]; sc=sl[KD(C_).query(AR)[1]]; bd=np.r_[sl[KD(C_).query([0,AR[0,1]])[1]],(sc[1:]+sc[:-1])/2,sc[-1]+1.7]; bi=np.interp(s_,sc,A(bones.BITE)); near=(d<2.4)&(s_<bd[-1]+.1); ct=np.interp(s_,sc,sc); m=np.abs(s_[:,None]-sc[None]).argmin(1); wd=np.interp(s_,sc,A(bones.TW)); r=(s_-sc[m])/np.maximum(wd,.5); z=P[:,2]
        gum=301.25+bi+4.05-.12*m-.75*r*r if g=='skull' else 301.25+bi-3.2+.06*m+.7*np.clip(r*r,0,.6)*np.interp(m,[3,5],[1,.0]); body=near*(SM(gum+.1,gum-.1,z) if g=='skull' else SM(gum-.1,gum+.1,z)); out_=SM(-.15,.25,(N*np.c_[P[:,0],P[:,1]+12,0*z]).sum(1)/np.maximum(np.hypot(P[:,0],P[:,1]+12),1)); tk=body*(z>298)*out_
        tc=ramp(np.clip(.80+.10*side_light(N)+.05*noise(P,1.5,0)-.10*r*r-.10*SM(1.2,0,np.abs(z-gum)),0,1),BONE)*[1.,.995,.97]; col=lerp(col,tc,tk*.85); ln=np.exp(-((np.abs(s_[:,None]-bd[None]).min(1))/.17)**2)*body*out_+np.exp(-((z-gum)/.17)**2)*near*out_*.8; col=lerp(col,np.tile(A([58,46,35.]),(len(P),1)),np.clip(ln,0,1)*.85); X['h']=X.get('h',0)-.12*np.clip(ln,0,1)
        if g=='skull': root=near*out_*SM(gum,gum+.4,z)*SM(gum+4.5,gum+1,z); col=lerp(col,col*[.80,.76,.70],root*SM(.35,.8,np.abs(r))*.55)
    if g=='jaw': x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; inn=SM(.2,.7,-N[:,0]*np.sign(P[:,0]))*.0; col=lerp(col,col*[.5,.44,.38],np.clip(SM(.25,.7,N[:,1])*SM(2,-6,y)+SM(.45,.12,ao)*.6,0,.8))
    if g=='ribs':
        bk=SM(-2,8,P[:,1]); col=lerp(col,col*[.80,.76,.71],bk*.75)                    # the back of the cage and the spine sink into the dark coat
    if g in('armL','armR','leg'):                                              # hairline cracks along the shafts
        q=noise(P*[1,1,.35],2.6,2); f=np.exp(-(q/.05)**2)*SM(.5,1.1,noise(P,5.5,1)); col=lerp(col,col*.62,f*.55)
    under=SM(.35,.85,-N[:,2])*SM(.9,.5,ao)*.45; col=lerp(col,col*[.56,.50,.46],under); X['h']=X.get('h',0)+.022*noise(P,.8,0)+.03*np.minimum(noise(P,2.2,1),0); return col
# ---------------------------------------------------------------- texels
def fine_normals(X):
    """normals and fold bend of the cloth with its fine folds, evaluated on the flat pattern"""
    import cloth; H=X['N'].copy(); bend=np.zeros(len(H)); at=X['att']
    for n,S in(('coat',cloth.COAT),('skirt',cloth.SKIRT),('mantle',cloth.MANT)):
        m=(X['nm']==n)&(at[:,3]<2)
        if not m.any(): continue
        p=at[m][:,:2]; o=S.fold; fn,co=o.fine,o; res=[]
        for f in(fn,co): S.fold=f; res.append(frame(S,p,.9)[2])
        S.fold=o; sg=np.sign((res[1]*X['N'][m]).sum(1)); d=(res[0]-res[1])*sg[:,None]; H[m]=nrm(X['N'][m]+d*.9); th=np.degrees(p[:,0]/S.K); z=-p[:,1]; g=lambda q: fn(np.degrees(q/S.K),z); e=2.2; bend[m]=-(g(p[:,0]+e)+g(p[:,0]-e)-2*g(p[:,0]))/e*np.where(at[m][:,3]==1,-1,1)
    return H,bend
def paint(g):
    q=np.load(W+f'low_{g}.npz'); R=RES[g]; f=q['f']; uv=q['uv'].copy(); uv[:,1]=1-uv[:,1]; lv=f.ravel(); px=1/np.sqrt(np.median(.5*np.abs(cross2(uv.reshape(-1,3,2)[:,1]-uv.reshape(-1,3,2)[:,0],uv.reshape(-1,3,2)[:,2]-uv.reshape(-1,3,2)[:,0]))[~q['rim']]/np.maximum(.5*np.linalg.norm(np.cross(q['v'][f[:,1]]-q['v'][f[:,0]],q['v'][f[:,2]]-q['v'][f[:,0]]),axis=1)[~q['rim']],1e-9)))
    at=np.concatenate([q['v'][lv],q['n'][lv],q['att'][lv],q['tan'],q['sgn'][:,None]],1); T=np.arange(len(lv)).reshape(-1,3); T=T[~q['rim']]; S=np.c_[uv*R,np.zeros(len(uv))]; _,ti,Bc=zras(S,T.astype(np.int64),R,R); m=ti>=0; t=T[ti[m]]; b=Bc[m]; w=np.stack([1-b.sum(1),b[:,0],b[:,1]],-1)[...,None]; Q=(at[t]*w).sum(1); kd=q['kind'][~q['rim']][ti[m]]
    P,N=Q[:,:3],nrm(Q[:,3:6]); att=Q[:,6:10].copy(); att[:,3]=np.round(at[t[:,0],9]) if g not in('collar','mantle') else at[t[:,0],9]; a=np.load(W+f'ao_{g}.npy')[::-1]; yy,xx=np.where(m); ao=mc(gf(a,1.8 if g in('skull','jaw') else .7),[(yy+.5)*a.shape[0]/R-.5,(xx+.5)*a.shape[1]/R-.5],order=1,mode='nearest')
    if g in('collar','mantle'): att[:,2]=np.where(q['att'][f[~q['rim']][ti[m]][:,0]][:,3]>=7,at[t[:,0],8],att[:,2])
    # true distance to the cut edge of every shell (seams that are welded shut do not count)
    ed=np.full(len(P),9.); fr=f[q['rim']]; kr=q['kind'][q['rim']]
    if len(fr):
        from scipy.spatial import cKDTree as KD
        for i in np.unique(kr):
            r=fr[kr==i]; e=np.concatenate([r[:,[0,1]],r[:,[1,2]],r[:,[2,0]]]); L3=np.linalg.norm(q['v'][e[:,0]]-q['v'][e[:,1]],axis=1); fl=q['att'][:,:2]; e=e[np.linalg.norm(fl[e[:,0]]-fl[e[:,1]],axis=1)>1e-6]
            if q['names'][i] in('crown','cowl','belt','sleeveL','sleeveR'): lo,hi=fl[e.ravel()].min(0)[0],fl[e.ravel()].max(0)[0]; sm=lambda x:(np.abs(fl[e][:,:,0]-x)<.02).all(1); e=e[~sm(lo)&~sm(hi)]
            if q['names'][i]=='crown':                                              # its seam: rim points that meet others from the far end of the flat pattern
                mv=q['v'][e].mean(1); mf=fl[e].mean(1)[:,0]; nb=KD(mv).query_ball_point(mv,1.6); e=e[~A([(np.abs(mf[b]-mf[a_])>60).any() for a_,b in enumerate(nb)])]
            pts=np.concatenate([q['v'][e[:,0]]*(1-a_)+q['v'][e[:,1]]*a_ for a_ in np.linspace(0,1,10)]); k=kd==i; ed[k]=np.minimum(KD(pts).query(P[k],distance_upper_bound=9.)[0],9.)
    X=dict(ed=ed,P=P,N=N,H=N,ao=ao,att=att,pi=kd,nm=q['names'][kd],uvp=None,px=px)
    if g in('coat','robe'): X['H'],X['bend']=fine_normals(X); col=cloth_paint(X)
    elif g=='sash': X['bend']=np.zeros(len(P)); col=cloth_paint(X,True)
    elif g in('collar','mantle'):
        if g=='mantle': X['H'],_=fine_normals(X)
        col=fur_paint(X)
    elif g in('crown','gold'): col=gold_paint(g,X)
    elif g=='axe': col=axe_paint(X)
    else:
        import bones; Sd=bones.SPEC[g][0](); sy=bones.SPEC[g][4]; Ps=P.copy(); fx=1.; 
        if g=='ribs': ax=np.abs(P[:,0]); Ps[:,0]=np.sign(P[:,0])*np.where(ax>17,17+(ax-17)/.58,ax); fx=np.where(ax>17,1/.58,1.)
        sg=np.where(Ps[:,0]<0,-1.,1.) if sy else np.ones(len(P)); Ps[:,0]*=sg
        for _ in range(2): Ps=Ps-Sd.grad(Ps,.3)*np.clip(Sd(Ps).astype(float),-.4,.4)[:,None]*.8
        H=Sd.grad(Ps,.30); H[:,0]*=sg*fx; X['H']=nrm(H); X['S']=Sd; X['Ps']=Ps; col=bone_paint(g,X)
    i=edt(~m,return_distances=False,return_indices=True); img=np.zeros((R,R,3)); img[m]=col; os.makedirs(D+'textures',exist_ok=True); Image.fromarray(np.clip(img[i[0],i[1]]+.5,0,255).astype('uint8')).save(D+T_+NAME[g]+'_Color.png')
    # normal map in the mesh's own tangent frame, plus painted relief
    H=nrm(X['H']); H=np.where(((H*N).sum(-1)<.2)[:,None],N,H); tg=nrm(Q[:,10:13]-N*(Q[:,10:13]*N).sum(-1,keepdims=True)); bt=np.cross(N,tg)*np.sign(Q[:,13])[:,None]; n=np.stack([(H*tg).sum(-1),(H*bt).sum(-1),(H*N).sum(-1)],-1); h=np.zeros((R,R)); h[m]=X.get('h',np.zeros(len(P))); h=h[i[0],i[1]]; gy,gx=np.gradient(gf(h,.6)); tp=R/px; inner=edt(m)[m]>1.5; n[:,0]-=np.clip(gx[m]*tp,-.7,.7)*inner; n[:,1]+=np.clip(gy[m]*tp,-.7,.7)*inner; n=nrm(n)
    img=np.zeros((R,R,3)); img[...,2]=1; img[m]=n; img=img[i[0],i[1]]; Image.fromarray(np.clip((img*.5+.5)*255+.5,0,255).astype('uint8')).save(D+T_+NAME[g]+'_Normal.png'); print(g,'texels %.2f'%m.mean(),'per px %.1f'%tp,'mean',col.mean(0).round(),flush=True)
if __name__=='__main__':
    os.chdir(D); views() if sys.argv[1]=='views' else [paint(g) for g in sys.argv[1:]]
