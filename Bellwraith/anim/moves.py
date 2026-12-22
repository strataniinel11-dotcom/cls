"""Every Bellwraith movement as key poses. Run: hxpy Bellwraith/anim/moves.py"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../HollowKit'); from motion import *; from common import *
NPZ=H+'/../../HollowKit/.work/Bellwraith.npz'; r=Rig(NPZ); GR=dict(IF=('InnerFront',10),F=('Front',9),S=('Side',7),R=('Rear',9),IR=('InnerRear',9)); SD=dict(L='Left',R='Right'); G=list(GR)
ch=dict(go=('pos','Root'),p=('pos','Body'),b=('body',[('Body',1)]),bell=('body',[('Bell',1)]),sk=('body',[('Skull',1)]),fl=(None,[])); springs=[]
for i in range(8): h=r.head[r.i['BellFlap%d'%(i+1)]]; ch['f%d'%i]=(('hang',np.degrees(np.arctan2(h[1],h[0]))),[('BellFlap%d'%(i+1),1)])
for s in SD:
    for g,(nm,n) in GR.items():
        B=[SD[s]+nm+str(j+1) for j in range(n)]; h=r.head[r.i[B[0]]]; az=np.degrees(np.arctan2(h[1],h[0]))
        ch[s+g+'b']=('limb',[(B[0],.4),(B[1],.35,1),(B[2],.25,2)]); ch[s+g+'m']=('limb',[(b,1/(n-3),1+j*.45) for j,b in enumerate(B[3:])]); ch[s+g+'w']=(('hang',az),[(b,.55+.09*j,2.6*j) for j,b in enumerate(B)])
        springs.append(dict(bones=B,f=4.2,z=.42,drag=1.5,amt=.9))
springs.append(dict(bones=['Bell'],f=3.2,z=.35,drag=.5,amt=.7))
own=r.owner(); tips=dict(eyeL=('Skull',(.98,-3.05,8.2)),eyeR=('Skull',(-.98,-3.05,8.2)),mouth=('Skull',(0,-3.3,6.2)),mask=('Skull',(0,-2.9,7.8)),hole=('Body',(0,-1.9,10.35)),core=('Body',(0,0,9.6)),top=('Bell',(0,0,16.1)),bellF=('Bell',(0,-4.4,12.3)),bellL=('Bell',(4.4,0,12.3)),bellR=('Bell',(-4.4,0,12.3)),bellB=('Bell',(0,4.4,12.3)))
for s in SD:
    for g,(nm,n) in GR.items(): k=r.i[SD[s]+nm+str(n)]; q=r.P[own==k]; e=q[np.linalg.norm(q-r.head[k],axis=1).argmax()]; tips['t'+s+g]=(r.names[k],tuple(e)); tips['u'+s+g]=(SD[s]+nm+str(n-3),tuple(r.head[k-3]))
k=Kit(NPZ,ch,{},springs=springs,lag=dict(bell=3,sk=1),tips=tips,body='Body',floor=dict(gap=.12))
Z=(0,0,0)
def T(b=(0,0),m=(0,0),**o):
    d={}
    for s in SD:
        for g in G:
            for q,v in(('b',b),('m',m)): d[s+g+q]=o.get(s+g+q,o.get('X'+g+q,v))
    return d
S=[]
def state(id,name,atk,N,ph,keys,miss=None,**kw):
    k.bake(id,keys,N,**kw); x=dict(id=id,name=name,atk=atk,ph=ph,miss=None,keys=[(q.f,q.n) for q in keys if q.n])
    if miss: k.bake(id+'_miss',miss[1],miss[0],**kw); x['miss']=miss[2]
    S.append(x)
def flaps(C,f,w=0,a=3.,ph=.5):
    for i in range(8): C['f%d'%i][:,0]+=C['fl'][:,0]+a*np.sin(w-ph*np.cos(i*np.pi/4)); C['f%d'%i][:,1]+=.4*a*np.sin(w+i)
def waves(C,f,N,A=5.,c=2,side=4.):
    for i,s in enumerate(SD):
        for j,g in enumerate(G): w=2*np.pi*f/N; q=j*1.3+i*.6; C[s+g+'w'][:,0]+=A*np.sin(c*w-q); C[s+g+'w'][:,1]+=side*np.sin(max(1,c-1)*w+q*1.7)
def hover(N,A=5.,c=2,bob=.35,fa=3.,side=4.):
    def g(C,f): w=2*np.pi*f/N*c; C['p'][:,2]+=bob*np.sin(w); flaps(C,f,w-.9,fa); waves(C,f,N,A,c,side); C['bell'][:,0]+=1.4*np.sin(w-.6); C['sk'][:,0]+=1.6*np.sin(w-1.2); C['b'][:,2]+=1.2*np.sin(w/2+.4)
    return g
def soft(A=2.4,bob=.2):                                                      # keeps an attack alive between its keys, starts and ends on Idle frame 0
    def g(C,f): w=2*np.pi*f/120; N=len(f)-1; hover(120,5.,1,.35,3.,4.)(C,f); 
    return g
def pre(extra=None):
    def g(C,f):
        hover(120,5.,1,.35,3.,4.)(C,f)
        if extra: extra(C,f)
    return g
H0=dict(p=(0,0,.7),b=Z,bell=Z,sk=Z,fl=Z,go=Z,**T())
state('idle','Idle',0,240,[['Loop','l',0,240]],[K(0,'sm','Floats, bell breathing',base=H0),K(60,'sm','Looks to its left',b=(1,6,2),sk=(2,8)),K(130,'sm','Sinks and leans in',b=(4,-5,-2),sk=(5,-9,-4),p=(.2,0,.45)),K(190,'sm',b=(-1,-2,1),sk=(-2,-3,3),p=(0,0,.8))],loop=True,post=hover(240))
def rg(C,f): hover(96,8.,2,.28,6.,7.)(C,f); [osc(C,'sk',i,1.2*np.sin(2*np.pi*f*q/96)) for i,q in((1,11),(2,7))]
k.bake('rage',[K(0,'sm',base=H0,p=(.4,0,1.3),b=(9,0),bell=(-6,0),sk=(4,0),fl=(14,),**T((12,14),(14,10),XIFb=(26,16),XIFm=(40,-6),XFb=(20,26),XFm=(38,0),XSb=(8,30),XSm=(20,24),XIRb=(-8,8),XRb=(-4,20))),K(48,'sm',b=(11,4),sk=(6,-5,4))],96,loop=True,post=rg)
def dr(C,f): hover(96,6.,1,.45,8.,3.)(C,f); C['b'][:,0]+=3*np.sin(2*np.pi*f/96+1)
state('walk','Drift',0,96,[['Loop','l',0,96]],[K(0,'sm','Bell opens and glides',base=H0,p=(0,0,.9),b=(9,0),bell=(5,0),sk=(-6,0),fl=(8,),**T((-9,0),(-10,0))),K(40,'sm','Bell squeezes, body lifts',fl=(-9,),b=(12,0),**T((-13,-2),(-16,-3)))],loop=True,post=dr,speed=5.5)
def rn(C,f): hover(40,7.,1,.8,5.,3.)(C,f)
state('run','Chase',0,40,[['Loop','l',0,40]],[K(0,'sm','Bell wide open',base=H0,p=(0,0,1.6),b=(34,0),bell=(12,0),sk=(-25,0),fl=(17,),**T((-14,8),(-12,6),XIFb=(-4,6),XFb=(-8,10))),K(13,'sm','Snaps shut and shoots ahead',fl=(-16,),b=(42,0),sk=(-31,0),**T((-24,-4),(-26,-5),XIFb=(-16,-2),XFb=(-20,-3)))],loop=True,post=rn,speed=17)
E1=dict(base=H0)
state('flinch','Flinch',0,40,[['Knocked back','s',0,7],['Recover','r',7,33]],[K(0,base=H0),K(5,'co','Mask snaps aside',p=(-1.0,.3,1.2),b=(-14,10,8),bell=(-9,0,8),sk=(-16,16,10),fl=(-14,),**T((22,6),(26,-4))),K(12,'io',p=(-.8,.2,.8),b=(-6,5,3),bell=(6,0,-4),sk=(-5,8,4),fl=(9,),**T((8,8),(4,4))),K(24,'sm','Steadies itself',p=(-.2,0,.6),b=(3,-2,-1),sk=(6,-4,-2),fl=(-4,),**T((-4,0),(-4,0))),K(40,'io',base=H0)],post=pre())
state('stagger','Stagger',0,140,[['Blown back','s',0,26],['Sags, open to hits','l',26,70],['Lifts off','r',96,44]],[K(0,base=H0),
 K(5,'co','Bell folds back',go=(-1.2,0,0),p=(-.6,0,1.8),b=(-26,-8,6),bell=(-16,0,8),sk=(-22,-14,-8),fl=(-20,),**T((30,8),(40,0))),K(15,'qo',go=(-4,0,0),p=(-.4,0,.8),b=(-10,10,-10),bell=(10,0,-8),sk=(6,10,6),fl=(16,),**T((6,16),(-10,10))),
 K(26,'ci','Drops onto its tentacles',go=(-4.6,0,0),p=(0,0,-2.6),b=(14,4,-6),bell=(16,0,-6),sk=(22,4,-8),fl=(-22,),**T((10,30),(26,46),XIRb=(-24,14),XIRm=(-60,20),XRb=(-16,30),XRm=(-34,50),XIFb=(26,14),XIFm=(56,16))),K(32,'co',p=(0,0,-2.0),bell=(6,0,-4),fl=(-8,)),K(40,'io',p=(0,0,-2.5),bell=(14,0,-7),fl=(-20,)),
 K(62,'sm','Bell heaves for breath',p=(0,.1,-2.1),b=(10,-3,-3),bell=(8,0,-3),sk=(16,-8,-5),fl=(-6,)),K(84,'sm',p=(0,0,-2.5),b=(14,2,-5),bell=(14,0,-6),sk=(22,5,5),fl=(-20,)),K(100,'sm',fl=(14,),p=(0,0,-2.2),b=(4,0),bell=(0,0),sk=(8,0)),
 K(112,'xo','Bell snaps shut and lifts it',p=(0,0,1.4),b=(-4,0),bell=(-4,0),sk=(-4,0),fl=(-16,),**T((-4,0),(-8,-6))),K(140,'io','Floating again',base={**H0,'go':(-4.6,0,0)})],post=pre())
def dd(C,f): pre()(C,f); q=win(f,8,14,60,110); C['sk'][:,1]+=q*3*shake(f,1); C['sk'][:,2]+=q*3*shake(f,4); C['bell'][:,2]+=q*2*shake(f,7,.7)
state('death','Death',0,190,[['Last blow','s',0,18],['Collapse','a',18,42],['Breaks into spirit dust','r',60,130]],[K(0,base=H0),
 K(6,'co','Mask is split',go=(-1,0,0),p=(-.5,0,1.9),b=(-22,8,-6),bell=(-14,0,-8),sk=(-26,18,12),fl=(-22,),**T((34,10),(44,0))),K(22,'io','Every tentacle goes rigid',go=(-2,0,0),p=(-.3,0,2.8),b=(-16,-6,5),bell=(-8,0,6),sk=(-30,-10,-10),fl=(26,),**T((20,44),(24,30),XIFb=(48,16),XFb=(34,40),XSb=(0,56),XIRb=(-40,14),XRb=(-24,44))),K(36,'sm',p=(-.3,0,2.5),b=(-12,4,-3),sk=(-24,8,8)),
 K(58,'ci','Falls out of the air',p=(0,0,-3.3),b=(16,6,10),bell=(20,0,14),sk=(20,6,14),fl=(-30,),**T((10,36),(28,58),XIRb=(-30,20),XIRm=(-70,24),XRb=(-20,36),XRm=(-40,60),XIFb=(32,18),XIFm=(66,24))),K(64,'co',p=(0,0,-2.7),bell=(8,0,8),fl=(-10,)),K(73,'io',p=(0,0,-3.3),bell=(20,0,16),fl=(-30,)),
 K(120,'sm','Bell sags flat',p=(0,.1,-3.6),b=(20,7,13),bell=(26,0,20),sk=(26,8,18),fl=(-38,)),K(190,'io','Gone',p=(0,.1,-3.7),b=(21,7,14),bell=(28,0,21),fl=(-40,))],post=dd)
# ---------------- attacks
def tl(C,f): pre()(C,f); q=win(f,30,34,72,84); C['bell'][:,2]+=q*C['bell'][:,2]*0
toll=[K(0,base=H0),K(22,'io','Curls in, bell tucked',p=(-.3,0,1.6),b=(12,0),bell=(10,0,0),sk=(26,0),fl=(-24,),**T((10,-10),(46,-14))),K(30,'sm',p=(-.3,0,1.4),b=(14,0),fl=(-28,)),
 K(35,'xo','First toll',p=(0,0,3.2),b=(-12,0),bell=(-4,0,20),sk=(-22,0),fl=(30,),**T((14,46),(6,26),XIFb=(36,26),XIFm=(16,10),XIRb=(-26,20)))]
for i,(t,sg) in enumerate(((47,-1),(59,1))): toll+= [K(t-6,'io',p=(0,0,2.9),fl=(-14,),bell=(0,0,0),b=(-6,0)),K(t,'xo',['Second toll','Third toll'][i],p=(0,0,3.2),fl=(30,),bell=(-4,0,sg*20),b=(-12,0),sk=(-22,0,-sg*8))]
toll+=[K(76,'sm','Lets the sound die out',p=(0,0,2.4),b=(0,0),bell=(0,0,0),sk=(-4,0),fl=(8,)),K(110,'io','Enraged',base=H0,p=(.4,0,1.3),b=(9,0),bell=(-6,0),sk=(4,0),fl=(14,),**T((12,14),(14,10),XIFb=(26,16),XIFm=(40,-6),XFb=(20,26),XFm=(38,0),XSb=(8,30),XSm=(20,24),XIRb=(-8,8),XRb=(-4,20)))]
state('toll','Death Toll',1,110,[['Curls in','s',0,30],['Three tolls','a',30,32],['Settles, enraged','r',62,48]],toll,post=pre())
CL=dict(LFb=(8,64,0,-30),LFm=(-50,40),LIFb=(10,46,0,-20),LIFm=(-40,40)); CR={'R'+q[1:]:v for q,v in CL.items()}
def HIT(s,a): return {s+'Fb':(50,10,0,a),s+'Fm':(6,-14),s+'IFb':(46,2,0,a),s+'IFm':(10,-18)}
def END(s): return {s+'Fb':(44,-4,0,62),s+'Fm':(14,-62),s+'IFb':(40,-6,0,50),s+'IFm':(16,-60)}
state('lash','Tentacle Lash',1,134,[['Coils left','s',0,23],['Lash','a',23,8],['Swap','s',31,14],['Lash','a',45,8],['Draws all four back','s',53,20],['Spear','a',73,8],['Recover','r',81,53]],[K(0,base=H0),
 K(18,'io','Left tentacles coil back',go=(0,0,0),p=(-.7,0,.9),b=(-8,-26,8),bell=(-4,0,6),sk=(4,18),fl=(10,),**T((-6,8),(-6,0),RFb=(18,14),RIFb=(16,10),**CL)),K(23,'sm',p=(-.9,0,1.0),b=(-10,-34,10)),
 K(28,'ci','Left lash cuts across',go=(3.4,0,0),p=(1,0,-1.2),b=(15,18,-8),bell=(12,0,-8),sk=(-10,-12),fl=(-14,),**HIT('L',8)),K(33,'co',b=(16,38,-9),**END('L')),
 K(43,'io','Right tentacles coil back',go=(3.8,0,0),p=(-.7,0,.6),b=(-8,30,-9),bell=(-4,0,-6),sk=(4,-18),fl=(10,),**{'LFb':(14,16),'LFm':(10,0),'LIFb':(14,8),'LIFm':(10,0)},**CR),K(45,'sm',b=(-9,34,-10)),
 K(50,'ci','Right lash cuts back',go=(7.0,0,0),p=(1,0,-1.2),b=(15,-18,8),bell=(12,0,8),sk=(-10,12),fl=(-14,),**HIT('R',8)),K(55,'co',b=(16,-38,9),**END('R')),
 K(69,'io','Draws all four back',go=(7.2,0,0),p=(-1.6,0,1.5),b=(-18,0,0),bell=(-10,0,0),sk=(10,0),fl=(-24,),**{'XFb':(-40,34),'XFm':(84,10),'XIFb':(-22,22),'XIFm':(92,0)}),K(73,'sm',p=(-1.9,0,1.6),b=(-21,0),**{'XFb':(-44,36)}),
 K(77,'ci','Spears forward',go=(11,0,0),p=(1.6,0,-1.6),b=(24,0),bell=(16,0),sk=(-16,0),fl=(24,),**T((-24,8),(-14,0),XFb=(40,-8,0,16),XFm=(-6,-6),XIFb=(36,-2,0,8),XIFm=(-4,-4))),K(86,'sm',**{'XFb':(37,-8,0,16),'XIFb':(33,-2,0,8)}),K(106,'sm','Drags them back',p=(.2,0,.7),b=(4,0),bell=(0,0),sk=(4,0),fl=(4,),**T((6,4),(14,0))),K(134,'io','Floating again',base={**H0,'go':(11,0,0)})],post=pre(),spring=.35)
hd=dict(XIFb=(30,-2),XIFm=(100,-26),XFb=(34,4),XFm=(86,-36))
grab=[K(0,base=H0),K(20,'io','Opens its arms',p=(-.8,0,1.4),b=(-10,0),bell=(-6,0),sk=(8,0),fl=(-10,),**T((0,10),(6,0),XIFb=(10,52),XIFm=(20,30),XFb=(4,66),XFm=(16,36),XSb=(0,40))),K(29,'sm',p=(-1.1,0,1.5),b=(-13,0),**{'XIFb':(6,58),'XFb':(0,72)}),
 K(35,'ci','Snatches',go=(4,0,0),p=(.8,0,.7),b=(18,0),bell=(12,0),sk=(-14,0),fl=(20,),**{'XIFb':(52,8),'XIFm':(6,-30),'XFb':(54,18),'XFm':(8,-60)}),K(40,'co','Wraps its prey',**{'XIFb':(48,2),'XIFm':(20,-60),'XFb':(50,8),'XFm':(16,-90)})]
hit=grab+[K(56,'io','Lifts it to the mask',go=(4.4,0,0),p=(-.4,0,1.6),b=(-6,0),bell=(-4,0),sk=(4,0),fl=(-8,),**hd),K(72,'sm','Drinks its spirit',p=(-.3,0,1.8),b=(-3,0),sk=(10,0),fl=(10,)),K(88,'sm',p=(-.5,0,1.6),b=(-7,3),sk=(2,6,5),fl=(-10,)),K(104,'sm',p=(-.3,0,1.9),b=(-3,-2),sk=(11,-4,-4),fl=(12,)),
 K(114,'io','Swings back',p=(-1.2,0,1.8),b=(-14,-14),sk=(4,8),fl=(-14,),**{'XIFb':(10,2),'XIFm':(110,-26),'XFb':(10,8),'XFm':(96,-36)}),K(120,'ci','Throws it away',p=(.8,0,.9),b=(14,16),bell=(10,0),sk=(-10,-8),fl=(18,),**{'XIFb':(70,8),'XIFm':(10,-6),'XFb':(68,14),'XFm':(6,0)}),K(134,'sm',p=(.3,0,.8),b=(6,6),sk=(0,0),**T((16,6),(10,0))),K(164,'io','Floating again',base={**H0,'go':(4.4,0,0)})]
mis=grab+[K(46,'co','Grabs only air',b=(22,0),sk=(4,0),**{'XIFb':(40,-14),'XIFm':(30,-80),'XFb':(40,-6),'XFm':(20,-100)}),K(60,'sm','Tangled, open to hits',go=(4.4,0,0),p=(.4,0,.2),b=(16,-4,3),bell=(10,0,4),sk=(18,-8,-6),fl=(-12,)),K(78,'sm',b=(15,5,-3),bell=(8,0,-4),sk=(16,9,6),fl=(-4,)),K(110,'io','Floating again',base={**H0,'go':(4.4,0,0)})]
state('grab','Soul Snatch',1,164,[['Opens its arms','s',0,30],['Snatch','a',30,10],['Lifts prey','s',40,16],['Drains','a',56,54],['Throw','a',110,12],['Recover','r',122,42]],hit,miss=(110,mis,[['Opens its arms','s',0,30],['Snatch','a',30,10],['Tangled, open to hits','l',40,40],['Recover','r',80,30]]),post=pre(),spring=.5)
state('drop','Bell Drop',1,150,[['Sinks and squeezes','s',0,24],['Shoots up','s',24,34],['Falls','a',58,10],['Pinned, open to hits','l',68,40],['Recover','r',108,42]],[K(0,base=H0),K(18,'io','Bell gulps air',p=(0,0,-.4),b=(4,0),bell=(4,0),sk=(8,0),fl=(28,),**T((4,22),(10,20))),K(24,'sm',p=(0,0,-.6),fl=(32,)),
 K(32,'ci','Jets upward',go=(5,0,4),p=(0,0,1.5),b=(6,0),sk=(-6,0),fl=(-26,),**T((-6,-6),(-8,-8))),K(48,'qo','Hangs over its target',go=(12,0,11),p=(0,0,1),b=(4,0),sk=(28,0),bell=(0,0),fl=(20,),**T((0,8),(0,6))),K(58,'sm',go=(12.5,0,11.4),b=(8,0),sk=(34,0),fl=(34,),**T((10,30),(30,40),XIRb=(-16,24),XRb=(-10,34))),
 K(66,'ci','Slams down, tentacles spread',go=(12.5,0,0),p=(0,0,-3.6),b=(4,0),bell=(6,0),sk=(10,0),fl=(-34,),**T((14,52),(20,62),XIRb=(-44,28),XIRm=(-46,30),XRb=(-26,56),XRm=(-24,56),XIFb=(48,26),XIFm=(48,30),XSb=(0,60))),K(71,'co',p=(0,0,-2.7),bell=(-4,0),fl=(-8,)),K(79,'io',p=(0,0,-3.4),bell=(4,0),fl=(-26,)),
 K(94,'sm','Pushes off the sand',p=(0,0,-3.0),fl=(8,),bell=(0,0)),K(106,'sm',p=(0,0,-3.2),fl=(24,)),K(116,'xo',p=(0,0,1.4),b=(-2,0),sk=(0,0),fl=(-18,),**T((-2,4),(-4,0))),K(150,'io','Floating again',base={**H0,'go':(12.5,0,0)})],post=pre())
def sp(C,f):
    pre()(C,f); q=win(f,34,46,80,96)                                       # tips trail behind the turn
    for s,sg in(('L',1),('R',-1)):
        for g in G: C[s+g+'w'][:,1]+=q*5
state('whirl','Stinging Whirl',1,140,[['Winds up','s',0,30],['Spins','a',30,54],['Dizzy, open to hits','l',84,24],['Recover','r',108,32]],[K(0,base=H0),K(20,'io','Twists the other way',p=(0,0,1.0),b=(3,55,0),bell=(0,-18),sk=(4,-20),fl=(-14,),**T((10,6),(30,-10))),K(29,'sm',p=(0,0,.9),b=(4,70,0),bell=(0,-24),fl=(-18,)),
 K(42,'qi','Tentacles fly out',p=(0,0,-.6),b=(6,-190,4),bell=(0,20),sk=(0,0),fl=(18,),**T((0,58),(0,14),XIFb=(56,24,0,-34),XIFm=(6,8),XFb=(42,42,0,-34),XSb=(-10,64),XIRb=(-56,24),XRb=(-34,50))),K(56,'lin','Full speed',p=(0,0,-1.5),b=(5,-620,-4),fl=(24,)),K(70,'lin',b=(6,-1050,4),fl=(20,)),K(86,'qo','Slows down',b=(4,-1380,-6),bell=(0,0),fl=(4,),p=(0,0,.7),**T((0,30),(0,10))),
 K(98,'sm','Sways, dizzy',b=(8,-1452,10),bell=(8,0,8),sk=(14,8,10),fl=(-8,),**T((2,8),(4,4))),K(110,'sm',b=(5,-1434,-7),bell=(4,0,-6),sk=(8,-6,-6),fl=(2,)),K(140,'io','Floating again',base=H0,b=(0,-1440,0))],post=sp,spin='b')
state('cero','Phantom Cero',1,160,[['Charges','s',0,56],['Sweeping blast','a',56,48],['Smoking, open to hits','l',104,24],['Recover','r',128,32]],[K(0,base=H0),K(18,'io','Tentacles curl toward the hole',p=(-.4,0,1.6),b=(-4,0),bell=(-6,0),sk=(14,0),fl=(-10,),**T((10,10),(20,0),XIFb=(30,34),XIFm=(96,-20),XFb=(26,48),XFm=(100,-10),XSb=(10,40),XSm=(60,20))),K(44,'sm','Power gathers above the mask',p=(-.7,0,2.0),b=(-7,14),bell=(-9,0),sk=(20,0),fl=(-20,)),K(54,'sm',p=(-1.0,0,2.1),b=(-9,20),fl=(-28,)),
 K(59,'xo','Fires',p=(-.3,0,1.7),b=(9,17),bell=(12,0),sk=(28,0),fl=(28,),**T((-6,30),(-10,20),XIFb=(10,60),XIFm=(20,30),XFb=(0,66),XFm=(0,34))),K(100,'sine','Sweeps across',p=(-1.2,0,1.8),b=(9,-17),fl=(20,)),K(110,'io','Blast cuts out',p=(0,0,-.4),b=(12,-8),bell=(12,0),sk=(20,0),fl=(-14,),**T((8,8),(12,4))),K(128,'sm',p=(0,0,-.2),b=(9,-3),bell=(7,0),sk=(16,4),fl=(-6,)),K(160,'io','Floating again',base=H0)],post=pre())
TITLE='Bellwraith'
INTRO='A floating bell with a skull and ten jointed tentacles. It drifts like a jellyfish, tolls like a bell, and drinks the spirit of whatever it catches.'
NOTES=dict(
 idle=dict(do='Hangs in the air while the bell opens and closes. Every tentacle has its own wave, and the skull slowly looks around.',vfx=[('always','Faint cold light under the bell, a few drifting spirit specks')],sfx=[('0 and 120','Low breath through the bell, audible within 40 studs')]),
 walk=dict(do='The bell opens, squeezes and pushes the body on. Tentacles trail.',vfx=[('every 16','One spirit speck from a tentacle tip')],sfx=[(40,'Soft wet pulse')]),
 run=dict(do='Tips forward and jets ahead with each snap of the bell.',vfx=[('14 and 17','3 dust puffs on the sand below')],sfx=[(13,'Sharp pulse of air')]),
 flinch=dict(do='The skull snaps aside, the bell folds back and swings through.',vfx=[(0,'White flash on the mask, 8 bone chips')],sfx=[(0,'Bone crack')]),
 stagger=dict(do='Blown back, then it sags onto its own tentacles and heaves for breath. Players get a 70 frame window.',vfx=[(0,'White flash, 14 bone chips'),(26,'Dust ring as it touches the sand')],sfx=[(0,'Bone crack, bell rings off key'),(26,'Soft heavy flop'),(112,'Pulse of air')]),
 death=dict(do='Every tentacle goes rigid, it drops out of the air and the bell sags flat. The mask burns away first, then the body turns to black ash and teal spirit particles.',vfx=[(0,'Mask flash and 20 bone chips'),(58,'Dust wall and cracked ground'),('84 to 132','Mask dissolves'),('96 to 186','Body dissolves, ash and spirit particles rise')],sfx=[(8,'Long scream falling in pitch'),(58,'Body lands'),(84,'Dry ash wind')]),
 toll=dict(do='The enrage. It curls into a ball, bursts open and rings its own bell three times.',dmg='8 per ring, and each one pushes 1.6 studs. Jump over the ground ring to avoid it. Use once at 50% health',vfx=[('35, 47, 59','Flash on top of the bell, bent-air ring at bell height, ground ring to 26 studs, dust running with it'),(36,'Dark pressure starts to pour off the body')],sfx=[('35, 47, 59','Deep bell toll, each a tone lower, with a hollow roar underneath')]),
 lash=dict(do='Left pair cuts across, right pair cuts back, then all four draw back and spear forward.',dmg='12, 12, then 24. 4 second cooldown',vfx=[('23 to 33, 45 to 55, 72 to 78','Teal smears along the outer third of each striking tentacle'),('28, 50','Flash, sparks and dust thrown sideways'),(77,'Bent-air ring, stones, dust thrown forward')],sfx=[('24, 46','Whip crack'),('28, 50','Hit'),(77,'Heavy stab')]),
 grab=dict(do='Opens four tentacles, snatches, lifts the player to the skull, drinks for 54 frames and throws them away.',dmg='6 every 9 frames while draining (36 in total) and 12 on the throw. Heals the boss by the drained amount. 14 second cooldown. If the snatch misses, play the miss version: it tangles and stays open for 40 frames',vfx=[(37,'Flash at the catch'),('56 to 110','Braided stream of teal spirit runs from the player into the mouth'),(120,'Flash on release')],sfx=[(35,'Four wet slaps'),('56 to 110','Rising inhale'),(120,'Throw')]),
 drop=dict(do='Gulps air, shoots 11 studs up, hangs above the target and falls with its tentacles spread.',dmg='34 inside the circle, 14 from the ring. 10 second cooldown. Open to hits from 68 to 108',vfx=[(30,'Jet of dust below'),('30 to 66','Red warning circle of 7 studs that fills until landing'),(66,'Cracks 10 studs wide with a teal glow, 36 stones, dust wall, ground ring to 26 studs')],sfx=[(28,'Big gulp of air and jet'),(60,'Falling whistle'),(66,'Deep impact and one bell toll')]),
 whirl=dict(do='Winds up the other way, then makes four full turns with the tentacles flung out. It is dizzy afterwards.',dmg='9 every 13 frames inside 10.5 studs. 9 second cooldown',vfx=[('6 to 42','Red circle on the ground'),('40 to 84','Teal disc of tentacle smears, small lightning between the tips, sand swirl on the ground')],sfx=[(32,'Rising spin'),('43, 56, 69','Stings'),(86,'Spin winds down')]),
 cero=dict(do='The tentacles curl toward the hole above the skull. A violet Cero burns down into the sand and sweeps from its left to its right.',dmg='9 every 6 frames on the beam. 16 second cooldown. Open to hits from 104 to 128',vfx=[('10 to 59','Dark-edged violet orb grows in the hole and pulls in streaks. The scene darkens'),('10 to 59','Red cone of 24 studs'),(59,'One inverted frame, flash, then a beam 2.5 studs thick'),('60 to 103','Orb, dust and stones where the beam meets the sand, a burnt line stays behind'),(104,'Smoke from the hole')],sfx=[('10 to 56','Rising hum'),(59,'Cero blast'),('60 to 104','Roaring beam'),(106,'Power cuts out')]))
if __name__=='__main__':
    k.check(); k.save(H+'/../preview/motion.json',dict(states=S))
