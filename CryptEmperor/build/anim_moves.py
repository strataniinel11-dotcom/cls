"""All moves of Ashcrown on the Crypt Emperor model. 60 frames a second. python3 anim_moves.py [clip ...] -> .work/anim.npz, preview/motion.json"""
import sys,os,json,base64; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from anim_core import *
pi2=2*np.pi; osc=lambda f,n,k=1,ph=0.: np.sin(pi2*(f*k/n)+ph); win=lambda f,a,b,e=6: cl((f-a)/e)*cl((b-f)/e); up=A(0,0,1)
HL,HR=HF['Left'],HF['Right']; rp=lambda s: (lambda sh,el,wr: nz(el-sh-nz(wr-sh)*((el-sh)@nz(wr-sh))))(H[s+'UpperArm'],H[s+'LowerArm'],H[s+'Hand'])
REST_A=axe(AX['g'],AX['d'],AX['e']); LRest=hand(HL['w'],HL['f'],HL['n']); RRest=hand(HR['w'],HR['f'],HR['n']); RP=rp('Right'); LP=rp('Left')
# ---------- the two idle poses every move starts and ends on
I1=dict(root=A(0,0,1),Hips=A(0,0,0),Spine=A(0,1,0),Chest=A(-1,-1.5,2),Neck=A(0,0,0),Head=A(-3,5,11),Jaw=0.,jz=0.,headT=A(0,0,0),LUL=A(-5,0,0),LLL=A(9,0,0),LFo=A(40,0,0),LTo=A(12,0,0),RUL=A(4,0,0),RLL=A(6,0,0),RFo=A(32,0,0),RTo=A(10,0,0),
    L=LRest,R=RRest,Lp=LP,Rp=RP,Lg=0.,Rg=1.,Lr=A(0,2.4),Rr=A(0,0),Lc=RESTF['Left'],Rc=RESTF['Right'],A=REST_A,At=A(0,0,0),spin=0.,roll=0.,spc=HEADT,flare=flare(),stiff=1.,rx=0.,rx2=0.,wind=A(0,0,0))
L2=hand((4.35,-1.0,8.7),(.62,-.62,.12),(-.25,-.35,.9)); R2=hand((-4.2,-.35,8.0),(-.55,-.55,-.35),(.15,-.7,.6))
HALO=axec((.25,3.9,12.7),(.10,-.20,1),(1,0,-.10))
I2={**I1,**dict(root=A(0,0,3),Hips=A(5,-2,0),Spine=A(-5,2,0),Chest=A(-9,2,-5),Neck=A(6,0,0),Head=A(12,-6,-9),Jaw=15.,LUL=A(-16,-3,0),LLL=A(30,0,0),LFo=A(46,0,0),LTo=A(16,0,0),RUL=A(5,3,0),RLL=A(15,0,0),RFo=A(48,0,0),RTo=A(16,0,0),
    L=L2,R=R2,Lp=A(.35,1,-.55),Rp=A(-.35,1,-.6),Rg=0.,Lc=curl([.10,.18,.28,.38],34,7),Rc=curl([.16,.12,.24,.30],36,8),A=HALO,flare=flare((15,18,13),(5,8,5),(16,12),4))}
C={}; O={}; CL={}; EV={}
def clip(name,n,base,**k): c=Clip(name,n,base,**k); C[name]=c; return c
def tremble(f,P,a,b,k=1.):
    w=win(f,a,b,3)*k
    if w>0: P['Chest']=P['Chest']+w*A(.5*np.sin(f*2.3),.35*np.sin(f*2.9+1),.3*np.sin(f*2.6)); P['Head']=P['Head']+w*A(.6*np.sin(f*2.7+2),.4*np.sin(f*2.1),0); P['At']=P['At']+w*A(.02*np.sin(f*2.5),.02*np.sin(f*2.2+1),.03*np.sin(f*2.8))
def drift(n,z=.16):
    """a small float under every attack, so no hold is frozen"""
    def q(f,P): u=np.sin(np.pi*cl(f/n)); P['root']=P['root']+A(.05*u*np.sin(f*.05),0,z*u*np.sin(f*.075)); P['Head']=P['Head']+u*A(.8*np.sin(f*.09),.6*np.sin(f*.07+1),.9*np.sin(f*.06)); P['Chest']=P['Chest']+u*A(.5*np.sin(f*.08+2),.4*np.sin(f*.06),0)
    return q
def pm(k,**o): q=dict(k); q.update(o); return q
# ================================================================ loops
c=clip('idle1',240,I1,loop=True); c.lag={}
def q(f,P):
    s=lambda k=1,ph=0.: osc(f,240,k,ph); P['root']=P['root']+A(.07*(s(1,1.2)-np.sin(1.2)),0,.3*s()); br=s(2,-.6)-np.sin(-.6)
    P['Hips']=P['Hips']+A(.5*(s(1,-.9)+np.sin(.9)),.5*s(),0); P['Spine']=P['Spine']+A(-.5*br,0,.4*s()); P['Chest']=P['Chest']+A(-1.0*br,.5*s(),.7*s()); P['Head']=P['Head']+A(1.1*br,.8*s(),1.5*s()); P['L']=(pm(LRest,p=LRest['p']+A(.05*s(),-.10*s(),.05*br)),)*2+(0.,)
    P['LFo']=P['LFo']+A(3*s(),0,0); P['RFo']=P['RFo']+A(3*(s(1,-1)+np.sin(1)),0,0); P['flare']=P['flare']+flare(1.6*br,1.0*br,1.2*br,.8*s()); t=lambda a: np.sin(np.pi*cl((f-a)/9))**2; tp=t(150)+t(163); v=P['Lc'].copy(); v[0]+=15*tp; v[1]-=6*tp; v+=1.2*br*A([1,1,1.4,1.2,1.7,1.4,2,1.6,.5,.4,0]); P['Lc']=v
c.post.append(q)
c=clip('glide',96,I1,loop=True); c.lag={}
def q(f,P):
    s=lambda k=1,ph=0.: osc(f,96,k,ph); P['root']=P['root']+A(0,0,.16*s()); P['Hips']=A(-8,1.2*s(),0); P['Spine']=P['Spine']+A(1.5,0,0); P['Head']=A(5+.8*s(1,1),4,9); P['LUL']=A(-12+2*s(),0,0); P['RUL']=A(-5-2*s(),0,0); P['LLL']=A(16,0,0); P['wind']=A(.05*s(),.42+.06*s(2),.04); P['flare']=flare((3,8+3*s(),3),(2,5,2),3,-4); P['L']=(pm(LRest,p=LRest['p']+A(.1,.35+.08*s(),.05)),)*2+(0.,); P['Chest']=P['Chest']+A(.6*s(1,.5),0,1.2*s())
c.post.append(q)
c=clip('idle2',160,I2,loop=True); c.lag={}
def q(f,P):
    s=lambda k=1,ph=0.: osc(f,160,k,ph); z=lambda k,ph: s(k,ph)-np.sin(ph); P['root']=P['root']+A(.12*s(),0,.38*s()); br=z(2,-.7); tw=lambda a,n: np.exp(-((f-a)/n)**2)
    P['Hips']=P['Hips']+A(1.5*z(1,-.6),1.2*s(),0); P['Spine']=P['Spine']+A(-1.2*br,0,.8*s()); P['Chest']=P['Chest']+A(-1.8*br,.8*s(),1.6*s()); P['Head']=P['Head']+A(2*z(1,-1)-6*tw(97,1.8),2*s()+13*tw(97,1.7)-5*tw(101,1.6),2.5*s()-20*tw(97,1.8)+7*tw(101,1.7)); P['Jaw']=P['Jaw']+3*br+9*tw(98,2.2)
    for h,k,o in(('L',L2,1),('R',R2,-1)): P[h]=(pm(k,p=k['p']+A(o*.10*z(1,.5),-.14*z(1,1.1*o),.22*z(1,-.9 if o>0 else -1.6))),)*2+(0.,)
    P['Lc']=P['Lc']+5*A([z(1,.4*i) for i in range(5) for _ in(0,1)]+[0]); P['Rc']=P['Rc']+5*A([z(1,2+.4*i) for i in range(5) for _ in(0,1)]+[0])
    P['flare']=P['flare']+np.r_[9*z(2,0),6*z(2,-.5),8*z(2,-.9),6*z(2,-1.4),9*z(2,-.4),6*z(2,-.9),4*z(2,-1.8),3*z(2,-2.2),4*z(2,-2.2),3*z(2,-2.6),4*z(2,-2),3*z(2,-2.4),5*z(2,-.8),5*z(2,-1.2),2*s(),2*s()]
    P['LUL']=P['LUL']+A(4*z(1,-1),0,0); P['LLL']=P['LLL']+A(5*z(1,-1.6),0,0); P['RUL']=P['RUL']+A(3*z(1,-2),0,0); P['RLL']=P['RLL']+A(4*z(1,-2.6),0,0); P['spin']=9*s(); P['At']=A(.12*z(1,1),0,.3*z(1,-1.2))
c.post.append(q)
FL2=hand((3.0,2.7,8.3),(.25,.75,-.55),(-.7,.2,-.4)); FR2=hand((-3.2,2.5,8.0),(-.3,.7,-.6),(.7,.2,-.4))
c=clip('fly',72,I2,loop=True); c.lag={}
def q(f,P):
    s=lambda k=1,ph=0.: osc(f,72,k,ph); b=np.exp(-((f-16)/7.5)**2); dn=np.exp(-((f-29)/8)**2); P['root']=A(0,0,1.7+.55*np.sin(pi2*(f-30)/72)); P['Hips']=A(25-3*dn,1.5*s(),0); P['Spine']=A(-3,0,0); P['Chest']=A(-7+6*b-7*dn,0,2*s()); P['Neck']=A(-8,0,0); P['Head']=A(-8+3*dn,-3,-4+3*s()); P['Jaw']=12+8*dn
    for h,k,o in(('L',FL2,1),('R',FR2,-1)): P[h]=(pm(k,p=k['p']+A(o*(.9*b-.3*dn),-.5*b,.7*b-.25*dn)),)*2+(0.,)
    P['Lp']=A(.8,.4,.4); P['Rp']=A(-.8,.4,.4); P['LUL']=A(14+4*s(),0,0); P['RUL']=A(24-4*s(),0,0); P['LLL']=A(24,0,0); P['RLL']=A(34,0,0); P['wind']=A(0,.55-.15*b+.25*dn,.10*dn); P['flare']=flare((10+44*b-8*dn,10+26*b,10+44*b-8*dn),(4+10*b,8+8*b,4+10*b),(10+20*b,10+20*b),-6)
    P['A']=(axec((.2,4.6+.5*dn,13.0-.4*dn),(.06,-.62,.8),(1,0,0)),)*2+(0.,); P['spin']=5*s()
c.post.append(q)
# ================================================================ phase 1
rel=lambda k,d: pm(k,p=k['p']+A(d))
# --- Royal Flick
c=clip('flick',66,I1); EV['flick']=dict(warn=10,on=26,off=40,shake=[(26,.2,6)])
Fp=hand((4.35,-2.0,11.7),(.10,-.42,.90),(-.30,-.88,-.36)); c.lag['Lc']=0; c.lag['Lp']=0
c.k(7,'sine',L=rel(LRest,(.12,.28,-.10)),Chest=(1,-1.5,-3),Head=(-2,4,4))
c.k(17,'io',L=Fp,Lp=(.75,.35,-.85),Chest=(0,-2,-7),Head=(-7,9,-24),Lc=curl([.22,1.0,.38,.52],0,4,.82))
c.k(24,'sine',L=rel(Fp,(.03,.22,.05)),Chest=(.5,-2,-8.5),Head=(-8,10,-26))
c.k(25,'lin',Lc=curl([.20,1.02,.36,.5],0,4,.8)); c.k(27,'xo',Lc=curl([.10,-.10,.16,.30],0,10,.1))
c.k(27,'sine',L=rel(Fp,(.02,.14,.03)),Chest=(0,-2,-7)); c.k(31,'qo',L=hand((4.15,-2.95,11.35),(.12,-.96,.18),(-.30,-.15,-.94)),Chest=(-3,-1,5),Head=(-7,9,-22),flare=flare(3,1,9))
c.k(40,'qo',L=hand((4.25,-2.6,11.2),(.22,-.80,.50),(-.32,-.48,-.80)),Lc=curl([.12,.10,.2,.3],0,5,.2),Chest=(-1,-1,3)); c.k(50,'io',L=hand((3.5,-2.1,9.0),(.2,-.75,-.55),(-.1,-.45,.85)),Lc=curl([.2,.26,.34,.42],6,3,.3),Head=(-4,6,-8),Lp=(.8,.6,-.4),flare=flare(0,0,3))
def q(f,P):
    if 18<f<25: v=P['Lc'].copy(); v[2:4]+=1.8*np.sin(f*2.9); v[8:10]+=1.4*np.sin(f*2.5); P['Lc']=v
c.post+=[drift(66),q]; c.hold(24,('spin',))
# --- King's Cut: a lazy one-handed sweep of the axe, right to left
c=clip('cut',66,I1); EV['cut']=dict(warn=10,on=28,off=36,shake=[(30,.2,6)])
PV=(-.6,.2,9.4); tz=lambda d: np.cross(up,nz(d)); ax_=lambda p,d,tilt=0: axe(p,d,tz(d)+A(0,0,tilt),piv=PV)
K0=ax_((-4.55,.95,9.75),(-.80,.62,.22),.10); K1=ax_((-3.6,-2.5,9.2),(-.72,-.70,.02)); K2=ax_((-.9,-3.55,8.95),(.38,-.92,-.05)); K3=ax_((1.35,-2.7,9.1),(.97,-.18,.05)); K4=ax_((1.75,-2.35,9.3),(.95,.28,.12))
RPo=A(-.5,.5,-.8)
def seq(c,keys,pole,prev=0.):
    """axe keys with the hand turned to suit; keeps the turn continuous"""
    for f,e,k,po in keys:
        b=fit(k,'Right',nz(A(po))); ro=b[1]; ro+=360*round((prev-ro)/360); prev=ro; c.k(f,e,A=k,Rr=(ro,0),Rp=nz(A(po))); print('   ',c.name,f,'roll',ro,'wrist bend',b[2],'short by',b[3])
c.k(8,'sine',Chest=(1,-1,6),A=axe(AX['g']+A(.05,-.25,-.12),AX['d'],AX['e']),Head=(-3,5,8))
seq(c,[(22,'io',K0,(-.6,.3,-.9))],None)
c.k(22,'co',Hips=(-2,2,-14),Spine=(0,1,-8),Chest=(-4,-2,-16),Head=(-5,8,-4),L=hand((3.0,-.9,7.0),(.1,-.5,-.85),(-.9,.1,-.1)),flare=flare((2,4,10),1,(3,8)),root=(-.15,.25,1.1))
c.k(28,'sine',Chest=(-4.5,-2,-18.5),Hips=(-2,2,-15.5),At=(-.02,.05,.03))
seq(c,[(28,'sine',ax_((-4.6,1.1,9.8),(-.76,.67,.24),.10),(-.6,.3,-.9)),(30,'qi',K1,(-.7,.2,-.7)),(31.6,'lin',K2,(-.8,-.1,-.6)),(33.5,'lin',K3,(-.7,-.5,-.5)),(39,'qo',K4,(-.7,-.6,-.5))],None)
c.k(35,'io',Hips=(3,-2,13),Spine=(1,-1,8),Chest=(4,2,17),Head=(-1,8,-14),root=(.2,-.45,.8),L=hand((3.3,.9,7.2),(.5,.35,-.8),(-.7,.6,-.2)),flare=flare((9,14,4),(2,5,2),(9,4)))
c.k(41,'qo',Hips=(3,-2,16),Chest=(4,2,20),root=(.2,-.4,.72))
KU=axe((-1.9,-3.2,11.4),(.10,-.25,.96),(-.8,-.6,-.05),piv=PV); KB=axe((-3.35,-1.75,11.35),(.62,.30,.72),(-.62,-.32,.70),piv=PV)
seq(c,[(50,'io',KU,(-.8,.1,-.6)),(58,'io',KB,(-.8,.5,-.5))],None)
c.k(52,'io',Hips=(0,0,2),Spine=(0,1,0),Chest=(-2,-2,-4),Head=(-3,5,4),root=(0,0,1.05),flare=flare(3,1,3))
c.post.append(drift(66,.1)); c.settle=16; c.hold(28,('spin',))
# --- Sky Spears
c=clip('spears',102,I1); EV['spears']=dict(warn=10,on=36,off=76,shake=[(36+8*i,.2,6) for i in range(5)])
Pu=hand((4.15,-1.7,12.9),(.30,-.70,.35),(-.12,.35,.95)); Fd=hand((3.95,-1.75,13.7),(.10,-.85,.42),(-.15,-.42,-.90)); dz=lambda z,y=0: rel(Fd,(0,y,z)); c.lag['Lc']=0
c.k(7,'sine',L=rel(LRest,(.05,.15,-.22)),Chest=(2,-1,3),root=(0,0,.86)); c.k(16,'sine',L=hand((3.35,-2.3,8.6),(.3,-.85,.15),(-.1,.05,1)),Lc=curl([.12,.16,.22,.28],8,8,.15),Lp=(.8,.6,-.6))
c.k(25,'qo',L=Pu,Chest=(-5,-4,6),Hips=(-2,1,0),Head=(-9,7,22),root=(0,0,1.35),Lc=curl([.10,.14,.2,.26],10,10,.1),flare=flare(3,1,12)); c.k(33,'io',L=dz(.12)); c.k(35,'sine',L=dz(.2),root=(0,0,1.4),Chest=(-6,-4,7))
c.k(37,'xi',L=dz(-1.0,-.15)); c.k(39,'qo',L=dz(-1.12,-.15),Chest=(5,1,4),Hips=(2,0,0),Head=(-4,6,20),root=(0,0,.95),flare=flare(2,1,-2)); c.k(43,'sine',L=dz(-.74,-.1))
for i in(1,2,3,4): c.k(36+8*i+1,'xi',L=dz(-1.05-.10*i,-.15)); c.k(36+8*i+3,'qo',L=dz(-1.12-.10*i,-.15),Chest=(4.5+.4*i,1,4-1.5*i),root=(0,0,.95-.03*i)); (c.k(36+8*i+7,'sine',L=dz(-.76-.10*i,-.1),Chest=(2,0,4-1.5*i),root=(0,0,1.03)) if i<4 else 0)
c.k(78,'sine',L=dz(-1.9,-.1),Head=(-4,6,14)); c.k(86,'io',L=hand((3.35,-1.6,8.3),(.2,-.8,-.55),(-.3,-.3,-.9)),Lc=curl([.14,.2,.26,.34],6,5,.2),Chest=(0,-1,2),Hips=(0,0,0),flare=flare(1,0,5))
def q(f,P):
    if 24<f<82:                                                  # the fingers close one after the other, little finger first
        v=P['Lc'].copy()
        for i in range(5): t=25+1.9*(3-i) if i<4 else 32.5; u=E['io'](cl((f-t)/4))*(1-E['io'](cl((f-77-1.2*i)/6))); g=[(76,98),(78,98),(80,98),(82,96),(48,46)][i]; v[2*i]+=(g[0]-v[2*i])*u; v[2*i+1]+=(g[1]-v[2*i+1])*u
        P['Lc']=v
c.post+=[drift(102,.08),q]; c.hold(36,('spin',))
# ================================================================ the change
c=clip('change',150,I1,endbase=I2); c.settle=16; EV['change']=dict(warn=None,on=None,off=None,shake=[(20,.2,8),(88,.5,14)])
LAY=lay((-4.6,-1.2,0),(-.42,-.90,-.02),(.90,-.42,0),.12); DEAD=hand((2.9,-1.0,6.5),(.10,-.25,-.96),(-.95,.1,-.1)); DR=hand((-2.75,-.9,6.45),(-.12,-.2,-.97),(.95,.1,-.1)); G2=curl([.22,.28,.34,.4],0,0,.3)
c.k(10,'io',Head=(16,3,5),Chest=(6,-2,-2),Jaw=0,Rc=RESTF['Right']); c.k(11,'sine',Rg=1.,A=REST_A)
c.k(14,'qi',Rg=0.,A=axe((-4.7,-1.5,6.4),(-.46,-.62,.55),(.80,-.60,.0),'world')); c.k(21,'qi',A=axe(LAY['p']+A(.3,0,.35),(-.30,-.90,.12),LAY['e'],'world')); c.k(25,'qo',A=axe(LAY['p']+A(.1,0,.42),(-.38,-.90,-.02),LAY['e']+A(0,0,.10),'world')); c.k(30,'qi',A=LAY)
c.k(12,'sine',R=rel(RRest,(-.1,-.2,-.5))); c.k(24,'io',R=DR,Rc=G2,Rp=(-.5,1,.1)); c.k(23,'io',L=DEAD,Lc=G2,Lp=(.5,1,.1))
KN=dict(root=A(0,0,-2.85),LUL=A(-12,-5,0),LLL=A(98,0,0),LFo=A(58,0,0),LTo=A(18,0,0),RUL=A(-20,5,0),RLL=A(104,0,0),RFo=A(56,0,0),RTo=A(18,0,0),rx2=-74.)
c.k(8,'sine',root=(0,0,1.15)); c.k(20,'ci',**KN); c.k(23,'qo',root=(0,0,-2.95),Hips=(10,2,0),Spine=(14,0,0),Chest=(18,3,-3),Neck=(12,0,0),Head=(26,6,6)); c.k(30,'sine',root=(0,0,-2.85),Hips=(7,2,0),Spine=(11,0,0),Chest=(14,3,-3),Head=(24,7,7)); c.k(49,'sine',Chest=(15.5,3,-3),Head=(26,8,8),root=(0,0,-2.88))
for f,h,ch in((51,(20,-7,-4),(11,0,2)),(57,(17,9,8),(12,3,-4)),(62,(9,-9,-6),(8,-2,3))): c.k(f,'xo',Head=h,Chest=ch); c.k(f+4,'sine',Head=A(h)+A(4,2,2),Chest=A(ch)+A(2,0,0))
c.k(63.5,'lin',Jaw=2.); c.k(66,'xo',Jaw=30.,Head=(-10,6,-3),Neck=(2,0,0)); c.k(71,'sine',Jaw=22.,Head=(-2,8,-4),jz=0.)
SQL=hand((-.75,-1.95,9.55),(-.86,.05,.50),(.05,.98,-.1)); SQR=hand((.80,-2.30,9.10),(.86,.02,.50),(-.05,.98,-.1))
c.k(72,'sine',L=DEAD,R=DR,flare=flare(),stiff=1.); c.k(83,'ci',L=SQL,R=SQR,Lp=(.35,-.35,-1),Rp=(-.35,-.35,-1),Lc=curl(.55,20),Rc=curl(.55,20),Hips=(16,0,0),Spine=(22,0,0),Chest=(24,0,0),Neck=(16,0,0),Head=(30,0,0),Jaw=6.,flare=flare(-14,-8,-10,-6),stiff=2.2,root=(0,0,-3.0)); c.k(88,'sine',Hips=(17,0,0),Chest=(26,0,0),Head=(32,0,0),flare=flare(-16,-9,-12,-6),stiff=2.4,root=(0,0,-3.05))
OL=hand((4.55,1.1,11.6),(.72,.35,.60),(.1,-.92,.35)); OR=hand((-4.45,1.2,11.2),(-.75,.38,.52),(-.1,-.92,.35))
c.k(88,'sine',L=rel(SQL,(.05,.08,-.08)),R=rel(SQR,(-.05,.08,-.08))); c.k(87.5,'sine',Lp=(.35,-.35,-1),Rp=(-.35,-.35,-1),Lc=curl(.6,20),Rc=curl(.6,20)); c.tr['Hips'].append((91.5,'sine',A(17,0,0))); c.tr['Spine'].append((91,'sine',A(23,0,0))); c.tr['Chest'].append((90.6,'sine',A(26.5,0,0))); c.tr['Neck'].append((89,'sine',A(17,0,0)))
c.k(92,'xo',L=OL,R=OR,Lp=(.2,.9,-.8),Rp=(-.2,.9,-.8),Lc=curl([-.05,-.02,.02,.05],16,16,-.1),Rc=curl([-.05,-.02,.02,.05],16,16,-.1)); c.k(97,'xo',Hips=(-9,0,0)); c.k(96.5,'xo',Spine=(-14,0,0)); c.k(96,'xo',Chest=(-22,0,2)); c.k(93,'xo',Neck=(-14,0,0),Head=(-34,0,0),Jaw=34.,root=(0,0,-2.0),stiff=2.6)
c.k(103,'sine',Chest=(-17,0,0)); c.k(98,'sine',Head=(-27,2,3),root=(0,0,-1.7),L=rel(OL,(.05,-.5,-.4)),R=rel(OR,(-.05,-.5,-.5))); c.k(112,'sine',Head=(-20,6,16),Jaw=24.,Chest=(-14,2,4)); c.k(117,'lin',Head=(-18,6,17)); c.k(120,'xo',Head=(6,-3,-2),Neck=(4,0,0),Jaw=10.)
c.k(88,'lin',flare=flare(-16,-9,-12,-6)); c.k(126,'sine',flare=flare((26,30,24),(10,14,10),(20,16),6),stiff=1.2)
c.k(101,'sine',**{k:v for k,v in KN.items() if k not in('root','rx2')}); c.k(97,'sine',rx2=-60.); c.k(116,'io',rx2=0.); c.k(104,'sine',root=(0,0,-1.4)); c.k(122,'io',root=(0,0,.4)); c.k(149,'io',root=(0,0,3))
c.k(120,'sine',L=hand((3.9,-.2,9.3),(.7,-.3,-.1),(-.1,-.6,.7)),R=hand((-3.8,.1,8.9),(-.7,-.35,-.1),(.1,-.6,.7)))
c.k(100,'lin',A=LAY); c.k(106,'sine',A=axe(LAY['p']+A(0,.2,1.2),(-.45,-.85,.25),LAY['e'],'world')); c.k(113,'qi',A=axec((-4.2,4.4,16.0),(-.55,.05,.85),(.85,0,.5),'world')); c.k(120,'co',A=axec((.25,3.9,15.4),(.10,-.20,1),(1,0,-.10),'world')); c.k(121,'lin',A=axec((.25,3.9,15.0),(.10,-.20,1),(1,0,-.10),'root')); c.k(134,'sine',A=pm(HALO,p=HALO['p']+A(0,0,.5)))
c.tr['spin']=[(0,'lin',0.),(105,'lin',0.),(119,'sine',354.),(121,'qo',369.),(128,'sine',357.),(136,'sine',361.),(150,'sine',360.)]
def q(f,P):
    tremble(f,P,76,88,2.2); tremble(f,P,30,49,.18)
    if 88<=f<126:                                                # sleeves at 88, coat at 91, robe at 94: each opens in 5 frames, goes too far, swings back
        def b(t,a,z): u=f-t; return -14+(a+14)*E['back'](cl(u/7)) if u<12 else z+(a-z)*np.exp(-(u-12)/9)
        P['flare']=np.r_[A([b(91,64,28),b(91,34,16),b(92,58,32),b(92,30,18),b(91,60,26),b(91,32,15),b(94,34,11),b(94,20,6),b(94,30,15),b(94,18,8),b(94,34,11),b(94,20,6),b(88,55,22),b(88,50,18),b(94,24,6),b(94,14,3)])]
        P['wind']=A(0,0,.35*np.exp(-(f-88)/8)) if f>=89 else A(0,0,0)
    if 100<f<106: P['At']=P['At']+A(.05*np.sin(f*2.9),.05*np.sin(f*2.3),.05*np.sin(f*3.1))
c.post.append(q)
# ================================================================ phase 2
# --- Headsman: both hands take the axe out of the air and bring it down
c=clip('slam',84,I2); EV['slam']=dict(warn=10,on=43,off=48,shake=[(43,.5,14)]); c.settle=16
UPK=axe((-1.0,.15,14.0),(-.14,.86,.49),(-.10,-.50,.86)); UPK2=axe((-1.0,.35,14.05),(-.16,.93,.33),(-.08,-.34,.94)); MID=axe((-.35,-3.0,13.1),(-.05,-.72,.69),(0,-.69,-.72),piv=(0,.4,9.8))
HIT=axe((-.15,-3.75,7.55),(.02,-.70,-.715),(0,-.715,.70),'root',piv=(0,-.6,9.2)); HIT2=pm(HIT,p=HIT['p']+A(0,-.1,-.28))
c.k(8,'sine',Chest=(0,-2,6),Hips=(8,0,0),root=(0,0,2.6),R=rel(R2,(.2,.2,-.3)),L=rel(L2,(-.1,.2,-.3)),A=pm(HALO,p=HALO['p']+A(0,.4,-.5)))
c.k(19,'io',A=axe((-1.2,1.6,14.0),(-.10,.45,.88),(-.15,-.88,.45)),R=hand((-1.6,.1,13.2),(.0,.35,.93),(.2,-.9,.3)),L=hand((1.2,-.2,13.3),(-.2,.3,.93),(-.2,-.9,.3)),Lp=(.9,-.35,.2),Rp=(-.9,-.35,.2),Lc=curl(.35,20,8),Rc=curl(.3,16,8))
roU=fit(UPK,'Right',nz(A(-.9,-.4,.1)))[1]; roL=fit(UPK,'Left',nz(A(.9,-.4,.1)),-1.3)[1]; print('    slam overhead',fit(UPK,'Right',nz(A(-.9,-.4,.1))),fit(UPK,'Left',nz(A(.9,-.4,.1)),-1.3))
c.tr['Rr']=[(0,'lin',A(roU,0.))]; c.tr['Lr']=[(0,'lin',A(roL,-1.3))]
c.k(16,'lin',Rg=0.,Lg=0.); c.k(22,'io',Rg=1.,Lg=1.,Rc=RESTF['Right'],Lc=curl([1.08]*4,0,0,.9)); c.k(24,'io',A=UPK)
c.k(32,'qo',A=UPK2,Hips=(-6,4,-6),Spine=(-8,3,-2),Chest=(-16,5,-4),Neck=(4,3,0),Head=(4,11,4),root=(.3,.5,3.7),Jaw=22,flare=flare((34,24,30),(12,8,12),(6,6),4),LUL=(-26,0,0),LLL=(52,0,0),RUL=(-4,0,0),RLL=(40,0,0))
c.k(40,'sine',A=axe((-1.02,.42,14.1),(-.17,.95,.26),(-.07,-.27,.96)),Chest=(-18,5,-4),root=(.3,.6,3.85),Head=(6,12,4))
c.k(41.4,'qi',A=MID); c.k(43,'lin',A=HIT); c.k(45,'qo',A=HIT2)
c.k(47.5,'io',Hips=(30,0,3),Spine=(16,0,2),Chest=(18,-2,3)); c.k(43,'ci',root=(0,-1.0,.75),Head=(-22,-3,0),Neck=(-10,0,0),flare=flare((26,44,26),(10,20,10),(8,8),10),LUL=(-30,0,0),LLL=(60,0,0),RUL=(10,0,0),RLL=(26,0,0)); c.k(47,'qo',root=(0,-1.1,.38),Jaw=30)
c.k(56,'sine',Hips=(31,0,3),Chest=(19,-2,3),root=(0,-1.1,.45),A=pm(HIT2,p=HIT2['p']+A(0,0,-.05)),flare=flare((12,20,12),(4,10,4),(6,6),2),Head=(-18,-4,-2),Jaw=16)
c.k(60,'lin',Rg=1.,Lg=1.,Rc=RESTF['Right'],Lc=curl([1.08]*4,0,0,.9)); c.k(66,'io',Rg=0.,Lg=0.); c.k(60,'sine',A=pm(HIT2,p=HIT2['p']+A(0,.1,.35))); c.k(69,'io',A=axec((-6.2,-1.8,10.2),(-.35,-.50,.62),(.5,0,.6))); c.k(77,'io',A=axec((-4.2,4.6,13.6),(-.25,-.1,.95),(.95,0,.25)))
c.k(66,'io',R=hand((-3.0,-2.5,8.2),(-.3,-.9,-.1),(.3,-.1,-.9)),L=hand((3.0,-2.6,8.2),(.3,-.9,-.1),(-.3,-.1,-.9)),Rc=curl([.2,.2,.3,.36],30,8),Lc=curl([.2,.2,.3,.36],30,8),Hips=(16,0,0),Spine=(6,0,0),Chest=(4,0,0),root=(0,-.4,1.3))
def q(f,P): tremble(f,P,31,41,1.5)
c.post+=[drift(84,.06),q]; c.hold(40,('spin',))
# --- Spear Storm
c=clip('storm',104,I2); EV['storm']=dict(warn=10,on=48,off=72,shake=[(48,.5,14),(56,.3,8),(64,.3,8)]); c.settle=16
XL=hand((-.75,-1.95,9.75),(-.84,.05,.52),(.05,.98,-.1)); XR=hand((.80,-2.35,9.30),(.84,.02,.54),(-.05,.98,-.1))
c.k(9,'sine',L=rel(L2,(.25,.3,.35)),R=rel(R2,(-.25,.3,.35)),Chest=(-14,0,0),root=(0,0,3.3),flare=flare((24,26,22),(8,10,8),(20,18),4))
c.k(30,'io',L=XL,R=XR,Lp=(.35,-.35,-1),Rp=(-.35,-.35,-1),Lc=curl([.15,.2,.25,.3],20,6),Rc=curl([.15,.2,.25,.3],20,6)); c.k(36,'io',Hips=(9,0,0),Spine=(12,0,0),Chest=(15,0,0),Neck=(10,0,0),Head=(28,0,0),Jaw=2,root=(0,0,2.0),flare=flare(-14,-8,-8,-6),stiff=1.8,LUL=(-34,0,0),LLL=(62,0,0),RUL=(-28,0,0),RLL=(66,0,0))
c.k(47,'sine',Chest=(17,0,0),Head=(31,0,0),root=(0,0,1.9),stiff=2.2,L=rel(XL,(.06,.1,-.05)),R=rel(XR,(-.06,.1,-.05)))
WL=hand((4.55,-.4,11.9),(.70,-.12,.70),(.05,-.95,.15)); WR=hand((-4.6,-.1,11.3),(-.78,-.12,.60),(-.05,-.95,.15))
c.k(51,'xo',L=WL,R=WR,Lp=(.2,.8,-.9),Rp=(-.2,.8,-.9),Lc=curl([-.05,0,.03,.08],20,16,-.1),Rc=curl([-.05,0,.03,.08],20,16,-.1)); c.k(52,'xo',Hips=(-6,0,0),Spine=(-10,0,0),Chest=(-19,0,-3),Neck=(-8,0,0),Head=(-18,4,-4),Jaw=32,root=(0,0,3.5),flare=flare((58,50,56),(24,22,24),(46,42),14),stiff=2.4,LUL=(-6,-6,0),LLL=(18,0,0),RUL=(10,6,0),RLL=(26,0,0))
for f,dy in((56,.32),(64,.4)): c.k(f+1,'ci',L=rel(WL,(0,-dy,-.55)),R=rel(WR,(0,-dy,-.55)),Chest=(-11,0,2 if f==56 else -4)); c.k(f+5,'qo',L=rel(WL,(0,-.1,-.12)),R=rel(WR,(0,-.1,-.12)),Chest=(-17,0,0))
c.k(72,'sine',L=rel(WL,(.05,-.2,-.5)),R=rel(WR,(-.05,-.2,-.5)),Head=(-6,0,-4),Jaw=22,flare=flare((36,34,34),(14,14,14),(26,24),8),stiff=1.4)
c.k(80,'io',flare=flare((8,12,8),(2,6,2),(8,8),2),root=(0,0,2.55),Hips=(6,0,0),Chest=(-2,0,-3)); c.k(86,'io',flare=flare((38,34,36),(12,14,12),(22,18),6),root=(0,0,3.05)); c.k(93,'io',flare=flare((8,12,8),(3,6,3),(10,8),3),root=(0,0,2.85)); c.k(99,'io',flare=flare((22,24,20),(7,10,7),(18,14),5))
c.tr['spin']=[(0,'lin',0.),(30,'io',-28.),(47,'sine',-34.),(78,'qo',692.),(94,'sine',726.),(104,'sine',720.)]
def q(f,P): tremble(f,P,35,48,1.6)
c.post+=[drift(104,.05),q]; c.hold(48,('spin',))
# --- Last Light
c=clip('light',160,I2); EV['light']=dict(warn=10,on=60,off=120,hits=[60,80,100],shake=[(60,.5,14),(74,.12,46)]); c.settle=18
FRONT=lambda y=-5.2,z=9.9: axec((0,y,z),(0,0,1),(1,0,0)); TL=hand((4.75,-.2,10.6),(.85,-.25,.30),(0,-.85,.5)); TR=hand((-4.75,0,10.2),(-.85,-.25,.25),(0,-.85,.5))
c.k(8,'sine',Chest=(-4,0,-6),root=(0,0,2.7),A=pm(HALO,p=HALO['p']+A(0,.3,-.6))); c.k(17,'qo',R=TR,flare=flare((16,20,34),(5,9,8),(14,30),4)); c.k(25,'qo',L=TL,flare=flare((40,26,36),(8,10,8),(32,30),4)); c.k(40,'sine',flare=flare((46,40,42),(20,18,20),(34,32),8),root=(0,0,3.6),Chest=(-15,0,0),Head=(-4,0,-2),Jaw=20,Hips=(0,0,0),L=rel(TL,(.05,.1,.4)),R=rel(TR,(-.05,.1,.4)))
c.k(18,'sine',A=axec((.5,2.4,18.6),(.10,-.45,.89),(1,0,0))); c.k(30,'io',A=axec((0,-4.2,14.2),(0,.12,1),(1,0,0))); c.k(38,'sine',A=FRONT())
PL=hand((3.3,1.7,8.6),(.35,.55,.70),(-.5,-.75,.2)); PR=hand((-3.3,1.8,8.4),(-.35,.55,.70),(.5,-.75,.2))
c.k(54,'io',L=PL,R=PR,Lp=(.5,.9,-.2),Rp=(-.5,.9,-.2),Lc=curl(.75,24),Rc=curl(.75,24),Hips=(12,0,0),Spine=(10,0,0),Chest=(8,0,0),Neck=(10,0,0),Head=(26,0,0),Jaw=4,root=(0,.9,2.6),flare=flare((14,18,14),(2,4,2),(6,6),0),stiff=1.5,LUL=(-30,0,0),LLL=(58,0,0),RUL=(-22,0,0),RLL=(62,0,0),A=FRONT(-4.3,9.6)); c.k(60,'sine',Head=(29,0,0),Chest=(10,0,0),root=(0,1.0,2.5),A=FRONT(-4.2,9.6))
BL=hand((3.95,2.35,10.5),(.55,.78,.22),(-.2,-.5,.8)); BR=hand((-3.95,2.45,10.1),(-.55,.78,.18),(.2,-.5,.8))
c.k(64,'xo',Hips=(-4,0,0),Spine=(-13,0,0),Chest=(-24,0,0),Neck=(-6,0,0),Head=(-22,0,0),Jaw=36,root=(0,.2,3.2),L=BL,R=BR,Lc=curl([.02,.05,.1,.15],14,12,0),Rc=curl([.02,.05,.1,.15],14,12,0),flare=flare((40,50,40),(18,24,18),(20,20),-8),wind=(0,.95,.12),LUL=(6,-4,0),LLL=(26,0,0),RUL=(16,4,0),RLL=(34,0,0),stiff=1.9); c.k(63,'xo',A=FRONT(-6.0,9.9)); c.k(120,'sine',A=FRONT(-5.7,9.9),wind=(0,.80,.08),root=(0,1.2,3.1),Hips=(2,0,0),Chest=(-20,0,0),Head=(-16,0,0),L=rel(BL,(0,-.1,-.2)),R=rel(BR,(0,-.1,-.2)),Jaw=30,flare=flare((34,44,34),(16,22,16),(18,18),-6))
c.k(129,'co',wind=(0,.05,0),Hips=(12,0,0),Spine=(8,0,0),Chest=(8,0,3),Neck=(8,0,0),Head=(24,-4,3),Jaw=12); c.k(136,'io',root=(0,.7,1.95),flare=flare((3,6,3),(0,3,0),(3,3),0),L=hand((3.4,-.4,6.9),(.25,-.3,-.92),(-.8,-.1,0)),R=hand((-3.3,-.3,6.7),(-.25,-.3,-.92),(.8,-.1,0)),Lc=curl([.2,.26,.32,.4],10,3),Rc=curl([.2,.26,.32,.4],10,3),stiff=1.); c.k(146,'sine',Head=(18,-5,-4),root=(0,.2,2.3))
c.k(126,'io',A=FRONT(-5.0,10.4)); c.k(138,'io',A=axec((.6,-1.6,18.4),(.05,-.3,.95),(1,0,0))); c.k(150,'io',A=pm(HALO,p=HALO['p']+A(0,.4,.6)))
c.tr['spin']=[(0,'lin',0.),(24,'sine',10.),(60,'qi',900.),(120,'lin',900.+13.5*60),(150,'co',2152.),(160,'sine',2160.)]
def q(f,P):
    tremble(f,P,53,61,1.8); w=win(f,62,121,3)
    if w>0: b=np.sin((f-60)*pi2/15); P['Chest']=P['Chest']+w*A(1.6*np.sin(f*1.9)+1.2*b,1.1*np.sin(f*2.3),1.2*np.sin(f*1.7)); P['Head']=P['Head']+w*A(1.8*np.sin(f*2.1),1.5*np.sin(f*1.8),1.8*np.sin(f*2.6)); P['Jaw']+=w*2.5*np.sin(f*2.4); P['root']=P['root']+w*A(.05*np.sin(f*1.8),.10*b,.12*b); P['flare']=P['flare']+w*flare(12*b,7*np.sin((f-63)*pi2/15),5*b,2*b)
c.post+=[drift(160,.05),q]; c.hold(60,('spin',))
# ================================================================ entrance and death
SIT=dict(root=A(0,12.4,14.75),LUL=A(-72,-8,0),LLL=A(70,0,0),LFo=A(20,0,0),RUL=A(-66,8,0),RLL=A(58,0,0),RFo=A(24,0,0)); c=clip('entrance',120,{**I1,**SIT,**dict(Hips=A(4,0,0),Spine=A(10,1,0),Chest=A(12,-1,2),Neck=A(14,0,0),Head=A(26,6,6),rx=-52.,flare=flare(0,(0,-6,0)))},endbase=I1); EV['entrance']=dict(warn=None,on=None,off=None,shake=[]); c.settle=16
c.lag.update(Hips=-2,Spine=-1,Chest=0); st=c.base
c.k(28,'sine',Neck=st['Neck'],Head=st['Head']); c.k(48,'io',Neck=(2,0,0),Head=(-2,5,4)); c.k(50,'lin',Hips=(4,0,0),Spine=(10,1,0),Chest=(12,-1,2),**SIT,rx=-52.); c.k(56,'sine',root=(0,12.0,14.9)); c.k(60,'sine',Hips=(16,0,0),Spine=(8,0,0),Chest=(8,-1,2),root=(0,10.4,14.8),LUL=(-40,0,0),LLL=(50,0,0),RUL=(-34,0,0),RLL=(44,0,0),rx=-24)
c.tr['root'].append((80,'lin',A(0,0,1.))); c.k(68,'sine',Hips=(0,0,0),Spine=(0,1,0),Chest=(-2,-1.5,2),rx=0,LUL=(-3,0,0),LLL=(5,0,0),LFo=(52,0,0),RUL=(2,0,0),RLL=(4,0,0),RFo=(48,0,0),Head=(4,5,4)); c.k(84,'xo',Hips=(3,0,0),Chest=(3,-1.5,2),Head=(10,5,6)); c.k(100,'io',Hips=(-1,0,0),Chest=(-2,-1.5,2),Head=(-4,5,10))
def q(f,P):
    if 60<f<80: u=(f-60)/20; P['root']=A(0,10.4*(1-u)**1.35,14.8-13.8*(u**1.75))
    elif 80<=f<112: P['root']=A(0,0,1+.07*np.sin((f-80)*.33)*np.exp(-(f-80)/9))
c.post.append(q)
c=clip('death',150,I2,end=False); EV['death']=dict(warn=None,on=None,off=None,shake=[(52,.2,8),(80,.3,10)])
HO=[hand((3.9,-1.8,9.6),(.45,-.80,.35),(-.3,-.4,.85)),hand((-3.8,-1.5,9.1),(-.5,-.78,.25),(.3,-.4,.85))]
c.k(4,'xo',L=HO[0],R=HO[1],Chest=(-16,3,-4),Head=(-10,8,-12),Jaw=26,Hips=(0,0,0),Lc=curl([0,.05,.1,.15],10,14,0),Rc=curl([0,.05,.1,.15],10,14,0)); c.k(29,'sine',Chest=(-14,3,-4),Head=(-7,8,-12),Jaw=20)
for i,f in enumerate((30,40,50,60,70)): z=3-1.05*(i+1)+(0 if i<4 else .1); c.k(f,'sine',root=(0,0,3-1.05*i+(.12 if i else 0))); c.k(f+5,'qi',root=(0,0,z-.12),Chest=(-6+6*i,(5,-5,4,-3,1)[i],(-8,7,-5,3,0)[i]),Head=(4+5*i,(-9,10,-6,5,2)[i],(-6,8,-5,4,0)[i]),flare=flare(12-3*i,5-i,(10-3*i,10-3*i),0))
c.k(80,'ci',**KN); c.k(84,'qo',root=(0,0,-2.97),Hips=(9,0,0),Spine=(12,0,0),Chest=(17,2,0),Neck=(10,0,0),Head=(24,4,2),Jaw=10); c.k(92,'sine',root=(0,0,-2.86),Chest=(13,2,0),Head=(22,4,2),Jaw=12)
c.k(35,'qi',R=hand((-3.7,-.7,7.2),(-.3,-.5,-.8),(.6,-.4,.3)),Rc=G2); c.k(45,'qi',L=hand((3.7,-.8,7.4),(.3,-.5,-.8),(-.6,-.4,.3)),Lc=G2); c.k(82,'io',L=DEAD,R=DR,Lp=(.5,1,.1),Rp=(-.5,1,.1))
DL=lay((4.6,6.6,0),(-.86,.50,-.02),(.50,.86,0),.10); c.k(39,'sine',A=pm(HALO,p=HALO['p']+A(.1,.5,-2.0))); c.k(44,'sine',A=axec((1.2,5.2,10.6),(-.25,.25,.93),(.95,.2,.2),'world')); c.k(53,'qi',A=axe(DL['p']+A(0,0,.2),(-.86,.5,.08),DL['e'],'world')); c.k(57,'qo',A=axe(DL['p']+A(0,0,.5),(-.86,.5,-.02),DL['e']+A(0,0,.12),'world')); c.k(62,'qi',A=DL)
c.k(97,'xo',Jaw=0.); c.k(95,'sine',Neck=(10,0,0)); c.k(108,'io',Head=(-9,0,0),Neck=(-4,0,0),Chest=(3,0,0),Spine=(4,0,0),Hips=(3,0,0)); c.k(119,'sine',Head=(-7,2,0)); c.k(122,'xo',Head=(-3,-5,3)); c.k(135,'qi',root=(0,0,-7.6),Chest=(9,0,0),Head=(4,-3,2),flare=flare(16,20,0))
CR=A(0,.0,12.72)
def fix(f,L,M):                                                  # from 135 only the crown is left: it drops, bounces, rolls on its rim and falls flat
    if f<135: return
    if not hasattr(fix,'a'): fix.a=ap(M['Head'],CR); fix.R=M['Head'][:3,:3].copy()
    z0=fix.a[2]; t=(f-135)/60; g=196.; T=np.sqrt(2*(z0-.25)/g)
    if t<T: z=z0-.5*g*t*t; a=8*t/T; y=-.35*t/T
    else:
        s=t-T; v1=9.; t1=2*v1/g; u=cl((s-t1)/.05); z=.25+(v1*s-.5*g*s*s if s<t1 else .10*(1-u)); a=8+16*np.sin(np.pi*cl(s/t1)) if s<t1 else 8*(1-u); y=-.35-.9*cl(s/.12)
    R=Ro.from_euler('xyz',[a,-a*.5,20*cl(t/.2)],degrees=True).as_matrix(); z=max(z-.22,.98*np.sin(np.radians(abs(a))*1.1)+.03); M['Head']=T4(R,fix.a*[1,1,0]+A(0,y,z)-R@CR); L['Head']=np.linalg.inv(M['Neck'])@M['Head']; M['Jaw']=M['Head']@L['Jaw']
c.fix=fix
c.post.append(lambda f,P: tremble(f,P,1,29,.7))
# --- hits: only neck, head and jaw move, so they lie on top of any other move
HB=('Neck','Head','Jaw')
def hit(f,p2):
    d=np.exp(-f/4.5)*np.sin(f*(.95 if p2 else .62)+.0001)*(1-E['io'](cl((f-9)/7))); d0=E['xo'](cl(f/3))*np.exp(-f/5)*(1-E['io'](cl((f-9)/7))); return dict(Neck=(-2*d0,0,-1.5*d0),Head=(-2*d0-1*d,3*d,-6*d0-2.5*d),Jaw=(0,0,0)) if not p2 else dict(Neck=(-3*d0,0,2*d0),Head=(-5*d0+2*d,4*d,7*d0+3*d),Jaw=(13*abs(d)+5*d0,0,5*d))
# ================================================================ bake
LOOPS=('idle1','glide','idle2','fly'); ORDER=['entrance','idle1','glide','flick','cut','spears','change','idle2','fly','slam','storm','light','death']
def bakeall(names=None):
    names=names or ORDER; O.clear()
    for n in('idle1','idle2',*names):
        if n in O: continue
        c=C[n]
        if c.loop: O[n],CL[n]=bake(c)
        elif n=='entrance': O[n]=bake(c,O['idle1'][0])
        elif n=='change': O[n]=bake(c,O['idle2'][0],CL['idle1'])
        else: b='idle1' if n in('flick','cut','spears') else 'idle2'; O[n]=bake(c,O[b][0],CL[b])
    return O
def quat(m): x,y,z,w=Ro.from_matrix(m).as_quat().T; return np.stack([x,z,-y,w],-1)          # Blender axes to web axes
TIPS=dict(tip=('Axe',AX['g']+AX['d']*9.7),cen=('Axe',AX['g']+AX['d']*HEADT),e1=('Axe',AX['g']+AX['d']*HEADT+AX['e']*2.45),e2=('Axe',AX['g']+AX['d']*HEADT-AX['e']*2.45),grip=('Axe',AX['g']),butt=('Axe',AX['g']+AX['d']*BUTT),fl=('LeftMiddle2',FP['Left'][1][2]),lh=('LeftHand',np.mean([p[0] for p in FP['Left'][:4]],0)),rh=('RightHand',np.mean([p[0] for p in FP['Right'][:4]],0)),eyeL=('Head',A(.35,-.55,12.36)),eyeR=('Head',A(-.35,-.55,12.36)),mouth=('Head',A(0,-.8,11.75)),chest=('Chest',A(0,-1.1,9.5)),heart=('Chest',A(0,-.2,9.3)),crown=('Head',A(0,0,13.2)),kneeL=('LeftLowerLeg',H['LeftLowerLeg']+A(0,-.35,0)),kneeR=('RightLowerLeg',H['RightLowerLeg']+A(0,-.35,0)),cbL=('CoatLeft2',DY['CoatLeft2']['t']),cbB=('CoatBack2',DY['CoatBack2']['t']),cbR=('CoatRight2',DY['CoatRight2']['t']),footL=('LeftFoot',H['LeftToes']),footR=('RightFoot',H['RightToes']),slL=('LeftSleeve',DY['LeftSleeve']['t']),slR=('RightSleeve',DY['RightSleeve']['t']))
TB=('Root','Axe','Head')
def write():
    J=dict(bones=N,parent=[PAR[n] for n in N],rest={n:[round(float(x),5) for x in (H[n]-(H[PAR[n]] if PAR[n] else 0))[[0,2,1]]*[1,1,-1]] for n in N},clips={},ev=EV)
    for n in ORDER:
        F=O[n]; Q=np.stack([quat(np.stack([l[b][:3,:3] for l in F])) for b in N],1)
        for i in range(1,len(Q)): s=(Q[i]*Q[i-1]).sum(-1)<0; Q[i][s]*=-1
        t=np.stack([[ap(l[b],H[b])-H[b] for b in TB] for l in F]); t=np.stack([t[...,0],t[...,2],-t[...,1]],-1); Ms=[fk(l) for l in F]; w=lambda v:(v[0],v[2],-v[1])
        J['clips'][n]=dict(n=len(F),loop=n in LOOPS,q=base64.b64encode((Q*32767).round().astype('<i2').tobytes()).decode(),t=base64.b64encode(t.astype('<f4').tobytes()).decode(),tips={k:[round(float(c),2) for M in Ms for c in w(ap(M[b],p))] for k,(b,p) in TIPS.items()})
    for nm,p2 in(('hit1',0),('hit2',1)): J['clips'][nm]=dict(n=17,add=1,**{b:[[round(float(x),5) for x in quat(eul(hit(f,p2)[b])[None])[0]] for f in range(17)] for b in HB})
    J['tbones']=TB; os.makedirs(r.D+'preview',exist_ok=True); json.dump(J,open(r.D+'preview/motion.json','w'),separators=(',',':')); print({k:len(v) for k,v in O.items()},os.path.getsize(r.D+'preview/motion.json')//1024,'KB')
if __name__=='__main__': bakeall(); write()
