"""Fur: a broad collar draped from the neck to a ragged hem (V at the back), and the mantle under it.
Both are smooth lofted bodies; the shag is hundreds of thin curved locks that follow the drawn flow and break the outline."""
import numpy as np, sys, os, pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *; import cloth
# x,y,z of the roll centre, its half width and half height | x,y,z of the hem below it
CL=spl([(25.5,-9,274,3,3.2,28,-10.5,269.5),(30,-5,283,9.5,9,41,-4,274),(37,6,290.5,13,12.5,55,6,280.5),(41.5,20,293.5,13.5,13.5,62,22,283),(36,32,292,15.5,15.5,57,42,278),(22,41,290,16.5,16.5,36,57,268),(0,45,287.5,17,16,11,63,256.5),(-20,42,284.5,16.5,14.5,-15,60,266),(-33,32,282.5,15,12.5,-41,46,275),(-39.5,20,282,13.5,11.5,-55,24,279),(-37,7,281.5,11.5,10.5,-52,8,276),(-31,-3,279.5,9,8.5,-40,-3,271.5),(-25.5,-9,274,3,3.2,-28,-10.5,269.5)],400)
UI=np.linspace(0,1,400)
from scipy.ndimage import gaussian_filter1d as g1
CL[:,5:]=g1(CL[:,5:],5,axis=0,mode='nearest')
def _er():
    t=nrm(np.gradient(CL[:,:2],axis=0)); er=np.stack([-t[:,1],t[:,0]],-1); return nrm(g1(er*np.where((er*(CL[:,:2]-A([0,14]))).sum(-1,keepdims=True)<0,-1,1),8,axis=0,mode='nearest'))
ER=_er()
def _tab():
    """profile points for every u: neck side, over the crest, down to the hem; the hem always clears the mantle"""
    a=np.radians(A([196,158,125,92,60,30,2])); c,rr,rz=CL[:,None,:3],CL[:,3:4],CL[:,4:5]; e=np.c_[ER,np.zeros(400)][:,None]; P=c+e*(rr*np.cos(a))[...,None]+A([0,0,1.])*(rz*np.sin(a))[...,None]; H=CL[:,5:8].copy()
    th=np.degrees(np.arctan2(H[:,0],-(H[:,1]-14)))%360; r=np.hypot(H[:,0],H[:,1]-14); q=cloth.MANT(cloth.MANT.uv(np.c_[th,H[:,2]])); r2=np.hypot(q[:,0],q[:,1]-14); rn=g1(np.maximum(r,r2+2.2),6,mode='nearest'); H[:,0]*=rn/r; H[:,1]=14+(H[:,1]-14)*rn/r
    M=P[:,-1]*.45+H*.55+e[:,0]*1.6*np.minimum(CL[:,3:4]/10,1)+A([0,0,.6]); return np.concatenate([P,M[:,None],H[:,None]],1)
TB=_tab(); 
def _fine():
    out=[]
    for i in range(400): out.append(spl(TB[i],80))
    return A(out)
SF=_fine(); SF=gf(SF,(2.5,1,0),mode='nearest')
def S_(u,w):
    """surface point: u along the collar, w 0 neck side .. 1 hem"""
    u,w=np.broadcast_arrays(np.asarray(u,float),np.asarray(w,float)); c=np.stack([np.clip(u,0,1)*399,np.clip(w,0,1)*79]).reshape(2,-1); return np.stack([mc(SF[...,k],c,order=1,mode='nearest') for k in range(3)],-1).reshape(*u.shape,3)
def N_(u,w): 
    u=np.clip(u,.008,.992); w=np.clip(w,.02,.98); du=S_(u+.007,w)-S_(u-.007,w); dw=S_(u,w+.018)-S_(u,w-.018); n=nrm(np.cross(du,dw)); c=np.stack([np.interp(u,UI,CL[:,k]) for k in range(3)],-1)-A([0,0,6]); return n*np.where(((S_(u,w)-c)*n).sum(-1,keepdims=True)<0,-1,1)
def collar():
    u=np.linspace(0,1,86); w=np.linspace(0,1,15); U,Q=np.meshgrid(u,w,indexing='ij'); G=S_(U,Q); N=N_(U,Q); G=G-N*np.interp(Q,[0,.8,1],[0,.2,1.2])[...,None]
    # inside: a second skin so the hem is closed and hides its underside
    G2=G[:,::-1]-N[:,::-1]*np.interp(Q[:,::-1],[0,.5,1],[1.5,3.5,1.6])[...,None]; at=np.zeros((*U.shape,4)); at[...,0]=U; at[...,1]=Q; at[...,2]=9; at2=at[:,::-1].copy(); at2[...,3]=8
    a=patch(G,N,'fur',at,'collar'); b=patch(G2,-N[:,::-1],'fur',at2,'collar'); rim=np.stack([G[:,-1],G2[:,0]],1); r=patch(rim,np.stack([nrm(N[:,-1]*.2-A([0,0,1.]))]*2,1),'fur',np.stack([at[:,-1],at2[:,0]],1),'collar'); out=[a,b,r]
    for k in(0,-1): e=np.stack([G[k],G2[k][::-1]],1); out.append(patch(e,np.stack([nrm(A([np.sign(G[k][:,0]).mean()*-.8,-.6,0]))[None].repeat(15,0)]*2,1),'fur',np.stack([at[k],at2[k][::-1]],1),'collar'))
    return [outward(p) for p in out]
def lock(P,d,n,nb,L,w,lift,curl,side,seed,rows=4,tilt=.16):
    """thin curved lock, three sided. P root, d direction, n up, nb shading normal of the body so locks melt together"""
    d=nrm(d-n*(d@n)); s=np.cross(n,d); t=np.linspace(0,1,rows+1); C=P+np.outer(t*L,d)+np.outer(L*(lift*t-curl*t**2),n)+np.outer(L*side*t**2.,s); W_=w*np.interp(t,[0,.15,.4,.7,1],[.5,.95,.92,.5,0]); H=w*.5*np.interp(t,[0,.3,1],[.3,1,.2]); T=nrm(np.gradient(C,axis=0)); v=[];N=[];at=[]
    for i in range(rows):
        si=nrm(np.cross(n,T[i])); up=nrm(np.cross(T[i],si)); v+=[C[i]-si*W_[i],C[i]+up*H[i],C[i]+si*W_[i]]; m=nrm(nb*2.2+up*.22); N+=[nrm(m-si*tilt*.6),m,nrm(m+si*tilt*.6)]; at+=[(t[i],-1,seed,7),(t[i],0,seed,7),(t[i],1,seed,7)]
    v.append(C[-1]); N.append(nrm(nb+T[-1]*.15)); at.append((1,0,seed,7)); X=len(v)-1; F=[]
    for i in range(rows-1): a=3*i; b=a+3; F+=[(a,a+1,b+1),(a,b+1,b),(a+1,a+2,b+2),(a+1,b+2,b+1),(a+2,a,b),(a+2,b,b+2)]
    a=3*(rows-1); F+=[(a,a+1,X),(a+1,a+2,X),(a+2,a,X)]; F=A(F); v,N,at=A(v),A(N),A(at,float); uvv=np.stack([at[:,1]*w*1.05,at[:,0]*L],-1)
    un=np.zeros(len(F),bool); un[4:6*(rows-1):6]=un[5:6*(rows-1):6]=True; un[-1]=True; fn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); 
    if (fn[0]@N[1])<0: F=F[:,::-1]; fn=-fn
    # underside gets its own vertices, shaded down
    o=len(v); v=np.r_[v,v]; N=np.r_[N,nrm(-N*.6-A([0,0,.6]))]; a2=at.copy(); a2[:,3]=8; at=np.r_[at,a2]; uvv=np.r_[uvv,uvv+[2.4*w,0]]; F[un]+=o; return dict(name='lock',kind='fur',v=v,n=N,f=F,uv=uvv[F].reshape(-1,2),att=at)
def build(only=None):
    r=np.random.RandomState(7); cO=[]; mO=[]; k=0
    def put(L_,*a,**q): nonlocal k; k+=1; L_.append(lock(*a,(k*37%101)/101.,**q))
    ends=lambda u: float(np.interp(u,[0,.05,.14,.86,.95,1],[.42,.7,1,1,.7,.42]))
    # rows on the collar: (w, count, length, half width, lift, tip curl)
    for row,(w0,cnt,L,w,lf,cu) in enumerate(((.20,46,11,1.35,.30,.12),(.33,56,14,1.45,.26,.24),(.47,60,15.5,1.5,.15,.20),(.60,64,16,1.55,.11,.15),(.73,66,15.5,1.6,.09,.10),(.86,72,14.5,1.7,.07,.04),(.95,78,12.5,1.8,.06,.02))):
        for i in range(cnt):
            u=np.clip((i+.5+r.uniform(-.4,.4)+(row%2)*.5)/(cnt+.5),.012,.988); w1=np.clip(w0+r.uniform(-.05,.05),.12,.97); e=ends(u); P=S_(u,w1); n=N_(u,w1); d=S_(u,min(w1+.03,1))-S_(u,min(w1+.03,1)-.03); tu=nrm(S_(min(u+.01,1),w1)-S_(max(u-.01,0),w1)); 
            sw=(1 if u<.5 else -1)*np.interp(min(u,1-u),[0,.08,.25,.42,.5],[.9,.7,.35,-.15,0])      # sweeps outward from the clasps
            d=nrm(nrm(d)+tu*(sw+r.uniform(-.22,.22))); big=r.rand()<.18; ln=L*e*r.uniform(.7,1.15)*(1.35 if big else 1); put(cO,P-n*.7,d,n,n,ln,w*(.55+.45*e)*r.uniform(.8,1.2),lf*r.uniform(.6,1.3),cu,r.uniform(-.30,.30))
    S=cloth.MANT; _m=cloth.mantle(); _q=_m['att'][_m['att'][:,3]==0][:,:2]; _t=np.degrees(_q[:,0]/S.K); _z=-_q[:,1]; _b=np.arange(47,314,1.); _h=A([_z[np.abs(_t-x)<2.2].min() if (np.abs(_t-x)<2.2).any() else np.nan for x in _b]); _h=np.interp(_b,_b[~np.isnan(_h)],_h[~np.isnan(_h)]); hem=lambda th: float(np.interp(th,_b,g1(_h,2.)))+4.0
    top=lambda th: float(np.interp(th,[47,60,80,110,150,181,210,250,280,300,313],[269,276,281,280,272,262,270,278,277,273,268]))
    for row,(f0,cnt,L,w,lf) in enumerate(((.30,60,15,1.5,.05),(.55,66,15.5,1.6,.05),(.78,72,14.5,1.7,.06),(.97,84,12.5,1.8,.06),(1.03,60,10,1.7,.04))):
        for i in range(cnt):
            th=47.5+264.5*np.clip((i+.5+r.uniform(-.4,.4)+(row%2)*.5)/(cnt+.5),0,1); back=np.exp(-((th-181)/40)**2)
            if row<3 and r.rand()<back*.9: continue                                     # the drawn back is smooth, folded cloth-like hide
            z=top(th)+(hem(th)-top(th))*(f0+r.uniform(-.07,.07)); q=S.uv([(th,z)]); P=S(q)[0]; n=frame(S,q,3.)[2][0]; n=n*np.sign(n@(P-A([0,14,z-8]))); D_=nrm(S(q+[0,1.5])[0]-P); tg=nrm(S(q+[1.5,0])[0]-P); side=np.sign(181-th); d=nrm(D_+tg*side*np.interp(min(abs(th-47),abs(th-313)),[0,25,70,110],[.55,.45,.25,0.])+tg*r.uniform(-.22,.22)); big=r.rand()<.2
            put(mO,P-n*(.4 if row<4 else 1.0),d,n,n,L*r.uniform(.65,1.15)*(1.35 if big else 1)*(1-.42*back),w*r.uniform(.8,1.25),lf*r.uniform(.5,1.4),.06,r.uniform(-.28,.28))
    # wind-blown points on the shoulders and at the back V: bundles of locks
    for a,b,w,sd,m in(((60,20,262),(93,27,250.5),3.6,.24,5),((60,13,257),(82,15,247),3.2,-.12,4),((58,16,270),(79,18,263),3.,.2,4),((55,28,259),(74,38,246),3.,.1,4),((-52,14,267),(-71,14,257.5),3.2,-.2,5),((-51,12,274),(-66,12,267),3.,-.2,4),((-50,24,263),(-64,30,250),3.,-.1,4)):
        a,b=A(a,float),A(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; c=A([0,14,a[2]-16.]); n=nrm(a-c); sd_=np.cross(n,d)
        for j in range(m): g=(j-(m-1)/2); put(mO,a+sd_*g*2.6+n*r.uniform(-.8,.4),nrm(d+sd_*g*.07),n,n,L*(1-.13*abs(g))*r.uniform(.88,1.),w*(1-.1*abs(g)),.10,.10,sd+r.uniform(-.1,.1),rows=5)
    cu=merge(collar()+cO,'fur','collar'); ma=merge(mO,'fur','mantlefur'); return [cu,ma]
if __name__=='__main__':
    M=build(); pickle.dump(M,open(W+'fur.pkl','wb')); print([(p['name'],len(p['f'])) for p in M])
