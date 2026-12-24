"""All moves of Voidheart. 60 frames a second. python3 anim_moves.py -> preview/motion.json"""
import sys,os,json,base64; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from anim_core import *
pi2=2*np.pi; osc=lambda f,n,k=1,ph=0.: np.sin(pi2*(f*k/n)+ph); win=lambda f,a,b,e=6: cl((f-a)/e)*cl((b-f)/e); ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(cl((x-a)/(b-a))); EP=rp('Left')
def pm(k,**o): q=dict(k); q.update(o); return q
def sh(k,*d): return pm(k,p=k['p']+A(*d))
# ---------- the pose every move starts and ends on: heavy, hunched, claws half open
CLAW=curl([.20,.24,.30,.36],24,6); FIST=curl(1.0,0,0,.9); OPEN=curl([.02,.0,.02,.06],16,12,.0); RAKE=curl([.10,.12,.14,.20],38,9,.35)
IL=hand((6.25,-2.1,5.75),(.10,-.42,-.90),(-.80,.52,-.30)); IR=hand((-6.05,-1.5,5.55),(-.12,-.34,-.93),(.84,.45,-.28))
I0=dict(root=A(0,0,-.42),turn=0.,Hips=A(9,0,-3),Spine=A(5,0,2),Chest=A(7,-1,4),Neck=A(-3,0,0),Head=A(-10,2,-3),Jaw=3.,jz=0.,L=IL,R=IR,Lp=A(.75,.75,.1),Rp=A(-.75,.75,.1),Lc=CLAW,Rc=CLAW,LF=(.55,-.75,8.),RF=(-.50,.70,-14.),LA=np.zeros(6),RA=np.zeros(6))
C={}; O={}; EV={}
def clip(name,n,base=None,**k):
    c=Clip(name,n,base or I0,**k); C[name]=c; c.lag.update(LA=0,RA=0,root=0,turn=-4)
    def air(f,P):
        for q in 'LR': a=P[q+'A']; F=P[q+'F']; F['x']+=a[0]; F['y']+=a[1]; F['z']+=a[2]; F['pitch']+=a[3]; F['toe']+=a[4]; F['yaw']+=a[5]
    c.post.append(air); return c
def tremble(f,P,a,b,k=1.):
    w=win(f,a,b,4)*k
    if w>0: P['Chest']=P['Chest']+w*A(.6*np.sin(f*2.3),.4*np.sin(f*2.9+1),.4*np.sin(f*2.6)); P['Head']=P['Head']+w*A(.8*np.sin(f*2.7+2),.6*np.sin(f*2.1),.5*np.sin(f*2.45)); P['Jaw']+=w*1.2*np.sin(f*1.9)
def shiver(P,k,f):
    for h,o in(('L',0),('R',2.)): a,b,u=P[h]; d=A(.05*np.sin(f*2.2+o),.05*np.sin(f*2.7+o),.05*np.sin(f*2.4+1+o))*k; P[h]=(sh(a,*d),sh(b,*d),u)
def dig(a,k=.45):
    return lambda f,P: P.__setitem__('dig',.08+k*win(f,a,a+34,4)) if f>=a else None
def drift(n):
    """breath under every attack, so no hold is frozen"""
    def q(f,P): u=np.sin(np.pi*cl(f/n)); P['Chest']=P['Chest']+u*A(.7*np.sin(f*.11),.4*np.sin(f*.07),.4*np.sin(f*.06)); P['Head']=P['Head']+u*A(.8*np.sin(f*.09+1),.6*np.sin(f*.07+1),.9*np.sin(f*.06))
    return q
# ================================================================ loops
c=clip('idle',200,loop=True); c.lag={}
def q(f,P):
    s=lambda k=1,ph=0.: osc(f,200,k,ph)-np.sin(ph); br=s(2,-.6); tw=lambda a,n: np.exp(-((f-a)/n)**2)
    P['root']=P['root']+A(.16*s(),0,-.07*s(2,.5)); P['Hips']=P['Hips']+A(.5*br,.9*s(),.8*s(1,.4)); P['Spine']=P['Spine']+A(-.9*br,-.4*s(),0); P['Chest']=P['Chest']+A(-1.9*br,-.5*s(),1.0*s(1,-.4)); P['Neck']=P['Neck']+A(.9*br,0,0)
    P['Head']=P['Head']+A(1.4*br-3.5*tw(140,5)+2.5*tw(150,6),1.6*s(1,.8)+6*tw(141,4)-3*tw(150,5),4.5*s(1,-.5)-7*tw(141,5)+3*tw(151,6)); P['Jaw']=P['Jaw']+1.6*br+6*tw(143,6)
    for h,o in(('L',1),('R',-1)): k=P[h][0]; P[h]=(sh(k,o*.10*br,-.10*s(1,.9*o),.17*s(2,-1.2)),)*2+(0.,)
    for h,p in(('Lc',0.),('Rc',2.2)):
        t=lambda a: np.sin(np.pi*cl((f-a)/26))**2; v=P[h].copy()
        for i in range(4): e=t((96 if h=='Lc' else 22)+4*(3-i)); v[2*i]+=15*e; v[2*i+1]+=26*e
        v[10]-=4*t(100 if h=='Lc' else 26); P[h]=v
c.post.append(q)
def gait(n,D,st,lift,W,hs,rl):
    """feet of a loop: planted for the share st of the cycle while the ground runs back under them, then swung forward"""
    def foot(P,h,f,ph):
        u=(f/n+ph)%1.; o=1 if h=='L' else -1; L=D*st
        if u<st: v=u/st; y=-L/2+L*v; z=0.; pi=hs*(1-ss(0,.16,v))*-1+rl*ss(.62,1,v)**1.5; to=0.
        else: v=(u-st)/(1-st); y=L/2-L*(v+ .0*np.sin(pi2*v))-.10*L*np.sin(pi2*v); z=lift*np.sin(np.pi*v**.85)**1.1; pi=rl*(1-ss(0,.55,v))+.5*rl*np.sin(np.pi*v)*(1-v)-hs*ss(.6,1,v); to=16*np.sin(np.pi*v)
        P[h+'F']=dict(x=o*W,y=y,yaw=o*7.,z=z,pitch=pi,toe=to)
    return foot
WALK=dict(n=84,D=11.2); c=clip('walk',84,loop=True); c.lag={}; gw=gait(84,WALK['D'],.62,1.35,.10,12,34)
def q(f,P):
    s=lambda k=1,ph=0.: osc(f,84,k,ph); gw(P,'L',f,0.); gw(P,'R',f,.5)           # left foot lands at 0, right at 42
    P['root']=A(.52*s(1,-.35),.12*s(2,.4),-.62-.24*np.cos(pi2*2*f/84-.55)); P['Hips']=A(11+1.5*s(2,.8),-3.0*s(1,-.3),-9*np.cos(pi2*f/84)); P['Spine']=A(5,1.5*s(1,-.3),5*np.cos(pi2*f/84-.2)); P['Chest']=A(7+1.8*s(2,-.2),2.4*s(1,-.5),13*np.cos(pi2*f/84-.35)); P['Neck']=A(-3,0,-4*np.cos(pi2*f/84-.5)); P['Head']=A(-11-2.2*s(2,-.9),1.5*s(1,-1.2),-5*np.cos(pi2*f/84-.6)); P['Jaw']=4+2.5*s(2,-1.4)
    for h,o,k in(('L',1,IL),('R',-1,IR)): w=o*np.cos(pi2*f/84-.55); w2=o*np.cos(pi2*f/84-1.0); K=pm(k,p=A(o*(6.1-.35*w),-1.7+2.6*w,5.7+.55*w*w-.15*w),f=nz(A(o*.10,-.40+.42*w2,-.9)),n=k['n']); P[h]=(K,)*2+(0.,); P[h+'c']=CLAW+6*w2*A([1,1.4]*4+[.4,.4,0])
c.post.append(q)
RUN=dict(n=44,D=20.5); c=clip('run',44,loop=True); c.lag={}; gr=gait(44,RUN['D'],.36,2.7,-.15,4,52)
def q(f,P):
    s=lambda k=1,ph=0.: osc(f,44,k,ph); gr(P,'L',f,0.); gr(P,'R',f,.5); c_=lambda p: np.cos(pi2*f/44-p)
    P['root']=A(.35*s(1,-.2),0,-.95-.50*np.cos(pi2*2*f/44-1.05)); P['Hips']=A(25+3*s(2,.3),-3.5*s(1,-.2),-13*c_(.1)); P['Spine']=A(9,2*s(),7*c_(.3)); P['Chest']=A(9+3.5*s(2,-.8),3*s(1,-.4),19*c_(.4)); P['Neck']=A(-12,0,-5*c_(.5)); P['Head']=A(-24-3.5*s(2,-1.4),2*s(1,-1),-8*c_(.6)); P['Jaw']=9+5*s(2,-1.8)
    for h,o,k in(('L',1,IL),('R',-1,IR)): w=o*c_(.5); w2=o*c_(.95); K=hand((o*(6.3-.9*w*(w<0)),-3.4+4.6*w,7.0+1.5*w*w-1.1*w),(o*.05,-.55+.6*w2,-.75),k['n']); P[h]=(K,)*2+(0.,); P[h+'c']=curl([.42,.46,.5,.55],18,2)+8*w2*A([1,1.4]*4+[.4,.4,0]); P[h+'p']=A(o*.75,.8,.1)
c.post.append(q)
# ================================================================ claw swipes: right, left, both
c=clip('swipe',122); EV['swipe']=dict(warn=8,hits=[(26,32),(49,55),(79,85)],shake=[(28,.18,6),(51,.18,6),(81,.4,10)])
RW=hand((-7.6,3.2,13.2),(-.35,.35,.87),(.35,-.93,.1)); RM=hand((-3.4,-8.6,10.2),(.15,-.97,.05),(.80,-.1,-.55)); RE=hand((4.4,-5.2,5.0),(.86,-.35,-.35),(.25,.75,-.6)); GL=hand((6.4,-3.0,8.6),(-.1,-.75,.55),(-.80,-.35,-.4)); LG=mir(GL)
c.k(8,'sine',root=(0,.25,-.65),Chest=(4,0,8)); c.k(20,'io',root=(-.5,.7,-.9),Hips=(4,0,-16),Spine=(3,2,-8),Chest=(-2,5,-30),Neck=(0,0,14),Head=(-6,-4,26),R=RW,Rp=(-.8,.5,-.4),Rc=RAKE,L=GL,Lc=OPEN,Jaw=8)
c.hold(23); c.step('Left',14,26,.75,-2.7,14,1.0); c.k(24,'sine',root=(-.5,.6,-.95)); c.k(28,'qi',root=(.2,-1.5,-1.15),Hips=(17,0,8),Spine=(8,0,6),Chest=(14,-3,14),Neck=(-6,0,-6),Head=(-16,2,-12),R=RM,Rp=(-.9,.3,.3),Jaw=20)
c.k(33,'qo',Hips=(18,2,16),Spine=(9,-2,11),Chest=(15,-7,32),Neck=(-6,2,-14),Head=(-14,5,-28),R=RE,Rp=(-.7,-.1,.7),L=hand((7.3,2.6,12.6),(.35,.35,.87),(-.35,-.93,.1)),Lp=(.8,.5,-.4),Lc=RAKE,root=(.4,-1.8,-1.2))
c.k(43,'sine',Chest=(6,-5,35),Head=(-10,4,-32),Hips=(10,1,18),L=mir(RW),root=(.5,-1.6,-1.0),Jaw=10); c.hold(46); c.step('Right',38,49,-.8,-3.0,-14,1.0)
c.k(47,'sine',root=(.5,-1.7,-1.05)); c.k(51,'qi',root=(-.2,-3.5,-1.25),Hips=(18,0,-8),Spine=(8,0,-6),Chest=(15,3,-14),Neck=(-6,0,6),Head=(-16,-2,12),L=mir(RM),Lp=(.9,.3,.3),Jaw=20)
c.k(56,'qo',Hips=(19,-2,-14),Spine=(9,2,-10),Chest=(16,6,-28),Neck=(-6,-2,12),Head=(-14,-4,24),L=mir(RE),Lp=(.7,-.1,.7),R=hand((-6.8,-1.0,9.6),(-.3,-.3,.9),(.4,-.9,0)),Rp=(-.8,.5,-.2),root=(-.4,-3.7,-1.3))
UPL=hand((3.6,-1.2,19.4),(-.12,.10,.98),(-.15,-.98,.12)); c.k(70,'io',root=(0,-2.7,-.2),Hips=(0,0,0),Spine=(-6,0,0),Chest=(-15,0,0),Neck=(4,0,0),Head=(4,0,0),L=UPL,R=mir(UPL),Lp=(.9,-.1,0),Rp=(-.9,-.1,0),Lc=RAKE,Rc=RAKE,Jaw=14); c.k(74,'sine',root=(0,-2.4,-.05),Chest=(-18,0,0),Spine=(-7,0,0)); c.hold(76)
c.step('Left',66,79,.7,-5.6,12,1.5); DM=hand((3.9,-8.9,10.6),(.02,-.95,-.25),(-.25,-.25,-.93)); DE=hand((6.9,-5.2,3.4),(.35,-.55,-.75),(-.35,.55,-.75))
c.k(77,'sine',root=(0,-2.6,-.1)); c.k(81,'qi',root=(0,-5.0,-1.9),Hips=(28,0,0),Spine=(13,0,0),Chest=(17,0,0),Neck=(-10,0,0),Head=(-24,0,0),L=DM,R=mir(DM),Lp=(.95,.2,.2),Rp=(-.95,.2,.2),Jaw=26); c.k(86,'qo',L=DE,R=mir(DE),Hips=(31,0,0),Chest=(19,0,0),root=(0,-5.3,-2.2),Head=(-27,0,0)); c.k(95,'sine',root=(0,-4.9,-1.9),Hips=(27,0,0),Chest=(16,0,0),Head=(-24,3,4),Jaw=14)
c.step('Left',94,107,.55,-.75,8,1.0); c.step('Right',105,118,-.5,.70,-14,.8); c.post.append(drift(122)); c.fin=8
# ================================================================ two fists into the ground
c=clip('smash',116); EV['smash']=dict(warn=8,hits=[(46,52)],shake=[(46,.75,20)])
U1=hand((1.15,.9,19.2),(-.10,.55,.80),(-1,0,-.1)); HM=hand((1.10,-8.4,13.8),(-.12,-.95,.25),(-1,0,0)); HD=hand((1.05,-9.6,1.75),(-.10,-.80,-.55),(-1,.05,0)); GR=hand((1.3,-5.0,8.4),(-.3,-.6,.7),(-.95,-.3,0))
c.k(9,'sine',root=(0,-.3,-1.2),Hips=(16,0,0),Spine=(8,0,0),Chest=(11,0,0),Head=(-16,0,0)); c.k(18,'io',L=GR,R=mir(GR),Lp=(.95,.1,-.1),Rp=(-.95,.1,-.1),Lc=FIST,Rc=FIST,root=(0,-.1,-.8)); c.k(34,'io',L=U1,R=mir(U1),Lp=(.9,-.45,.2),Rp=(-.9,-.45,.2),root=(0,.9,.05),Hips=(-6,0,0),Spine=(-9,0,0),Chest=(-20,0,0),Neck=(6,0,0),Head=(10,0,0),Jaw=12)
c.k(39,'sine',root=(0,1.1,.12),Hips=(-8,0,0),Chest=(-23,0,0),L=sh(U1,0,.6,-.5),R=sh(mir(U1),0,.6,-.5),Jaw=18); c.hold(40); c.step('Left',28,42,1.0,-2.6,12,1.9); c.step('Right',14,26,-1.0,1.0,-16,.7)
c.k(43.5,'qi',L=HM,R=mir(HM),root=(0,-1.4,-.9),Hips=(14,0,0),Spine=(4,0,0),Chest=(2,0,0),Neck=(-6,0,0),Head=(-14,0,0),Lp=(.95,.1,.1),Rp=(-.95,.1,.1),Jaw=26); c.k(46,'lin',L=HD,R=mir(HD),root=(0,-2.7,-2.55),Hips=(40,0,0),Spine=(17,0,0),Chest=(21,0,0),Neck=(-14,0,0),Head=(-34,0,0))
c.k(49,'qo',L=sh(HD,.15,.1,-.25),R=sh(mir(HD),-.15,.1,-.25),root=(0,-2.8,-2.95),Hips=(43,0,0),Chest=(24,0,0),Head=(-30,0,0)); c.k(55,'sine',root=(0,-2.7,-2.6),Hips=(40,0,0),Chest=(20,0,0),Head=(-36,0,0),Jaw=16); c.k(66,'sine',root=(0,-2.6,-2.5),Chest=(19,0,2),Head=(-37,2,-4),L=sh(HD,.2,.15,0),R=sh(mir(HD),-.2,.15,0))
c.k(84,'io',root=(0,-1.2,-1.3),Hips=(18,0,-2),Spine=(8,0,0),Chest=(8,-2,4),Neck=(-6,0,0),Head=(-14,3,-4),L=sh(IL,.3,-2.2,.3),R=sh(IR,-.3,-2.4,.4),Lc=CLAW,Rc=CLAW,Jaw=6); c.step('Left',80,94,.55,-.75,8,1.0); c.step('Right',95,107,-.5,.7,-14,.6); c.post.append(drift(116)); c.post.append(dig(46))
# ================================================================ leap slam: 18 studs forward, lands with both fists
LEAP=18.; c=clip('leap',134); EV['leap']=dict(warn=8,hits=[(68,74)],shake=[(68,1.0,26)]); c.trav=lambda f: LEAP*(lambda u: u+ .06*np.sin(np.pi*u)*0)(cl((f-28)/38))
B1=hand((6.6,2.8,5.4),(.25,.45,-.85),(-.8,.1,-.55)); UP2=hand((2.4,-.6,19.6),(-.15,.30,.94),(-.9,-.4,0))
c.k(10,'sine',root=(0,.2,-1.4),Hips=(20,0,0),Chest=(12,0,0),Head=(-20,0,0)); c.k(20,'io',root=(0,.5,-3.0),Hips=(38,0,0),Spine=(14,0,0),Chest=(16,0,0),Neck=(-16,0,0),Head=(-36,0,0),L=B1,R=mir(B1),Lp=(.6,.8,.3),Rp=(-.6,.8,.3),Lc=FIST,Rc=FIST,Jaw=10); c.k(25,'sine',root=(0,.4,-3.2)); c.hold(26)
def q(f,P):                                                      # the flight: a true throw, 13 studs high
    if 28<=f<=66: u=(f-28)/38; P['root']=P['root']+A(0,0,4*13.*u*(1-u))
    for h in 'LR':
        F=P[h+'F']
        if f>28: F['y']+=-LEAP*cl((f-28)/38); F['z']+=(4*13.*(lambda u:u*(1-u))(cl((f-28)/38)))
c.post.append(q)
c.k(29,'qi',root=(0,-.7,.55),Hips=(24,0,0),Spine=(2,0,0),Chest=(-4,0,0),Neck=(-6,0,0),Head=(-20,0,0),LA=(0,0,0,34,0,0),RA=(0,0,0,38,0,0)); c.k(34,'qo',L=hand((6.8,1.0,9.0),(.3,.2,-.9),(-.8,0,-.5)),R=hand((-6.8,1.0,9.0),(-.3,.2,-.9),(.8,0,-.5)),LA=(0,1.2,.6,46,24,0),RA=(0,1.6,.5,52,28,0),root=(0,-.4,.4)); c.k(48,'io',L=UP2,R=mir(UP2),Lp=(.9,-.4,.2),Rp=(-.9,-.4,.2),Hips=(-6,0,0),Spine=(-9,0,0),Chest=(-22,0,0),Neck=(6,0,0),Head=(6,0,0),Jaw=22,root=(0,0,.2),LA=(.3,-.8,2.6,26,6,0),RA=(-.3,.3,2.2,34,6,0)); c.k(57,'sine',Chest=(-25,0,0),LA=(.4,-1.6,2.4,14,8,0),RA=(-.4,-.9,2.0,20,8,0)); 
c.k(59,'sine',L=sh(UP2,0,.5,-.3),R=sh(mir(UP2),0,.5,-.3)); LD=hand((2.6,-8.2,1.7),(-.05,-.80,-.55),(-.95,.1,0)); c.k(64,'qi',L=hand((2.4,-8.6,12.0),(-.1,-.97,.1),(-.95,0,0)),R=hand((-2.4,-8.6,12.0),(.1,-.97,.1),(.95,0,0)),Lp=(.95,.1,.1),Rp=(-.95,.1,.1),Hips=(20,0,0),Spine=(6,0,0),Chest=(4,0,0),Neck=(-8,0,0),Head=(-18,0,0),LA=(.7,-1.0,.3,-6,8,6),RA=(-.7,-.6,.3,-4,8,-6),root=(0,-.4,-.3)); c.k(66,'lin',LA=(.7,-.9,0,0,0,6),RA=(-.7,-.5,0,0,0,-6)); c.k(68,'qi',L=LD,R=mir(LD),Hips=(44,0,0),Spine=(17,0,0),Chest=(22,0,0),Neck=(-16,0,0),Head=(-36,0,0),root=(0,-1.7,-3.3),Jaw=28)
c.k(71,'qo',root=(0,-1.8,-3.75),Hips=(47,0,0),Chest=(24,0,0),L=sh(LD,.2,.1,-.2),R=sh(mir(LD),-.2,.1,-.2)); c.k(79,'sine',root=(0,-1.7,-3.3),Hips=(43,0,0),Head=(-40,0,0),Jaw=18); c.k(92,'sine',Chest=(19,0,-3),Head=(-41,-2,5),root=(0,-1.6,-3.2)); c.k(110,'io',root=(0,-.6,-1.2),Hips=(16,0,-2),Spine=(8,0,0),Chest=(9,-1,4),Neck=(-6,0,0),Head=(-14,2,-3),L=sh(IL,.2,-1.4,.3),R=sh(IR,-.2,-1.4,.3),Lc=CLAW,Rc=CLAW,Lp=I0['Lp'],Rp=I0['Rp'],Jaw=6)
def q(f,P):                                                      # wide landing stance goes back to the idle stance in two short steps
    for h,a,b in(('L',96,109),('R',110,123)):
        if f>66: F=P[h+'F']; w=P[h+'A']; u=cl((f-a)/(b-a)); F['z']+=.8*np.sin(np.pi*u); F['pitch']+=22*np.sin(np.pi*u)*(1-u)
c.k(96,'lin',LA=(.7,-.9,0,0,0,6)); c.k(109,'io',LA=np.zeros(6)); c.k(110,'lin',RA=(-.7,-.5,0,0,0,-6)); c.k(123,'io',RA=np.zeros(6)); c.post.append(q); c.post.append(drift(134)); c.post.append(dig(68))
# ================================================================ charge on all fours: 24 studs, ends in a ram with the mask
CH=24.; c=clip('charge',150); EV['charge']=dict(warn=8,hits=[(48,94)],shake=[(56,.2,6),(74,.25,6),(87,.7,16)])
def tr(f):                                                       # speeds up, runs, brakes in the sand
    V=lambda x: 0. if x<44 else min(1.,(x-44)/8) if x<90 else max(0.,1-(x-90)/14)
    return CH*sum(V(x+.5) for x in range(int(f)))/TOT+(CH*V(int(f)+.5)*(f-int(f))/TOT)
TOT=1.; TOT=sum((0. if x<44 else min(1.,(x+.5-44)/8) if x<90 else max(0.,1-(x+.5-90)/14)) for x in range(200)); TRV=[tr(i) for i in range(152)]; c.trav=lambda f: TRV[int(f)]
KN=lambda o,x,y,z=1.55: hand((o*x,y,z),(o*-.05,-.30,-.95),(o*-.35,.92,-.2),'world')
KF=curl([.72,.75,.78,.8],10,0,.5)
c.k(10,'sine',root=(0,.1,-1.0),Hips=(18,0,0),Head=(-18,0,0),Jaw=8); c.k(24,'io',root=(0,.3,-2.5),Hips=(46,0,0),Spine=(14,0,0),Chest=(12,0,0),Neck=(-16,0,0),Head=(-42,0,0),L=KN(1,4.2,-6.6),R=KN(-1,4.2,-6.0),Lc=KF,Rc=KF,Jaw=16)
c.k(28,'sine',R=hand((-4.4,-7.4,2.7),(.05,-.75,-.6),(.35,.75,-.5),'world'),Rc=RAKE); c.k(35,'io',R=KN(-1,4.4,-4.6,1.35),root=(0,.8,-2.6),Hips=(42,0,-5),Chest=(8,0,-6),Head=(-38,0,8)); c.k(38,'sine',root=(0,1.0,-2.9),Hips=(43,0,0),Chest=(9,0,0),Head=(-40,0,0),Rc=KF); c.hold(42)
# gallop: hands land, feet land beside them, long push
def q(f,P):
    if 42<f<100:
        w=win(f,42,96,5); p=(f-46)/22.; s=np.sin(pi2*p); k=np.cos(pi2*p)
        P['root']=P['root']+w*A(0,0,.9+1.05*s); P['Hips']=P['Hips']+w*A(-4-13*k,0,0); P['Chest']=P['Chest']+w*A(-9*np.cos(pi2*p-.5),0,0); P['Head']=P['Head']+w*A(15*k,0,0); P['Jaw']+=w*(6+5*s)
c.post.append(q); 
def hop(c,side,K): 
    for a,b,y in K: c.step(side,a,b,(.75 if side=='Left' else -.75),y,0.,2.2,roll=1.5)
hop(c,'Left',[(46,60,-9.2),(68,81,-20.0)]); hop(c,'Right',[(48,62,-8.4),(70,83,-19.0)]); c.step('Left',84,92,1.0,-24.6,10,.7); c.step('Right',86,97,-1.0,-22.6,-14,.6)
HS=dict(L=[(24,1,4.2,-6.6),(44,56,3.6,-15.2),(64,77,3.6,-27.0)],R=[(24,1,4.4,-4.6),(42,54,3.6,-14.0),(62,75,3.6,-26.0)])
def q(f,P):
    if 42<=f<=84:
        for h,o in(('L',1),('R',-1)):
            x,y=(4.2,-6.6) if h=='L' else (4.4,-4.6); z=1.55; lf=0.
            for a,b,X,Y in HS[h][1:]:
                if f>a: u=cl((f-a)/(b-a)); v=E['io'](u); x+=(X-x)*v; y+=(Y-y)*v; lf=np.sin(np.pi*u); z=1.55+3.6*lf**1.1
            k=pm(KN(o,x,y,z),f=nz(A(o*-.05,-.30-.9*lf*1,-.95+.5*lf))); P[h]=(k,k,0.)
c.post.append(q)
RL=hand((7.4,1.8,8.6),(.55,.35,-.72),(-.55,-.2,-.8)); c.k(83,'lin',L=KN(1,3.6,-27.),R=KN(-1,3.6,-26.)); c.k(82,'sine',Hips=(42,0,0),Head=(-47,0,0)); c.k(89,'qi',root=(0,-2.6,-1.7),Hips=(36,0,0),Spine=(18,0,0),Chest=(20,0,0),Neck=(2,0,0),Head=(-36,0,0),L=RL,R=mir(RL),Lc=OPEN,Rc=OPEN,Lp=(.7,.7,.2),Rp=(-.7,.7,.2),Jaw=6); c.k(94,'qo',Neck=(-20,0,0),Head=(-48,0,0),Chest=(2,0,0),Spine=(4,0,0),Hips=(28,0,0),Jaw=28,root=(0,-1.6,-1.9),L=sh(RL,.2,.6,1.),R=sh(mir(RL),-.2,.6,1.)); c.k(104,'sine',root=(0,.2,-2.1),Hips=(22,0,0),Chest=(2,0,-4),Head=(-34,0,8),Jaw=22,L=sh(RL,0,-1.5,-.6),R=sh(mir(RL),0,-1.5,-.6)); c.k(122,'io',root=(0,-.2,-1.),Hips=(13,0,-2),Spine=(6,0,0),Chest=(8,-1,3),Neck=(-4,0,0),Head=(-13,3,-6),Jaw=8,L=sh(IL,.2,-.4,.3),R=sh(IR,-.2,-.4,.3),Lc=CLAW,Rc=CLAW)
c.step('Left',108,121,.55,-24.75,8,.9); c.step('Right',122,136,-.5,-23.3,-14,.8); c.post.append(drift(150))
# ================================================================ grab, lift, roar in the face, throw
c=clip('grab',156); EV['grab']=dict(warn=8,hits=[(30,37)],hold=(33,105),shake=[(33,.25,8),(105,.5,12)])
W1=hand((-7.2,3.4,9.4),(-.3,.1,-.6),(.5,-.85,0)); G1=hand((-1.9,-8.0,4.3),(.25,-.95,-.05),(.88,.10,-.46)); G2_=hand((-1.4,-7.4,14.6),(.22,-.90,.10),(.90,.18,-.30)); GC=curl([.62,.64,.66,.70],20,2,.72)
c.k(10,'sine',root=(-.2,.3,-.8),Chest=(8,0,2)); c.k(23,'io',root=(-.4,.8,-1.4),Hips=(10,0,-16),Spine=(6,0,-8),Chest=(8,3,-24),Neck=(-2,0,10),Head=(-14,-3,24),R=W1,Rc=OPEN,Rp=(-.6,.8,.1),L=GL,Lc=OPEN,Jaw=12); c.hold(27); c.step('Right',22,33,-.7,-3.4,-10,1.1)
c.k(33,'qi',root=(.1,-3.2,-2.5),Hips=(34,0,10),Spine=(13,0,8),Chest=(16,-2,20),Neck=(-10,0,-8),Head=(-30,3,-22),R=G1,Rp=(-.9,.5,.2),L=hand((7.0,1.2,8.0),(.4,-.2,-.85),(-.6,.3,-.7)),Jaw=22); c.k(35,'xo',Rc=GC); c.k(39,'sine',root=(.1,-3.1,-2.4),Jaw=10)
c.k(56,'io',R=G2_,Rp=(-.8,.7,-.1),root=(-.1,-1.4,-.25),Hips=(4,0,4),Spine=(0,0,3),Chest=(-4,0,6),Neck=(-1,0,-2),Head=(-6,3,-4),L=sh(IL,.6,-.5,1.0),Lc=RAKE,Jaw=5); c.k(66,'sine',R=sh(G2_,.1,1.7,.2),Neck=(5,0,0),Head=(-2,5,-2),Chest=(0,0,6)); c.k(70,'xo',Jaw=30,Head=(-10,3,-3),Neck=(8,0,0),Chest=(4,0,5),L=hand((7.4,.6,8.4),(.5,-.2,-.8),(-.5,.0,-.85)),Lc=OPEN); c.k(84,'sine',Jaw=26)
RT=hand((-6.8,4.6,15.4),(-.2,.75,.6),(.5,-.55,.65)); c.k(97,'io',R=RT,Rp=(-.8,-.2,-.5),root=(-.4,.6,-.5),Hips=(-2,0,-14),Spine=(-4,0,-8),Chest=(-12,3,-26),Neck=(2,0,12),Head=(2,-4,24),Jaw=10,L=GL); c.hold(98,('Rc',)); c.step('Left',92,104,.8,-3.4,12,1.0)
c.k(104,'qi',R=hand((-3.0,-7.6,14.6),(.1,-.98,.1),(.6,-.3,-.75)),Rp=(-.9,.2,.2),root=(.2,-2.6,-1.3),Hips=(22,0,8),Spine=(10,0,6),Chest=(14,-2,16),Neck=(-8,0,-6),Head=(-22,2,-14),Jaw=22); c.k(105,'lin',Rc=curl([.4,.42,.45,.5],20,4,.4)); c.k(107,'xo',Rc=OPEN); c.k(110,'qo',R=hand((2.6,-7.6,7.6),(.45,-.80,-.4),(.55,.0,-.85)),Chest=(18,-3,26),Hips=(26,0,14),root=(.3,-3.0,-1.7),Head=(-26,3,-22),L=hand((7.0,2.4,8.0),(.4,.3,-.85),(-.6,.1,-.7))); c.k(120,'sine',root=(.2,-2.8,-1.5),Head=(-24,3,-18),Jaw=12)
c.step('Right',118,131,-.5,.7,-14,1.0); c.step('Left',132,146,.55,-.75,8,.8); c.post.append(drift(156)); c.post.append(lambda f,P: tremble(f,P,68,88,1.2))
# ================================================================ Cero: braces, draws it in at the mouth, rakes the beam forward
c=clip('cero',210); EV['cero']=dict(warn=20,fire=(84,130),hits=[(88,92),(100,104)],shake=[(84,.5,56),(100,.6,50)])
BR=hand((7.3,1.4,6.6),(.35,.25,-.90),(-.70,-.35,-.6)); BF=hand((7.5,3.0,8.0),(.40,.50,-.75),(-.55,-.5,-.65))
c.step('Left',12,24,1.5,-1.9,16,1.1); c.step('Right',24,36,-1.5,1.5,-20,1.0); c.k(12,'sine',root=(0,.2,-.8)); c.k(36,'io',root=(0,.4,-1.3),Hips=(6,0,0),Spine=(0,0,0),Chest=(-4,0,0),Neck=(0,0,0),Head=(-6,0,0),L=BR,R=mir(BR),Lc=OPEN,Rc=OPEN,Jaw=20); c.k(74,'sine',root=(0,1.0,-1.6),Hips=(-2,0,0),Spine=(-6,0,0),Chest=(-16,0,0),Neck=(4,0,0),L=BF,R=mir(BF),Lc=RAKE,Rc=RAKE,Jaw=27,Lp=(.6,.9,.1),Rp=(-.6,.9,.1)); c.k(80,'sine',root=(0,1.2,-1.7),Chest=(-19,0,0),Jaw=20); c.hold(81)
c.k(85,'qi',root=(0,-1.2,-1.9),Hips=(14,0,0),Spine=(7,0,0),Chest=(8,0,0),Neck=(6,0,0),Jaw=34); c.k(88,'qo',root=(0,-.9,-1.9)); c.k(130,'sine',root=(0,.5,-1.5),Hips=(8,0,0),Spine=(2,0,0),Chest=(2,0,0),Neck=(0,0,0),Jaw=32,L=sh(BF,0,.4,.6),R=sh(mir(BF),0,.4,.6)); c.k(138,'sine',Jaw=20,root=(0,.4,-1.7)); c.k(156,'io',root=(0,-.2,-1.9),Hips=(20,0,0),Spine=(9,0,0),Chest=(12,0,0),Neck=(-2,0,0),Jaw=10,L=sh(IL,.4,-1.2,-.4),R=sh(IR,-.4,-1.2,-.4),Lc=CLAW,Rc=CLAW,Lp=I0['Lp'],Rp=I0['Rp']); c.k(172,'sine',Chest=(9,0,0),root=(0,-.1,-1.6),Jaw=14)
MOUTH=A(0,-5.1,13.55); BD0,BD1=13.,62.; beam=lambda f: BD0+(BD1-BD0)*(lambda u:u**1.3)(cl((f-86)/40))
def q(f,P):                                                      # the mask always points where the beam goes
    w=ss(8,30,f)*(1-ss(132,160,f)); d=beam(f); aim=np.degrees(np.arctan2(12.2,d-4.6)) if f>=87 else (np.degrees(np.arctan2(12.2,8.4))*ss(79,87,f)+(-12)*(1-ss(79,87,f)) if f>74 else -4-8*ss(30,74,f)); t=P['Hips'][0]+P['Spine'][0]+P['Chest'][0]+P['Neck'][0]; h=np.clip(aim-t,-60,34); P['Head']=P['Head']*(1-w)+A(h,0,0)*w
    P['Head']=P['Head']+(1-w)*0
    if 40<f<132: k=ss(40,82,f)*(1 if f<84 else 1.4)*(1-ss(122,132,f)); shiver(P,k*1.3,f); tremble(f,P,38,132,.5+.9*k)
c.post.append(q); c.step('Right',160,174,-.5,.7,-14,1.0); c.step('Left',176,190,.55,-.75,8,.9); c.post.append(drift(210))
# ================================================================ roar: at half health, and to push you away
c=clip('roar',138); EV['roar']=dict(warn=8,hits=[(40,46)],shake=[(40,.6,54)])
RI=hand((4.2,-4.6,8.6),(-.3,-.45,-.8),(-.85,-.2,.4)); RO=hand((8.6,.6,10.2),(.70,-.30,-.2),(-.05,-.62,.78))
c.k(10,'sine',root=(0,.1,-.9)); c.k(30,'io',root=(0,.2,-2.2),Hips=(26,0,0),Spine=(15,0,0),Chest=(20,0,0),Neck=(4,0,0),Head=(6,0,0),L=RI,R=mir(RI),Lc=FIST,Rc=FIST,Jaw=0); c.k(35,'sine',root=(0,.3,-2.4),Chest=(23,0,0)); c.hold(36); c.step('Left',14,26,1.2,-1.6,14,.9); c.step('Right',22,33,-1.2,1.0,-18,.8)
c.k(42,'sn',root=(0,-1.1,-.65),Hips=(4,0,0),Spine=(-6,0,0),Chest=(-14,0,0),Neck=(-9,0,0),Head=(-20,0,0),L=RO,R=mir(RO),Lp=(.5,.8,-.5),Rp=(-.5,.8,-.5),Lc=RAKE,Rc=RAKE,Jaw=34); c.k(60,'sine',Head=(-23,0,8),Chest=(-17,0,4),root=(0,-1.0,-.6)); c.k(76,'sine',Head=(-22,0,-9),Chest=(-16,0,-4)); c.k(92,'sine',Head=(-18,0,0),Chest=(-11,0,0),Jaw=28,L=sh(RO,-.4,-.5,-.9),R=sh(mir(RO),.4,-.5,-.9)); c.k(110,'io',root=(0,-.3,-1.2),Hips=(14,0,0),Spine=(7,0,0),Chest=(11,0,0),Neck=(-4,0,0),Head=(-10,0,0),Jaw=9,L=sh(IL,.3,-.6,0),R=sh(IR,-.3,-.6,0),Lc=CLAW,Rc=CLAW,Lp=I0['Lp'],Rp=I0['Rp']); c.step('Left',100,113,.55,-.75,8,.9); c.step('Right',114,127,-.5,.7,-14,.8)
c.post.append(lambda f,P: (tremble(f,P,40,98,2.0),shiver(P,1.6*win(f,40,98,5),f))); c.post.append(drift(138))
# ================================================================ entrance: two hands pull the tear open, then it walks out
E0=9.5; RY=3.6; c=clip('entrance',250); EV['entrance']=dict(warn=None,hits=[],plane=RY,shake=[(74,.35,12),(106,.3,8),(132,.35,8),(158,.35,8),(186,.45,34)])
c.tr['root'][0]=(0,'lin',A(0,E0+1.5,-.6)); c.step('Left',-3,-2,.3,E0+.8,4,0); c.step('Right',-3,-2,-.3,E0+2.2,-6,0)
FAR=hand((4.0,E0-1.2,7.6),(-.2,-.6,.5),(-.6,-.7,0),'world'); c.tr['L'][0]=(0,'lin',FAR); c.tr['R'][0]=(0,'lin',mir(FAR)); GE=hand((6.6,RY-1.0,10.2),(.10,-.55,.10),(.55,.62,0),'world'); GE=hand((4.8,RY-1.2,10.4),(.80,.35,.35),(.30,.85,.0),'world'); GO=pm(GE,p=A(7.5,RY-1.5,10.9))
GRP=curl([.55,.58,.6,.62],26,8,.25); c.k(34,'sine',root=(0,E0,-1.0),Hips=(12,0,0),Chest=(10,0,0)); c.k(30,'lin',R=mir(FAR)); c.k(44,'sn',R=mir(GE)); c.k(46,'xo',Rc=GRP); c.k(46,'lin',L=FAR); c.k(58,'sn',L=GE); c.k(60,'xo',Lc=GRP); c.k(66,'sine',root=(0,E0-1.4,-1.7),Hips=(20,0,0),Spine=(8,0,0),Chest=(14,0,0),Neck=(-8,0,0),Head=(-14,0,0),L=GE,R=mir(GE),Lp=(.8,.5,-.6),Rp=(-.8,.5,-.6)); c.k(76,'back',L=GO,R=mir(GO),root=(0,E0-2.4,-1.1),Chest=(2,0,0),Head=(-18,0,0),Jaw=16); c.k(92,'sine',L=GO,R=mir(GO),Head=(-20,0,6),Jaw=8)
c.step('Left',58,74,.4,E0-2.6,6,1.4); c.step('Right',86,106,-.4,2.6,-8,2.2); c.k(104,'io',root=(-.35,3.6,-1.2),Hips=(20,0,8),Spine=(7,0,2),Chest=(10,0,4),Neck=(-5,0,-3),Head=(-16,0,-8)); c.k(108,'sine',root=(-.5,3.2,-1.5)); c.k(106,'sine',L=pm(GO,p=GO['p']+A(-.3,-.2,-.6)),R=sh(IR,-.3,1.6,.9)); c.k(104,'io',Rc=CLAW,Rp=(-.75,.75,.1)); c.k(120,'io',L=sh(IL,.4,.4,1.2),Lc=CLAW,Lp=(.75,.75,.1)); c.step('Left',114,132,.55,-.75,8,1.9); c.k(130,'io',root=(.3,.6,-.8),Hips=(15,0,-9),Chest=(9,0,-8),Head=(-14,0,9),R=sh(IR,0,-2.2,.4),Jaw=6); c.k(134,'sine',root=(.45,.3,-1.2)); c.k(136,'io',L=sh(IL,0,-.6,.3)); c.step('Right',142,158,-.5,.7,-14,1.3); c.k(156,'io',root=(-.1,0,-.55),Hips=(11,0,-2),Chest=(9,0,4),Head=(-12,2,-3),R=sh(IR,0,-.4,.2)); c.k(161,'sine',root=(-.1,-.1,-.95))
c.k(178,'io',Hips=(18,0,0),Spine=(9,0,0),Chest=(16,0,0),Head=(-2,0,0),root=(0,0,-1.5),Jaw=0,L=sh(IL,-.6,-1.2,.8),R=sh(IR,.6,-1.2,.8)); c.k(190,'sn',Hips=(7,0,0),Spine=(0,0,0),Chest=(-6,0,0),Neck=(-10,0,0),Head=(-20,0,0),Jaw=32,root=(0,-.4,-.7),L=hand((7.7,-.6,7.6),(.5,-.3,-.7),(-.4,-.3,-.85)),R=hand((-7.7,-.6,7.6),(-.5,-.3,-.7),(.4,-.3,-.85)),Lc=RAKE,Rc=RAKE); c.k(212,'sine',Head=(-18,0,5),Chest=(-3,0,0),Jaw=26)
c.post.append(lambda f,P: (tremble(f,P,60,76,.8),tremble(f,P,186,220,1.6)))
# ================================================================ death
c=clip('death',260,end=False); EV['death']=dict(warn=None,hits=[],crack=(0,46,86),split=128,dissolve=(140,236),shake=[(0,.4,10),(92,.55,14),(128,.35,10)])
FM=hand((-2.1,-6.3,12.6),(.35,.12,.93),(.15,.97,-.1),'head'); FM2=hand((2.0,-6.6,12.0),(-.30,.12,.95),(-.15,.97,-.1),'head')
c.k(7,'sn',root=(0,1.0,-.9),Hips=(-4,0,6),Spine=(-6,0,4),Chest=(-14,3,10),Neck=(-8,0,4),Head=(-18,6,10),Jaw=26,L=hand((7.6,-1.6,8.6),(.5,-.4,-.7),(-.4,-.3,-.8)),R=hand((-7.6,-2.6,9.8),(-.5,-.5,-.6),(.4,-.3,-.8)),Lc=OPEN,Rc=OPEN); c.step('Right',2,14,-1.0,3.2,-18,.9); c.k(18,'sine',R=hand((-4.6,-6.0,10.6),(.2,-.9,.2),(.75,.3,.55))); c.k(30,'io',root=(-.3,1.5,-1.3),Hips=(14,0,-4),Spine=(10,0,-4),Chest=(18,-3,-8),Neck=(6,0,-4),Head=(12,-6,-6),R=FM,Rp=(-.9,.2,-.4),Rc=curl([.25,.28,.3,.35],22,8,.2),Jaw=10); c.step('Left',30,44,1.2,1.4,14,1.0)
c.k(50,'sn',root=(.4,2.4,-1.0),Hips=(0,0,8),Spine=(-4,0,6),Chest=(-6,4,14),Head=(-16,8,14),Jaw=30); c.k(55,'sine',L=hand((4.8,-5.4,10.0),(-.2,-.9,.2),(-.75,.3,.55))); c.k(66,'io',root=(.3,2.2,-1.6),Hips=(16,0,2),Spine=(12,0,2),Chest=(18,0,0),Neck=(6,0,0),Head=(10,3,-6),L=FM2,Lp=(.9,.2,-.4),Lc=curl([.25,.28,.3,.35],22,8,.2),Jaw=14); c.k(78,'sine',root=(.2,2.0,-2.0),Hips=(18,0,-2),Head=(14,-4,6))
KNL=dict(root=A(0,1.0,-3.55),Hips=A(6,0,0),Spine=A(8,0,0),Chest=A(14,0,0),Neck=A(4,0,0),Head=A(14,0,0)); c.k(92,'qi',**KNL,Jaw=20); c.k(97,'qo',Chest=(20,0,0),Head=(20,0,0),root=(0,.9,-3.75)); c.k(106,'sine',Chest=(14,0,0),root=(0,.95,-3.6))
c.k(88,'lin',LA=np.zeros(6),RA=np.zeros(6)); c.k(80,'lin',LA=np.zeros(6),RA=np.zeros(6)); c.k(92,'io',LA=(-.5,3.1,.03,60,0,0),RA=(.4,1.4,.03,60,0,0)); c.k(86,'sine',LA=(-.2,1.4,.8,40,30,0),RA=(.2,.6,.7,40,30,0)); HG=hand((5.9,-1.2,3.4),(.25,-.35,-.90),(-.55,-.80,.1)); c.k(112,'io',L=HG,R=mir(HG),Lp=(.8,.6,.1),Rp=(-.8,.6,.1),Lc=curl([.3,.34,.38,.42],14,3),Rc=curl([.3,.34,.38,.42],14,3))
c.k(126,'io',Hips=(-2,0,0),Spine=(-6,0,0),Chest=(-12,0,0),Neck=(-6,0,0),Head=(-2,0,0),Jaw=16,root=(0,1.0,-3.5)); c.k(129,'xo',Head=(-9,0,0),Jaw=34,Chest=(-17,0,0),L=sh(HG,.9,.4,1.2),R=sh(mir(HG),-.9,.4,1.2),Lc=OPEN,Rc=OPEN); c.k(165,'sine',Head=(-6,0,0),Chest=(-18,0,0),Jaw=28,L=sh(HG,1.3,.2,1.9),R=sh(mir(HG),-1.3,.2,1.9)); c.k(220,'io',Head=(-6,4,0),Neck=(4,0,0),Chest=(-4,0,0),Jaw=6,L=sh(HG,.4,0,.3),R=sh(mir(HG),-.4,0,.3))
c.post.append(lambda f,P: [P[h].update(out=.30-.18*ss(82,92,f),up=.05-.6*ss(82,92,f)) for h in('LF','RF')]); c.post.append(lambda f,P: (tremble(f,P,-5,5,1.2),tremble(f,P,40,92,1.0),tremble(f,P,126,190,1.4)))
# --- hit: only neck, head and jaw move, so it lies on top of any other move
HB=('Neck','Head','Jaw')
def hit(f):
    d=np.exp(-f/4.5)*np.sin(f*.8+.0001)*(1-E['io'](cl((f-9)/7))); d0=E['xo'](cl(f/3))*np.exp(-f/5)*(1-E['io'](cl((f-9)/7))); return dict(Neck=(-4*d0,0,3*d0),Head=(-7*d0+2*d,5*d,10*d0+3*d),Jaw=(11*abs(d)+7*d0,0,0))
# ================================================================ bake
LOOPS=('idle','walk','run'); ORDER=['entrance','idle','walk','run','swipe','smash','leap','charge','grab','cero','roar','death']
def bakeall(names=None):
    O.clear()
    for n in names or ORDER: O[n]=bake(C[n])
    return O
def quat(m): x,y,z,w=Ro.from_matrix(m).as_quat().T; return np.stack([x,z,-y,w],-1)          # Blender axes to web axes
fing=lambda s,i: (s+FN[i]+'2',FP[s][i][2]); TIPS=dict(lh=('LeftHand',np.mean([p[0] for p in FP['Left'][:4]],0)),rh=('RightHand',np.mean([p[0] for p in FP['Right'][:4]],0)),mouth=('Head',MOUTH),aim=('Head',A(0,-9.1,13.1)),grip=('RightHand',HF['Right']['w']+HF['Right']['f']*1.45+HF['Right']['n']*.85),jaw=('Jaw',A(0,-5.0,12.9)),eyeL=('Head',A(.71,-4.9,14.66)),eyeR=('Head',A(-.71,-4.9,14.66)),brow=('Head',A(0,-5.0,15.9)),hole=('Chest',A(0,-.6,11.06)),back=('Chest',A(0,2.6,11.4)),hips=('Hips',H['Hips']),footL=('LeftToes',BALL['Left']-A(0,.3,.5)),footR=('RightToes',BALL['Right']-A(0,.3,.5)),kneeL=('LeftLowerLeg',H['LeftLowerLeg']),kneeR=('RightLowerLeg',H['RightLowerLeg']),elL=('LeftLowerArm',H['LeftLowerArm']),elR=('RightLowerArm',H['RightLowerArm']),**{f'{a}{i}':fing(s,i) for a,s in(('l','Left'),('r','Right')) for i in range(5)})
TB=('Root',)
def write():
    J=dict(bones=N,parent=[PAR[n] for n in N],rest={n:[round(float(x),5) for x in (H[n]-(H[PAR[n]] if PAR[n] else 0))[[0,2,1]]*[1,1,-1]] for n in N},clips={},ev=EV,walk=WALK['D']/WALK['n']*60,run=RUN['D']/RUN['n']*60)
    for n in O:
        F=O[n]; Q=np.stack([quat(np.stack([l[b][:3,:3] for l in F])) for b in N],1)
        for i in range(1,len(Q)): s=(Q[i]*Q[i-1]).sum(-1)<0; Q[i][s]*=-1
        t=np.stack([[ap(l[b],H[b])-H[b] for b in TB] for l in F]); t=np.stack([t[...,0],t[...,2],-t[...,1]],-1); Ms=[fk(l) for l in F]; w=lambda v:(v[0],v[2],-v[1])
        J['clips'][n]=dict(n=len(F),loop=n in LOOPS,trav=[round(float(C[n].trav(i)),3) for i in range(len(F))] if n in('leap','charge') else 0,q=base64.b64encode((Q*32767).round().astype('<i2').tobytes()).decode(),t=base64.b64encode(t.astype('<f4').tobytes()).decode(),tips={k:[round(float(c),2) for M in Ms for c in w(ap(M[b],p))] for k,(b,p) in TIPS.items()})
    J['clips']['hit']=dict(n=17,add=1,**{b:[[round(float(x),5) for x in quat(eul(hit(f)[b])[None])[0]] for f in range(17)] for b in HB})
    J['tbones']=TB; os.makedirs(r.D+'preview',exist_ok=True); json.dump(J,open(r.D+'preview/motion.json','w'),separators=(',',':')); print({k:len(v) for k,v in O.items()},os.path.getsize(r.D+'preview/motion.json')//1024,'KB')
if __name__=='__main__': bakeall(sys.argv[1:] or None); write()
