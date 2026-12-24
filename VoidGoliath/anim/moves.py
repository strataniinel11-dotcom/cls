"""Every Void Goliath movement as key poses. Run: hxpy VoidGoliath/anim/moves.py"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); KIT=H+'/../../HollowKit'; sys.path.insert(0,KIT); from biped import *; from cloak import Cloak
class Goliath(Biped):
    """no arms: the cloak does their acting"""
    def __init__(s,npz,tips):
        r=s.r=Rig(npz); own=r.owner(); s.S=[]; ch=dict(go=('pos','Root'),go_yaw=('body',[('Root',1)]),p=('pos','Hips'),h=('body',[('Hips',1)]),s=('body',[('Spine',.42),('Chest',.58,1)]),n=('body',[('Neck',.4),('Head',.6,2)]),j=('body',[('Jaw',1)])); legs={}; T_={}
        for S_ in 'LR':
            N='Left' if S_=='L' else 'Right'; [ch.__setitem__(S_+q,(None,[])) for q in 'aew']; legs[S_+'F']=dict(up=N+'Thigh',lo=N+'Shin',end=N+'Foot',toe=N+'Toes',lift=2.2,grp=0 if S_=='L' else 1)
            for q,b in(('t','Thigh'),('k','Shin'),('b','Foot')): ch[S_+q]=('limb',[(N+b,1)])
            x=1 if S_=='L' else -1; T_['f'+S_]=(N+'Foot',(3.3*x,-1.6,0.)); T_['k'+S_]=(N+'Shin',(2.47*x,-1.2,6.94))
        T_.update(tips); s.hipname='Hips'; s.hz=r.head[r.i['Hips']][2]; s.q=s.hz/6.85
        s.k=Kit(npz,ch,legs,springs=[dict(bones=['Jaw'],f=6,z=.38,drag=.05,amt=.4,end=(0,-1.1,-1.6))],lag=dict(n=3,j=1.,s=1.5),tips=T_,body='Hips',floor=dict(gap=.05)); s.N=Kit
        cl_=[n for n in r.names if 'Cloak' in n]; ci=[r.i[n] for n in cl_]; s.k.cloud=s.k.cloud[~np.isin(s.k.own,ci)]; s.k.own=r.owner()[s.k.cloud]
        s.zero={n:tuple([0]*s.k.dim[n]) for n in ch if n not in legs}; s.zero.update(LF=(0,0,0),RF=(0,0,0)); s.base=dict(s.zero)
        c=lambda n:[n+str(i) for i in(1,2,3)]; L=[]
        for N,x in(('Left',1),('Right',-1)):
            a,b,e,t,z=[r.head[r.i[N+q]] for q in('Thigh','Shin','Foot','Toes')]+[r.tail[r.i[N+'Toes']]]
            L+=[(N+'Thigh',a+(b-a)*.55,.85),(N+'Thigh',a+(b-a)*.8,.9),(N+'Shin',b,.95),(N+'Shin',b+(e-b)*.35,.9),(N+'Shin',b+(e-b)*.7,.85),(N+'Foot',e+[0,.3,.2],.9),(N+'Foot',(e+t)/2+[0,0,.3],.9),(N+'Toes',t+[0,0,.3],.9),(N+'Toes',z+[0,.3,.3],.8)]
        s.cl=Cloak(s.k,'Hips',[c('CloakFront'),c('LeftCloakFrontSide'),c('LeftCloakSide'),c('LeftCloakBackSide'),c('CloakBack'),c('RightCloakBackSide'),c('RightCloakSide'),c('RightCloakFrontSide')],L)
    def bake(s,id,keys,N,post=None,hands=None,wind=None,blow=None,lift=None,cuts=(),tilt=None,**kw):
        k=s.k; loop=kw.get('loop',False); o=k.bake(id,keys,N,post=post,**kw); F=len(o['W']); f=np.arange(F); w=2*np.pi*f/(N if loop else 240); fade=1 if loop else 1-ramp(f,N-60,N)
        br=np.stack([5*np.sin(w)*np.ones(F),2.5*np.sin(2*w),0*w],-1)*np.reshape(fade*np.ones(F),(-1,1)); wd=br+(wind(f) if wind else 0); s.cl.run(o,loop,kw.get('speed',0),wind=wd,blow=blow(f) if blow else None,lift=lift(f) if lift else None,cuts=cuts,tilt=tilt); return o
    def rage(s,N,c,keys,extra=None,a=2.,**kw): s.bake('rage',keys,N,loop=True,post=s.alive(N,c,a,0,extra),**kw)
TP=dict(eyeL=('Head',(.5,-2.35,23.85)),eyeR=('Head',(-.5,-2.35,23.85)),mouth=('Head',(0,-2.3,22.0)),maw=('Head',(0,-1.5,22.1)),cero=('Head',(0,-7.4,20.9)),nose=('Head',(0,-5.75,22.35)),mask=('Head',(0,-2.9,24.0)),crown=('Head',(0,-.4,25.7)),head=('Head',(0,-.4,23.6)),core=('Chest',(0,0,16.8)),hole=('Chest',(0,-2.6,16.9)),shL=('Chest',(3.3,0,19.4)),shR=('Chest',(-3.3,0,19.4)),hips=('Hips',(0,0,12)),
 hemF=('CloakFront3',(0,-4.5,2.)),hemB=('CloakBack3',(0,8.2,2.)),hemL=('LeftCloakSide3',(7.7,1.4,2.)),hemR=('RightCloakSide3',(-7.7,1.4,2.)),hemFL=('LeftCloakFrontSide3',(5.4,-2.9,2.)),hemFR=('RightCloakFrontSide3',(-5.4,-2.9,2.)),hemBL=('LeftCloakBackSide3',(5.2,6.3,2.)),hemBR=('RightCloakBackSide3',(-5.2,6.3,2.)))
B=Goliath(KIT+'/.work/VoidGoliath.npz',TP); k,S,state=B.k,B.S,B.state; G=B.base; tips=k.tips
at=lambda g,**o:{**B.shift(g),'go':(g,0,0),**o}
G.update(p=(.05,0,-.4),h=(1,0,0),s=(5,0,0),n=(-3,0,0),j=(0,),LF=(.35,.1,0,0,4),RF=(-.35,.15,0,0,7))
FREE=lambda g,up=0.,pit=60:dict(LF=(g,.1,up,pit,0,0,0),RF=(g,.1,up,pit,0,0,0)); IK0=dict(Xt=(0,0),Xk=(0,0),Xb=(0,0))
# ---------- layers
def strain(C,f,q,a=1.):
    C['s'][:,2]+=q*a*.7*shake(f,2); C['s'][:,0]+=q*a*.7*shake(f,5); C['n'][:,1]+=q*a*1.6*shake(f,1); C['n'][:,2]+=q*a*1.3*shake(f,7); C['j'][:,0]+=q*a*1.5*shake(f,4)
def sink(C,f,t,a=.5,d=13.):
    """weight that sinks on after a landing and comes back slowly"""
    u=np.maximum(0,f-t); q=(f>=t)*(1-np.exp(-u/3.))*np.exp(-u/d); C['p'][:,2]-=a*q; C['s'][:,0]+=a*9*q; C['n'][:,0]+=a*10*(f>=t)*(1-np.exp(-u/6.))*np.exp(-u/(d*1.2)); C['j'][:,0]+=a*9*(f>=t)*(1-np.exp(-u/4.))*np.exp(-u/d)
def hum(C,f,t,a=1.,d=14.):
    u=np.maximum(0,f-t); q=(f>=t)*a*np.exp(-u/d); C['n'][:,2]+=q*4*np.sin(u*1.1); C['n'][:,1]+=q*3*np.sin(u*1.1+1.2); C['j'][:,0]+=q*5*np.abs(np.sin(u*.6))
def al(e=None,a=1.):
    def g(C,f):
        B.alive(120,1,a)(C,f)
        if e: e(C,f)
    return g
def go(C,f,L):
    """the way the body travels: [(frame, ahead)] with soft ends"""
    from scipy.interpolate import PchipInterpolator as P; C['go'][:,0]=P(*zip(*L))(np.clip(f,L[0][0],L[-1][0]))
# ---------- standing around
def idl(C,f):
    v=win(f,140,150,176,190); C['j'][:,0]+=v*7*np.abs(np.sin((f-140)*.42)); C['n'][:,2]+=5*np.sin(2*np.pi*f/240-.6)
state('idle','Idle',0,240,[['Loop','l',0,240]],[K(0,'sm','Sways in the wind',base=G),K(62,'sm','Looks down to its left',p=(.05,.35,-.45),h=(1,1,-1),s=(8,4,1),n=(6,14,4)),K(118,'sm','Lifts its head',p=(.05,.05,-.36),h=(1,0,0),s=(4,0,0),n=(-7,2,0),j=(4,)),K(172,'sm','Teeth chatter',p=(.05,-.35,-.45),h=(1,-1,1),s=(6,-4,-1),n=(1,-13,-5),j=(2,))],loop=True,post=al(idl))
RG={**G,**dict(p=(.4,0,-1.5),h=(7,0,0),s=(24,0,0),n=(-24,0,0),j=(17,),LF=(1.0,.5,0,0,9),RF=(-.9,.55,0,0,12))}
def rg(C,f):
    w=2*np.pi*f/60; C['s'][:,0]+=4*np.sin(w); C['p'][:,2]+=.18*np.sin(w); C['j'][:,0]+=5*np.maximum(0,np.sin(w-1)); C['n'][:,1]+=1.6*np.sin(2*np.pi*f/120*13); C['n'][:,2]+=1.2*np.sin(2*np.pi*f/120*17)
B.rage(120,2,[K(0,'sm',base=RG),K(60,'sm',p=(.5,.3,-1.62),s=(27,-4,-2),n=(-26,5,2))],extra=rg,a=.6,blow=lambda f:26+12*np.sin(2*np.pi*f/60),lift=lambda f:10+7*np.sin(2*np.pi*f/60-1))
def wk(C,f,w):
    for t in (0,.5): u=((f/len(f)-t)%1)*len(f); q=np.exp(-u/9.)*(1-np.exp(-u/2.5)); C['p'][:,2]-=.42*q; C['s'][:,0]+=2.4*q; C['n'][:,0]+=3.2*q; C['j'][:,0]+=5*q
B.gait('walk','Walk',108,.62,4.9,1.35,{**G,**dict(p=(.1,0,-1.0),s=(9,0,0),n=(-8,0,0),LF=(0,0,0),RF=(0,0,0))},bob=.13,sway=.42,hip=6,twist=8,lean=3.4,out=-.25,center=.1,heel=12,toe=24,nod=1.2,extra=wk,label=('Left foot lands','Right foot lands'))
def rn(C,f,w):
    for t in (0,.5): u=((f/len(f)-t)%1)*len(f); q=np.exp(-u/7.)*(1-np.exp(-u/2.)); C['p'][:,2]-=.5*q; C['s'][:,0]+=4*q; C['n'][:,0]-=1.5*q; C['j'][:,0]+=8*q
B.gait('run','Run',70,.55,6.3,1.7,{**G,**dict(p=(.5,0,-1.6),h=(1,0,0),s=(31,0,0),n=(-28,0,0),j=(9,),LF=(0,0,0),RF=(0,0,0))},bob=.2,sway=.36,hip=9,twist=12,lean=4,out=-.3,center=.3,heel=8,toe=32,nod=1.8,extra=rn,label=('Left foot crashes down','Right foot crashes down'))
# ---------- hurt
state('flinch','Flinch',0,44,[['Mask knocked aside','s',0,9],['Turns back','r',9,35]],[K(0,base=G),K(5,'co','Mask knocked aside',p=(-.35,.1,-.5),h=(-2,3,1),s=(-3,8,3),n=(-9,20,10),j=(18,)),K(13,'io',p=(-.25,.05,-.6),s=(3,5,2),n=(-2,13,7),j=(5,)),K(26,'io','Turns back',p=(.1,0,-.5),s=(9,-2,-1),n=(4,-5,-3),j=(9,)),K(44,'io',base=G)],post=al(lambda C,f:hum(C,f,3,.8,7)),blow=lambda f:60*win(f,1,3,6,14))
g=-6.
def sg(C,f): sink(C,f,58,.5,9); hum(C,f,3,1.1,10); q=win(f,66,76,132,146); C['s'][:,0]+=q*4*np.sin(2*np.pi*(f-66)/44); C['p'][:,2]+=q*.16*np.sin(2*np.pi*(f-66)/44); C['j'][:,0]+=q*9*np.maximum(0,np.sin(2*np.pi*(f-66)/44-1.6)); strain(C,f,win(f,138,146,160,172),1.2)
state('stagger','Stagger',0,214,[['Reels backward','s',0,58],['On one knee, open to hits','l',58,82],['Rises again','r',140,74]],[K(0,base=G),
 K(7,'co','Mask thrown back',go=(-.8,0,0),p=(-1.0,0,-.6),h=(-6,-4,0),s=(-14,-10,-3),n=(-24,-14,-6),j=(34,)),
 K(24,'io','Reels backward',go=(g*.55,0,0),p=(-.8,.6,-1.2),h=(-2,0,-3),s=(2,4,-4),n=(4,8,4),j=(16,),RF=(g-.6,.5,0,0,12)),K(40,'io',go=(g*.9,0,0),p=(.0,-.5,-1.8),h=(4,0,3),s=(14,-4,3),n=(8,-6,-2),LF=(g+1.4,.6,0,0,6)),
 K(58,'ci','Knee hits the ground',go=(g,0,0),p=(-.6,0,-5.6),h=(-14,0,-2),s=(48,-4,-3),n=(14,6,-4),j=(20,),LF=(g+3.4,.7,0,0,8),RF=(g-5.4,.2,.05,62,0)),K(66,'co',s=(44,-3,-2),n=(18,6,-4)),K(130,'sm','Heaves for breath',s=(47,3,2),n=(12,-4,3)),
 K(156,'io','Pushes itself up',p=(.8,0,-4.2),h=(-6,0,0),s=(46,0,0),n=(-12,0,0),j=(10,),RF=(g-4.6,.2,.1,50,0)),K(182,'io',go=(g,0,0),p=(.4,0,-1.7),h=(6,0,0),s=(16,0,0),n=(-10,0,0),RF=(g-.5,.3,0,0,9)),K(214,'io',base=at(g))],post=al(sg),blow=lambda f:70*win(f,2,5,9,18))
def dd(C,f): hum(C,f,3,1.4,12); strain(C,f,win(f,18,26,50,58),1.6); sink(C,f,82,.6,9); strain(C,f,win(f,104,112,126,132),1.1)
state('death','Death',0,268,[['Last blow','s',0,62],['On its knees','l',62,64],['Falls like a tower','a',126,30],['Breaks into spirit dust','r',156,112]],[K(0,base=G),
 K(8,'co','Mask splits',p=(-1.0,0,-.7),h=(-6,-5,-1),s=(-16,-12,-5),n=(-24,-20,-10),j=(30,),RF=(-2.2,.5,0,0,14)),K(28,'io','Screams at the sky',p=(-.8,0,-.8),h=(-7,2,0),s=(-20,4,2),n=(-38,6,3),j=(42,)),K(54,'sm',s=(-23,-4,-2),n=(-41,-6,-4),j=(38,)),
 K(80,'ci','Falls on its knees',p=(-.2,0,-5.9),h=(3,0,2),s=(16,4,3),n=(22,6,5),j=(22,),LF=(-5.0,.1,.05,62,0),RF=(-5.6,.2,.05,62,0)),K(88,'co',s=(12,4,3),n=(26,6,6)),K(108,'sm','Sways',p=(-.5,.1,-5.8),h=(-3,0,-2),s=(4,-4,-4),n=(8,-8,-9),j=(30,)),K(126,'sm',p=(-.3,0,-5.8),h=(2,0,0),s=(6,2,1),n=(-4,3,2)),
 K(152,'ci','Falls like a tower',p=(4.6,0,-8.35),h=(83,2,2),s=(-3,2,1),n=(-52,4,3),j=(18,),LF=(-5.0,.1,.05,75,0,0,0),RF=(-5.6,.2,.05,75,0,0,0),Lt=(6,4),Rt=(2,6),Lk=(-6,0),Rk=(-10,0),Xb=(-58,0)),K(158,'co',p=(4.7,0,-7.9),h=(81,2,2),n=(-46,5,4)),K(168,'ci','Lies still',p=(4.7,0,-8.35),h=(84,2,2),n=(-56,9,6),j=(26,)),K(268,'io','Gone',n=(-56,11,7))],post=al(dd),blow=lambda f:80*win(f,2,5,9,18)-40*ramp(f,150,164),lift=lambda f:-330*ramp(f,147,160),tilt=np.where(np.arange(269)<126,.35,.35+.6*ramp(np.arange(269),128,150))[:,None])
# ---------- arrival: walks out of a tear in the sky
def ar(C,f):
    go(C,f,[(0,-21),(52,-21),(66,-19.5),(96,-13.2),(132,-7.0),(168,-1.6),(196,0),(270,0)]); B.dash(C,f,54,190,74,duty=.60,lift=1.5,first='R',lead=.5,out=-.1,toe=26)
    for t in(84,121,158): sink(C,f,t,.4,9)
    strain(C,f,win(f,214,220,240,250),.8)
state('arrive','Garganta Arrival',0,290,[['The sky tears open','s',0,56],['Steps out','a',56,134],['Looks down, howls','l',190,60],['Settles','r',250,40]],[K(0,base=at(-21)),K(50,'io','Waits in the dark',s=(12,0,0),n=(-6,0,0)),K(84,'io','Beak and foot come out first',p=(.3,.3,-1.2),h=(4,0,-2),s=(16,3,-2),n=(-10,-3,1)),K(121,'sm','Pulls the cloak through',p=(.3,-.4,-1.2),h=(4,0,2),s=(14,-3,2),n=(-8,4,-1)),K(158,'sm',p=(.2,.3,-1.1),h=(3,0,-1),s=(12,2,-1),n=(-6,-2,0)),
 K(200,'io','Looks down',base={**G},p=(.0,0,-.5),h=(0,0,0),s=(10,0,0),n=(16,0,0)),K(212,'io',s=(6,0,0),n=(10,0,0),j=(4,)),K(222,'co','Howls',s=(-7,0,0),n=(-16,0,0),j=(34,)),K(242,'sm',s=(-8,3,0),n=(-14,7,2),j=(30,)),K(258,'io',s=(6,0,0),n=(-2,0,0),j=(4,)),K(290,'io',base=G)],post=al(ar),blow=lambda f:40*win(f,218,224,240,256))
# ---------- enrage
def rr(C,f): strain(C,f,win(f,40,70,92,97),1.8); strain(C,f,win(f,98,102,150,164),1.5); C['j'][:,0]+=win(f,98,102,150,164)*3*np.sin(f*1.2); sink(C,f,99,.3,10)
state('roar','Hollow Howl',1,220,[['Folds into its cloak','s',0,40],['Pressure builds','s',40,56],['Howls at the sky','a',96,58],['Smoulders, enraged','r',154,66]],[K(0,base=G),
 K(38,'io','Folds into its cloak',p=(.2,0,-3.2),h=(12,0,0),s=(44,0,0),n=(30,0,0),j=(0,),LF=(.9,.6,0,0,9),RF=(-.9,.65,0,0,12)),K(80,'sm','Pressure builds',p=(.2,0,-3.7),h=(14,0,0),s=(50,0,0),n=(34,0,0)),K(93,'qi',p=(.2,0,-4.0),s=(54,0,0),n=(36,0,0)),
 K(101,'xo','Howls at the sky',p=(-.3,0,-.75),h=(-7,0,0),s=(-20,0,0),n=(-28,0,0),j=(44,)),K(120,'sm',s=(-18,7,2),n=(-24,16,5)),K(142,'sm',s=(-18,-7,-2),n=(-24,-16,-5),j=(40,)),K(172,'io','Smoulders',**{q:RG[q] for q in('p','h','s','n','j')}),K(220,'io',base=G)],post=al(rr),
 blow=lambda f:-14*win(f,20,40,88,95)+150*win(f,96,99,106,120)+58*win(f,104,112,148,172),lift=lambda f:95*win(f,96,99,108,122)+30*win(f,104,112,148,172))
# ---------- 1: two stomps, the second one splits the ground
g=7.6
def st(C,f): sink(C,f,52,.7,9); sink(C,f,122,1.0,14); strain(C,f,win(f,92,100,112,116),.7)
state('stomp','Titan Stomp',1,214,[['Lifts a foot','s',0,44],['First stomp','a',44,14],['Lifts the other, higher','s',58,56],['Titan stomp','a',114,30],['Foot stuck, open to hits','l',144,24],['Recover','r',168,46]],[K(0,base=G),
 K(28,'io','Lifts a foot',p=(-.5,-1.7,-.5),h=(-6,3,-5),s=(-4,-4,-6),n=(12,-3,5),LF=(4.4,.1,3.0,-12,4)),K(41,'sm',p=(-.6,-1.8,-.4),h=(-8,3,-5),s=(-7,-4,-6),LF=(5.0,.1,3.6,-18,4)),
 K(51,'ci','First stomp',go=(1.8,0,0),p=(1.4,.7,-1.9),h=(0,-2,3),s=(23,3,5),n=(4,0,-2),j=(12,),LF=(5.4,.3,0,0,5)),K(57,'co',s=(21,3,4)),
 K(90,'io','Lifts the other, higher',go=(3.4,0,0),p=(-.2,1.8,-.35),h=(-14,-4,6),s=(-5,5,7),n=(16,3,-5),j=(4,),RF=(8.2,.0,3.9,-16,4)),K(108,'sm',p=(-.5,1.9,-.3),h=(-18,-4,6),s=(-8,5,7),n=(20,3,-5),j=(10,),RF=(9.4,.0,4.5,-26,4)),
 K(119,'ci','Titan stomp',go=(g-1.5,0,0),p=(2.6,-.6,-2.9),h=(-8,3,-2),s=(52,-4,-4),n=(-14,0,0),j=(30,),RF=(11.4,.3,0,0,6),LF=(5.4,.3,0,14,5)),K(127,'co',h=(-9,3,-2),s=(47,-4,-4)),K(162,'sm','Foot stuck in the ground',p=(2.3,-.6,-2.5),s=(46,-3,-3),n=(-4,4,2),j=(8,)),K(184,'io',go=(g,0,0),p=(.9,-.4,-1.4),h=(6,0,0),s=(12,0,0),n=(-6,0,0),RF=(g-.35,.15,0,0,7)),K(214,'io',base=at(g))],post=al(st),blow=lambda f:70*win(f,51,53,58,72)+120*win(f,119,121,127,146),lift=lambda f:60*win(f,119,121,127,140))
# ---------- 2: the tongue
def tg_(C,f): strain(C,f,win(f,66,72,104,112),1.1); sink(C,f,58,.3,8); C['j'][:,0]+=win(f,64,68,112,118)*3*np.sin(f*.7)
OPEN=[K(0,base=G),K(26,'io','Head draws back, jaw opens',p=(-.7,0,-.7),h=(-5,0,0),s=(-12,0,0),n=(-10,0,0),j=(20,),LF=(1.2,.3,0,0,5),RF=(-1.0,.35,0,0,9)),K(46,'sm',p=(-.9,0,-.9),h=(-6,0,0),s=(-15,0,0),n=(-14,0,0),j=(28,)),K(56,'ci','Tongue shoots out',p=(1.1,0,-1.9),h=(13,0,0),s=(26,0,0),n=(-8,0,0),j=(44,)),K(63,'co',s=(24,0,0))]
TONG=OPEN+[K(82,'sm','Prey speared',p=(1.0,0,-1.9),s=(27,2,1),n=(-6,2,1),j=(40,)),K(114,'io','Reels it in',p=(-.5,0,-.7),h=(-3,0,0),s=(-6,0,0),n=(-4,0,0),j=(46,)),
 K(121,'ci','Bites',s=(2,0,0),n=(8,0,0),j=(9,)),K(131,'io',s=(-3,3,0),n=(-6,7,4),j=(32,)),K(138,'ci','Bites',s=(3,3,0),n=(6,7,2),j=(9,)),K(148,'io',s=(-3,-3,0),n=(-6,-7,-4),j=(32,)),K(155,'ci','Bites',s=(3,-3,0),n=(6,-7,-2),j=(8,)),
 K(174,'io','Draws back',p=(-.8,0,-.9),h=(-6,0,0),s=(-14,0,0),n=(-18,0,0),j=(10,)),K(183,'ci','Spits it out',p=(1.0,0,-1.6),h=(9,0,0),s=(18,0,0),n=(2,0,0),j=(46,)),K(190,'co',s=(16,0,0)),K(206,'sm',s=(14,0,0),n=(0,0,0),j=(12,)),K(244,'io',base=G)]
MISS=OPEN+[K(74,'sm','Tongue stuck in the ground',s=(26,3,1),n=(0,4,3),j=(38,)),K(88,'io','Pulls',p=(.2,0,-1.2),h=(4,0,0),s=(8,-3,-1),n=(-10,-4,-3),j=(42,)),K(96,'io',p=(.7,0,-1.6),s=(18,0,0),n=(-2,2,2)),K(110,'co','Tears it loose',p=(-1.1,0,-.9),h=(-8,0,0),s=(-16,0,0),n=(-20,0,0),j=(34,)),K(124,'io',s=(2,0,0),n=(4,8,5),j=(6,)),K(164,'io',base=G)]
state('devour','Devour',1,244,[['Jaw opens','s',0,50],['Tongue shoots out','a',50,14],['Reels its prey in','a',64,52],['Three bites','a',116,42],['Spits it out','a',158,30],['Recover','r',188,56]],TONG,miss=(164,MISS,[['Jaw opens','s',0,50],['Tongue shoots out','a',50,14],['Tongue stuck, open to hits','l',64,44],['Recover','r',108,56]]),post=al(tg_))
# ---------- 3: Cero from the mouth, drawn from its feet to the horizon
g=-3.0
def ce(C,f): strain(C,f,win(f,30,92,104,108),1.6); strain(C,f,win(f,109,113,186,196),1.1); q=win(f,204,214,240,260); C['s'][:,0]+=q*3*np.sin((f-204)*.14); C['j'][:,0]+=q*6*np.maximum(0,np.sin((f-204)*.14-1)); sink(C,f,197,.3,9)
CF=lambda x:dict(LF=(1.9+x,.9,0,0,9),RF=(-1.7+x,.95,0,0,13),slide=1)
state('cero','Cero',1,292,[['Red light gathers at its mouth','s',0,111],['Cero','a',111,79],['Jaw snaps shut','r',190,16],['Smoking, open to hits','l',206,46],['Recover','r',252,40]],[K(0,base=G),
 K(28,'io','Plants its feet',p=(-.2,0,-1.5),h=(-2,0,0),s=(-4,0,0),n=(-6,0,0),j=(24,),LF=(1.9,.9,0,0,9),RF=(-1.7,.95,0,0,13)),K(66,'sm','Light gathers',p=(-.4,0,-1.7),h=(-4,0,0),s=(-9,0,0),n=(-10,0,0),j=(34,)),K(100,'sm',p=(-.7,0,-1.9),h=(-6,0,0),s=(-13,0,0),n=(-15,0,0),j=(40,)),
 K(107,'qi',s=(-15,0,0),n=(-19,0,0)),K(112,'xo','Fires at its own feet',go=(-.4,0,0),p=(.6,0,-2.2),h=(9,0,0),s=(22,0,0),n=(24,0,0),j=(46,)),K(126,'sm',go=(-1.0,0,0),**CF(-.6),s=(20,0,0),n=(18,0,0)),K(156,'sm','Raises it to the horizon',go=(-2.2,0,0),p=(.0,0,-1.9),h=(2,0,0),s=(7,0,0),n=(8,0,0),**CF(-1.6)),K(188,'sm',go=(g,0,0),p=(-.4,0,-1.7),h=(-1,0,0),s=(-1,0,0),n=(3,0,0),**CF(-2.6),j=(42,)),
 K(197,'ci','Jaw snaps shut',p=(.2,0,-1.9),h=(4,0,0),s=(16,0,0),n=(10,0,0),j=(0,)),K(214,'io','Smokes',s=(19,0,0),n=(8,0,0),j=(12,)),K(248,'sm',s=(16,0,0),n=(4,5,3),j=(16,)),K(292,'io',base=at(g))],post=al(ce),wind=lambda f:np.stack([0*f,46*win(f,108,113,178,196)-16*win(f,40,90,102,107),0*f],-1),blow=lambda f:90*win(f,108,111,116,130),lift=lambda f:26*win(f,50,98,186,200))
# ---------- 4: Negacion, the pillar of light that carries its prey off the ground
def ng(C,f): strain(C,f,win(f,60,80,92,98),1.0); strain(C,f,win(f,104,112,196,204),.8); C['j'][:,0]+=win(f,104,112,196,204)*3*np.sin(f*.5); sink(C,f,98,.35,10); sink(C,f,208,.35,10)
state('negacion','Negacion',1,316,[['Calls to the sky','s',0,96],['The light falls','a',96,14],['The ground rises','a',110,92],['The light goes out','a',202,24],['Recover','r',226,90]],[K(0,base=G),
 K(34,'io','Lifts its mask to the sky',p=(-.5,0,-.7),h=(-5,0,0),s=(-14,0,0),n=(-34,0,0),j=(12,),LF=(1.1,.5,0,0,7),RF=(-1.0,.55,0,0,10)),K(68,'sm','Calls to the sky',p=(-.6,0,-.7),h=(-6,0,0),s=(-17,3,1),n=(-40,3,2),j=(40,)),K(88,'sm',s=(-18,-2,-1),n=(-42,-3,-2)),
 K(98,'ci','The light falls',p=(.7,0,-1.8),h=(8,0,0),s=(22,0,0),n=(10,0,0),j=(16,)),K(108,'co',s=(18,0,0),n=(6,0,0)),K(150,'sm','Raises its prey',p=(.2,0,-1.0),h=(1,0,0),s=(6,0,0),n=(-10,0,0),j=(24,)),K(198,'sm',p=(-.3,0,-.7),h=(-4,0,0),s=(-8,0,0),n=(-22,0,0),j=(30,)),
 K(207,'ci','Lets it drop',p=(.6,0,-1.7),h=(7,0,0),s=(20,0,0),n=(12,0,0),j=(0,)),K(218,'co',s=(17,0,0)),K(262,'sm','Watches it fall',s=(13,0,0),n=(10,0,0),j=(6,)),K(316,'io',base=G)],post=al(ng),lift=lambda f:20*win(f,40,80,92,100)+22*win(f,108,130,196,206),blow=lambda f:18*win(f,40,80,92,100)+70*win(f,97,99,103,116))
# ---------- 5: steps back into one tear, falls out of another
g=27.; CUT=108; UP=40.
def dr(C,f):
    x=C['go'][:,0].copy(); go(C,f,[(0,0),(32,0),(44,-1.4),(90,-18.6),(102,-21),(107,-21)]); C['go'][:,0]=np.where(f<CUT,C['go'][:,0],x); B.dash(C,f,32,101,33,duty=.58,lift=1.1,first='L',lead=.42,out=-.1,toe=-8)
    for t in(49,65,82): sink(C,f,t,.35,7)
    sink(C,f,143,1.0,15); hum(C,f,142,.7,12); strain(C,f,win(f,196,206,224,236),1.)
AIR=dict(LF=(g,.2,UP,10,6,0,0),RF=(g,.2,UP,10,8,0,0))
state('drop','Garganta Drop',1,290,[['Tears the air open','s',0,34],['Steps back into the dark','s',34,72],['A tear above you','s',106,12],['Falls out of the sky','a',118,26],['Buried to the ankles, open to hits','l',144,46],['Rises','r',190,100]],[K(0,base=G),
 K(24,'io','A tear opens behind it',p=(-.1,0,-.8),h=(-1,0,0),s=(6,0,0),n=(12,0,0),j=(10,)),K(42,'io','Steps back into the dark',p=(-.2,0,-1.2),h=(0,0,0),s=(13,0,0),n=(-3,0,0),j=(3,)),K(72,'sm','Only its eyes are left',p=(-.2,0,-1.2),s=(15,0,0),n=(-2,0,2),j=(8,)),K(100,'sm',p=(-.2,0,-1.0),s=(12,0,0),n=(-4,0,0),j=(2,),LF=(-20.65,.1,0,0,4),RF=(-21.35,.15,0,0,7)),K(CUT-1,'lin'),
 K(CUT,'hold','Above you',go=(g,0,UP),p=(0,0,-.4),h=(4,0,0),s=(14,0,0),n=(20,0,0),j=(8,),Lt=(34,2),Rt=(22,2),Lk=(-52,0),Rk=(-40,0),Xb=(20,0),**AIR),K(118,'sm','Feet come out first',go=(g,0,UP-4.5),LF=(g,.2,UP-4.5,14,6,0,0),RF=(g,.2,UP-4.5,14,8,0,0)),
 K(136,'qi','Falls out of the sky',go=(g,0,UP*.42),h=(3,0,0),s=(4,0,0),n=(26,0,0),j=(26,),Lt=(16,4),Rt=(6,4),Lk=(-22,0),Rk=(-14,0),Xb=(10,0),LF=(g,.2,UP*.42,10,6,0,0),RF=(g,.2,UP*.42,10,8,0,0)),
 K(143,'lin','Lands on you',go=(g,0,0),p=(.3,0,-3.2),h=(-6,0,0),s=(44,0,0),n=(4,0,0),j=(34,),LF=(g+1.4,1.1,0,0,10,0,1),RF=(g-1.2,1.15,0,0,14,0,1),**IK0),K(150,'co',p=(.4,0,-4.0),h=(-12,0,0),s=(66,0,0),n=(-4,0,0),j=(16,)),K(184,'sm','Buried to the ankles',p=(.3,0,-3.6),h=(-11,0,0),s=(62,0,0),n=(0,5,3),j=(20,)),K(236,'io','Rises',p=(.1,0,-1.2),h=(4,0,0),s=(12,0,0),n=(-14,0,0),j=(8,)),K(290,'io',base=at(g))],post=al(dr),cuts=(CUT,),lift=lambda f:70*win(f,120,126,138,143)+130*win(f,143,144,149,162),blow=lambda f:120*win(f,143,144,150,166))
TITLE='Void Goliath'
INTRO="""A tower in a black cloak. It has no arms, so the cloak, the head and the feet do all the acting. It moves slowly, never wastes a step, and everything it does lands with weight. The cloak was simulated against its own legs and the ground for every clip, so nothing has to be simulated in the game.

## Importing the model and the animations

- 3D Importer: Scale Unit `Stud`, World Forward `Front`, World Up `Top`. The model should come in 26 studs tall and look the same way as other characters.
- Animations: Animation Editor, `Import From FBX Animation`, one file per move. Publish, then use the id.

## The effects as Roblox objects

`Roblox/VoidGoliath_VFX.fbx` holds the pictures and stones, `Roblox/VoidGoliath_VFX.rbxm` holds the particles, beams, move timings and scripts.

1. 3D Importer: `VoidGoliath_VFX.fbx`. Leave it in Workspace.
2. Right-click ReplicatedStorage, `Insert from File`: `VoidGoliath_VFX.rbxm`.
3. Press Play. The buttons on the left play every move.
4. Paste your published animation ids into the `Animations` folder inside it. The effects then follow each animation by themselves.

More is in the `ReadMe` script in that folder.

## The extra files in `effects`

- `VoidGoliath_Tongue_Devour.fbx` and `VoidGoliath_Tongue_Devour_Miss.fbx`: the tongue, rigged, with its own animation. Put its root at the same place as the Goliath's root and start both animations together. Show it only from frame 56 to 120 (56 to 118 on a miss).
- `VoidGoliath_EffectMeshes.fbx`: `TongueCoil` (weld it to the caught player's torso at frame 63), `GroundSlab` and `StoneShard` for Negacion, `StonePlate` for the ground that stands up around a stomp, `LightShaft` for the pillar.
- `GargantaOpen_4x4.png`: 16 pictures of a tear opening, read left to right, top to bottom. Use it on a SurfaceGui image (step `ImageRectOffset`) and run it backwards to close the tear.
- `NegacionShaft_tile.png`: tiles upwards on `LightShaft`. Scroll it slowly upwards.
- The other pictures are the Cero orb and beam, cracks, rings, dust and scorch marks.

## Hiding the body behind a tear

Roblox cannot cut a model at a plane. In the preview the tear does this. In the game, fade the model with `LocalTransparencyModifier` and let the black of the tear hide the change. The frames are written under Garganta Arrival and Garganta Drop."""
STEP=[('each footfall','dust, small stones and a pressure ring at the foot'),('whole clip','the train of the cloak drags a little dust')]
NOTES=dict(
 idle=dict(do='Sways like a tree in the wind. Looks down to its left, lifts its head, and its teeth chatter once. The enraged idle hangs forward with the jaw open and the cloak blown wide, twice as fast.',vfx=[('enraged','black pressure rises from under the hem, red eyes')],sfx=[('0 to 240','Low wind in cloth'),('140 to 190','Teeth chatter')]),
 walk=dict(do='Very long, slow steps. The whole body sinks a little after each foot lands.',vfx=STEP,sfx=[('0 and 54','Deep footfall with a sub bass')]),
 run=dict(do='Leans forward and falls from foot to foot.',vfx=STEP,sfx=[('0 and 35','Heavier footfall'),('whole clip','Cloth flapping')]),
 flinch=dict(do='Only the mask is knocked aside. The body barely answers.',vfx=[(1,'bone chips at the mask')],sfx=[(1,'Bone knock')]),
 stagger=dict(do='Reels back two steps and falls on one knee. The cloak folds around it. Open to hits from frame 58 to 140.',vfx=[(1,'bone chips at the mask'),(24,'dust at the foot'),(58,'dust and stones at the knee')],sfx=[(1,'Bone crack'),(24,'Footfall'),(58,'Knee hits the ground'),('66 to 146','Heavy breathing')]),
 death=dict(do='The mask splits and it screams at the sky, falls on both knees, sways, then falls forward like a tower. The cloak comes down after the body. It breaks into black ash and pale spirit dust.',vfx=[(1,'bone chips'),(80,'dust and a crack under both knees'),(152,'impact: crack, ring, dust, stones'),('170 to 262','ash and spirit particles')],sfx=[(8,'Last scream'),(80,'Double knee impact'),(152,'Huge body fall'),('170 to 262','Ash in the wind')]),
 arrive=dict(do='Spawn. A crooked line appears in the air, the sky pulls apart in uneven slabs and two red eyes light up in the black. The beak comes out first, then a foot, then the whole cloak. It looks down at the players and howls. No damage. The tear stands 8.5 studs behind the point where it ends, facing ahead, 42 studs long and 37 wide when open, centre 8 studs up. Keep the model invisible until frame 78 and fade it in until frame 96. Place the character at the end point from the start: the clip itself begins 21 studs behind it and walks up to it.',vfx=[(4,'crooked pale line in the air'),('26 to 46','tear opens, black smoke and dust'),(52,'eyes light up'),('84, 121 and 158','footfall: crack, ring, dust'),('196 to 220','tear closes')],sfx=[(4,'Glass-like crack'),(26,'Sky tears open, deep'),('84, 121 and 158','Giant footfall'),(218,'Long hollow howl'),(214,'Tear snaps shut')]),
 roar=dict(do='Folds into its own cloak while the air is pulled in, then stands up all at once and howls at the sky. The cloak is blown outward. Becomes enraged at frame 98.',dmg='No damage. Pushes players within 17 studs away.',vfx=[('24 to 90','dust is pulled in along the ground'),(60,'black pressure under the hem'),(98,'howl rings, crack, dust, one negative frame'),('98 to 148','black pressure rises around it')],sfx=[('24 to 90','Air pulled in, rising rumble'),(98,'Hollow howl, two layered voices'),(150,'Cloth settles')]),
 stomp=dict(do='Lifts its left foot and stamps, then lifts the right one higher and holds it. The second stamp breaks the ground open and sends out a ring. Jump over the ring. The foot stays stuck: open to hits from frame 144 to 168.',dmg='First stomp: medium. Second stomp: very heavy, knocks away. Ring: medium.',vfx=[(10,'first warning circle'),(51,'first stomp: crack, stone plates, dust'),(62,'second warning circle'),(119,'second stomp: 17 stud crack, 12 stone plates, dust, stones'),('122 to 149','ring grows from 4 to 25 studs')],sfx=[(20,'Cloth lifted'),(51,'Giant stomp'),(90,'Low creak while it holds'),(119,'Ground breaks, long bass tail'),(122,'Stones raining')]),
 devour=dict(do='Draws its head back, the jaw drops far open and a long tongue shoots at the player. It wraps around the prey, lifts it to the mouth, bites three times and spits it out. If it misses, the tongue sticks in the ground: open to hits from frame 64 to 108.',dmg='Tongue: light, holds the player. Bites: medium each. Spit: light.',vfx=[(14,'thin warning lane, 15 studs long'),('56 to 63','tongue shoots 23 studs ahead'),(63,'coil wraps around the player'),('82 to 117','player is lifted to the mouth'),('121, 138 and 155','bite: dark red bits, bone sparks'),(183,'spits the player out')],sfx=[(30,'Jaw creaks open'),(56,'Wet whip'),(63,'Slap'),('121, 138 and 155','Bone crunch'),(183,'Spit'),(108,'Miss: tongue tears loose')]),
 cero=dict(do='Plants its feet and gathers red light in front of its mouth while stones lift off the ground. It fires down at its own feet and raises the beam to the horizon, sliding backward from the force. After the beam ends, the burnt line breaks open from near to far. Safe spots: far to either side, or behind it. Open to hits from frame 206 to 252.',dmg='Beam: very heavy. Burnt line: visual only, or light damage.',vfx=[('16 to 106','red orb grows to 2.7 studs, black sparks crawl over it'),('30 to 106','warning lane from 14 to 68 studs'),('50 to 104','stones float up'),(111,'fires, one negative frame, ground ring'),('111 to 190','beam end moves from 15 to 68 studs'),('196 to 212','9 bursts along the burnt line'),('202 to 246','smoke from the mouth')],sfx=[('16 to 106','Rising hum with a low pulse'),(108,'Half a second of silence cut short'),(111,'Cero, three layers'),('196 to 212','Row of explosions, near to far'),(197,'Jaw clack')]),
 negacion=dict(do='Lifts its mask and calls. A tear opens high above the player, and a shaft of cold gold falls out of it. The piece of ground under the prey breaks loose and rises to the height of its face. Then it bows, the light goes out and the ground falls. The circle can be left until frame 102. After that nothing gets in or out of the light.',dmg='In the light: small damage every half second. Fall: heavy.',vfx=[(34,'pale line in the sky, 46 studs up'),('44 to 100','warning circle, 5.4 studs'),(60,'tear opens'),('92 to 100','light falls to the ground'),(113,'ground breaks loose'),('113 to 199','slab rises 19 studs, crumbs fall'),(203,'light goes thin and out'),(226,'slab hits the ground: 9 pieces, crack, ring')],sfx=[(40,'Long calling howl'),(60,'Distant tear'),(98,'One pure, cold tone'),(113,'Ground tears loose'),('113 to 200','Tone holds'),(203,'Tone stops at once'),(226,'Rock impact')]),
 drop=dict(do='A tear opens behind it. It steps backward into the dark, still looking at the player, until only its eyes are left. Then the sky opens above the player and it falls out feet first. A ring runs out from the landing. Jump over it. Open to hits from frame 144 to 190. First tear: 8.5 studs behind the start, same size as in Garganta Arrival. Second tear: 27.5 studs ahead and 35 up, tilted 16 degrees toward the player side. Fade the model out from frame 72 to 96, keep it invisible until 120, and fade it in until 130. Inside the clip the body jumps to 27 studs ahead and 40 up at frame 108. If the player is somewhere else, move the character by the difference while it is invisible and open the second tear at the same offset from it.',dmg='Landing: very heavy. Ring: medium.',vfx=[(4,'pale line behind it'),(18,'tear opens, black smoke'),('49, 65 and 82','footfalls'),('98 to 114','tear closes'),(98,'warning circle, 10 studs'),(106,'tear opens in the sky'),(143,'landing: 24 stud crack, 16 stone plates, dust wall, one negative frame'),('145 to 175','ring grows from 6 to 30 studs'),('146 to 172','sky tear closes')],sfx=[(18,'Tear opens'),('49, 65 and 82','Footfalls that get duller'),(100,'Tear shuts, silence'),(106,'Tear opens overhead'),(120,'Falling air'),(143,'Giant impact, long bass tail'),(150,'Stones raining')]))
if __name__=='__main__':
    k.check()
    if not int(os.environ.get('NOSAVE','0')): k.save(H+'/../preview/motion.json',dict(states=S))
