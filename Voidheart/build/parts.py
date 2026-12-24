"""Authored parts with their own UV charts: claws, teeth, eyes, fur locks and the skin tufts on the shoulders."""
import numpy as np, pickle, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *; import body, mask, furmass as fm; from scipy.spatial import cKDTree as KD
W=body.W; nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def tris(q): return np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def sweep(P,uv,kind,i,su,sv):
    """grid of rings -> triangle part; att = along, around, seed"""
    v,q=mask.grid(P); f=tris(q); ok=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>1e-6; f=f[ok]; _,iv=np.unique(np.round(v,3),axis=0,return_inverse=True); iv=iv.ravel(); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); a=np.zeros((iv.max()+1,3)); [np.add.at(a,iv[f[:,j]],fn) for j in range(3)]
    u=uv.reshape(-1,2); return dict(v=v,n=nrm(a[iv]),f=f,uv=(u*[su,sv])[f].reshape(-1,2),att=np.stack([u[:,1],u[:,0],np.full(len(v),float(i))],-1),kind=kind)
def claw(b,t,pv,r,i,flat=.82,sink=.8,hook=.5,k=12,n=11,drop=(0,0,0)):
    b,t,pv=A(b,float),A(t,float),A(pv,float); d0=nrm(b-pv); l=np.linalg.norm(t-b); st=b-d0*r*sink; c1=b+d0*l*hook+A(drop,float); s=np.linspace(0,1,n)[:,None]; C=(1-s)**2*st+2*(1-s)*s*c1+s*s*t; s=s[:,0]; R=r*1.04*np.where(s<.16,.88+.12*np.sin(s/.16*np.pi/2),1-(np.clip(s-.16,0,1)/.84)**1.5); R[-1]=.03
    T=nrm(np.gradient(C,axis=0)); u=A([1.,0,0]); P=[]; th=np.linspace(0,2*np.pi,k+1)
    for c,tt,rr in zip(C,T,R): a=nrm(u-tt*(u@tt)); q=np.cross(tt,a); u=a; P.append(c+rr*(np.cos(th)[:,None]*a*flat+np.sin(th)[:,None]*q))
    return sweep(A(P),np.stack(np.meshgrid(th/(2*np.pi),s),-1),3,i,2*np.pi*r,l)
def claws(J,foot): return [claw(j[2][:3],j[3][:3],j[1][:3],j[2][3]*(.90 if foot else .93),i,flat=.92 if foot else .82,drop=(0,0,1.8) if foot else ((0,0,0) if n!='Thumb' else (-2.6,-1.,0))) for i,(n,j) in enumerate(J)]
def teeth(up):
    out=[]
    for i,p in enumerate(mask.TEETH):
        P,uv=mask.tooth(*p,up); a=sweep(P,uv,4,i,2*np.pi*3.0,12.); out.append(a); f=a['f'][:,::-1]; b=dict(a,v=a['v']*[-1,1,1],n=a['n']*[-1,1,1],f=f,uv=a['uv'].reshape(-1,3,2)[:,::-1].reshape(-1,2),att=a['att']+[0,0,20]); out.append(b)
    return out
def eyes():
    P,uv=mask.eye(); a=sweep(P,uv,5,0,6.,9.); return [a,dict(a,v=a['v']*[-1,1,1],n=a['n']*[-1,1,1],f=a['f'][:,::-1],uv=a['uv'].reshape(-1,3,2)[:,::-1].reshape(-1,2))]
def lock(P,d,n,nb,L,w,lift,curl,side,seed,kind=2,rows=5,tilt=.30,hk=.42):
    """one curved, three-sided tuft with a crest. P root, d direction, n up, nb body normal so tufts melt into the coat"""
    d=nrm(d-n*(d@n)); s=np.cross(n,d); t=np.linspace(0,1,rows+1); C=P+np.outer(t*L,d)+np.outer(L*(lift*t-curl*t**2),n)+np.outer(L*side*t**2.,s); W_=w*np.interp(t,[0,.15,.4,.7,1],[.72,1.,.90,.50,0]); H=w*hk*np.interp(t,[0,.3,1],[.35,1,.25]); T=nrm(np.gradient(C,axis=0)); v=[];N=[];at=[]
    for i in range(rows):
        si=nrm(np.cross(n,T[i])); up=nrm(np.cross(T[i],si)); v+=[C[i]-si*W_[i],C[i]+up*H[i],C[i]+si*W_[i]]; m=nrm(nb*1.5+up*.6); N+=[nrm(m-si*tilt),m,nrm(m+si*tilt)]; at+=[(t[i],-1,seed),(t[i],0,seed),(t[i],1,seed)]
    v.append(C[-1]); N.append(nrm(nb+T[-1]*.15)); at.append((1,0,seed)); X=len(v)-1; F=[]
    for i in range(rows-1): a=3*i; b=a+3; F+=[(a,a+1,b+1),(a,b+1,b),(a+1,a+2,b+2),(a+1,b+2,b+1),(a+2,a,b),(a+2,b,b+2)]
    a=3*(rows-1); F+=[(a,a+1,X),(a+1,a+2,X),(a+2,a,X)]; F=A(F); v,N,at=A(v),A(N),A(at,float); uvv=np.stack([at[:,1]*w*1.05,at[:,0]*L],-1); un=np.zeros(len(F),bool); un[4:6*(rows-1):6]=un[5:6*(rows-1):6]=True; un[-1]=True; fn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]])
    if fn[0]@N[1]<0: F=F[:,::-1]
    o=len(v); v=np.r_[v,v]; N=np.r_[N,nrm(-N*.6-A([0,0,.6]))]; a2=at.copy(); a2[:,1]+=10; at=np.r_[at,a2]; uvv=np.r_[uvv,uvv*.4+[2.2*w,0]]; F[un]+=o                      # underside has its own vertices (att around > 5)
    if v[:,1].min()>25 and np.abs(P[0])<34 and 225<P[2]<325: fn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); F=F[~(un&(fn[:,1]<0))]                                              # nothing may close the view through the chest hole
    return dict(v=v,n=N,f=F,uv=uvv[F].reshape(-1,2),att=at,kind=kind)
def spread(p,r,rs):
    """evenly spaced picks"""
    p=p[rs.permutation(len(p))]; keep=[]; t=KD(p); dead=np.zeros(len(p),bool)
    for i in range(len(p)):
        if not dead[i]: keep.append(i); dead[t.query_ball_point(p[i],r)]=True
    return p[keep]
SM=fm.SM
def flow(P):
    """drawn hair direction: swept back over the head, away from the face at the cheeks, outward on the shoulders, down the back into the V"""
    x,y,z=P.T; ax=np.abs(x); sx=np.clip(x/40,-1,1); hd=SM(-20,-36,y)*SM(56,46,ax); top=SM(362,380,z)
    c=nrm(P-A([0,-104,352.]))*A([1.,1.2,.9])+A([0,0,-.45]); c=c*(1-top[:,None])+top[:,None]*np.stack([.25*sx,1+0*x,-.05-1.3*SM(-62,-42,y)],-1)                            # head
    a=np.stack([.95*sx*SM(6,50,ax),.75+0*x,-.55-.5*SM(355,310,z)],-1); fr=SM(-10,-34,y); a=a*(1-fr[:,None])+fr[:,None]*np.stack([.85*sx,.10+0*x,-.75+0*x],-1)      # shoulders, front collar
    bk=SM(18,42,y)*SM(362,330,z); a=a*(1-bk[:,None])+bk[:,None]*np.stack([.42*sx*SM(292,345,z)*SM(8,60,ax)-.22*sx*SM(305,262,z),0*x,-1+0*x],-1)                 # back
    return nrm(a*(1-hd[:,None])+c*hd[:,None])
def mane():
    rs=np.random.RandomState(5); q=np.load(W+'mane_hi.npz'); v=q['v']; S=fm.MANE; vis=fm.SOLID(v)>1.5; v=v[vis]; n=S.grad(v,1.2); x,y,z=v.T; k=SM(-18,28,y); h=np.interp(np.abs(x),fm.HF[:,0],fm.HF[:,1])*(1-k)+np.interp(np.abs(x),fm.HB[:,0],fm.HB[:,1])*k
    ok=(n[:,2]>-.45)&~((y>-36)&(y<-24)&(z>352)&(np.abs(x)<40))&(n[:,1]>-.93)&~((np.abs(x)<24)&(y<-66)&(z>276))&~((np.abs(x)<23)&(z>366)&(y<-66)); hemd=z-h; out=[]; c=0
    def put(p,L,w,lf,cu,sd,rnd=.14,**kw):
        nonlocal c; L=max(9.,min(L,p[2]-243.)) if p[1]>30 else L; nn=S.grad(p[None],3.5)[0]; d=flow(p[None])[0]; t=nrm(d-nn*(d@nn)); s=np.cross(nn,t); t=nrm(t+s*rs.uniform(-rnd,rnd)); c+=1; edge=p[1]>-20 and p[2]>300 and rs.rand()<.42; lim=3. if p[1]<-24 else (11.5 if edge else 5.); lf=max(lf,rs.uniform(.30,.42)) if edge else lf; L=min(L,27.) if edge else L
        for _ in range(12):                                                    # bend each tuft along the body until its tip lies in the coat
            q=lock(p-nn*1.1,t,nn,nn,L,w,lf,cu,sd,(c*37%101)/101.,**kw)
            X=q['v'][5*3][None]
            if min(S(X)[0],fm.SOLID(X)[0]-4)<lim: break
            lf*=.7; cu+=.05; L*=.96
        else: return
        out.append(q)
    def big(P,r,L0,L1,W0,W1):
        for p in P:
            head=SM(-22,-36,p[1])*SM(54,46,abs(p[0])); up=SM(362,376,p[2]); side=SM(56,72,abs(p[0])); f=rs.uniform(0,1); L=L0+(L1-L0)*f; put(p,L*(1-.45*head*up-.18*side),W0+(W1-W0)*(.6*f+.4*rs.rand()),rs.uniform(.10,.20)*(1-.55*side)*(1-1.*max(head*up,SM(360,374,p[2])*SM(-20,-34,p[1]))),.10+.10*side+.05*up,rs.uniform(-.24,.24))
    b=v[ok&(hemd>13)]; big(spread(b,14.6,rs),0,30,43,6.6,9.2)                                                                       # large painted clumps
    big(spread(b,12.0,rs),0,17,27,2.8,4.6)                                                                                       # thin strands between them
    for lo,hi,r,L0,L1,w0,w1 in((4,13,8.6,23,32,5.0,7.2),(.2,4,5.8,12,21,2.8,4.6)):                                                         # ragged hem, two deep
        for p in spread(v[ok&(hemd>lo)&(hemd<=hi)],r,rs): f=rs.rand(); put(p,L0+(L1-L0)*f,w0+(w1-w0)*f,.07,.07,rs.uniform(-.24,.24))
    out=[p for p in out if not((p['v'][:,1].min()<-60)&(p['v'][np.abs(p['v'][:,0])<17,2].min(initial=999)<271.5))]        # keep the chest hole clear
    def under(p):                                                                # shows its dark underside to someone behind the creature
        f=p['f'][p['att'][p['f'][:,0],1]>5]
        if len(f)==0: return False
        v=p['v']; fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]).sum(0); return v[:,2].mean()>349 and fn[1]>.4*np.linalg.norm(fn)
    out=[p for p in out if not under(p)]
    return [p for p in out if p['v'][:,2].max()<(394 if np.abs(p['v'][:,0]).max()>14 else 399)]                         # nothing stands up above the drawn crest
def cuff():
    rs=np.random.RandomState(9); q=np.load(W+'cuff_hi.npz'); v=q['v']; S=fm.CUFF; v=v[fm.SOLID(v)>1.6]; n=S.grad(v,1.); ax=nrm(A([8.,-32,-88])); out=[]; c=0; v=v[(n@ax<.75)]; n=S.grad(v,1.); up=nrm(A([22.,36,70])); top=v[:,2]+.55*v[:,1]                          # high = elbow side
    for r,a,b in((11.0,0,1),(9.4,1,1)):
        for p in spread(v,r,rs):
            nn=S.grad(p[None],2.)[0]; e=SM(196,214,p[2]+.35*p[1])*SM(-14,4,p[1]); d=ax*(1-e)+up*e; t=nrm(d-nn*(d@nn)); s=np.cross(nn,t); low=SM(158,140,p[2]); c+=1; out.append(lock(p-nn*.8,nrm(t+s*rs.uniform(-.2,.2)),nn,nn,(rs.uniform(24,33) if a==0 else rs.uniform(14,21))*(1-.25*e-.12*low),(rs.uniform(5.0,7.0) if a==0 else rs.uniform(2.4,3.6)),.07+.12*e,.06,rs.uniform(-.2,.2),(c*37%101)/101.))
    for a,b,w in(((149,14,212),(152.5,33,233),5.4),((153,4,200),(162,20,216),4.8),((157,-8,184),(164.5,4,197),4.4),((143,22,208),(146,37,226),4.8),((148,24,196),(153,34,210),3.2),((139,24,198),(141,33,212),3.)):               # drawn elbow points
        a=S.snap(A([a],float),14)[0]; nn=S.grad(a[None],2.)[0]; b=A(b,float); d=b-a; L=np.linalg.norm(d); c+=1; lf=np.clip(d@nn/L,-.05,.6); out.append(lock(a-nn*1.2,d,nn,nn,L,w*1.25,lf,.0,rs.uniform(-.08,.08),(c*37%101)/101.))
    return out
def tufts():
    """skin points on the shoulder outline"""
    out=[]; S=body.BODY
    for i,(a,b,w) in enumerate((((104,-14,329),(117,-12,327),3.2),((101,-2,331.5),(112.5,3,329.5),2.8),((118,-10,313),(128,-8,305),3.2),((113,2,322),(122.5,6,316),2.7))):
        a=S.snap(A([a],float),14)[0]; nn=S.grad(a[None],2.)[0]; b=A(b,float); d=b-a; L=np.linalg.norm(d)*1.12; lf=np.clip(d@nn/np.linalg.norm(d),.12,.5); out.append(lock(a-nn*1.7-nrm(d)*2.5,d,nn,nn,L+2.5,w,lf,.04,0.,i/6.,kind=6,hk=.34))
    return out
if __name__=='__main__':
    O=dict(claws_arm=claws(body.FING,0),claws_leg=claws(body.TOES,1),teeth_up=teeth(1),teeth_low=teeth(0),eyes=eyes(),mane=mane(),cuff=cuff(),tufts=tufts()); pickle.dump(O,open(W+'parts.pkl','wb'))
    def sv(n,L,mir=False):
        V=[];T=[];o=0
        for p in L:
            V.append(p['v']);T.append(p['f']+o);o+=len(p['v'])
            if mir: V.append(p['v']*[-1,1,1]);T.append(p['f'][:,::-1]+o);o+=len(p['v'])
        np.savez(W+n+'_hi.npz',v=np.concatenate(V),t=np.concatenate(T)); print(n,len(L),'parts',sum(len(t) for t in T),'tris')
    sv('claws',O['claws_arm']+O['claws_leg'],1); sv('manelocks',O['mane']); sv('cufflocks',O['cuff'],1); sv('tufts',O['tufts'],1)
