"""Turns the key poses into 60 FPS motion: eased keys, stepping feet, lagging limbs, a springy lure, planted contacts.
Writes .work/motion.npz (parameters) and preview/motion.json (joint rotations for the web preview)."""
import sys,os,json,base64; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np, rig as r; from anim_data import S as K; from scipy.interpolate import CubicSpline; from scipy.ndimage import gaussian_filter1d as gf
DIM=dict(T=3,H=3,J=1,U=5,Us=1,LA=3,RA=3,LH=1,RH=1,LC=1,RC=1,LL=2,RL=2,LF=1,RF=1,fwd=1); OFF={}; n=0
for k,d in DIM.items(): OFF[k]=slice(n,n+d); n+=d
ND=n; ARM=('LA','RA'); LEGS=('LL','RL','LF','RF')
def vec(p): v=np.zeros(ND); [v.__setitem__(OFF[k],p[k]) for k in DIM if k in p]; return v
def pose(v): return {k:(float(v[OFF[k]][0]) if d==1 else tuple(map(float,v[OFF[k]]))) for k,d in DIM.items()}
def P(st,f,**o): q=dict([k for k in K[st] if k['f']==f][0]); q.update(o); return q
I=P('idle',0)
E=dict(lin=lambda u:u,sine=lambda u:.5-.5*np.cos(np.pi*u),qo=lambda u:1-(1-u)**2,qi=lambda u:u*u,co=lambda u:1-(1-u)**3,ci=lambda u:u**3,xi=lambda u:u**4,xo=lambda u:1-(1-u)**5,back=lambda u:1+2.2*(u-1)**3+1.2*(u-1)**2,io=lambda u:u*u*(3-2*u))
def ev(keys,t,which):
    t=min(max(t,keys[0][0]),keys[-1][0]); i=max(j for j,k in enumerate(keys) if k[0]<=t); 
    if i==len(keys)-1: return vec(keys[i][2])[which]
    a,b=keys[i],keys[i+1]; u=(t-a[0])/(b[0]-a[0]); return vec(a[2])[which]+(vec(b[2])[which]-vec(a[2])[which])*E[b[1]](u)
def legs(keys,t):
    """feet step one after the other, with a small lift, instead of sliding"""
    t=min(max(t,keys[0][0]),keys[-1][0]-1e-6); i=max(j for j,k in enumerate(keys) if k[0]<=t); a,b=keys[i],keys[i+1]; u=(t-a[0])/(b[0]-a[0]); A,B=vec(a[2]),vec(b[2]); out={}; mv={s:abs(B[OFF[s+'L']]-A[OFF[s+'L']]).max() for s in 'LR'}; long=b[0]-a[0]>9 and min(mv.values())>5
    for j,s in enumerate('LR'):
        w=u
        if long: w=np.clip(u/.6,0,1) if j==(0 if B[OFF['LL']][0]>A[OFF['LL']][0] else 1) else np.clip((u-.4)/.6,0,1)
        e=E['sine'](w) if long or b[1] in('sine','io') else E[b[1]](w); q=lambda n:A[OFF[n]]+(B[OFF[n]]-A[OFF[n]])*e
        out[s+'L']=tuple(q(s+'L')); out[s+'F']=float(q(s+'F')[0]); out[s+'o']=(0,(0 if b[2].get('slide') else .5*np.sin(np.pi*w)*min(1,mv[s]/18)))
    return out
CON={a:(r.geo()[a][0][::5],r.geo()[a][1][::5]) for a in('foot.L','foot.R','hand.L','hand.R','torso','mask','leg.R','leg.L')}
def lows(p,parts=CON): M=r.world(p); return {a:float(r.skin(*CON[a],M)[:,2].min()*r.S) for a in parts}
def spring(x,f=3.2,z=.42,loop=False):
    """each lure bone chases its target a little late and overshoots"""
    n=len(x); sub=4; w=2*np.pi*f/60/sub; y=x[0].copy(); v=0*y; out=[]
    for i in range(n*(3 if loop else 1)):
        for _ in range(sub): v=v+w*w*(x[i%n]-y)-2*z*w*v; y=y+v
        out.append(y.copy())
    return np.array(out[-n:])
def bake(name,keys,total,lure=(3.2,.42),post=None,air=None,ground=None,sm=1.2):
    fr=np.arange(total+1); LAG=dict(T=-1,H=2,LH=2,RH=2,LC=3,RC=3,U=0,Us=0); ps=[]
    for f in fr:
        p={}
        for k in DIM:
            if k in LEGS: continue
            x=ev(keys,f-LAG.get(k,0),OFF[k]); p[k]=float(x[0]) if DIM[k]==1 else tuple(map(float,x))
        p.update(legs(keys,f)); ps.append(p)
    return finish(name,ps,lure,post,air,ground,sm,False)
def finish(name,ps,lure,post,air,ground,sm,loop):
    n=len(ps); X=np.array([[*p['U'],p['Us']] for p in ps]); T=np.array([p['T'][0]+.6*p['H'][0] for p in ps]); m='wrap' if loop else 'nearest'; acc=gf(T,1.5,order=2,mode=m); 
    for i in range(5): X[:,i]=np.roll(X[:,i],i*2) if loop else np.r_[[X[0,i]]*(i*2),X[:n-i*2,i]]
    X[:,:5]-=np.clip(acc,-3,3)[:,None]*np.array([.6,1,1.4,2,3]); X=spring(X,*lure,loop=loop) if lure else X
    for i,p in enumerate(ps): p['U']=tuple(X[i,:5]); p['Us']=X[i,5]
    if post: [post(i,p) for i,p in enumerate(ps)]
    up=np.array([-min(lows(p,ground(i) if ground else CON).values()) for i,p in enumerate(ps)]); up=gf(up,sm,mode=m); need=np.array([-min(lows(p).values()) for p in ps])-(.22 if ground else .10); up=gf(np.maximum(up,need),.7,mode=m); up=np.maximum(up,need-.04)   # nothing sinks into the floor
    
    for i,p in enumerate(ps): p['up']=float(up[i])+(air(i) if air else 0)
    return ps
OUT={}
# ---------- loops
def loop(st,N,lag=dict(H=3,LA=5,RA=5,LH=8,RH=8,LC=10,RC=10),drop=()):
    ks=K[st]; t=[k['f'] for k in ks]+[N]; V=np.array([vec(k) for k in ks]+[vec(ks[0])]); cs=CubicSpline(t,V,bc_type='periodic'); ps=[]
    for f in range(N): ps.append({k:(float(cs((f-lag.get(k,0))%N)[OFF[k]][0]) if d==1 else tuple(map(float,cs((f-lag.get(k,0))%N)[OFF[k]]))) for k,d in DIM.items()})
    return ps
bump=lambda f,c,w:max(0,1-abs(f-c)/w)
ps=loop('idle',180)
for f,p in enumerate(ps): p['J']=9*bump(f,131,3)+5*bump(f,138,3)+1.2*np.sin(2*np.pi*f/180)**2; p['Us']=5*np.sin(2*np.pi*(f-20)/180)+2*np.sin(4*np.pi*f/180); p['fwd']=0
OUT['idle']=finish('idle',ps,(2.2,.4),None,None,None,1.5,True)
def plant(p,side,target,param='L'):
    """turn the leg or arm until its contact point sits at target (studs ahead of the root)"""
    n='Left' if side=='L' else 'Right'; s=1 if side=='L' else -1; k=side+param; g=(lambda q:-r.at(r.world(q),n+'Foot',(60*s,-20,2))[1]) if param=='L' else (lambda q:-r.at(r.world(q),n+'Hand',(120*s,-22,92))[1])
    for _ in range(6):
        a=g(p); q=dict(p); l=list(p[k]); l[0]+=1; q[k]=tuple(l); d=g(q)-a; l[0]+=-1+np.clip((target-a)/d,-12,12); p[k]=tuple(l)
io=lambda u:u*u*(3-2*u)
def walk(f,p):
    v=8/60
    for s,o in(('L',0),('R',28)):
        q=(f-o)%56; ph=q/28
        if q<=28: c=.35-(q-14)*v; p[s+'o']=(.4*np.cos(np.pi*ph),0); p[s+'F']=-10*max(0,1-q/5)+26*max(0,(q-20)/8)**1.5; p[s+'L']=(p[s+'L'][0],3); plant(p,s,c)
        else:
            u=(q-28)/28; p[s+'o']=(-.4*np.cos(np.pi*u),.95*np.sin(np.pi*u)**.8); p[s+'F']=26*max(0,1-u*2.2)-14*io(max(0,u*1.6-.6)); p[s+'L']=(0,3+9*np.sin(np.pi*u)); plant(p,s,.35-14*v+28*v*io(u))
ps=loop('walk',56,dict(H=2,LH=4,RH=4,LC=5,RC=5)); 
for f,p in enumerate(ps): p['fwd']=0; p['T']=(30+2*np.sin(4*np.pi*f/56-.6),p['T'][1],p['T'][2]); walk(f,p)
OUT['walk']=finish('walk',ps,(3.0,.32),None,None,lambda i:('foot.L',) if i<28 else ('foot.R',),1.5,True)
def run(f,p):
    v=20/60
    for s,o in(('L',0),('R',-1.5)):
        t=(f-o+6)%36-6; 
        if -1<=t<=9: plant(p,s,8.6-v*(t+1)*1.0-(.8 if s=='R' else 0),'A')
        t=(f-o)%36
        if 11<=t<=20: c=1.5-v*(t-11); p[s+'o']=(0,.25-.25*(t-11)/9); p[s+'F']=max(0,(t-15)/5)*40; p[s+'L']=(p[s+'L'][0],5); plant(p,s,c)
        elif t<11: u=t/11; p[s+'o']=(0,.25+.75*np.sin(np.pi*u)); p[s+'F']=50*(1-u)**1.2-12*np.sin(np.pi*u); p[s+'L']=(-46+76*io(u),5+4*np.sin(np.pi*u))
        else: u=(t-20)/16; p[s+'F']=40+20*np.sin(np.pi*u); p[s+'L']=(-34-20*np.sin(np.pi*min(1,u*.9)),5); p[s+'o']=(0,.25*u)
ps=loop('run',36,dict(H=1,LH=2,RH=2,LC=2,RC=2))
for f,p in enumerate(ps): p['fwd']=0; run(f,p)
A=np.array([[*p['LA'],*p['RA'],*p['LL'],*p['RL'],p['LF'],p['RF']] for p in ps]); A=gf(A,.8,axis=0,mode='wrap')
for p,a in zip(ps,A): p.update(LA=tuple(a[:3]),RA=tuple(a[3:6]),LL=tuple(a[6:8]),RL=tuple(a[8:10]),LF=a[10],RF=a[11])
OUT['run']=finish('run',ps,(3.6,.4),None,lambda i:1.5*max(0,1-((i-28)/8)**2),lambda i:('hand.L','hand.R') if i<9 or i>33 else ('foot.L','foot.R'),1.6,True)
# ---------- one-shots
OUT['flinch']=bake('flinch',[(0,'lin',P('flinch',0)),(2,'lin',P('flinch',0)),(6,'xo',P('flinch',6)),(12,'qo',P('flinch',6,T=(-6,6,-3),H=(-4,8,-6),J=6,LA=(10,10,0),RA=(-2,12,0),LL=(6,3),RL=(-7,3),RF=6)),(24,'io',I)],24,(4,.35))
st=P('stagger',34); s60=P('stagger',60)
OUT['stagger']=bake('stagger',[(0,'lin',P('stagger',0)),(3,'lin',P('stagger',0,T=(-15,0,2))),(14,'co',P('stagger',14,fwd=-4,slide=1)),(20,'qo',P('stagger',14,T=(-18,0,2),J=18,fwd=-4.2,slide=1)),(34,'io',dict(st,fwd=-4.2)),(47,'sine',dict(st,T=(33,-2,1),H=(4,-6,2),fwd=-4.2)),(60,'sine',dict(s60,fwd=-4.2)),(84,'io',dict(I,fwd=-4.2))],84,(3,.3),post=lambda f,p:p.update(T=(p['T'][0]+(1.6*np.sin(f*.42) if 30<f<62 else 0),*p['T'][1:])))
d=lambda f,**o:P('death',f,**o)
def dpost(f,p):
    if 66<f<112: w=np.sin(np.pi*(f-66)/46); p['RC']+=6*w*np.sin(f*1.1); p['RA']=(p['RA'][0]+1.2*w*np.sin(f*.9),*p['RA'][1:])
OUT['death']=bake('death',[(0,'lin',P('stagger',0)),(3,'lin',P('stagger',0)),(10,'co',d(10)),(18,'sine',d(10,T=(-14,0,2),J=16)),(36,'ci',d(36)),(40,'qo',d(36,T=(32,0,-6))),(48,'sine',d(36,T=(26,0,-5))),(72,'io',d(72)),(94,'sine',d(72,T=(14,16,-6),RA=(102,2,8))),(118,'io',d(118)),(126,'sine',d(118,T=(36,4,-6))),(150,'ci',d(150)),(155,'qo',d(150,T=(64,0,1),H=(-14,0,3))),(160,'qi',d(150)),(240,'lin',d(150,LC=8,RC=8))],240,(2.4,.5),dpost)
w=lambda f,**o:P('swipe',f,**o); rec=dict(I,T=(17,12,-2),LA=(6,6,0),RA=(16,6,12),LL=(-6,3),RL=(8,3),J=2)
def lunge(f):  # small body drive into each slash
    return 0
OUT['swipe']=bake('swipe',[(0,'lin',I),(7,'sine',w(20,T=(12,-8,2),H=(-2,6,0),LA=(12,6,4),RA=(4,10,0),LL=(3,2),RL=(-3,2),RF=0,J=2,Us=4,LH=0,LC=0)),(20,'co',w(20)),(24,'sine',w(20,T=(6,44,-7),LA=(16,86,0))),(28,'qi',w(28)),(32,'qo',w(42,T=(28,-36,5),LA=(56,0,40),RA=(6,52,0),RC=-4,LL=(24,5),RL=(-22,5),J=12)),(41,'co',w(42)),(45,'sine',w(42,T=(20,-50,5),RA=(16,88,0))),(50,'qi',w(50)),(54,'qo',w(64,T=(33,30,-6),RA=(58,0,38),LL=(-22,5),RL=(26,5),J=14)),(64,'co',w(64)),(75,'sine',rec),(86,'io',I)],86,(4.2,.38))
q=lambda f,**o:P('slam',f,**o)
trem=lambda a,b,k:(lambda f,p:p.update(T=(p['T'][0]+(k*np.sin(f*2.6)*np.sin(np.pi*(f-a)/(b-a)) if a<f<b else 0),*p['T'][1:]),LA=(p['LA'][0]+(k*1.6*np.sin(f*2.9+1)*np.sin(np.pi*(f-a)/(b-a)) if a<f<b else 0),*p['LA'][1:]),RA=(p['RA'][0]+(k*1.6*np.sin(f*2.7)*np.sin(np.pi*(f-a)/(b-a)) if a<f<b else 0),*p['RA'][1:])))
pull=q(70,T=(48,0,0),LA=(66,4,8),RA=(66,4,8),LC=60,RC=60,J=10,LL=(12,14),RL=(-10,14))
OUT['slam']=bake('slam',[(0,'lin',I),(12,'sine',q(12)),(31,'co',q(30,T=(-22,0,0))),(46,'sine',q(46)),(49,'sine',q(46,T=(-27,0,0),LA=(182,8,0),RA=(182,8,0))),(54,'ci',q(54)),(56,'qo',q(54,T=(58,0,0),H=(-14,0,0))),(61,'qo',q(54,T=(54,0,0),H=(-26,0,0))),(70,'sine',q(70)),(84,'sine',q(70,T=(56,0,0),J=4)),(90,'qo',q(70,T=(60,0,0),J=0)),(97,'ci',pull),(101,'co',q(12,T=(26,0,0),LA=(44,20,0),RA=(44,20,0),LC=30,RC=30,J=8)),(116,'io',dict(I,T=(4,0,0),LA=(2,8,0),RA=(2,8,0),J=2)),(132,'io',I)],132,(3.4,.4),trem(32,49,.7))
h=lambda f,**o:P('whip',f,**o)
W0=[(0,'lin',I),(6,'sine',dict(I,T=(12,0,0))),(18,'io',h(18)),(36,'qo',h(36)),(41,'sine',h(36,T=(-25,0,0),J=0)),(46,'ci',h(46)),(49,'qo',h(46,T=(50,0,0)))]
OUT['whip']=bake('whip',W0+[(53,'sine',h(46,T=(42,0,0),J=10)),(58,'co',h(62,T=(22,0,0),J=20)),(64,'io',h(62)),(69,'sine',h(62,T=(4,0,0),H=(-14,0,0),J=42,LA=(20,34,0),RA=(20,34,0))),(74,'ci',h(74)),(77,'qo',h(74,T=(63,0,0),J=0)),(84,'sine',h(74,T=(52,0,0),J=0)),(90,'io',h(96,H=(4,-16,-8),T=(40,-8,-4))),(96,'sine',h(96,T=(38,8,6))),(102,'sine',h(96,H=(4,-12,-6),T=(30,-5,-3),J=2)),(108,'sine',h(96,H=(2,4,2),T=(22,2,2),J=9)),(126,'io',I)],126,(6.5,.62))
OUT['whip_miss']=bake('whip_miss',W0+[(56,'sine',h(46,T=(44,0,0),U=(26,6,-16,-40,-20))),(70,'io',h(96,T=(30,0,0),H=(0,-10,0),U=(-18,-14,-10,-20,-20),J=8)),(98,'io',I)],98,(5,.4))
c=lambda f,**o:P('pounce',f,**o)
PA=[(0,'lin',I),(8,'sine',dict(I,T=(-2,0,0),LA=(-4,8,0),RA=(-4,8,0))),(20,'qo',c(20)),(32,'sine',c(32)),(43,'sine',c(32,T=(59,0,0),J=2)),(48,'co',c(52,T=(38,0,0),LA=(96,16,0),RA=(96,16,0))),(54,'qo',c(52)),(66,'sine',c(66)),(75,'sine',c(66,T=(46,0,0),LA=(124,14,0),RA=(124,14,0),J=34)),(80,'ci',c(80)),(82,'qo',c(80,T=(60,0,0),H=(-6,0,0)))]
air=lambda f:4*4.84*np.clip((f-44)/36,0,1)*(1-np.clip((f-44)/36,0,1)); D=17.5
def leap(ps):
    for f,p in enumerate(ps): p['fwd']=D*float(np.clip((f-44)/36,0,1))
    return ps
pin=c(100); lift=lambda s:c(100,T=(50,0,6*s),H=(-6,0,5*s),J=26,LA=(74+(16 if s>0 else 0),8,10),RA=(74+(16 if s<0 else 0),8,10)); crush=lambda s:c(100,T=(60,0,-3*s),J=6)
cry=trem(24,44,.5)
OUT['pounce']=leap(bake('pounce',PA+[(86,'qo',c(80)),(89,'qo',lift(1)),(92,'ci',crush(1)),(99,'qo',lift(-1)),(102,'ci',crush(-1)),(109,'qo',lift(1)),(112,'ci',crush(1)),(118,'sine',pin),(130,'io',c(20,T=(34,0,0),LA=(30,14,0),RA=(30,14,0),LL=(12,12),RL=(-12,12))),(158,'io',I)],158,(4,.4),cry,air))
OUT['pounce_miss']=leap(bake('pounce_miss',PA+[(88,'qo',c(80)),(96,'sine',c(80,T=(56,14,0),H=(-8,10,0),J=6)),(108,'io',c(20,T=(34,-10,0),H=(-8,-12,0),LA=(30,14,0),RA=(30,14,0),LL=(12,12),RL=(-12,12))),(134,'io',I)],134,(4,.4),cry,air))
o=lambda f,**k:P('roar',f,**k); rr=o(158)
def rpost(f,p):
    if 48<=f<132: p['Us']=16*np.sin(2*np.pi*(f-48)/42)*min(1,(f-48)/20)
    if 156<f<196: a=min(1,(f-156)/4)*min(1,(196-f)/14); n=lambda s:np.sin(f*2.3+s)+.6*np.sin(f*3.7+2*s); p['J']+=a*(3*n(1)-3); p['H']=(p['H'][0]+a*1.3*n(2),p['H'][1]+a*1.6*n(3),p['H'][2]+a*1.6*n(4)); p['LA']=(p['LA'][0]+a*2*n(5),p['LA'][1]+a*2*n(6),p['LA'][2]); p['RA']=(p['RA'][0]+a*2*n(7),p['RA'][1]+a*2*n(8),p['RA'][2]); p['U']=tuple(x+a*3*n(i) for i,x in enumerate(p['U']))
pant=lambda x:o(252,T=(16+x,0,0),LA=(12,14+x*.5,0),RA=(12,14+x*.5,0),J=10+x)
OUT['roar']=bake('roar',[(0,'lin',I),(10,'sine',dict(I,T=(10,0,0))),(36,'io',o(36)),(60,'sine',o(84,T=(26,0,2),J=2)),(84,'sine',o(84)),(110,'sine',o(84,T=(26,4,3),H=(4,4,16),J=5)),(131,'sine',o(84,T=(27,0,3))),(134,'lin',o(84,T=(28,0,2),H=(4,0,8),J=0)),(146,'co',o(144)),(151,'sine',o(144,T=(-23,0,0))),(158,'ci',rr),(168,'sine',o(158,T=(38,14,0),H=(-22,6,0))),(180,'sine',o(158,T=(38,-14,0),H=(-22,-6,0))),(190,'sine',o(158,T=(34,0,0),J=30)),(206,'io',pant(8)),(218,'sine',pant(-3)),(230,'sine',pant(6)),(241,'sine',pant(-2)),(252,'sine',pant(0))],252,(3,.35),rpost)
# enraged idle: faster, lower, claws open
ps=[]
for f in range(96): b=np.sin(2*np.pi*f/96); ps.append(dict(o(252),T=(16+4.5*b,1.5*np.sin(2*np.pi*f/96+1),0),H=(-6+1.5*b,2*np.sin(2*np.pi*f/96),0),J=10+4*b,LA=(12-1.5*b,14+3*b,0),RA=(12-1.5*b,14+3*b,0),Us=5*np.sin(2*np.pi*f/96),fwd=0))
OUT['rage']=finish('rage',ps,(2.6,.4),None,None,None,1.5,True)
def quat(m):
    from scipy.spatial.transform import Rotation as Ro; x,y,z,w=Ro.from_matrix(m).as_quat().T; return np.stack([x,z,-y,w],-1)      # Blender axes to web axes
TIPS=dict(Lc=('LeftFingers',(114,-22,40)),Rc=('RightFingers',(-114,-22,40)),Lw=('LeftHand',(120,-10,112)),Rw=('RightHand',(-120,-10,112)),lure=('Lure5',(0,-161,274)),hook=('Lure3',(0,-160,350)),mouth=('Head',(0,-108,226)),eyeL=('Head',(15,-104,268)),eyeR=('Head',(-15,-104,268)),hole=('Torso',(0,-30,143)),shL=('Torso',(84,20,270)),shR=('Torso',(-84,20,270)),back=('Torso',(0,60,290)),fL=('LeftFoot',(58,-20,2)),fR=('RightFoot',(-58,-20,2)),kR=('RightLeg',(-54,-2,55)))
if __name__=='__main__':
    J={'bones':[n for n in r.NAMES],'rest':{n:[round(float(x),4) for x in ((r.BONES[n]['head']-(r.BONES[r.BONES[n]['parent']]['head'] if r.BONES[n]['parent'] else 0))*r.S)[[0,2,1]]*[1,1,-1]] for n in r.NAMES},'clips':{}}
    for n,ps in OUT.items():
        L=[r.local(p) for p in ps]; Q=np.stack([quat(np.stack([l[b] for l in L])) for b in r.NAMES],1)
        for i in range(1,len(Q)): s=(Q[i]*Q[i-1]).sum(-1)<0; Q[i][s]*=-1
        mv=np.array([[p.get('fwd',0),p['up'],*p.get('Lo',(0,0)),*p.get('Ro',(0,0))] for p in ps]); Ms=[r.world(p) for p in ps]
        J['clips'][n]=dict(n=len(ps),q=base64.b64encode((Q*32767).round().astype('<i2').tobytes()).decode(),m=[round(float(x),3) for x in mv.ravel()],tips={k:[round(float(c),2) for M in Ms for c in (lambda v:(v[0],v[2],-v[1]))(r.at(M,b,p))] for k,(b,p) in TIPS.items()})
    os.makedirs(r.D+'preview',exist_ok=True); json.dump(J,open(r.D+'preview/motion.json','w'),separators=(',',':')); print({k:len(v) for k,v in OUT.items()},os.path.getsize(r.D+'preview/motion.json')//1024,'KB')
