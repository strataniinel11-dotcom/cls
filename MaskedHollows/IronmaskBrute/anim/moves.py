"""Every Ironmask Brute movement as key poses. Run: hxpy MaskedHollows/IronmaskBrute/anim/moves.py"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../../HollowKit'); from biped import *
from scipy.optimize import least_squares
B=Biped(H+'/../../../HollowKit/.work/IronmaskBrute.npz','Hips',[('Spine',.45),('Chest',.55,1)],[('Neck',.35),('Head',.65,1.5)],'Jaw',dict(bones=['LeftUpperArm','LeftForearm','LeftHand'],fingers=[['LeftFingers'],['LeftThumb']]),dict(bones=['LeftThigh','LeftShin','LeftFoot','LeftToes']),
 tips=dict(eyeL=('Head',(.5,-2.42,8.74)),eyeR=('Head',(-.5,-2.42,8.74)),mouth=('Jaw',(0,-2.6,7.95)),mask=('Head',(0,-2.65,8.9)),crown=('Head',(0,-1.6,10.5)),hole=('Spine',(0,-.7,5.3)),back=('Chest',(0,1.6,8.0)),padL=('LeftUpperArm',(3.0,.1,8.6)),padR=('RightUpperArm',(-3.0,.1,8.6))),
 springs=[],lag=dict(n=2.2,Le=1.5,Re=1.5,Lw=2.5,Rw=2.5,s=1.0),jawspring=.35)
k,S,state=B.k,B.S,B.state; G=B.base; tips=k.tips
# ---------- hands that go to a point: (left, ahead, up) in studs from where the creature stands
def place(P,side,at,start=None):
    r=k.r; b,q=k.tips['m'+side]; ns=['p','h','s',side+'a',side+'e',side+'w']; base={n:k.fill(P,n) for n in ns}; x0=np.r_[base[side+'a'][[0,1,3]],base[side+'e'][0]].astype(float)
    def hand(x):
        v=dict(base); a=base[side+'a'].copy(); a[[0,1,3]]=x[:3]; e=base[side+'e'].copy(); e[0]=x[3]; v[side+'a']=a; v[side+'e']=e; R=np.tile(np.eye(3),(1,r.n,1,1)); t=np.zeros((1,r.n,3))
        for n in ns:
            kd,to=k.ch[n]
            if kd=='pos': t[:,r.i[to]]+=np.array([v[n][1],-v[n][0],v[n][2]]); continue
            for o in to: R[:,r.i[o[0]]]=R[:,r.i[o[0]]]@turn(o[3] if len(o)>3 else kd,v[n][None]*o[1],SIDE(n) if n[0] in 'LR' else 1)
        W,X=r.fk(R,t); return r.at(W,X,b,q)[0]
    g=np.array([at[0],-at[1],at[2]]); f=lambda x:np.r_[(hand(x)-g)*8,(x-x0)*.02,max(0,2-x[3])*.5,max(0,x[3]-135)*.5,max(0,x[0]-185)*.3,max(0,x[1]-120)*.3]; best=min((least_squares(f,q) for q in (x0,np.array([40.,20,0,50]),np.array([120.,30,0,40]))),key=lambda s:s.cost); m=np.linalg.norm(hand(best.x)-g); place.miss=max(place.miss,m); x=best.x; return (x[0],x[1],0,x[2]),(x[3],0)
place.miss=0; P={}
def where(P,tip):
    """where a tip is in this pose: (left, ahead, up) from where the creature stands"""
    r=k.r; b,q=tips[tip]; R=np.tile(np.eye(3),(1,r.n,1,1)); t=np.zeros((1,r.n,3))
    for n in ('p','h','s','n'):
        kd,to=k.ch[n]; v=k.fill(P,n)
        if kd=='pos': t[:,r.i[to]]+=np.array([v[1],-v[0],v[2]]); continue
        for o in to: R[:,r.i[o[0]]]=R[:,r.i[o[0]]]@turn(o[3] if len(o)>3 else kd,v[None]*o[1],1)
    W,X=r.fk(R,t); x=r.at(W,X,b,q)[0]; return np.array([x[0],-x[1],x[2]])
class HD(tuple): "a hand target measured from the middle of the head"
def Q(f,e,name=None,base=None,tl=None,tr=None,**c):
    """a key that remembers the pose before it. tl, tr = where the left and right hand go"""
    q=K(f,e,name,base=base,**c); P.update(q)
    for s,t in(('L',tl),('R',tr)):
        if t is not None:
            if isinstance(t,HD): t=where(P,'head')+np.array(t)
            a,x=place(P,s,t); q[s+'a'],q[s+'e']=a,x; P[s+'a'],P[s+'e']=a,x
    if place.miss>.12: print('   hand misses by %.2f at frame %d %s'%(place.miss,f,q.n or ''))
    place.miss=0; return q
start=lambda **o:(P.clear(),P.update({**G,**o}))
# ---------- layers: slow furnace breath, strain, and a mask that rings after a blow
def al(e=None,a=1.,still=()):
    def g(C,f):
        c={n:v.copy() for n,v in C.items()}; B.alive(120,1,1.35,0)(c,f); q=a*np.ones(len(f))
        for t in still: q=q*(1-win(f,t[0],t[0]+2,t[1],t[1]+4))
        for n in C: C[n][:]+=(c[n]-C[n])*q[:,None]
        if e: e(C,f)
    return g
def hum(C,f,t,a=1.,d=16.):
    """the head trembles like a struck bell"""
    u=np.maximum(0,f-t); q=(f>=t)*a*np.exp(-u/d); C['n'][:,2]+=q*5*np.sin(u*1.9); C['n'][:,1]+=q*4*np.sin(u*1.9+1.2); C['s'][:,2]+=q*1.2*np.sin(u*1.9-.8); C['j'][:,0]+=q*4*np.abs(np.sin(u*.95))
def strain(C,f,q,a=1.):
    C['s'][:,2]+=q*a*1.3*shake(f,2); C['s'][:,0]+=q*a*1.3*shake(f,5); C['n'][:,1]+=q*a*2.2*shake(f,1); C['n'][:,2]+=q*a*1.8*shake(f,7)
    for i,x in enumerate(['La','Ra','Le','Re']): C[x][:,0]+=q*a*1.5*shake(f,i*3+4)
def sink(C,f,t,a=.22,d=9.):
    """weight that sinks on after a landing and comes back slowly"""
    u=np.maximum(0,f-t); q=(f>=t)*(1-np.exp(-u/2.2))*np.exp(-u/d); C['p'][:,2]-=a*q; C['s'][:,0]+=a*22*q; C['n'][:,0]+=a*18*(f>=t)*(1-np.exp(-u/4.))*np.exp(-u/d)
    for x in('La','Ra'): C[x][:,1]+=a*24*q
at=lambda g,**o:{**B.shift(g),'go':(g,0,0),**o}
G.update(p=(.1,0,-.5),h=(4,0,0),s=(17,0,0),n=(-15,0,0),j=(0,),Xa=(6,13),Xe=(24,0),Xw=(0,0),Xf=(6,),LF=(.5,.25,0,0,14),RF=(-.45,.3,0,0,20))
FREE=lambda g,up=.3,pit=60:dict(LF=(g,.1,up,pit,0,0,0),RF=(g,.1,up,pit,0,0,0)); KNEEL=dict(Xt=(-6,7),Xk=(-80,0),Xb=(-46,0)); IK0=dict(Xt=(0,0),Xk=(0,0),Xb=(0,0))
ARMS=dict(tl=(6.2,5.6,.2),tr=(-6.2,5.6,.2))
# ---------- standing around
def idl(C,f):
    u=win(f,92,104,112,132); C['Rf'][:,0]+=34*u; C['Re'][:,0]+=16*u; C['Ra'][:,1]+=5*u; C['Rw'][:,0]+=10*np.sin((f-92)*.16)*u     # tightens a fist
    v=win(f,150,172,176,204); C['n'][:,1]+=17*np.sin((f-150)/54*2*np.pi)*v; C['n'][:,2]+=13*np.sin((f-150)/54*2*np.pi+.9)*v; C['j'][:,0]+=8*win(f,196,202,208,226)
state('idle','Idle',0,240,[['Loop','l',0,240]],[K(0,'sm','Breathes in',base=G),K(52,'sm','Breathes out',p=(.12,.14,-.42),s=(12,0,2),n=(-12,0,-1)),K(104,'sm','Tightens a fist',p=(.1,.26,-.62),h=(4,-3,2),s=(20,-3,-3),n=(-17,3,2)),K(172,'sm','Rolls its neck',p=(.1,-.1,-.48),h=(4,1,-1),s=(15,2,2),n=(-13,0,0))],loop=True,post=al(idl))
RG={**G,**dict(p=(.35,0,-1.0),h=(9,0,0),s=(30,0,0),n=(-34,0,0),j=(9,),Xa=(22,30),Xe=(46,0),Xf=(26,),LF=(.8,.5,0,0,18),RF=(-.6,.55,0,0,24))}
def rg(C,f):
    w=2*np.pi*f/48; C['s'][:,0]+=5*np.sin(w); C['p'][:,2]+=.12*np.sin(w); C['j'][:,0]+=6*np.maximum(0,np.sin(w-1)); [C[x].__setitem__((slice(None),1),C[x][:,1]+5*np.sin(w-.5)) for x in('La','Ra')]; C['n'][:,1]+=2*np.sin(2*np.pi*f/96*9); C['n'][:,2]+=1.5*np.sin(2*np.pi*f/96*11)
B.rage(96,2,[K(0,'sm',base=RG),K(48,'sm',p=(.42,.12,-1.08),s=(33,-3,-2),n=(-36,3,1))],extra=rg,a=.6)
def wk(C,f,w):
    for t in (0,.5): u=((f/len(f)-t)%1)*len(f); q=np.exp(-u/7.)*(1-np.exp(-u/2.)); C['p'][:,2]-=.24*q; C['s'][:,0]+=5*q; C['n'][:,0]+=6*q; C['j'][:,0]+=4*q
    C['s'][:,2]+=3*np.sin(w); C['n'][:,2]-=3*np.sin(w-.4)
B.gait('walk','Walk',84,.64,5.4,1.5,{**G,**dict(p=(.1,0,-.42),s=(18,0,0),n=(-17,0,0),Xa=(4,17),Xe=(22,0),LF=(0,0,0),RF=(0,0,0))},bob=.14,sway=.62,hip=8,twist=13,lean=6,arm=17,elbow=9,out=.12,heel=10,toe=20,nod=1.5,extra=wk,label=('Left foot sinks in','Right foot sinks in'))
def rn(C,f,w):
    for t in (0,.5): u=((f/len(f)-t)%1)*len(f); q=np.exp(-u/5.)*(1-np.exp(-u/1.6)); C['p'][:,2]-=.3*q; C['s'][:,0]+=6*q; C['n'][:,0]-=3*q; C['j'][:,0]+=6*q; C['La'][:,1]+=7*q; C['Ra'][:,1]+=7*q
B.gait('run','Run',40,.47,6.6,1.6,{**G,**dict(p=(.35,0,-.72),h=(13,0,0),s=(26,0,0),n=(-36,0,0),j=(6,),Xa=(6,22),Xe=(58,0),Xf=(30,),LF=(0,0,0),RF=(0,0,0))},bob=.34,sway=.42,hip=9,twist=19,lean=5,arm=34,elbow=12,out=.1,center=.1,heel=4,toe=28,nod=2,extra=rn,label=('Left foot pounds','Right foot pounds'))
# ---------- hurt
state('flinch','Flinch',0,32,[['Hardly moves','s',0,8],['Snorts','r',8,24]],[K(0,base=G),K(4,'co','The mask takes it',p=(-.12,.06,-.58),h=(2,2,1),s=(11,6,3),n=(-19,13,7),j=(10,),Xa=(9,18),Xe=(30,0),Xf=(22,)),K(11,'io',s=(16,4,1),n=(-9,8,3),j=(2,)),K(18,'io','Snorts',p=(.16,0,-.6),s=(21,0,0),n=(-8,0,0),j=(12,)),K(32,'io',base=G)],post=al(lambda C,f:hum(C,f,2,.6,7)))
start(); g=-2.6
def sg(C,f): sink(C,f,26,.2,8); hum(C,f,3,.7,9); q=win(f,30,38,92,104); C['s'][:,0]+=q*5*np.sin(2*np.pi*(f-30)/36); C['p'][:,2]+=q*.10*np.sin(2*np.pi*(f-30)/36); C['j'][:,0]+=q*7*np.maximum(0,np.sin(2*np.pi*(f-30)/36-1.6)); strain(C,f,win(f,96,102,116,124),.9)
state('stagger','Stagger',0,154,[['Rocked back','s',0,26],['On one knee, open to hits','l',26,72],['Forces itself up','r',98,56]],[Q(0,'io',base=G),
 Q(5,'co','Mask knocked back',p=(-.45,0,-.35),h=(-5,-4,0),s=(-8,-12,-4),n=(-20,-16,-8),j=(20,),Xa=(16,34),Xe=(34,0),Xf=(-10,)),
 Q(14,'io','One heavy step back',go=(g*.6,0,0),p=(-.3,-.3,-.5),h=(2,0,2),s=(8,4,4),n=(2,8,6),RF=(g-.7,.35,0,0,20)),
 Q(26,'ci','Knee hits the sand',go=(g,0,0),p=(.1,0,-1.72),h=(8,0,-2),s=(28,-5,-5),n=(16,8,-6),j=(12,),LF=(g+1.7,.5,0,0,12),RF=(g-1.1,.2,.1,60,0,0,0),Rt=(-10,5),Rk=(-66,0),Rb=(-60,0),tl=(2.2,2.7,3.3),tr=(-2.5,2.9,.62),Xf=(20,)),
 Q(32,'co',s=(24,-4,-4),n=(20,8,-6)),Q(92,'sm','Heaves for breath',s=(27,-4,-3),n=(14,-2,-2)),
 Q(106,'io','Pushes itself up',p=(.35,0,-1.35),h=(14,0,0),s=(36,0,0),n=(-14,0,0),j=(4,),RF=(g-1.2,.25,.25,52,0,0,.5),tr=(-2.4,3.0,.62)),Q(120,'io',go=(g+.1,0,0),p=(.2,0,-.8),h=(8,0,0),s=(24,0,0),RF=(g-.7,.3,0,14,20,0,1),Rt=(0,0),Rk=(0,0),Rb=(0,0),Xa=(16,18),Xe=(30,0)),Q(154,'io',base=at(g))],post=al(sg))
start()
def dd(C,f): hum(C,f,3,1.2,10); hum(C,f,104,.5,8); strain(C,f,win(f,14,20,36,44),1.2); strain(C,f,win(f,74,82,92,98),1.4); sink(C,f,46,.18,7)
state('death','Death',0,190,[['Last blow','s',0,42],['On its knees','l',42,52],['Falls on its mask','a',94,18],['Breaks into spirit dust','r',112,78]],[Q(0,'io',base=G),
 Q(6,'co','Mask is split',p=(-.5,0,-.4),h=(-6,-4,0),s=(-12,-12,-5),n=(-22,-18,-10),j=(24,),Xa=(24,40),Xe=(40,0),RF=(-1.2,.4,0,0,20)),
 Q(20,'io','Holds the mask together',p=(-.4,0,-.7),h=(2,0,0),s=(14,4,3),n=(8,6,4),j=(8,),tl=HD((1.75,.25,-.25)),tr=HD((-1.75,.35,.1))),Q(34,'sm',s=(18,-3,-3),n=(12,-4,-5),tl=HD((1.75,.25,-.25)),tr=HD((-1.75,.35,.1))),
 Q(46,'ci','Falls on its knees',go=(-.3,0,0),p=(.0,0,-2.02),h=(2,0,2),s=(26,3,3),n=(22,5,6),j=(16,),La=(16,20),Ra=(20,18),Le=(16,0),Re=(10,0),Xf=(4,),**FREE(-1.6),**KNEEL),Q(52,'co',s=(21,3,4)),Q(70,'sm','Sways',s=(12,-4,-4),n=(18,-6,-8)),
 Q(84,'io','Tries to rise anyway',p=(.25,0,-1.75),h=(14,0,0),s=(26,0,0),n=(-22,0,0),j=(26,),Xt=(4,7),Xk=(-74,0),Xb=(-50,0),Xa=(22,26),Xe=(44,0),Xf=(40,)),Q(92,'sm',p=(.25,0,-1.7),n=(-26,3,3)),
 Q(104,'ci','Falls on its mask',p=(1.5,0,-1.75),h=(76,3,2),s=(8,3,2),n=(-38,8,5),j=(10,),La=(128,46),Ra=(74,56),Le=(16,0),Re=(30,0),Xt=(22,8),Xk=(-10,0),Xb=(-74,0),Xf=(10,),**FREE(-3)),Q(106,'sm',p=(1.5,0,-1.7),h=(77,3,2),n=(-52,8,5)),Q(110,'qi',p=(1.5,0,-1.95),h=(82,3,2),n=(-104,8,5),Xa=(94,72),Xe=(22,0)),Q(114,'qi','Body drops flat',p=(1.5,0,-3.1),h=(89,2,1),s=(-2,2,1),n=(-104,8,5),Xt=(9,9),Xk=(-4,0),Xb=(-72,0),tl=(6.0,7.0,.3),tr=(-6.2,6.6,.3)),Q(118,'co',p=(1.5,0,-2.95),h=(87,2,1)),Q(122,'io','Lies still',p=(1.5,0,-3.12),h=(89,2,1),n=(-104,12,7)),Q(190,'io','Gone',Xf=(-4,))],post=al(dd))
start()
# ---------- enrage: fists in the sand, two breaths into the hollow, then the furnace opens
def rr(C,f): sink(C,f,27,.2,8); q=win(f,92,95,130,144); strain(C,f,q,1.3); C['j'][:,0]+=q*3*np.sin(f*1.3); strain(C,f,win(f,60,84,87,90),.7); sink(C,f,93,.2,10)
state('roar','Stoke the Furnace',1,176,[['Drives its fists into the sand','s',0,28],['Two deep breaths','s',28,60],['Furnace roar','a',88,42],['Smoulders, enraged','r',130,46]],[Q(0,'io',base=G),
 Q(17,'io','Lifts both fists',p=(-.2,0,-.35),h=(-3,0,0),s=(-6,0,0),n=(-10,0,0),Xf=(40,),tl=(2.3,2.2,10.6),tr=(-2.3,2.2,10.6),LF=(.7,.6,0,0,18),RF=(-.45,.65,0,0,22)),
 Q(27,'ci','Fists in the sand',p=(.5,0,-1.5),h=(20,0,0),s=(42,0,0),n=(-20,0,0),tl=(1.9,4.0,.42),tr=(-1.9,4.0,.42)),
 Q(44,'sm','Breathes in',p=(.5,0,-1.4),h=(18,0,0),s=(34,0,0),n=(-28,0,0),j=(16,),tl=(1.9,4.0,.42),tr=(-1.9,4.0,.42)),Q(56,'sm','Out',p=(.5,0,-1.52),h=(20,0,0),s=(43,0,0),n=(-10,0,0),j=(3,),tl=(1.9,4.0,.42),tr=(-1.9,4.0,.42)),
 Q(80,'sm','Breathes in until it glows',p=(.5,0,-1.38),h=(17,0,0),s=(31,0,0),n=(-32,0,0),j=(20,),tl=(1.9,4.0,.42),tr=(-1.9,4.0,.42)),Q(87,'ci',p=(.45,0,-1.6),h=(20,0,0),s=(46,0,0),n=(4,0,0),j=(0,),tl=(1.9,4.0,.45),tr=(-1.9,4.0,.45)),
 Q(94,'xo','Furnace roar',p=(-.1,0,-.6),h=(-6,0,0),s=(-16,0,0),n=(-20,0,0),j=(34,),Xa=(-16,52),Xe=(66,0),Xf=(46,)),Q(112,'sm',p=(.0,0,-.7),h=(-3,0,0),s=(-12,3,2),n=(-16,-5,-3)),Q(128,'sm',s=(-10,-3,-2),n=(-14,5,3),j=(30,)),Q(148,'io','Smoulders',p=(.3,0,-1.0),h=(8,0,0),s=(30,0,0),n=(-28,0,0),j=(10,),Xa=(20,30),Xe=(46,0),Xf=(26,)),Q(176,'io',base=G)],post=al(rr))
start()
# ---------- 1: strikes its own mask twice like a bell, the third toll is a headbutt
g=2.4
def tl(C,f): hum(C,f,24,1.,9); hum(C,f,50,1.4,10); hum(C,f,96,1.5,16); sink(C,f,96,.26,12)
state('toll','Three Tolls',1,164,[['First toll','s',0,30],['Second toll','s',30,28],['Leans back','s',58,30],['Third toll','a',88,12],['Mask still ringing, open to hits','l',100,30],['Recover','r',130,34]],[Q(0,'io',base=G),
 Q(14,'io','Lifts a fist',p=(.1,-.25,-.55),h=(2,-6,0),s=(10,-14,-4),n=(-10,14,2),La=(76,66),Le=(76,0),Lf=(44,)),Q(23,'ci','First toll',p=(.1,-.1,-.6),h=(4,2,0),s=(16,6,-3),n=(-12,-4,-6),tl=HD((1.95,.5,.1))),Q(28,'co',s=(16,8,-4),n=(-10,-14,-16),La=(80,52),Le=(78,0)),
 Q(39,'io','The other fist',p=(.1,.3,-.6),h=(2,8,0),s=(8,18,5),n=(-8,-16,0),La=(20,22),Le=(40,0),Ra=(78,72),Re=(70,0),Rf=(44,)),Q(49,'ci','Second toll',p=(.1,.1,-.7),h=(4,-3,0),s=(18,-9,4),n=(-10,5,8),tr=HD((-1.95,.5,.1))),Q(54,'co',s=(18,-12,5),n=(-6,18,20),Ra=(82,54),Re=(76,0)),
 Q(76,'io','Leans back',p=(-.65,0,-.75),h=(-12,0,0),s=(-24,0,0),n=(-24,0,0),j=(8,),Xa=(-34,40),Xe=(56,0),Xf=(44,)),Q(87,'sm',p=(-.8,0,-.9),h=(-14,0,0),s=(-28,0,0),n=(-28,0,0),j=(14,)),
 Q(96,'ci','Third toll',go=(g,0,0),p=(.75,0,-1.25),h=(36,0,0),s=(50,0,0),n=(8,0,0),j=(0,),Xa=(-62,34),Xe=(24,0),LF=(g+1.3,.5,0,0,14),RF=(.3,.4,0,14,18)),Q(100,'co',h=(33,0,0),s=(46,0,0),n=(2,0,0),Xa=(-40,44)),
 Q(116,'sm','Mask still ringing',p=(.7,0,-1.1),h=(28,0,0),s=(44,0,0),n=(4,0,0),j=(8,),Xa=(6,24),Xe=(14,0),Xf=(4,)),Q(130,'sm',s=(40,0,0),n=(0,0,0)),Q(164,'io',base=at(g))],post=al(tl))
start()
# ---------- 2: tears a slab out of the ground and throws it
g=1.8
def sl(C,f): strain(C,f,win(f,40,50,62,66),1.8); strain(C,f,win(f,82,86,94,98),.8); sink(C,f,86,.2,8); sink(C,f,110,.22,10)
state('slab','Grave Slab',1,176,[['Digs its hands in','s',0,38],['Tears the ground loose','s',38,30],['Lifts the slab','s',68,28],['Throws','a',96,28],['Recover','r',124,52]],[Q(0,'io',base=G),
 Q(20,'io','Bends down',p=(.1,0,-1.0),h=(12,0,0),s=(28,0,0),n=(0,0,0),Xf=(-24,),tl=(2.6,3.6,2.6),tr=(-2.6,3.6,2.6),LF=(.8,.75,0,0,20),RF=(-.2,.8,0,0,22)),
 Q(32,'ci','Digs its hands in',p=(.45,0,-1.6),h=(24,0,0),s=(44,0,0),n=(-14,0,0),tl=(1.95,4.2,.25),tr=(-1.95,4.2,.25)),Q(38,'co',tl=(1.8,4.2,.3),tr=(-1.8,4.2,.3)),
 Q(60,'sm','Pulls',p=(.1,0,-1.45),h=(20,0,0),s=(40,0,0),n=(-24,0,0),j=(16,),tl=(1.8,4.1,.65),tr=(-1.8,4.1,.65)),
 Q(68,'xo','Tears it loose',p=(-.35,0,-1.0),h=(8,0,0),s=(18,0,0),n=(-18,0,0),j=(26,),tl=(1.85,3.9,3.6),tr=(-1.85,3.9,3.6)),
 Q(84,'io','Lifts the slab',p=(-.25,0,-.7),h=(-5,0,0),s=(-8,0,0),n=(-6,0,0),j=(6,),tl=(1.85,1.0,12.2),tr=(-1.85,1.0,12.2)),Q(95,'sm',p=(-.7,0,-1.0),h=(-10,0,0),s=(-18,0,0),n=(-4,0,0),tl=(1.85,-.6,11.5),tr=(-1.85,-.6,11.5)),
 Q(100,'ci',go=(g*.55,0,0),p=(.1,0,-.8),h=(6,0,0),s=(4,0,0),n=(-16,0,0),Xa=(148,-4,0,10),Xe=(16,0),RF=(g*.55-.2,.7,.5,10,20)),Q(105,'qo','Throws',go=(g,0,0),p=(.6,0,-.9),h=(18,0,0),s=(28,0,0),n=(-26,0,0),j=(28,),Xa=(112,-2,0,10),Xe=(10,0),LF=(.8,.75,0,0,20),RF=(g+1.0,.6,0,0,20)),Q(110,'co',p=(.75,0,-1.3),h=(24,0,0),s=(42,0,0),n=(-34,0,0),Xf=(0,),Xa=(76,2,0,12),Xe=(30,0)),
 Q(130,'sm','Watches it land',s=(36,0,0),n=(-32,0,0),j=(6,),p=(.6,0,-1.1),Xa=(42,14),Xe=(28,0)),Q(176,'io',base=at(g))],post=al(sl),hands=False)
start()
# ---------- 3: two stomps whose cracks walk toward the player, then the whole body comes down
g=11.4
def mr(C,f): sink(C,f,27,.3,8); sink(C,f,58,.34,9); q=win(f,112,116,122,140); C['n'][:,2]+=3*q*np.sin((f-112)*.7)*np.exp(-np.maximum(0,f-112)/12.); strain(C,f,win(f,146,152,166,174),1.)
state('march','Grave March',1,214,[['First stomp','s',0,30],['Second stomp','a',30,32],['Crouches','s',62,26],['Belly flop','a',88,28],['Lies there, open to hits','l',116,32],['Pushes itself up','r',148,66]],[Q(0,'io',base=G),
 Q(15,'io','Lifts one leg',p=(-.1,-.75,-.3),h=(-3,0,-7),s=(8,-8,-10),n=(-10,4,8),La=(20,40),Ra=(10,30),Xe=(40,0),Xf=(36,),LF=(1.0,.3,2.5,-14,8)),Q(20,'sm',LF=(1.2,.3,2.8,-18,8)),
 Q(27,'ci','First stomp',go=(.8,0,0),p=(.3,.45,-1.1),h=(8,0,3),s=(26,6,6),n=(-18,-4,-4),j=(14,),Xa=(-6,34),Xe=(20,0),LF=(1.9,.45,0,0,14)),Q(32,'co',s=(23,5,5)),
 Q(45,'io','Lifts the other',go=(1.2,0,0),p=(.0,.85,-.35),h=(-3,0,7),s=(6,9,10),n=(-10,-4,-8),j=(4,),Ra=(22,42),La=(10,30),Xe=(42,0),RF=(1.7,.3,2.6,-14,8)),Q(50,'sm',RF=(2.0,.3,3.0,-18,8)),
 Q(58,'ci','Second stomp',go=(2.2,0,0),p=(.3,-.45,-1.2),h=(10,0,-3),s=(30,-6,-6),n=(-20,4,4),j=(20,),Xa=(-8,38),Xe=(18,0),RF=(3.1,.45,0,0,16)),Q(63,'co',s=(26,-5,-5)),
 Q(80,'io','Crouches',go=(2.6,0,0),p=(-.3,0,-1.75),h=(18,0,0),s=(38,0,0),n=(-34,0,0),j=(4,),Xa=(-46,26),Xe=(24,0)),Q(87,'sm',p=(-.35,0,-1.9),s=(42,0,0)),
 Q(94,'co','Jumps',go=(4.8,0,0),p=(.2,0,.9),h=(8,0,0),s=(-6,0,0),n=(-24,0,0),j=(24,),Xa=(130,40),Xe=(20,0),Xf=(-20,),**FREE(3,1.0,40),Xt=(-8,6),Xk=(-14,0),Xb=(-50,0)),
 Q(103,'qo','Hangs in the air',go=(8.4,0,0),p=(0,0,4.4),h=(40,0,0),s=(-14,0,0),n=(-34,0,0),La=(96,74),Ra=(96,74),Xe=(22,0),Xt=(-12,16),Xk=(-40,0),Xb=(-40,0)),
 Q(108,'qi',go=(10.2,0,0),p=(0,0,1.9),h=(72,0,0),s=(-10,0,0),n=(-100,0,0),Xt=(4,12),Xk=(-14,0),Xb=(-70,0)),Q(112,'lin','Belly flop',go=(g,0,0),p=(0,0,-3.1),h=(89,0,0),s=(-2,0,0),n=(-102,0,0),j=(10,),**ARMS,Xt=(9,12),Xk=(-4,0),Xb=(-72,0)),Q(117,'co',p=(0,0,-2.85),h=(87,0,0),s=(-8,0,0),Xk=(-26,0),n=(-92,0,0)),Q(123,'ci',p=(0,0,-3.13),h=(89,0,0),s=(-2,0,0),Xk=(-4,0),n=(-102,6,3)),Q(146,'sm','Lies there',n=(-99,-6,-4)),Q(154,'sm',p=(-.5,0,-2.75),h=(68,0,0),s=(8,0,0),n=(-76,0,0),tl=(3.6,4.4,.4),tr=(-3.6,4.4,.4),Xt=(22,10),Xk=(-36,0),Xb=(-72,0)),
 Q(164,'io','Pushes itself up',p=(-1.0,0,-1.78),h=(42,0,0),s=(26,0,0),n=(-30,0,0),j=(12,),tl=(2.4,3.3,.3),tr=(-2.4,3.3,.3),Xt=(30,8),Xk=(-78,0),Xb=(-52,0),**FREE(g-2.6)),
 Q(172,'sm',p=(-.7,0,-1.25),h=(32,0,0),s=(34,0,0),tl=(2.4,3.6,.4),tr=(-2.4,3.6,.4),Xt=(24,8),Xk=(-66,0),Xb=(-26,0),LF=(g-.6,.3,1.5,10,10,0,.6),RF=(g-1.6,.3,1.3,50,10,0,.4)),Q(181,'io','Finds its feet',p=(-.2,0,-1.6),h=(18,0,0),s=(40,0,0),n=(-26,0,0),j=(4,),LF=(g+.4,.4,.05,0,14,0,1),RF=(g-.7,.35,.2,34,20,0,.7),**IK0,tl=(2.4,3.6,.7),tr=(-2.4,3.6,.7)),Q(190,'io',p=(.0,0,-1.1),h=(12,0,0),s=(30,0,0),RF=(g-.45,.3,0,0,20,0,1),LF=(g+.5,.25,0,0,14),Xa=(12,18),Xe=(26,0)),Q(214,'io',base=at(g))],post=al(mr))
start()
# ---------- 4: two iron fists close on the player
g=2.6
def pulse(f): return sum(win(f,t,t+4,t+7,t+13) for t in(70,85,100))
def cr(C,f):
    q=pulse(f); strain(C,f,q,1.3); C['s'][:,0]+=6*q; C['p'][:,2]-=.12*q; C['j'][:,0]+=9*q; C['n'][:,0]+=5*q; [C[x].__setitem__((slice(None),1),C[x][:,1]-1.6*q) for x in('La','Ra')]; sink(C,f,46,.18,8); sink(C,f,132,.26,10)
GO=[Q(0,'io',base=G),Q(20,'io','Opens its arms',p=(-.45,0,-.6),h=(-4,0,0),s=(-6,0,0),n=(-6,0,0),j=(12,),Xa=(48,74),Xe=(34,0),Xf=(-20,),LF=(.6,.4,0,0,16),RF=(-.45,.45,0,0,20)),Q(34,'sm',p=(-.6,0,-.8),h=(-6,0,0),s=(-10,0,0),j=(18,),Xa=(44,82),Xe=(40,0))]
STP=dict(go=(g,0,0),p=(.5,0,-1.15),h=(12,0,0),s=(28,0,0),n=(-28,0,0),RF=(g+.9,.5,0,0,18),LF=(.6,.4,0,8,16))
HIT=GO+[Q(45,'ci','Fists close',**STP,tl=(2.15,5.2,3.3),tr=(-2.15,5.2,3.3)),Q(50,'co',s=(30,0,0),tl=(2.1,5.1,3.3),tr=(-2.1,5.1,3.3)),
 Q(66,'io','Lifts the player',go=(g+.3,0,0),p=(-.1,0,-.75),h=(0,0,0),s=(4,0,0),n=(-2,0,0),j=(6,),LF=(g+.2,.5,0,0,16),tl=(2.05,4.7,7.2),tr=(-2.05,4.7,7.2)),Q(108,'sm','Crushes',s=(6,0,0),n=(0,0,0),tl=(2.05,4.6,7.2),tr=(-2.05,4.6,7.2)),
 Q(120,'io','Swings the player up',p=(-.4,0,-.6),h=(-6,0,0),s=(-14,0,0),n=(-14,0,0),j=(24,),Xa=(142,-3,0,14),Xe=(22,0)),Q(124,'sm',p=(-.5,0,-.7),Xa=(146,-3,0,14),Xe=(24,0)),
 Q(128,'qi',go=(g+.45,0,0),p=(.1,0,-1.0),h=(8,0,0),s=(14,0,0),n=(-24,0,0),Xa=(112,0,0,14),Xe=(14,0)),Q(133,'qo','Into the ground',go=(g+.6,0,0),p=(.5,0,-1.7),h=(24,0,0),s=(46,0,0),n=(-30,0,0),j=(10,),Xa=(58,0,0,14),Xe=(26,0)),Q(138,'co',s=(43,0,0),Xa=(57,0,0,14),Xe=(28,0)),Q(154,'sm','Leans on its fists',s=(41,0,0),n=(-22,0,0),Xa=(56,0,0,14),Xe=(28,0)),Q(192,'io',base=at(g+.6))]
start(); GO2=[Q(0,'io',base=G)]+GO[1:]; [P.update(q) for q in GO]
MISS=GO2+[Q(45,'ci','Fists meet',**STP,tl=(.78,5.6,4.2),tr=(-.78,5.6,4.2)),Q(50,'co','They bounce apart',p=(.2,0,-1.1),s=(16,0,0),n=(-20,0,0),j=(16,),tl=(2.7,4.6,4.8),tr=(-2.7,4.6,4.8)),Q(64,'io','Looks at its fists',p=(.2,0,-.9),h=(6,0,0),s=(22,0,0),n=(10,0,0),j=(4,),tl=(1.7,4.4,4.6),tr=(-1.7,4.4,4.6),LF=(g+.5,.35,0,0,16)),Q(82,'sm',n=(12,12,8)),Q(118,'io',base=at(g))]
B.state('crush','Iron Embrace',1,192,[['Opens its arms','s',0,38],['Fists close','a',38,12],['Lifts and crushes','a',50,70],['Into the ground','a',120,14],['Leans on its fists, open to hits','l',134,22],['Recover','r',156,36]],HIT,miss=(118,MISS,[['Opens its arms','s',0,38],['Fists close','a',38,12],['Looks at its empty fists, open to hits','l',50,36],['Recover','r',86,32]]),post=al(cr))
start()
# ---------- 5: a Cero it cannot hold in: flat beams leave through the slits of the mask
g=-1.8
def ce(C,f): strain(C,f,win(f,26,66,72,76),2.2); strain(C,f,win(f,78,82,130,138),.9); hum(C,f,142,.7,8); q=win(f,150,158,184,204); C['s'][:,0]+=q*4*np.sin((f-150)*.17); C['j'][:,0]+=q*5*np.maximum(0,np.sin((f-150)*.17-1))
state('cero','Furnace Cero',1,212,[['Holds the mask shut','s',0,74],['Beams burst out of the slits','a',74,64],['Jaw snaps shut','r',138,14],['Steams, open to hits','l',152,34],['Recover','r',186,26]],[Q(0,'io',base=G),
 Q(18,'io','Heat rises',p=(.0,0,-.7),h=(4,0,0),s=(20,0,0),n=(4,0,0),j=(6,),Xf=(-6,),tl=HD((2.4,.9,-.3)),tr=HD((-2.4,.9,-.3)),LF=(.9,.55,0,0,18),RF=(-.9,.6,0,0,22)),
 Q(30,'io','Holds the mask shut',p=(-.05,0,-1.0),h=(8,0,0),s=(30,0,0),n=(18,0,0),j=(0,),Xf=(10,),tl=HD((1.75,.45,-.4)),tr=HD((-1.75,.45,-.4))),Q(46,'sm',p=(.05,.1,-1.05),s=(24,6,4),n=(8,9,6),tl=HD((1.75,.45,-.4)),tr=HD((-1.75,.45,-.4))),Q(60,'sm',p=(.0,-.1,-1.2),s=(34,-6,-4),n=(20,-9,-6),tl=HD((1.75,.45,-.4)),tr=HD((-1.75,.45,-.4))),Q(71,'ci',p=(.1,0,-1.4),h=(10,0,0),s=(42,0,0),n=(24,0,0),tl=HD((1.75,.45,-.4)),tr=HD((-1.75,.45,-.4))),
 Q(77,'xo','Beams burst out',p=(-.3,0,-1.15),h=(2,0,0),s=(8,0,0),n=(34,0,0),j=(28,),Xa=(-34,58),Xe=(44,0),Xf=(-20,)),Q(100,'sm',go=(g*.45,0,0),p=(-.2,0,-1.2),h=(4,0,0),s=(8,0,0),n=(8,0,0),slide=1,LF=(.9+g*.45,.55,0,0,18),RF=(-.9+g*.45,.6,0,0,22)),Q(132,'sm',go=(g,0,0),p=(-.1,0,-1.2),h=(4,0,0),s=(6,0,0),n=(-6,0,0),slide=1,LF=(.9+g,.55,0,0,18),RF=(-.9+g,.6,0,0,22)),
 Q(142,'ci','Jaw snaps shut',p=(.1,0,-1.3),h=(8,0,0),s=(30,0,0),n=(6,0,0),j=(0,),Xa=(10,26),Xe=(20,0)),Q(158,'io','Steams',p=(.15,0,-1.2),h=(10,0,0),s=(38,0,0),n=(6,0,0),j=(10,),tl=(2.3,2.6,3.2),tr=(-2.3,2.4,3.2)),Q(184,'sm',s=(35,0,0),n=(2,3,2),j=(14,)),Q(212,'io',base=at(g))],post=al(ce))
TITLE='Ironmask Brute'
INTRO='A slow, enormously heavy hollow with a furnace behind its mask. The body always moves first and the fists follow. Its feet sink into the sand, hits hardly move it, and heat and steam leave through its teeth.'
STEP=[('each footfall','6 (walk) or 9 (run) dust puffs and small stones at the foot')]
NOTES=dict(
 idle=dict(do='Breathes like a bellows, tightens one fist, rolls its neck. The enraged idle sits lower and breathes twice as fast.',vfx=[(58,'steam and embers from the teeth'),(176,'steam and embers from the teeth')],sfx=[('58 and 176', 'Deep slow breath'),(104, 'Knuckles creak')]),
 walk=dict(do='Heavy walk, the body sinks after every step.',vfx=STEP,sfx=[('0 and 42', 'Thud on each footfall')]),
 run=dict(do='Short, unstoppable jog with the shoulders forward.',vfx=STEP,sfx=[('0 and 20', 'Hard thud on each footfall'),('5 and 25', 'Grunt on each breath')]),
 flinch=dict(do='Hardly moves. The mask hums and it snorts steam.',vfx=[(1,'sparks and one small ring at the mask'),(17,'steam from the teeth')],sfx=[(1, 'Short iron clang'),(17, 'Snort')]),
 stagger=dict(do='One heavy step back, then one knee and one fist in the sand. Open to hits from frame 26 to 98.',vfx=[(1,'two rings at the mask'),(26,'dust at the knee'),('38 and 74','breath into the sand'),(108,'steam from the back')],sfx=[(1, 'Iron clang'),(26, 'Knee thud'),(106, 'Strained growl while it gets up')]),
 death=dict(do='Tries to hold the cracked mask together, falls on its knees, tries to rise, then falls on the mask. The mask rings one last time, weaker each time.',vfx=[('6 to 100','light leaks out of the cracks'),(47,'dust under both knees'),(105,'three fading bell rings on the ground'),(114,'body drops flat, dust'),('118 to 186','ash and spirit particles')],sfx=[(1, 'Iron cracks'),(46, 'Two knee thuds'),(105, 'Last bell toll with a long tail'),(118, 'Wind')]),
 roar=dict(do='Drives both fists into the sand and takes two breaths into the hollow in its belly until it glows, then the furnace opens. Becomes enraged at frame 93.',vfx=[(27,'dust, stones and a crack at the fists'),('30 to 80','embers and air are pulled into the hollow and the mouth'),(93,'roar rings, flash, crack, dust'),('93 to 128','steam jets from back and shoulders')],sfx=[(27, 'Double ground hit'),('30 and 58', 'Two huge breaths in'),(93, 'Furnace roar'),('93 to 128', 'Steam hiss')]),
 toll=dict(do='Strikes its own mask with the left fist, then with the right fist. The third toll is a headbutt, and a shock ring runs out over the ground. Jump over the ring.',dmg='Headbutt: heavy, knocks away. Ring: medium.',vfx=[(24,'first toll: sparks, small rings'),(50,'second toll: sparks, larger rings'),(96,'headbutt: flash, crack, standing rings'),('96 to 122','ground ring grows from 2 to 15 studs')],sfx=[(24, 'Bell toll, low'),(50, 'Bell toll, louder'),(96, 'Bell toll with a deep boom and a long ring')]),
 slab=dict(do='Digs its hands in, tears a slab out of the ground, lifts it overhead and throws it with the whole body.',dmg='Slab: heavy. Burst where it lands: medium.',vfx=[('33 to 62','sand breaks open around the hands'),(65,'slab comes loose, a hole stays'),('68 to 101','crumbs fall from the slab'),(101,'lets go'),(121,'slab breaks into 9 pieces')],sfx=[(33, 'Sand dug up'),(65, 'Rock tears'),(84, 'Strained growl'),(121, 'Rock impact')]),
 march=dict(do='Two stomps send a row of broken ground toward the player, the second one reaches farther and holds the player. Then it jumps and lands on its belly.',dmg='Rows: light, the second holds the player until the landing. Belly flop: very heavy.',vfx=[('27 to 38','first row, 4 steps'),('58 to 73','second row, 7 steps'),(91,'jump dust'),(112,'landing: crack, ring, stones')],sfx=[(27, 'Stomp'),(28, 'Row of cracks'),(58, 'Louder stomp'),(60, 'Longer row of cracks'),(91, 'Air'),(112, 'Huge body slam')]),
 crush=dict(do='Opens its arms and closes both iron fists on the player, lifts, crushes three times, then slams the player into the ground. If it misses, the fists hit each other and bounce apart.',dmg='Three crushes: light each. Slam: very heavy.',vfx=[(46,'fists close, on a miss: sparks and rings'),('73, 88 and 103','crush: sparks at the fists, steam, one ring'),(133,'slam: crack, dust ring, stones')],sfx=[(46, 'Heavy clap, on a miss: iron clang'),('73, 88 and 103', 'Three iron groans with steam'),(133, 'Ground slam')]),
 cero=dict(do='Holds its mask shut while light leaks out, then three flat beams burst through the eye holes and the teeth and burn three tracks away from it. Stand between two tracks. The jaw snaps shut and it steams.',dmg='Beams: heavy, one hit.',vfx=[('26 to 76','thin leaks of light through the slits'),(76,'beams burst out, one negative frame'),('77 to 130','beam ends move from 6 to 39 studs'),('77 to 210','three tracks glow, then cool'),('144 to 200','steam from the mask')],sfx=[(26, 'Rising hum'),(60, 'Metal under strain'),(76, 'Three layered Cero beams'),(142, 'Jaw clang'),('144 to 200', 'Long steam hiss')]))
if __name__=='__main__': k.check(); k.save(H+'/../preview/motion.json',dict(states=S))
