"""Authored low-poly parts with their own UV charts: claws, teeth, back spikes and wings."""
import numpy as np, os, sys, pickle, importlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *
B=importlib.import_module('02_body'); K=importlib.import_module('03_skull'); W=B.W
from scipy.interpolate import PchipInterpolator as PI, RBFInterpolator as RBF
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def patch(P):
    n,m=P.shape[:2]; i=np.arange(n*m).reshape(n,m); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    uv=np.stack(np.meshgrid(np.linspace(0,1,m),np.linspace(0,1,n)),-1).reshape(-1,2); return dict(v=P.reshape(-1,3),q=q,uv=uv)
def tube(C,R,k=8,sx=1,up=(1,0,0)):
    """swept tube; sx scales the radius along 'up'; the seam column is doubled for UVs"""
    C=A(C,float); R=A(R,float); T=nrm(np.gradient(C,axis=0)); u=A(up,float); P=[]
    for c,t,r in zip(C,T,R): a=nrm(u-t*(u@t)); b=np.cross(t,a); u=a; th=np.linspace(0,2*np.pi,k+1); P.append(c+r*(np.cos(th)[:,None]*a*sx+np.sin(th)[:,None]*b))
    return patch(A(P)[:, ::-1])
def spline(p,n):
    p=A(p,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))]; return PI(t/t[-1],p)(np.linspace(0,1,n))
def claw(base,tip,prev,r,kind='claw',flat=.80,sink=.75,hook=.45,k=12,n=11,up=(1,0,0),drop=(0,0,0)):
    b,t,pv=A(base,float),A(tip,float),A(prev,float); d0=nrm(b-pv); l=np.linalg.norm(t-b); st=b-d0*r*sink; c1=b+d0*l*hook+A(drop,float); s=np.linspace(0,1,n)[:,None]; C=(1-s)**2*st+2*(1-s)*s*c1+s*s*t
    s=s[:,0]; R=r*1.04*np.where(s<.16,.88+.12*np.sin(s/.16*np.pi/2),1-(np.clip(s-.16,0,1)/.84)**1.5); R[-1]=.03; p=tube(C,R,k,flat,up); p['kind']=kind; return p
OUT={}
OUT['claws']=[claw(j[2][:3],j[3][:3],j[1][:3],j[2][3]*.95,hook=.5 if n!='thumb' else .55,drop=(0,0,0) if n!='thumb' else (-3.4,-1.0,0)) for n,j in B.FING]+[claw(j[2][:3],j[3][:3],j[1][:3],j[2][3]*.90,flat=.92,drop=(0,0,1.8),hook=.5) for _,j in B.TOES]
OUT['claws']+=[claw(B.DEW[1][:3],B.DEW[2][:3],B.DEW[0][:3],2.5,k=9,n=8),claw(B.ELBOW[1][:3],B.ELBOW[2][:3],B.ELBOW[0][:3],4.3,k=10,n=10,flat=.7,sink=.5,hook=.5)]
# ---- back spikes: hooked, flattened, planted on the spine. side view: base centre -> tip
SP=[((488,196),(484,180),2.2),((540,212),(560,187),4.4),((618,226),(651,189),5.9),((694,262),(723,236),6.0),((756,306),(792,300),5.6),((798,404),(850,421),6.2),((824,604),(848,624),4.7),((826,654),(842,674),4.2),((828,702),(842,720),3.7),((833,748),(846,764),3.2)]
sp=[]
for b,t,r in SP:
    y0,z0=(b[0]-680)/4,(1590-b[1])/4; p=B.BODY.snap(A([[0.,y0,z0]]),12)[0]; g=B.BODY.grad(p[None])[0]; g[0]=0; g=nrm(g); tip=A([0,(t[0]-680)/4,(1590-t[1])/4]); tip=tip if (tip-p)@g>r*.9 else p+g*r*1.05+nrm(A([0,0,-1.])-g*-g[2])*r*.7
    s=np.linspace(0,1,10)[:,None]; st=p-g*r*.40; c1=p+g*np.linalg.norm(tip-p)*.62; C=(1-s)**2*st+2*(1-s)*s*c1+s*s*tip; s=s[:,0]; q=tube(C,r*np.r_[1.22,1.0,.86,(1-np.linspace(.22,1,7)**1.25)*.98],8,.66); q['v'][-9:]=tip; q['kind']='spike'; sp.append(q)
OUT['spikes']=sp
# ---- teeth, in callout pixels
cs=K.cs; Te=[]
def tooth(x,b,t,r,bow=0,kind='tooth',top=True,x2=None,k=9,n=7): 
    cs=K.cs if top else K.csj; P0=A([x,*cs(*b)]); P1=A([x if x2 is None else x2,*cs(*t)]); s=np.linspace(0,1,n)[:,None]; m=(P0+P1)/2+A([0,bow,0]); C=(1-s)**2*P0+2*(1-s)*s*m+s*s*P1; s=s[:,0]; R=r*np.where(s<.3,.9+.1*np.sin(s/.3*np.pi/2),np.sqrt(np.clip(1-(np.clip(s-.3,0,1)/.7)**1.7,0,1))); R[-1]=.02; q=tube(C,R,k); q['kind']=kind; return q
U,Lw=[],[]
for x,b,t,r in((1.5,(673,535),(660,556),1.55),(4.0,(688,523),(678,548),1.5),(6.2,(712,506),(702,532),1.4)): U.append(tooth(x,b,t,r,top=True))
U.append(claw((8.3,*cs(757,466)),(7.6,*cs(756,531)),(8.6,*cs(762,440)),2.5,'tooth',.85,hook=.55,k=10))
for x,c,r in((9.6,(884,416),2.75),(10.4,(914,404),2.95),(11.2,(945,389),2.95),(12.0,(976,373),2.8)): U.append(tooth(x,(c[0]-3,c[1]-13),(c[0]+4,c[1]+15.5),r*1.05,k=10,n=8))
for x,b,t,r in((1.6,(756,570),(728,546),1.75),(4.4,(766,568),(738,551),1.7)): Lw.append(tooth(x,b,t,r,top=False))
Lw.append(claw((7.2,*K.csj(800,560)),(7.4,*K.csj(766,540)),(7.0,*K.csj(815,585)),2.5,'tooth',.85,hook=.5,k=10))
for x,c,r in((9.8,(918,478),2.5),(10.6,(946,462),2.75),(11.4,(974,445),2.75),(12.2,(1002,427),2.6)): Lw.append(tooth(x,(c[0]+4,c[1]+15),(c[0]-4,c[1]-18),r,k=10,n=8,top=False))
OUT['teeth_up'],OUT['teeth_low']=U,Lw
# ---- wing: a curved sheet y=f(x,z) through the points where front and side view agree
bk=lambda cx,cy: (abs(508-cx)/4,(1590-cy)/4)
KEY=A([(53,24,350.5),(60.7,27.5,360.5),(87,57.5,338),(102.3,82,299.5),(76.3,59,293.5),(55.3,43,300.5),(37,17.5,324),(47,21,335),(24,13,309),(28,21,298)],float)
f=RBF(KEY[:,[0,2]],KEY[:,1],kernel='thin_plate_spline',smoothing=1.); Y=lambda x,z: f(np.stack([np.ravel(x),np.ravel(z)],-1)).reshape(np.shape(x))
def on(p): p=A(p,float); return np.stack([p[:,0],Y(p[:,0],p[:,1]),p[:,1]],-1)
Wr,J1,T1,T2,T3=(53,350.5),(87,338.2),(102.3,299.5),(76.3,293.5),(55.3,300.5)
F1=[Wr,(70,345.4),J1,(94.5,325),(99.7,312),T1]; F2=[Wr,(63,340),(71.5,324),(75.3,308),T2]; F3=[Wr,(56.4,336),(57.2,318),T3]; F4=[(51,341),(49.5,328),(47.0,313.5)]
EDGE=[T1,(97.4,311),(91.5,317.6),(86.8,319.2),(85.4,317.4),(84.2,319.8),(83.2,323.6),(82.4,321.0),(81.8,316.8),(80.2,317.6),(78.2,310.5),(77.4,303),T2,(74.6,303.5),(71.6,309),(68.4,311.6),(66.2,309.8),(64.4,311.8),(61.4,310.2),(58.4,306.4),T3,(54.0,306.6),(51.2,309.6),(48.6,308.2),(46.6,311.6),(43.2,309.0),(39.2,308.2),(33.5,304.2),(27,300)]
TOP=[(26,312),(37,325),(47,335.4),Wr,(70,345.4),J1,(94.5,325),(99.7,312)]; HOLES=[[(80.6,325.2),(82.0,326.9),(83.0,325.5),(82.2,323.9),(81.2,324.0)]]
def smooth(p,m=3): p=A(p,float); return p
def membrane():
    import bpy, mathutils.geometry as mg; from mathutils import Vector as V_; from skimage.measure import points_in_poly as pip_
    O=A(EDGE+TOP); 
    def dens(p,close=True):
        out=[]; 
        for a,b in zip(p,np.roll(p,-1,0)): n=max(1,int(np.linalg.norm(b-a)/2.6)); out+= [a+(b-a)*i/n for i in range(n)]
        return A(out)
    ob=dens(O); hs=[A(h) for h in HOLES]; bones=[spline(np.c_[A(b,float),np.zeros(len(b))],40)[:, :2] for b in(F2,F3,F4)]; g=np.stack(np.meshgrid(np.arange(20,106,2.7),np.arange(290,354,2.7)),-1).reshape(-1,2); g[:,0]+=1.35*((g[:,1]/2.7).astype(int)%2)
    inn=lambda poly,q: pip_(q,poly); d=np.min(np.linalg.norm(g[:,None]-ob[None],axis=-1),1); g=g[inn(ob,g)&(d>1.5)]
    for h in hs: g=g[np.min(np.linalg.norm(g[:,None]-h[None],axis=-1),1)>1.2]; g=g[~inn(h,g)]
    P=np.concatenate([ob]+hs+[g]); E=[]; k=0
    for l in[ob]+hs: E+=[(k+i,k+(i+1)%len(l)) for i in range(len(l))]; k+=len(l)
    r=mg.delaunay_2d_cdt([V_(p) for p in P.tolist()],E,[],0,1e-5); p=A([q[:] for q in r[0]]); t=A(r[2]); c=p[t].mean(1); ok=inn(ob,c)
    for h in hs: ok&=~inn(h,c)
    t=t[ok]; u=np.unique(t); mp=-np.ones(len(p),int); mp[u]=np.arange(len(u)); p=p[u]; t=mp[t]
    allb=np.concatenate(bones+[spline(np.c_[A(F1,float),np.zeros(len(F1))],60)[:,:2],spline(np.c_[A(TOP[:4],float),np.zeros(4)],30)[:,:2]]); db=np.min(np.linalg.norm(p[:,None]-allb[None],axis=-1),1)
    v=np.stack([p[:,0],Y(p[:,0],p[:,1])+2.3*np.clip(db/9,0,1)**1.2,p[:,1]],-1)                         # skin billows backwards between the finger bones
    a=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); n=np.zeros_like(v); [np.add.at(n,t[:,i],a) for i in range(3)]; n=nrm(n); s=np.sign((n[:,1]).mean()); n*=s; t=t if s>0 else t[:,::-1]
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); w,cn=np.unique(e,axis=0,return_counts=True); be=set(map(tuple,w[cn==1])); N=len(v); rim=[]
    for q in t:
        for i in range(3):
            a_,b_=q[i],q[(i+1)%3]
            if tuple(sorted((a_,b_))) in be: rim.append((b_,a_,a_+N,b_+N))
    th=.42; return dict(v=np.concatenate([v+n*th,v-n*th]),t=np.concatenate([t,t[:,::-1]+N]),rim=A(rim),p=np.concatenate([p,p]),n=np.concatenate([n,-n]),db=np.concatenate([db,db]),kind='skin')
wing=[]
def bone(p,r,n,k=8,kind='bone'): q=spline(np.c_[on(p),A(r,float)],n); t=tube(q[:,:3],q[:,3],k,up=(0,1,0)); t['kind']=kind; return t
arm=np.array([(16,8,300,6.4),(26,12,310,5.6),(37,17.5,323.5,4.1),(47,21.2,336,3.5),(53,24,350.2,3.3),(54.6,24.6,353.4,2.5)]); q=spline(arm,18); a_=tube(q[:,:3],q[:,3],12,up=(0,1,0)); a_['kind']='bone'; wing.append(a_)
wing.append(claw((54.2,24.6,352.0),(60.9,27.6,361.0),(52.8,23.9,347),2.7,'claw',.85,hook=.55,k=10))
wing+=[bone(F1,(2.5,2.0,2.3,1.6,1.0,.15),26),bone(F2,(2.1,1.7,1.35,.95,.15),18),bone(F3,(1.9,1.5,1.05,.15),16),bone(F4,(1.4,1.0,.3),10,6)]
q=spline([(18,16,293,4.6),(27,20.5,300.5,2.6),(36,24,306,1.1),(43,27,309.5,.2)],10); a_=tube(q[:,:3],q[:,3],9,up=(0,1,0)); a_['kind']='bone'; wing.append(a_)   # lower root fold
OUT['wing']=wing; OUT['membrane']=membrane()
pickle.dump(OUT,open(W+'parts.pkl','wb'))
def tris(L):
    v=[];t=[];o=0
    for p in L: v.append(p['v']); q=p['q']+o; t+= [q[:,[0,1,2]],q[:,[0,2,3]]]; o+=len(p['v'])
    v,t=np.concatenate(v),np.concatenate(t); return v,t
for k in('claws','spikes','teeth_up','teeth_low','wing'):
    v,t=tris(OUT[k]); np.savez(W+k+'_hi.npz',v=v,t=t); print(k,len(t))
m=OUT['membrane']; np.savez(W+'wingskin_hi.npz',v=m['v'],t=np.concatenate([m['t'],m['rim'][:,[0,1,2]],m['rim'][:,[0,2,3]]])); print('membrane',len(m['t']))
