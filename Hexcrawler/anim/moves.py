"""Every Hexcrawler movement as key poses. Run: hxpy Hexcrawler/anim/moves.py"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../HollowKit'); from motion import *
LEGS=['LF','LM','LR','RF','RM','RR']; nm=lambda n:('Left' if n[0]=='L' else 'Right')+{'F':'Front','M':'Mid','R':'Rear'}[n[1]]
def leg(n): p=nm(n); return dict(up=p+'Femur',lo=p+'Tibia',end=p+'Metatarsus',pre=(p+'Coxa',.45),insect=.38,lift=1.5,grp={'LF':0,'RM':0,'LR':0,'RF':1,'LM':1,'RR':1}[n])
ch=dict(go=('pos','Root'),p=('pos','Thorax'),b=('body',[('Thorax',1)]),nk=('body',[('Neck',.45),('Head',.55,2)]),ab=('tail',[('Abdomen1',.42),('Abdomen2',.33,2),('Abdomen3',.25,4)]))
for n in LEGS: ch['cl'+n]=('limb',[(nm(n)+'Foot',1)])
def tip(n):
    from rig import Rig; r=TR; q=r.P[r.owner()==r.i[nm(n)+'Foot']]; return tuple(q[q[:,1].argmin() if n[1]=='F' else q[:,0].argmax() if n=='LM' else q[:,0].argmin() if n=='RM' else q[:,1].argmax()])
TR=Rig(H+'/../../HollowKit/.work/Hexcrawler.npz')
tips=dict(eyeL=('Head',(.68,-4.5,5.98)),eyeR=('Head',(-.68,-4.5,5.98)),mouth=('Head',(0,-5.0,4.9)),horn=('Head',(0,-4.6,8.7)),hole=('Thorax',(0,-2.7,3.2)),holeB=('Thorax',(0,2.6,3.3)),core=('Thorax',(0,0,4.6)),back=('Abdomen1',(0,3.6,8.1)),rump=('Abdomen3',(0,6.6,6.6)),spin=('Abdomen3',(0,7.85,5.6)))
for n in LEGS: tips['f'+n]=(nm(n)+'Foot',tip(n)); tips['k'+n]=(nm(n)+'Metatarsus',tuple(TR.head[TR.i[nm(n)+'Metatarsus']]))
k=Kit(H+'/../../HollowKit/.work/Hexcrawler.npz',ch,{n:leg(n) for n in LEGS},springs=[dict(bones=['Abdomen1'],f=3.4,z=.42,drag=.6,amt=.8),dict(bones=['Abdomen2'],f=3.9,z=.4,drag=.6,amt=.8),dict(bones=['Abdomen3'],f=4.6,z=.38,drag=.6,amt=.8)],lag=dict(nk=1.5,ab=2),tips=tips,body='Thorax',floor=dict(gap=.12))
Z=(0,0,0); ALL={n:(0,0,0) for n in LEGS}
def st(fwd=0,**o):
    """all six feet moved by fwd, some overridden: st(4,LF=(1,.5))"""
    d={}
    for n in LEGS: v=list(o.get(n,o.get('X'+n[1],(0,0,0)))); v+= [0]*(3-len(v)); v[0]+=fwd; d[n]=tuple(v)
    return d
S=[]
def state(id,name,atk,N,ph,keys,**kw):
    k.bake(id,keys,N,**kw); S.append(dict(id=id,name=name,atk=atk,ph=ph,miss=None,keys=[(q.f,q.n) for q in keys if q.n]))
def breathe(C,f,N,a=1.,c=2,tail=1.):
    w=2*np.pi*f/N*c; C['p'][:,2]+=a*.10*np.sin(w); C['b'][:,0]+=a*.8*np.sin(w-.7); C['ab'][:,0]+=tail*2.4*np.sin(w-1.1); C['ab'][:,1]+=tail*2.2*np.sin(w/2); C['nk'][:,0]+=a*1.4*np.sin(w-1.6); C['nk'][:,1]+=a*2.0*np.sin(w/2+.8)
def twitch(C,f,n,f0,h=.35,L=9):
    u=np.clip((f-f0)/L,0,1); C[n][:,2]+=h*np.sin(np.pi*u)*(1+.3*np.sin(u*12)); C[n][:,0]+=.25*h*np.sin(2*np.pi*u)
# ---------------- standing and travelling
def idle(C,f): breathe(C,f,240,1,3); twitch(C,f,'LF',52,.45); twitch(C,f,'LF',63,.3,7); twitch(C,f,'RM',118,.35); twitch(C,f,'RR',170,.3); twitch(C,f,'RF',196,.5,11)
state('idle','Idle',0,240,[['Loop','l',0,240]],[K(0,'sm','Stands and breathes',p=(0,0,-.15),b=(1,0),nk=(2,0),ab=(0,0),**ALL),K(48,'sm',nk=(0,14,4),b=(1,2)),K(84,'sm','Looks to its left',nk=(1,16,5)),K(120,'sm',nk=(5,-4,-3),b=(1,-1)),K(158,'sm','Tilts its mask',nk=(2,-14,-12),b=(0,-2)),K(196,'sm',nk=(3,-6,-6))],loop=True,post=idle)
def rage(C,f): breathe(C,f,96,2.0,2,1.7); C['nk'][:,1]+=1.1*np.sin(2*np.pi*f*12/96); C['nk'][:,2]+=2.*np.sin(2*np.pi*f*5/96); [C[n].__setitem__((slice(None),2),C[n][:,2]+np.maximum(0,.20*np.sin(2*np.pi*(f/96*4+i/6)))**1) for i,n in enumerate(['LF','RF'])]
k.bake('rage',[K(0,'sm',p=(.35,0,.35),b=(6,0),nk=(-6,0),ab=(20,0),**st(0,XF=(.5,.4),XM=(0,.5),XR=(-.3,.4))),K(48,'sm',b=(8,3),nk=(-8,-6,5),ab=(24,6))],96,loop=True,post=rage)
PH=dict(LF=0,RM=.04,LR=.08,RF=.5,LM=.54,RR=.58)
def gait(N,duty,stride,lift,**o):
    return walk_gait(LEGS,N,duty,stride,lift,center=dict(LF=.35,RF=.35,LM=0,RM=0,LR=-.2,RR=-.2),heel=8,toe=16,out=o.get('out',.15),phase=PH,swing_out=.25)
def wk(a):
    def g(C,f): w=2*np.pi*f/k_N[0]; C['p'][:,2]+=a*.10*np.cos(2*w+.6); C['p'][:,1]+=a*.12*np.sin(w); C['b'][:,2]+=a*2.2*np.sin(w); C['b'][:,1]+=a*2.0*np.sin(w+.5); C['nk'][:,1]-=a*2.2*np.sin(w+.3); C['nk'][:,0]+=a*1.6*np.cos(2*w); C['ab'][:,1]-=a*5*np.sin(w-.5); C['ab'][:,0]+=a*2.2*np.cos(2*w-1)
    return g
k_N=[56]; state('walk','Walk',0,56,[['Loop','l',0,56]],[K(0,'sm','One half of the legs swing',p=(0,0,-.1),b=(2,0),nk=(3,0),ab=(-1,0),**ALL),K(28,'sm','The other half swing')],loop=True,gait=gait(56,.58,3.1,1.0),post=wk(1),speed=3.1/(.58*56/60),wind=(0,0,0))
k_N=[26]; state('run','Run',0,26,[['Loop','l',0,26]],[K(0,'sm','First three legs reach',p=(.2,0,-.35),b=(7,0),nk=(-6,0),ab=(5,0),**ALL),K(13,'sm','Other three legs reach')],loop=True,gait=gait(26,.42,4.0,1.35,out=.3),post=wk(1.7),speed=4.0/(.42*26/60))
# ---------------- hurt
state('flinch','Flinch',0,34,[['Knocked back','s',0,7],['Recover','r',7,27]],[K(0,p=Z,b=Z,nk=Z,ab=Z,**ALL),K(4,'co','Mask snaps aside',p=(-.55,.2,-.25),b=(-7,8,5),nk=(-22,26,14),ab=(16,-10)),K(9,'io',p=(-.4,.1,-.4),b=(-4,5,3),nk=(-10,16,8),ab=(-8,6)),K(18,'io','Shakes it off',p=(-.1,0,-.2),b=(2,-2,-1),nk=(8,-8,-4),ab=(3,-3)),K(34,'io',p=Z,b=Z,nk=Z,ab=Z)])
state('stagger','Stagger',0,130,[['Blown back','s',0,22],['Down, open to hits','l',22,70],['Gets up','r',92,38]],[K(0,p=Z,b=Z,nk=Z,ab=Z,go=Z,**ALL),
 K(5,'co','Front end is thrown up',go=(-1.2,0,0),p=(-.4,0,.9),b=(-24,6,8),nk=(-28,20,10),ab=(-14,8),**{**st(-1.0),'LF':(-.2,1.2,3.2,0,0,0,1),'RF':(-.8,1.0,2.4,0,0,0,1)}),
 K(14,'qo',go=(-3.8,0,0),p=(-.3,0,.2),b=(-12,3,-4),nk=(-10,-12,-10),ab=(-20,-6),**st(-3.6,LF=(.3,1.3,1.4),RF=(0,1.2,.9))),
 K(22,'ci','Legs give out',go=(-4.6,0,0),p=(0,0,-1.75),b=(9,-3,-6),nk=(24,-8,-8),ab=(-16,-4),**st(-4.6,XF=(1.0,1.5),XM=(0,1.4),XR=(-.7,1.2))),
 K(27,'co',p=(0,0,-1.45),b=(5,-2,-3),nk=(12,-4,-8),ab=(-4,-4)),K(33,'io',p=(0,0,-1.68),b=(8,-2,-4),nk=(22,-6,-10),ab=(-12,-3)),
 K(52,'sm','Heaves for breath',p=(0,0,-1.5),b=(6,1,-2),nk=(16,8,-6),ab=(-6,4)),K(72,'sm',p=(0,0,-1.68),b=(8,-1,-3),nk=(22,-4,6),ab=(-12,-4)),K(92,'sm',p=(0,0,-1.55),b=(8,0,0),nk=(18,0,0),ab=(-8,0)),
 K(106,'io','Pushes itself up',p=(.1,0,.2),b=(-3,0,2),nk=(-8,6,4),ab=(4,0),**st(-4.6,XF=(.5,.7),XM=(0,.6),XR=(-.3,.5))),K(130,'io','Ready again',p=Z,b=Z,nk=Z,ab=Z,**st(-4.6))])
def dth(C,f):
    q=np.clip((f-44)/20,0,1)*np.clip((120-f)/40,0,1)
    for i,n in enumerate(LEGS): C[n][:,2]+=q*np.maximum(0,.35*np.sin(f*.9+i*2.1)); C['cl'+n][:,0]+=q*12*np.sin(f*1.1+i)
curl={n:(-1.6 if n[1]=='F' else 0. if n[1]=='M' else 1.6,-2.3,3.6,35,0,0,1) for n in LEGS}
state('death','Death',0,170,[['Last blow','s',0,18],['Collapse','a',18,28],['Breaks into spirit dust','r',46,124]],[K(0,p=Z,b=Z,nk=Z,ab=Z,go=Z,**ALL),
 K(6,'co','Mask is split',go=(-.8,0,0),p=(-.3,0,.7),b=(-20,-8,-6),nk=(-34,-18,-12),ab=(12,10),**{**st(-.6),'LF':(-.2,1.2,3.0,0,0,0,1),'RF':(-.4,.6,1.6,0,0,0,1)}),
 K(18,'io','Screams at the sky',go=(-1.6,0,0),p=(-.2,0,.5),b=(-16,4,3),nk=(-36,12,8),ab=(18,-6),**{**st(-1.4),'LF':(.5,1.4,2.6,0,0,0,1),'RF':(-.2,1.6,3.0,0,0,0,1)}),
 K(28,'sm',p=(-.1,.1,.7),b=(-12,-6,8),nk=(-28,-20,-8),ab=(10,8),**{**st(-1.6),'LF':(.2,1.3,3.1,0,0,0,1),'RF':(.4,1.2,2.2,0,0,0,1)}),
 K(38,'ci','Crashes down',go=(-1.6,0,0),p=(.3,.3,-2.2),b=(8,-6,11),nk=(18,-10,14),ab=(-15,6),**st(-1.6,XF=(1.4,1.7),XM=(.2,1.6),XR=(-1.1,1.4))),
 K(43,'co',p=(.3,.3,-1.9),b=(4,-5,8),nk=(6,-10,10),ab=(-6,6)),K(50,'io',p=(.3,.35,-2.2),b=(7,-6,12),nk=(18,-12,16),ab=(-14,5)),
 K(96,'io','Legs draw in',p=(.3,.4,-2.25),b=(7,-7,13),nk=(26,-14,18),ab=(-18,4),**{n:(v[0]*.45-1.6,v[1]*.45,.55,18,0,0,1) for n,v in curl.items()}),K(170,'io','Gone',p=(.3,.4,-2.25),b=(7,-7,13),nk=(28,-14,18),ab=(-19,4))],post=dth)
# ---------------- attacks
def sk(C,f):
    for a,b,s in((30,58,1.),): q=np.sin(np.pi*np.clip((f-a)/(b-a),0,1))**.5; C['nk'][:,1]+=q*3.4*np.sin(f*1.9); C['nk'][:,2]+=q*3*np.sin(f*2.6+1); C['ab'][:,1]+=q*6*np.sin(f*1.3); C['p'][:,2]+=q*.07*np.sin(f*2.3)
state('roar','Hollow Roar',1,104,[['Coils down','s',0,28],['Roar','a',28,34],['Settles, enraged','r',62,42]],[K(0,p=Z,b=Z,nk=Z,ab=Z,**ALL),
 K(18,'io','Sinks and tucks its mask',p=(-.6,0,-1.1),b=(9,0),nk=(26,0),ab=(-14,0),**st(0,XF=(.3,.5),XM=(0,.6),XR=(-.2,.5))),K(27,'sm',p=(-.7,0,-1.3),b=(11,0),nk=(31,0),ab=(-18,0)),
 K(33,'xo','Rears up and screams',p=(-.5,0,1.35),b=(-27,0,0),nk=(-20,0),ab=(-8,0),**{**st(0,XM=(.6,.6),XR=(.2,.5)),'LF':(.9,.5,5.4,-10,0,0,1),'RF':(.8,.6,5.0,-10,0,0,1)}),
 K(46,'sm',p=(-.45,0,1.45),b=(-29,2,1),nk=(-24,3),ab=(-4,0),**{'LF':(.5,1.0,6.3,-15,0,0,1),'RF':(.7,.9,6.0,-15,0,0,1)}),K(58,'sm',p=(-.5,0,1.25),b=(-26,-2,-1),nk=(-20,-3),ab=(-8,0),**{'LF':(.9,.6,5.5,-10,0,0,1),'RF':(.6,.8,5.9,-10,0,0,1)}),
 K(68,'ci','Front legs stamp down',p=(.5,0,-.7),b=(9,0),nk=(12,0),ab=(-14,0),**st(0,XF=(.7,.6),XM=(.2,.5),XR=(-.2,.4))),K(74,'co',p=(.4,0,-.4),b=(5,0),nk=(3,0),ab=(16,0)),K(104,'io','Enraged',p=(.35,0,.35),b=(6,0),nk=(-6,0),ab=(20,0),**st(0,XF=(.5,.4),XM=(0,.5),XR=(-.3,.4)))],post=sk)
stab=[K(0,p=Z,b=Z,nk=Z,ab=Z,go=Z,**ALL),
 K(17,'io','Draws the left leg back',go=(-.5,0,0),p=(-.7,-.35,.35),b=(-9,15,-6),nk=(5,-12,6),ab=(8,-10),**{**st(-.3,XR=(-.2,.3),XM=(0,.3)),'LF':(-1.5,.5,5.3,-25,0,0,1)},clLF=(-30,)),K(22,'sm',p=(-.9,-.4,.4),b=(-10,18,-7),nk=(6,-15,7),**{'LF':(-1.9,.6,5.7,-30,0,0,1)}),
 K(26,'ci','First stab',go=(1.4,0,0),p=(.7,.2,-.55),b=(9,-13,4),nk=(-5,11,-3),ab=(-9,8),**{**st(1.2,XR=(-.7,.2),XM=(-.2,.3)),'LF':(4.7,-1.9,.0,10,0,0,1)},clLF=(20,)),K(30,'hold',LF=(4.7,-1.9,0,10,0,0,1)),
 K(41,'io','Swaps sides',go=(1.8,0,0),p=(-.2,.35,.45),b=(-9,-17,7),nk=(4,14,-6),ab=(9,10),**{**st(1.8,XR=(-.4,.3),XM=(0,.3)),'LF':(2.4,.2,0),'RF':(-.1,.6,5.4,-28,0,0,1)},clLF=(0,),clRF=(-30,)),
 K(45,'ci','Second stab',go=(3.6,0,0),p=(.7,-.2,-.55),b=(9,13,-4),nk=(-5,-11,3),ab=(-9,-8),**{**st(3.4,XR=(-.7,.2),XM=(-.2,.3)),'LF':(3.3,.3,0),'RF':(7.0,-1.9,0,10,0,0,1)},clRF=(20,)),K(49,'hold',RF=(7.0,-1.9,0,10,0,0,1)),
 K(66,'io','Rears for the double',go=(3.9,0,0),p=(-.9,0,1.5),b=(-28,0),nk=(10,0),ab=(-10,0),**{**st(3.9,XR=(.2,.4),XM=(.5,.5)),'LF':(4.0,.2,7.0,-35,0,0,1),'RF':(4.0,.2,7.0,-35,0,0,1)},clRF=(-35,),clLF=(-35,)),K(72,'sm',p=(-1.0,0,1.65),b=(-31,0),nk=(13,0),**{'LF':(3.8,.3,7.5,-40,0,0,1),'RF':(3.8,.3,7.5,-40,0,0,1)}),
 K(77,'ci','Both legs drive in',go=(6.0,0,0),p=(.8,0,-.95),b=(13,0),nk=(-3,0),ab=(-16,0),**{**st(5.8,XR=(-.6,.4),XM=(-.1,.5)),'LF':(9.2,-1.6,0,16,0,0,1),'RF':(9.2,-1.6,0,16,0,0,1)},clRF=(25,),clLF=(25,)),K(81,'co',p=(.75,0,-.75),b=(10,0),ab=(6,0)),K(96,'sm','Pulls them free',p=(.6,0,-.6),b=(9,0),nk=(2,0),ab=(0,0)),K(122,'io','Ready again',go=(6,0,0),p=Z,b=Z,nk=Z,ab=Z,**st(6),clRF=Z,clLF=Z)]
state('stab','Skewer Combo',1,122,[['Wind up','s',0,22],['Stab','a',22,6],['Swap','s',28,13],['Stab','a',41,6],['Rear up','s',47,25],['Double stab','a',72,7],['Recover','r',79,43]],stab)
D=17.
air=lambda f,u,**o:{n:o.get(n,o.get('X'+n[1],(0,0,0)))for n in LEGS}
leap=[K(0,p=Z,b=Z,nk=Z,ab=Z,go=Z,**ALL),K(20,'io','Crouches',p=(-.8,0,-1.5),b=(-4,0),nk=(-6,0),ab=(-14,0),**st(0,XF=(.3,.8),XM=(0,.9),XR=(-.3,.8))),K(29,'sm',p=(-1.1,0,-1.75),b=(-8,0),nk=(-8,0),ab=(-20,0)),
 K(34,'ci','Leaves the ground',go=(3.2,0,3.6),p=(0,0,.6),b=(-24,0),nk=(6,0),ab=(-22,0),**{'XF':(3.6,.2,4.0,-10,0,0,1),'XM':(1.9,.1,1.6,20,0,0,1),'XR':(.9,-.1,.4,35,0,0,1)}),
 K(50,'qo','Top of the jump',go=(10.5,0,10.2),p=Z,b=(4,0),nk=(16,0),ab=(14,0),**{'XF':(12.1,-.7,11.6,10,0,0,1),'XM':(10.6,-1.0,11.3,20,0,0,1),'XR':(9.1,-.9,11.2,30,0,0,1)}),
 K(62,'sm','Hangs, legs folded',go=(D-2.4,0,10.4),b=(26,0),nk=(18,0),ab=(22,0),**{'XF':(D-1.6,.4,10.2,-10,0,0,1),'XM':(D-2.4,.2,10.9,-10,0,0,1),'XR':(D-3.2,.2,11.9,0,0,0,1)}),
 K(70,'ci','Lands on the target',go=(D,0,0),p=(0,0,-1.6),b=(8,0),nk=(16,0),ab=(-26,0),**st(D,XF=(.8,1.3),XM=(0,1.5),XR=(-.7,1.2))),K(74,'co',p=(0,0,-1.05),b=(3,0),nk=(4,0),ab=(10,0)),K(81,'io',p=(0,0,-1.45),b=(6,0),nk=(12,0),ab=(-10,0)),K(100,'sm','Peels itself up',p=(0,0,-1.1),b=(5,0),nk=(8,0),ab=(0,0)),K(128,'io','Ready again',p=Z,b=Z,nk=Z,ab=Z,**st(D))]
state('leap','Crushing Leap',1,128,[['Crouch','s',0,30],['Leap','s',30,36],['Crush','a',66,8],['Recover','r',74,54]],leap,settle=True)
def sn(C,f): q=np.clip((f-14)/12,0,1)*np.clip((44-f)/6,0,1); C['ab'][:,1]+=q*2.4*np.sin(f*2.1); C['ab'][:,0]+=q*1.6*np.sin(f*2.9)
state('snare','Silk Snare',1,142,[['Arches its tail','s',0,40],['Spits silk','a',40,8],['Web holds','l',48,38],['Reels in','a',86,14],['Recover','r',100,42]],[K(0,p=Z,b=Z,nk=Z,ab=Z,go=Z,**ALL),
 K(18,'io','Raises its tail',p=(.5,0,.1),b=(14,0),nk=(-16,0),ab=(50,0),**st(0,XF=(.5,.7),XM=(.1,.7),XR=(.3,.5))),K(30,'sm','Tail arches over its back',p=(.4,0,.45),b=(22,0),nk=(-24,0),ab=(104,0)),K(39,'sm',p=(.2,0,.55),b=(20,0),nk=(-22,0),ab=(112,0)),
 K(44,'xo','Spits the web',p=(1.0,0,-.25),b=(27,0),nk=(-28,0),ab=(134,0)),K(54,'io',p=(.7,0,.1),b=(22,0),nk=(-24,0),ab=(116,0)),
 K(74,'sm','Thread goes tight',p=(.5,0,.1),b=(18,0),nk=(-18,0),ab=(108,0),**st(0,XF=(1.1,.8),XM=(.6,.7),XR=(.3,.5))),K(85,'io',p=(.9,0,-.1),b=(20,0),nk=(-20,0),ab=(116,0)),
 K(93,'xo','Hauls the target in',p=(-1.5,0,-.35),b=(-6,0),nk=(8,0),ab=(42,0),**st(0,XF=(1.1,.8),XM=(.6,.7),XR=(.3,.5))),K(102,'io',p=(-1.2,0,-.3),b=(-2,0),nk=(6,0),ab=(22,0)),K(142,'io','Ready again',p=Z,b=Z,nk=Z,ab=Z,**st(0))],post=sn)
def hx(C,f): q=np.clip((f-40)/4,0,1)*np.clip((86-f)/8,0,1); C['p'][:,2]+=q*.05*np.sin(f*2.4); C['nk'][:,1]+=q*1.6*np.sin(f*2.1); C['ab'][:,0]+=q*2.5*np.sin(f*1.7)
state('spikes','Hex Spikes',1,132,[['Rises tall','s',0,32],['Legs drive in','a',32,8],['Six marks close in','s',40,20],['Spikes erupt','a',60,14],['Recover','r',74,58]],[K(0,p=Z,b=Z,nk=Z,ab=Z,**ALL),
 K(22,'io','Stands up on its claws',p=(0,0,1.3),b=(-8,0),nk=(16,0),ab=(16,0),**st(0,XF=(-.7,-.9),XM=(0,-1.2),XR=(.7,-.9))),K(31,'sm',p=(-.1,0,1.5),b=(-12,0),nk=(20,0),ab=(22,0),**{'XF':(-.4,-.3,1.7,0,0,0,1),'XM':(0,-1.2,0),'XR':(.7,-.9,0)}),
 K(37,'ci','Drives its claws into the sand',p=(.2,0,-1.2),b=(9,0),nk=(18,0),ab=(-20,0),**{**st(0,XF=(1.1,.7),XM=(0,1.0),XR=(-.7,.8)),'together':1}),K(42,'co',p=(.2,0,-.95),b=(6,0),nk=(10,0),ab=(-4,0)),K(58,'sm','Pushes power down its legs',p=(.2,0,-1.3),b=(9,0),nk=(16,0),ab=(-10,0)),
 K(64,'xo','Heaves the ground open',p=(0,0,-.1),b=(-9,0),nk=(-16,0),ab=(24,0)),K(78,'sm',p=(0,0,-.3),b=(-5,0),nk=(-10,0),ab=(14,0)),K(96,'sm','Works its claws loose',p=(0,0,-.5),b=(2,0),nk=(4,0),ab=(2,0)),K(132,'io','Ready again',p=Z,b=Z,nk=Z,ab=Z,**ALL)],post=hx)
def ce(C,f):
    q=np.clip((f-8)/40,0,1)*(f<58); C['nk'][:,1]+=q*1.2*np.sin(f*2.2); C['p'][:,2]+=q*.04*np.sin(f*2.7); C['ab'][:,1]+=q*2*np.sin(f*1.9)
    q=((f>=60)&(f<104))*1.; C['p'][:,0]+=q*.06*np.sin(f*2.5); C['b'][:,0]+=q*.6*np.sin(f*2.9+1); C['ab'][:,1]+=q*4*np.sin(f*1.1); C['ab'][:,0]+=q*3*np.sin(f*1.6)
state('cero','Hollow Cero',1,150,[['Braces and charges','s',0,58],['Blast','a',58,46],['Smoking, open to hits','l',104,20],['Recover','r',124,26]],[K(0,p=Z,b=Z,nk=Z,ab=Z,go=Z,**ALL),
 K(16,'io','Plants all six legs',p=(-.3,0,.35),b=(-7,0),nk=(-4,0),ab=(-8,0),**st(0,XF=(.7,1.0),XM=(0,1.2),XR=(-.7,1.0))),K(44,'sm','Power gathers in the hole',p=(-.7,0,.1),b=(-9,0),nk=(-16,0),ab=(-15,0)),K(56,'sm',p=(-1.1,0,-.1),b=(-10,0),nk=(-21,0),ab=(-20,0)),
 K(61,'xo','Fires from its chest',go=(-.7,0,0),p=(.15,0,.15),b=(-3,0),nk=(-32,0),ab=(22,0),**st(0,XF=(.4,1.0),XM=(-.3,1.2),XR=(-1.0,1.0))),K(80,'sm','Holds the blast',go=(-1.5,0,0),p=(0,0,.05),b=(-3,2),nk=(-28,-4),ab=(14,0)),K(102,'sm',go=(-2.2,0,0),p=(0,0,.05),b=(-3,-2),nk=(-26,4),ab=(10,0),**st(-1.6,XF=(.4,1.0),XM=(-.1,1.2),XR=(-.6,1.0))),
 K(110,'io','Blast cuts out',p=(.3,0,-.9),b=(8,0),nk=(16,0),ab=(-10,0)),K(124,'sm',p=(.2,0,-.8),b=(7,0),nk=(18,4),ab=(-8,0)),K(150,'io','Ready again',go=(-1.6,0,0),p=Z,b=Z,nk=Z,ab=Z,**st(-1.6))],post=ce)
TITLE='Hexcrawler'
INTRO='A six-legged hollow with a human mask. It hunts low and patient, pins its prey with silk, then opens the hole in its chest and fires.'
NOTES=dict(
 idle=dict(do='Heavy breathing through the whole shell. The mask searches left, then tilts, and single legs tap the sand.',sfx=[(0,'Slow, hollow breath, audible within 40 studs'),(52,'Dry claw tap'),(196,'Two quick claw taps')]),
 walk=dict(do='Three legs swing while three carry the body. The tail lags behind the hips.',vfx=[('each footfall','2 small dust puffs')],sfx=[('0 and 28','Three soft claw ticks, a few milliseconds apart')]),
 run=dict(do='The same tripod gait, low and stretched, with the mask held level.',vfx=[('each footfall','3 dust puffs and one chip of stone')],sfx=[('0 and 13','Fast triple claw hit')]),
 flinch=dict(do='A hit snaps the mask aside.',vfx=[(0,'White flash on the mask, 8 bone chips')],sfx=[(0,'Bone crack')]),
 stagger=dict(do='The front end is thrown up, then all six legs give out. Players get a 70 frame window.',vfx=[(0,'White flash, 14 bone chips'),(22,'Dust ring under the belly')],sfx=[(0,'Heavy bone crack'),(22,'Shell slams into sand')]),
 death=dict(do='The mask splits, it screams at the sky and collapses. The mask burns away first, then the body turns to black ash and pale spirit particles.',vfx=[(0,'Mask flash and 20 bone chips'),(38,'Dust and cracked ground'),('70 to 118','Mask dissolves with a pale blue edge'),('84 to 168','Body dissolves, black ash and spirit particles rise')],sfx=[(8,'Long hollow scream'),(38,'Body crash'),(84,'Dry ash wind that fades out')]),
 roar=dict(do='The enrage. It coils, rears on four legs and screams, then stamps down with burning eyes.',dmg='no damage. Pushes players within 14 studs back 4 studs. Use once at 50% health',vfx=[(33,'4 rings of bent air from the mask, ground ring to 21 studs'),(40,'Dark red pressure starts to pour off the shell'),(68,'Cracks under both front claws')],sfx=[(33,'Layered hollow roar, 30 frames'),(68,'Double stamp')]),
 stab=dict(do='Left stab, right stab, then it rears and drives both front legs in. The first two track the target until 4 frames before contact.',dmg='14, 14, then 26 damage. 4 second cooldown',vfx=[('21, 40, 72','Red smear behind each claw'),('26, 45','Dust, stone chips and sparks at the claw'),(77,'Cracked ground 5 studs wide, dust ring, sparks')],sfx=[('22, 41','Air cut'),('26, 45','Stab into sand'),(77,'Heavy double impact')]),
 leap=dict(do='It drops flat, springs 10 studs high with its legs folded and lands on the marked circle.',dmg='38 inside the circle, 16 from the ring. 9 second cooldown',vfx=[(34,'Take-off dust, thin air trails on the back claws'),(34,'Red warning circle of 6.5 studs that fills until landing'),(70,'Cracks 9 studs wide with a red glow, 40 stones, dust wall, ground ring')],sfx=[(34,'Shell creak and spring'),(62,'Rush of air'),(70,'Ground slam with a low thump')]),
 snare=dict(do='The tail arches over its back and spits silk. A caught player is reeled 7.6 studs closer.',dmg='8 damage and a 40 frame hold. 11 second cooldown. If the web misses, skip the reel and blend to Idle at frame 74',vfx=[('14 to 38','Silk gathers at the tail tip'),(44,'Spinning web in flight, 5 frames'),(49,'Web 4 studs wide on the ground, four hanging threads that tighten at 74'),(93,'Threads snap tight and drag the target')],sfx=[(18,'Wet stretching'),(44,'Spit and whip'),(49,'Sticky slap'),(93,'Rope tension, then a yank')]),
 spikes=dict(do='All six claws drive into the sand. Red lines race out and draw a hexagon, then a spike erupts from each corner and one from the middle.',dmg='12 per spike, 24 from the middle one. 10 second cooldown',vfx=[(37,'Dust at all six claws, red energy runs through the sand'),('60 to 70','Six chitin spikes, one every 1.6 frames'),(71,'Centre spike, 8.6 studs tall, with a red flash'),('94 to 112','Spikes sink back')],sfx=[(37,'Six claws punch in'),('40 to 58','Rising rumble'),('60 to 71','Fast series of stone cracks')]),
 cero=dict(do='It braces on six legs and gathers power in the hole through its chest, then fires straight ahead for 44 frames.',dmg='9 damage every 6 frames. 16 second cooldown. Open to hits from 104 to 124',vfx=[('12 to 60','Dark-edged red orb grows in the hole and pulls in streaks. The scene darkens'),('14 to 60','Red lane on the ground'),(60,'One inverted frame, white-red flash, then the beam: white core, red body, torn dark skin'),('60 to 104','Lightning around the beam, scorched ground with a hot rim'),('104 to 140','Smoke from the hole')],sfx=[('12 to 60','Rising charge hum'),(60,'Deep blast'),('60 to 104','Beam roar'),(104,'Hiss')]))
if __name__=='__main__':
    k.check(); k.save(H+'/../preview/motion.json',dict(states=S))
