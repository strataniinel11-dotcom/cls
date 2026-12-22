"""Every Jestermask movement as key poses. Run: hxpy MaskedHollows/Jestermask/anim/moves.py"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../../HollowKit'); from biped import *
from scipy.optimize import least_squares
F=lambda n:['LeftFinger%dA'%n,'LeftFinger%dB'%n]
B=Biped(H+'/../../../HollowKit/.work/Jestermask.npz','Hips',[('Spine',.45),('Chest',.55,1)],[('Neck',.4),('Head',.6,1.5)],None,dict(bones=['LeftUpperArm','LeftForearm','LeftHand'],fingers=[F(1),F(2),F(3),['LeftThumbA']]),dict(bones=['LeftThigh','LeftShin','LeftFoot','LeftToes']),
 tips=dict(eyeL=('Head',(.55,-2.75,9.35)),eyeR=('Head',(-.55,-2.75,9.35)),mouth=('Head',(0,-3.2,8.45)),mask=('Head',(0,-3.1,9.2)),horn=('Head',(1.2,-1.9,10.5)),crown=('Head',(0,-2.0,10.5)),hole=('Spine',(0,-.75,6.2)),holeB=('Spine',(0,.6,6.2)),back=('Chest',(0,.9,8.0))))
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
def Q(f,e,name=None,base=None,tl=None,tr=None,**c):
    """a key that remembers the pose before it. tl, tr = where the left and right hand go"""
    q=K(f,e,name,base=base,**c); P.update(q)
    for s,t in(('L',tl),('R',tr)):
        if t is not None: a,x=place(P,s,t); q[s+'a'],q[s+'e']=a,x; P[s+'a'],P[s+'e']=a,x
    if place.miss>.12: print('   hand misses by %.2f at frame %d %s'%(place.miss,f,q.n or ''))
    place.miss=0; return q
start=lambda **o:(P.clear(),P.update({**G,**o}))
# ---------- puppet manners: sudden pops, dead stillness, laughing with the shoulders
def pop(f,a,b,w=14,out=7): return EASE['el'](np.clip((f-a)/w,0,1))*(1-ramp(f,b,b+out))
def laugh(C,f,q,per=11,a=1.):
    w=2*np.pi*f/per; z=np.abs(np.sin(w/2))**1.4; C['s'][:,0]+=q*a*(5*z-2); C['n'][:,0]-=q*a*(7*np.abs(np.sin(w/2-.5))**1.4-3); C['n'][:,2]+=q*a*2.5*np.sin(w/2); C['p'][:,2]+=q*a*.10*(z-.5)
    for S_,i in(('L',0),('R',.35)): C[S_+'a'][:,1]+=q*a*5*np.abs(np.sin(w/2-.2-i))**1.4; C[S_+'e'][:,0]+=q*a*7*np.abs(np.sin(w/2-.6-i)); C[S_+'w'][:,0]+=q*a*9*np.sin(w-1.4-i)
def limp(C,f,q,sp=1.):
    """arms that only hang on"""
    for S_,i in(('L',0),('R',2.1)): C[S_+'e'][:,0]+=q*5*np.sin(f*.13*sp+i); C[S_+'w'][:,0]+=q*8*np.sin(f*.13*sp+i-.9); C[S_+'f'][:,0]+=q*6*np.sin(f*.13*sp+i-1.7)
def al(e=None,a=1.,still=()):
    def g(C,f):
        c={n:v.copy() for n,v in C.items()}; B.alive(120,1,1.,0)(c,f); q=a*np.ones(len(f))
        for t in still: q=q*(1-win(f,t[0],t[0]+2,t[1],t[1]+4))
        for n in C: C[n][:]+=(c[n]-C[n])*q[:,None]
        if e: e(C,f)
    return g
at=lambda g,l=0,**o:{**B.shift(g),'go':(g,l,0),'LF':(G['LF'][0]+g,G['LF'][1]+l)+tuple(G['LF'][2:]),'RF':(G['RF'][0]+g,G['RF'][1]-l)+tuple(G['RF'][2:]),**o}
# ---------- guard: hip out, knees loose, wrists hanging as if somebody else held them
G.update(p=(.1,.28,-.5),h=(4,-10,7),s=(4,8,-12),n=(-4,10,20),LF=(.55,.25,0,0,12),RF=(-.6,.35,0,0,26),La=(22,20),Le=(64,0),Lw=(-80,0),Lf=(6,),Ra=(6,22),Re=(62,0),Rw=(-58,0),Rf=(4,))
# ---------- feet at a place in the world while the body is turned
def ft(side,ah,lf,up=0,pit=0,yaw=0,w=1): b=k.legs[side+'F']['ball']; sd=1 if side=='L' else -1; return (ah+b[1],sd*lf-abs(b[0]),up,pit,yaw*sd,0,w)
def spot(a,l,psi,x,y): c,s=np.cos(np.radians(psi)),np.sin(np.radians(psi)); return a+x*c-y*s,l+x*s+y*c
def stand(a,l,psi,L=(.7,1.5),R=(-.5,-1.6),pl=0,pr=0): return dict(LF=ft('L',*spot(a,l,psi,*L),0,pl),RF=ft('R',*spot(a,l,psi,*R),0,pr))
FREE=lambda g,up=1.:dict(LF=(g,.1,up,20,0,0,0),RF=(g,.1,up,20,0,0,0))
KNEEL=dict(Xt=(-14,8),Xk=(-44,0),Xb=(-78,0)); HEAP=dict(Xt=(66,16),Xk=(-138,0),Xb=(-62,0))
def lie(g): return dict(go=(g,0,0),p=(.8,0,-4.55),h=(78,4,4),s=(-14,6,3),n=(-62,30,10),La=(150,34),Ra=(120,58),Le=(8,0),Re=(40,0),Xw=(0,0),Xf=(6,),LF=(g-2.5,.1,.2,80,0,0,0),RF=(g-2.6,.2,.2,80,0,0,0),Lt=(-8,8),Rt=(-16,14),Lk=(-6,0),Rk=(-20,0),Xb=(-74,0))
# ---------- standing around
def idl(C,f):
    a=pop(f,44,104); C['n'][:,2]+=a*46; C['n'][:,0]+=a*4; C['s'][:,2]+=a*4                          # the head snaps over and stays there
    b=pop(f,150,206); C['n'][:,2]-=b*66; C['n'][:,1]-=b*12; C['h'][:,2]-=b*9; C['p'][:,1]-=b*.42; C['s'][:,2]+=b*14
    laugh(C,f,win(f,116,120,140,146)*.7); 
    for i in range(3): u=np.clip((f-176-i*4)/16,0,1); C['Lf'][:,0]-=20*np.sin(np.pi*u); C['Lw'][:,0]+=14*np.sin(np.pi*u); C['Rf'][:,0]-=16*np.sin(np.pi*np.clip((f-70-i*4)/14,0,1))
state('idle','Idle',0,240,[['Loop','l',0,240]],[K(0,'sm','Hangs in its joints',base=G),K(44,'sm','Head snaps over'),K(60,'sm',p=(.1,.30,-.52)),K(104,'sm','Still',p=(.1,.30,-.52)),K(116,'sm','Snickers',p=(.05,.2,-.5)),K(150,'sm','Head snaps the other way',p=(.1,.24,-.5)),K(206,'sm','Hip drops back',p=(.1,.26,-.52))],loop=True,post=al(idl,still=((48,100),(156,172))))
RG={**G,**dict(p=(.35,.1,-1.05),h=(8,8,-6),s=(18,-8,8),n=(-24,-6,-38),La=(18,46),Ra=(24,40),Le=(76,0),Re=(84,0),Lw=(-46,0),Rw=(-50,0),Xf=(-16,),LF=(.9,.5,0,0,14),RF=(-.8,.6,0,0,24))}
def rg(C,f):
    laugh(C,f,.55*np.ones(len(f)),12); C['n'][:,2]+=62*win(f,38,41,74,78)
    for i,x in enumerate(['Lf','Rf']): C[x][:,0]+=9*np.sin(2*np.pi*f/96*5+i)
B.rage(96,2,[K(0,'sm',base=RG),K(48,'sm',p=(.42,-.05,-1.15),s=(20,-4,5))],extra=rg,a=1.2)
def wk(C,f,w): C['p'][:,2]+=.16*np.cos(2*w+1.2); C['h'][:,2]+=5*np.sin(w); C['n'][:,2]+=16*np.sin(w-.5); [C[S_+'w'].__setitem__((slice(None),0),C[S_+'w'][:,0]+18*np.sin(w-1.9+i*np.pi)) for i,S_ in enumerate('LR')]
B.gait('walk','Walk',68,.58,3.5,1.9,{**G,**dict(p=(.1,0,-.45),h=(4,0,0),s=(8,0,0),n=(-8,0,0),Xa=(26,18),Xe=(70,0),Xw=(-66,0),Xf=(2,),LF=(0,0,0),RF=(0,0,0))},bob=.16,sway=.34,hip=9,twist=13,lean=5,arm=13,elbow=16,out=-.35,heel=-16,toe=30,nod=3,extra=wk,label=('Left foot, on tiptoe','Right foot, on tiptoe'))
def rn(C,f,w): C['n'][:,2]+=22*np.sin(w-.6); C['s'][:,2]+=5*np.sin(w); [C[S_+'a'].__setitem__((slice(None),1),C[S_+'a'][:,1]+16*np.sin(w*2-1+i)) or C[S_+'w'].__setitem__((slice(None),0),C[S_+'w'][:,0]+30*np.sin(2*w-2+i)) or C[S_+'e'].__setitem__((slice(None),0),C[S_+'e'][:,0]+16*np.sin(2*w-1.4+i)) for i,S_ in enumerate('LR')]
B.gait('run','Run',30,.38,5.8,2.0,{**G,**dict(p=(.3,0,-.85),h=(14,0,0),s=(20,0,0),n=(-34,0,0),Xa=(-52,34),Xe=(26,0),Xw=(-24,0),Xf=(-6,),LF=(0,0,0),RF=(0,0,0))},bob=.34,sway=.2,hip=9,twist=15,lean=5,arm=12,elbow=6,out=-.4,center=.1,heel=0,toe=36,nod=3,extra=rn)
# ---------- hurt
state('flinch','Flinch',0,36,[['Head spins round','s',0,8],['Snaps back','r',8,28]],[K(0,base=G),K(4,'co','Head spins round',p=(-.4,.1,-.6),h=(-4,8,3),s=(-12,16,8),n=(-10,70,30),La=(40,44),Ra=(30,48),Xe=(24,0),Xw=(30,0),Xf=(-16,)),K(9,'io',p=(-.35,.15,-.75),s=(-4,10,4),n=(4,96,24),Xe=(40,0),Xw=(-40,0)),K(19,'sm','Looks at you backwards',n=(2,92,34)),K(25,'back','Snaps back',n=(-6,-6,8),s=(4,4,-6)),K(36,'io',base=G)],post=al())
start(); g=-3.4
def sg(C,f):
    al(still=((40,88),))(C,f); limp(C,f,win(f,28,36,84,92)*.5); q=win(f,30,34,60,80)*np.exp(-np.maximum(0,f-30)/14.); C['s'][:,1]+=q*5*np.sin((f-30)*.5); C['n'][:,2]+=q*9*np.sin((f-30)*.42)
    for t in(94,103,112): u=np.maximum(0,f-t); C['n'][:,0]+=(u>0)*9*np.exp(-u/6.)*np.sin(u*.8); C['s'][:,2]+=(u>0)*4*np.exp(-u/7.)*np.sin(u*.6)
state('stagger','Stagger',0,140,[['Strings snap','s',0,28],['Lies in a heap, open to hits','l',28,64],['Pulled back up','r',92,48]],[Q(0,'io',base=G),
 Q(5,'co','Mask thrown back',go=(g*.35,0,0),p=(-.6,0,-.2),h=(-12,-4,2),s=(-22,14,6),n=(-24,34,20),La=(70,50),Ra=(50,62),Xe=(18,0),Xw=(30,0),Xf=(-20,),LF=(g*.35+.2,.2,.7,-16),RF=(g*.2,.2,0,20)),
 Q(15,'io','Strings snap one by one',go=(g*.8,0,0),p=(-.3,.2,-.5),h=(2,4,-6),s=(6,-8,-10),n=(16,-20,-26),La=(6,16),Le=(10,0),Lw=(0,0),Ra=(120,40),Re=(40,0),Rw=(-60,0),Xf=(8,),LF=(g+.4,.2,0,0),RF=(g*.8,.3,.5,16)),
 Q(20,'io',go=(g,0,0),p=(-.1,.1,-.6),s=(14,0,-4),n=(26,0,-20),Ra=(14,14),Re=(8,0),Rw=(0,0),RF=(g-.6,.3,0,20)),
 Q(28,'ci','Drops in a heap',p=(-.1,.1,-3.35),h=(4,4,3),s=(44,6,8),n=(44,14,22),La=(66,20),Ra=(58,14),Le=(4,0),Re=(16,0),Xw=(6,0),Xf=(4,),**HEAP,**FREE(g,.4)),Q(33,'co',p=(-.1,.1,-3.15),s=(39,6,7),n=(48,14,20)),Q(40,'io',p=(-.1,.1,-3.35),s=(46,6,9)),Q(88,'sm',s=(47,5,10),n=(45,12,24)),
 Q(95,'xo','One wrist goes up',s=(34,-14,-14),n=(40,-8,-16),Ra=(166,16),Re=(-2,0),Rw=(-70,0)),Q(104,'xo','Then the other',s=(12,4,0),n=(36,0,10),La=(160,18),Le=(0,0),Lw=(-70,0),p=(-.1,0,-2.9)),
 Q(114,'io','Pulled onto its feet',p=(0,0,.35),h=(-4,0,0),s=(-10,0,0),n=(34,0,-14),Xt=(6,6),Xk=(-14,0),Xb=(-30,0),LF=(g+.3,.1,.5,30,0,0,.6),RF=(g-.3,.1,.5,30,0,0,.6)),Q(121,'ci',p=(.1,.1,-.9),s=(12,0,0),n=(6,6,10),Xa=(40,30),Xe=(60,0),LF=(g+.55,.25,0,0,12,0,1),RF=(g-.6,.35,0,0,26,0,1),Xt=(0,0),Xk=(0,0),Xb=(0,0)),Q(140,'io','Loose again',base=at(g))],post=sg)
start()
def dt(C,f): al(still=((64,78),))(C,f); laugh(C,f,win(f,24,28,40,44)*.8); q=win(f,86,88,96,104); C['s'][:,2]+=q*4*np.sin(f*.7)
state('death','Death',0,186,[['Last blow','s',0,44],['Takes a final bow','l',44,36],['Strings are cut','a',80,24],['Breaks into spirit dust','r',104,82]],[Q(0,'io',base=G),Q(6,'co','Mask is split',p=(-.6,0,-.3),h=(-8,-4,0),s=(-20,14,8),n=(-22,40,24),La=(60,50),Ra=(40,60),Xe=(20,0),Xw=(20,0),Xf=(-20,),RF=(-1.3,.4,0,0,26)),
 Q(20,'io','Holds its face',p=(-.2,.1,-.8),h=(4,4,2),s=(22,8,4),n=(18,6,8),tl=(.7,3.6,7.4),Ra=(14,30),Re=(70,0),Rw=(-50,0),Lw=(20,0),Lf=(20,)),Q(40,'sm','Laughs about it',s=(16,4,2),n=(-6,8,20)),
 Q(52,'io','Opens its arms',p=(-.1,0,-.1),h=(-2,0,0),s=(-8,0,0),n=(-8,0,14),La=(30,92),Ra=(30,92),Xe=(14,0),Xw=(10,0),Xf=(-10,),LF=(.2,.1,0,0,10),RF=(-.9,.2,0,0,26)),
 Q(66,'io','Takes a final bow',p=(-.7,0,-1.0),h=(22,0,0),s=(46,0,0),n=(10,0,10),tl=(-.6,2.6,4.6),Ra=(-40,74),Re=(20,0),Rw=(20,0),Lf=(10,),LF=(1.4,.1,0,0,8),RF=(-1.6,.3,0,0,30)),Q(80,'sm',s=(48,0,0),n=(12,0,12)),
 Q(88,'ci','Strings are cut',p=(-.1,0,-2.5),h=(4,0,3),s=(20,6,8),n=(34,10,20),La=(10,14),Ra=(4,18),Xe=(6,0),Xw=(0,0),**KNEEL,**FREE(-.4,.3)),Q(92,'co',p=(-.1,0,-2.35)),Q(104,'ci','Falls on its face',**{**lie(0),'p':(1.2,0,-4.5)}),Q(109,'co',p=(1.2,0,-4.3)),Q(116,'io'),Q(186,'io','Gone')],post=dt)
# ---------- Last Laugh: the enrage
start()
def rr(C,f): al(still=((62,84),))(C,f); laugh(C,f,win(f,12,24,54,60)*1.25,11); laugh(C,f,win(f,92,98,136,146)*.8,10); q=win(f,84,87,100,120); C['n'][:,1]+=q*4*shake(f,1,1.3); [C[x].__setitem__((slice(None),0),C[x][:,0]+q*5*shake(f,i)) for i,x in enumerate(['La','Ra','Lf','Rf'])]
state('roar','Last Laugh',1,150,[['Holds its belly and laughs','s',0,60],['Dead still','s',60,22],['Head turns over','a',82,34],['Loose and enraged','r',116,34]],[Q(0,'io',base=G),
 Q(16,'io','Snickers',p=(-.2,0,-.7),h=(4,0,0),s=(16,4,0),n=(-6,8,16),Xw=(10,0),Xf=(24,),tl=(.5,2.4,5.9),tr=(-.8,2.2,5.6)),Q(36,'sm','Doubles over laughing',p=(-.5,0,-1.3),h=(12,0,0),s=(40,-4,0),n=(14,-8,-14)),Q(54,'sm',s=(46,2,0),n=(24,4,8)),
 Q(62,'co','Stops',p=(-.4,0,-1.2),h=(10,0,0),s=(48,0,0),n=(46,0,0),La=(58,6),Ra=(58,6),Xe=(4,0),Xw=(0,0),Xf=(4,)),Q(81,'sm'),
 Q(86,'xo','Thrown upright, head upside down',p=(0,0,-.2),h=(-6,0,0),s=(-22,0,0),n=(-4,0,128),La=(40,104),Ra=(40,104),Xe=(16,0),Xw=(-50,0),Xf=(-24,),LF=(.5,.7,0,0,20),RF=(-.6,.8,0,0,28)),Q(112,'sm',p=(.05,0,-.35),s=(-18,4,0),n=(-2,0,134)),Q(128,'back','Head snaps round',n=(-10,0,-30),s=(6,0,0),p=(.2,0,-.8),Xa=(20,50),Xe=(60,0)),Q(150,'io','Enraged',base=RG)],post=rr)
# ---------- Five of Me: sonido copies, one is real
start(); A0,L0,PS=18.0,10.8,-80; g2=spot(A0,L0,PS,9.3,1.0); g3=spot(A0,L0,PS,16.5,1.4)
def cp(C,f): al(still=((44,84),))(C,f); laugh(C,f,win(f,148,152,166,172)*.8)
yaw=lambda a:(0,a,0)
state('copies','Five of Me',1,188,[['Bows','s',0,30],['Gone','s',30,8],['Five of them, one is real','s',38,48],['Real one strikes','a',86,18],['Slides past, open to hits','l',104,22],['Gone, laughs at home','r',126,62]],[Q(0,'io',base=G,go_yaw=yaw(0),go=(0,0,0)),
 Q(14,'io','Bows politely',p=(-.5,0,-.9),h=(16,0,0),s=(38,0,0),n=(6,0,12),tl=(-.5,2.7,4.9),Ra=(-34,70),Re=(24,0),Rw=(20,0),LF=(1.2,.1,0,0,8),RF=(-1.4,.3,0,0,30)),Q(24,'sm',s=(41,0,0),n=(-14,0,26)),Q(29,'co','One claw to its grin',p=(0,0,-.3),h=(0,0,0),s=(0,0,0),n=(-4,0,-24),tl=(2.6,1.6,4.6),tr=(-.1,4.0,8.3),Rw=(20,0),Rf=(10,)),Q(34,'lin',p=(0,0,-.4)),
 Q(35,'lin',go=(A0,L0,0),go_yaw=yaw(PS),p=(0,0,-1.5),h=(6,0,0),s=(22,10,0),n=(-26,-8,30),tl=(2.6,3.0,3.8),tr=(-2.8,2.4,3.4),Xw=(-50,0),Xf=(-14,),**stand(A0,L0,PS,(1.0,1.7),(-.6,-1.8))),
 Q(44,'co','Five of them, one is real',p=(0,0,-1.2),s=(18,10,0)),Q(84,'sm',p=(-.1,0,-1.35),s=(20,8,0),n=(-28,-6,34)),Q(92,'io','Coils',p=(-.8,0,-1.9),h=(4,-14,0),s=(18,-26,0),n=(-20,36,10),tr=(-3.0,-1.6,5.6),tl=(1.6,3.6,5.4),Rw=(-10,0),Rf=(-24,)),
 Q(98,'xo','Real one strikes',go=(*g2,0),p=(.7,0,-1.5),h=(10,16,0),s=(20,28,0),n=(-24,-40,-14),tr=(-.2,6.4,5.6),La=(-30,40),Le=(30,0),Rw=(0,0),Rf=(0,),**stand(*g2,PS,(2.6,1.2),(-2.2,-1.3),0,26)),
 Q(107,'qo','Slides past',go=(*g3,0),p=(.2,0,-1.8),h=(6,24,0),s=(16,44,8),n=(-10,-10,10),Ra=(60,-20,0,60),Re=(20,0),**stand(*g3,PS,(2.4,1.7),(-1.8,-1.8),0,20)),Q(120,'sm','Looks back',n=(-6,60,24),s=(12,40,8)),Q(130,'sm'),
 Q(131,'lin',base={**G,'go':(0,0,0)},go_yaw=yaw(0)),Q(136,'co','Back home',p=(0,.1,-.2),s=(-6,0,0),n=(-8,0,30),Xa=(30,70),Xe=(50,0),Xw=(20,0),Xf=(-12,)),Q(150,'sm','Laughs at you',s=(8,0,0),n=(-8,0,-20),tl=(1.0,2.5,5.8),tr=(-2.6,3.0,6.0)),Q(188,'io','Loose again',base={**G,'go':(0,0,0)},go_yaw=yaw(0))],post=cp)
# ---------- Cartwheel Drop
start(); up=dict(La=(168,30),Ra=(168,30),Xe=(6,0),Xw=(-30,0),Xf=(-14,)); fr=lambda g:dict(LF=(g,.1,1.5,0,0,0,0),RF=(g,.1,1.5,0,0,0,0)); E360=lambda b:{**b,'h':(360+b['h'][0],b['h'][1],b['h'][2]-360)}
def tb(C,f): al()(C,f); laugh(C,f,win(f,108,112,126,134)*.7)
state('tumble','Cartwheel Drop',1,158,[['Skips sideways','s',0,22],['Cartwheel','a',22,30],['Handspring','s',52,20],['Both heels come down','a',72,8],['Holds its pose, open to hits','l',80,34],['Recover','r',114,44]],[Q(0,'io',base=G),
 Q(10,'io','Hops sideways',go=(.4,0,0),p=(0,0,.25),h=(0,90,6),s=(0,0,4),n=(-4,-76,0),La=(60,70),Ra=(80,80),Xe=(20,0),Xw=(-30,0),LF=ft('L',-.9,0,.6,16,90),RF=ft('R',1.6,0,.6,16,90)),Q(20,'io','Arms up',go=(1.0,0,0),p=(0,0,-1.2),h=(0,90,14),s=(0,0,10),n=(-4,-70,-10),**up,LF=ft('L',-.8,0,0,0,90),RF=ft('R',2.6,0,0,0,90)),
 Q(28,'qi','Cartwheel',go=(4.2,0,0),p=(0,0,.4),h=(0,90,-84),s=(0,0,-8),n=(-10,-20,0),Lt=(0,64),Rt=(0,38),Xk=(-6,0),Xb=(-30,0),**fr(4.2)),Q(35,'lin',go=(6.6,0,0),p=(0,0,2.75),h=(0,90,-180),s=(0,0,0),Xt=(0,62)),Q(42,'lin',go=(9.0,0,0),p=(0,0,.6),h=(0,90,-272),Lt=(0,38),Rt=(0,64)),
 Q(46,'lin',go=(10.2,0,0),p=(0,0,-.62),h=(0,90,-322),n=(-8,-40,4),Lt=(0,20),Rt=(0,34),Xk=(-20,0),LF=ft('L',9.9,0,0,0,90,0),RF=ft('R',12.2,0,0,0,90,0)),
 Q(50,'qo','Lands',go=(11.0,0,0),p=(0,0,-1.7),h=(0,90,-354),n=(-6,-66,8),La=(120,60),Ra=(140,50),LF=ft('L',9.9,0,0,0,90),RF=ft('R',12.2,0,0,0,90),Xt=(0,0),Xk=(0,0),Xb=(0,0)),
 Q(57,'io','Turns into a handspring',go=(11.8,0,0),p=(.2,0,-.5),h=(20,0,-360),s=(6,0,0),n=(-20,0,0),La=(150,14),Ra=(150,14),Xe=(10,0),Xw=(-40,0),LF=(12.9,.1,0,0),RF=(11.2,.1,0,24)),
 Q(63,'qi',go=(14.0,0,0),p=(0,0,.5),h=(120,0,-360),s=(6,0,0),n=(-24,0,0),La=(172,8),Ra=(172,8),Xe=(4,0),Lt=(-10,8),Rt=(30,8),Xk=(-10,0),Xb=(-40,0),**fr(14)),Q(68,'lin','Feet go over',go=(15.4,0,0),p=(0,0,3.1),h=(196,0,-360),Lt=(-6,8),Rt=(0,8)),
 Q(75,'qi','Both heels come down',go=(17.2,0,0),p=(0,0,-1.0),h=(322,0,-360),s=(26,0,0),n=(10,0,0),Xa=(100,40),Lt=(66,10),Rt=(66,10),Xk=(-4,0),Xb=(20,0),LF=(20.8,.1,.1,-14,8,0,.4),RF=(20.8,.1,.1,-14,8,0,.4)),
 Q(80,'co','Lands in the crater',go=(18.6,0,0),p=(0,0,-2.6),h=(366,0,-360),s=(26,0,0),n=(-10,0,0),Xa=(60,50),Xe=(30,0),Xt=(0,0),Xk=(0,0),Xb=(0,0),LF=(20.0,.7,0,0,24,0,1),RF=(19.6,.7,0,0,24,0,1)),
 Q(94,'back','Arms up for applause',p=(0,0,-.2),h=(358,0,-360),s=(-10,0,0),n=(-14,0,22),Xa=(120,60),Xe=(16,0),Xw=(-10,0),Xf=(-16,),LF=(19.6,.1,0,0,14),RF=(18.0,.3,0,0,26)),Q(112,'sm',n=(-10,0,-26),s=(-6,0,0)),Q(158,'io','Loose again',base=E360(at(18.6)))],post=tb,hands=False)
# ---------- Grin Cards
start()
def cd(C,f): al()(C,f); laugh(C,f,win(f,58,62,78,84)*.6); C['p'][:,0]+=win(f,99,101,102,112)*.25
state('cards','Grin Cards',1,164,[['Fans five cards','s',0,38],['Throws them wide','a',38,10],['Looks the other way','l',48,44],['They come back','a',76,30],['Shows its hand','r',106,58]],[Q(0,'io',base=G),
 Q(14,'co','Five cards out of nowhere',p=(0,.2,-.3),h=(0,8,4),s=(2,10,-6),n=(-4,-14,26),tr=(-1.4,4.4,7.0),Rw=(10,0),Rf=(20,),tl=(2.8,.6,4.4),Lw=(-40,0)),Q(24,'sm',n=(-4,-10,-20)),Q(33,'io','Winds up across its body',p=(-.5,.2,-1.1),h=(2,26,0),s=(8,34,4),n=(-6,-56,-6),tr=(2.0,2.6,6.6),Rw=(26,0),LF=(1.3,.4,0,0,8),RF=(-1.2,.5,0,0,30)),Q(38,'sm',s=(8,40,4)),
 Q(43,'xo','Throws them wide',p=(.4,-.1,-1.0),h=(4,-18,0),s=(6,-34,-6),n=(-8,48,8),tr=(-4.6,3.2,6.4),Rw=(-14,0),Rf=(-20,),tl=(2.4,-1.2,4.8)),Q(50,'sm',s=(5,-38,-6)),
 Q(64,'io','Looks the other way',p=(0,-.2,-.2),h=(0,-26,-6),s=(0,-22,-4),n=(0,-46,24),tl=(.6,3.6,7.4),Lw=(20,0),Lf=(24,),Ra=(-10,24),Re=(40,0),Rw=(-50,0),Rf=(0,),LF=(.6,.2,0,0,8),RF=(-.5,.4,0,0,30)),Q(88,'sm','Admires its claws',n=(4,-50,30)),
 Q(97,'co','Hand goes up without looking',tr=(-2.6,4.2,8.2),Rw=(-20,0),Rf=(-20,),s=(-2,-16,-4)),Q(104,'sm',Rf=(30,)),Q(120,'io','Shows its hand',h=(0,4,4),s=(2,6,-6),n=(-6,0,-28),tr=(-1.2,4.6,7.4),tl=(2.6,1.2,4.4),Lw=(-50,0),Lf=(4,)),Q(134,'sm',n=(-6,0,-32)),Q(164,'io','Loose again',base=G)],post=cd)
# ---------- Puppet Play
start()
def st(C,f):
    al()(C,f); q=win(f,58,62,92,98); w=2*np.pi*(f-58)/16
    for S_,i in(('L',1),('R',-1)): C[S_+'a'][:,0]+=q*i*13*np.sin(w); C[S_+'w'][:,0]+=q*i*16*np.sin(w-.8); C[S_+'f'][:,0]+=q*16*np.sin(w*2+i)
    C['h'][:,2]+=q*7*np.sin(w); C['p'][:,1]-=q*.22*np.sin(w); C['n'][:,2]-=q*15*np.sin(w-.4)
state('strings','Puppet Play',1,184,[['Raises its claws','s',0,24],['Throws ten threads','a',24,10],['Lifts the player','s',34,24],['Makes the player dance','a',58,38],['Slam left, slam right','a',96,36],['Cuts the threads','r',132,52]],[Q(0,'io',base=G),
 Q(16,'io','Raises its claws',p=(-.3,0,-.4),h=(-2,0,0),s=(-10,0,0),n=(0,0,24),La=(140,30),Ra=(140,30),Xe=(30,0),Xw=(-30,0),Xf=(26,),LF=(.7,.3,0,0,10),RF=(-1.1,.4,0,0,28)),Q(23,'sm',p=(-.5,0,-.5),s=(-13,0,0)),
 Q(28,'xo','Throws ten threads',p=(.6,0,-1.1),h=(6,0,0),s=(20,0,0),n=(-24,0,10),tl=(1.5,5.6,5.8),tr=(-1.5,5.6,5.8),Xw=(20,0),Xf=(-20,),LF=(1.5,.4,0,0,8)),Q(36,'sm',tl=(1.6,5.2,5.2),tr=(-1.6,5.2,5.2),Xw=(-10,0),Xf=(20,)),
 Q(52,'io','Lifts the player',p=(-.3,0,-.3),h=(-4,0,0),s=(-8,0,0),n=(-14,0,18),tl=(2.0,3.8,9.6),tr=(-2.0,3.8,9.6),Xw=(-64,0),Xf=(8,)),Q(58,'sm'),Q(92,'sm','Makes the player dance',n=(-12,0,-14)),
 Q(98,'io','Pulls high',p=(-.5,-.3,-.1),h=(0,-14,-6),s=(-12,-16,-8),n=(-14,24,10),tl=(-.4,3.2,10.4),tr=(-3.4,2.4,10.0)),Q(104,'ci','Slams left',p=(.4,.4,-1.7),h=(8,22,8),s=(24,26,6),n=(-20,-24,-10),tl=(4.0,3.4,3.4),tr=(1.4,4.6,3.6),Xw=(0,0),LF=(1.6,.7,0,0,14)),Q(108,'co',p=(.4,.4,-1.5)),
 Q(118,'io','Pulls high again',p=(-.4,.3,-.2),h=(0,14,6),s=(-12,16,8),n=(-14,-24,-10),tr=(.4,3.2,10.4),tl=(3.4,2.4,10.0),Xw=(-60,0)),Q(126,'ci','Slams right',p=(.5,-.4,-1.9),h=(10,-22,-8),s=(26,-26,-6),n=(-22,24,10),tr=(-4.0,3.4,3.2),tl=(-1.4,4.6,3.4),Xw=(0,0),RF=(-.8,.8,0,0,30)),Q(130,'co',p=(.5,-.4,-1.7)),
 Q(146,'io','Cuts the threads',p=(0,0,-.4),h=(0,0,0),s=(0,6,0),n=(-6,-4,24),tl=(.7,3.8,6.6),tr=(-.7,4.0,6.4),Xw=(-20,0),Xf=(0,),LF=(.7,.3,0,0,12),RF=(-.6,.4,0,0,26)),Q(154,'co','Dusts off its hands',tl=(1.1,3.8,6.2),tr=(-1.1,4.0,6.8)),Q(184,'io','Loose again',base=G)],post=st)
# ---------- Three Little Ceros
start(); JB=[12+11*i for i in range(6)]                                       # one ball leaves a hand every 11 frames, right hand first
def jg(C,f):
    al()(C,f); q=win(f,6,10,74,80)
    for i,t in enumerate(JB):
        S_='RL'[i%2]; u=(f-t)/9.; z=np.where(np.abs(u)<1,np.sin(np.pi*u)*(1-np.abs(u)),0)*1.8; C[S_+'a'][:,0]+=z*15; C[S_+'e'][:,0]+=z*17; C[S_+'w'][:,0]+=z*14; C['p'][:,2]+=z*.10
    w=2*np.pi*(f-12)/22; C['n'][:,2]+=q*13*np.sin(w); C['n'][:,1]+=q*8*np.sin(w); C['p'][:,1]+=q*.2*np.sin(w); C['h'][:,2]+=q*4*np.sin(w)
state('juggle','Three Little Ceros',1,176,[['Juggles','s',0,70],['Overarm throw','a',70,12],['High lob','a',88,16],['Waits for the last one','s',104,14],['Kicks it','a',118,10],['Hops on one leg','r',128,48]],[Q(0,'io',base=G),
 Q(10,'io','Juggles three small Ceros',p=(0,0,-.6),h=(0,0,0),s=(0,0,0),n=(-14,0,6),tl=(1.9,3.7,5.7),tr=(-1.9,3.7,5.7),Xw=(24,0),Xf=(26,),LF=(.4,.5,0,0,16),RF=(-.4,.5,0,0,22)),Q(62,'sm','Watches them go round',n=(-20,0,-6)),
 Q(71,'io','Winds up',p=(-.5,-.2,-.8),h=(0,-20,0),s=(-6,-30,-6),n=(-2,44,8),tr=(-3.4,-1.4,8.6),tl=(1.8,3.8,5.9),Rw=(-20,0),LF=(1.4,.4,0,0,8),RF=(-1.0,.5,0,0,30)),Q(78,'xo','Overarm throw',p=(.6,.1,-1.0),h=(8,18,0),s=(20,30,4),n=(-18,-40,-8),tr=(-.8,6.0,6.6),Rw=(10,0),Rf=(-20,)),
 Q(92,'io','Swings the left hand low',p=(-.3,.2,-1.5),h=(6,14,0),s=(16,24,0),n=(-20,-26,16),tl=(3.0,-.6,3.4),tr=(-2.4,2.6,5.0),Lw=(10,0),Rf=(6,),Rw=(-40,0)),Q(100,'xo','High lob',p=(.1,0,-.1),h=(-6,-8,0),s=(-14,-14,0),n=(-22,18,-10),tl=(1.2,4.4,10.4),Lw=(-10,0),Lf=(-20,)),
 Q(114,'io','Leg back',p=(.3,.35,-.5),h=(6,-10,0),s=(10,-8,0),n=(6,10,14),La=(40,60),Ra=(20,66),Xe=(30,0),Xw=(-30,0),Xf=(-6,),LF=(.4,-.3,0,0,8),RF=(-3.0,0,1.5,50)),Q(121,'xo','Kicks it',p=(-.2,.4,-.45),h=(-14,14,0),s=(-6,12,0),n=(6,-18,-14),La=(70,50),Ra=(-40,50),RF=(3.6,0,2.6,-24)),
 Q(130,'io','Hops on one leg',p=(0,.4,-.2),h=(-4,8,4),s=(4,6,-8),LF=(.6,-.3,.5,14),RF=(1.6,.2,1.8,10),La=(40,70),Ra=(30,70)),Q(138,'qi',p=(.1,.4,-.8),LF=(.8,-.3,0,0),RF=(1.2,.2,1.4,14)),Q(152,'io','Finds its feet',p=(0,0,-.7),h=(0,0,0),s=(8,0,0),n=(-8,0,20),RF=(-.4,.4,0,0,24),LF=(.8,.3,0,0,12)),Q(176,'io','Loose again',base=G)],post=jg)
# ---------- Played Dead
start()
def fk(C,f):
    al(still=((62,112),))(C,f); laugh(C,f,win(f,146,150,166,174)*.8)
    for i in range(3): u=np.clip((f-88-i*3)/7,0,1); C['Lf'][:,0]-=26*np.sin(np.pi*u)                 # the one tell: a claw drums on the sand
    C['Rk'][:,0]-=20*np.where((f>70)&(f<80),np.sin((f-70)/10*np.pi)**2,0); q=win(f,20,24,34,40); C['n'][:,2]+=q*6*np.sin(f*.8); C['Ra'][:,0]+=q*5*np.sin(f*.9)
state('fake','Played Dead',1,190,[['Clutches its chest','s',0,44],['Falls over','s',44,18],['Plays dead','l',62,48],['Yanked up, claws first','a',110,14],['Wags a finger','r',124,66]],[Q(0,'io',base=G),
 Q(10,'co','Clutches its chest',p=(-.3,0,-.4),h=(-2,0,0),s=(-8,-6,4),n=(-16,8,20),tl=(-.5,2.4,6.9),tr=(.7,2.2,6.5),Xw=(20,0),Xf=(20,)),Q(28,'io','Back of the hand to its brow',p=(-.4,-.3,-.3),h=(-6,-14,-6),s=(-14,-14,-8),n=(-20,24,-26),tr=(-.9,2.6,9.9),Rw=(-60,0),Ra=(120,30),Re=(96,0),RF=(-1.4,.4,0,0,26)),Q(40,'sm',p=(-.7,-.35,-.5),s=(-18,-18,-10),n=(-24,28,-32)),
 Q(48,'ci','Knees give way',p=(-.1,0,-2.45),h=(4,0,0),s=(10,4,4),n=(16,8,14),La=(20,20),Ra=(60,30),Xe=(20,0),Xw=(0,0),Xf=(6,),**KNEEL,**FREE(-.4,.3)),Q(51,'co',p=(-.1,0,-2.35)),Q(62,'ci','Falls on its face',**lie(0)),Q(66,'co',p=(.8,0,-4.35)),Q(72,'io','Plays dead',p=(.8,0,-4.55)),Q(108,'sm'),
 Q(113,'xi','Yanked up by the back',go=(.6,0,0),p=(.6,0,-1.6),h=(40,0,0),s=(30,0,0),n=(30,0,0),Xa=(66,14),Xe=(10,0),Xw=(-10,0),Xf=(-20,),Xt=(10,10),Xk=(-30,0),Xb=(-50,0),LF=(1.0,.3,0,20,0,0,.6),RF=(-.4,.4,0,30,0,0,.6)),
 Q(118,'xo','Rips upward with both claws',go=(2.6,0,0),p=(.7,0,.2),h=(-6,0,0),s=(-14,0,0),n=(-10,0,30),La=(140,16),Ra=(140,16),Xe=(20,0),Xw=(10,0),Xf=(-6,),Xt=(0,0),Xk=(0,0),Xb=(0,0),LF=(4.0,.2,0,0,4,0,1),RF=(1.4,.3,0,30,8,0,1)),Q(126,'sm',p=(.5,0,.1),s=(-18,0,0),n=(-14,0,44)),
 Q(144,'io','Wags a finger',p=(0,.2,-.4),h=(0,-8,4),s=(6,4,-8),n=(-8,6,30),tr=(-1.2,4.6,7.6),Rw=(20,0),Rf=(20,),tl=(2.4,1.4,4.4),Lw=(-50,0),LF=(3.6,.25,0,0,12),RF=(2.0,.35,0,0,26)),Q(168,'sm',n=(-8,4,-20)),Q(190,'io','Loose again',base=at(2.6))],post=fk)
TITLE='Jestermask'
INTRO='A thin, loose hollow with a grinning mask. It moves like a puppet: joints hang, the head snaps too far to one side, and then it stands dead still. It would rather trick you than hit you.'
STEP=[('each footfall','3 dust puffs at the foot')]
NOTES=dict(
 idle=dict(do='Hangs in its joints. The head snaps over to one side and stays there without a twitch, then it snickers and the head snaps over to the other side.',sfx=[(44,'Neck clicks'),(116,'Short dry snicker'),(150,'Neck clicks twice')]),
 walk=dict(do='A tiptoe stroll. The hip swings out, the wrists flop and the head rocks from side to side.',vfx=STEP,sfx=[('0 and 34','Light clawed step')]),
 run=dict(do='Bent forward with both arms trailing behind like cloth. The head rolls with every step.',vfx=[('each footfall','5 dust puffs and 2 stones thrown back')],sfx=[('0 and 15','Fast light step, claws rattle')]),
 flinch=dict(do='A hit spins the head round to the back. It looks at you backwards for a moment, then snaps it into place.',vfx=[(0,'White flash on the mask, bone chips')],sfx=[(0,'Bone crack'),(25,'Neck snaps back')]),
 stagger=dict(do='The strings that hold it up become visible and snap one by one, and it drops in a heap. Players can attack freely from 28 to 92. New strings lift it by the wrists and put it back on its feet.',vfx=[(0,'White flash and bone chips'),('12, 16, 20','Violet strings on both wrists and the head snap and whip away'),(28,'Dust where it drops'),('86 to 124','Strings come down from the sky, go tight and lift it. They let go at 124')],sfx=[('12, 16, 20','String snaps'),(28,'Loose bones hit sand'),('95 and 104','String pulls tight, wood creaks')]),
 death=dict(do='The mask splits. It holds its face and laughs about it, opens its arms and takes a deep bow. One cut goes through all of its strings. It folds and falls on its face.',vfx=[(0,'Mask flash and bone chips'),('48 to 82','4 violet strings pull tight: wrists, head and back'),(81,'One thin white cut across all strings'),(88,'Dust under the knees'),(105,'Dust ring, small cracks'),('100 to 140','Mask dissolves'),('110 to 180','Body dissolves, ash and spirit particles rise')],sfx=[(0,'Mask splits'),(26,'Cracked laugh'),(66,'Silence'),(81,'One clean blade sound, 4 strings snap'),(104,'Body hits sand'),(112,'Dry ash wind')]),
 roar=dict(do='Last Laugh, the enrage. It doubles over laughing, stops in the middle of a laugh and hangs still. Then the strings throw it upright with the head upside down, and it tears loose.',dmg='no damage. Pushes players within 14 studs back 3 studs. Use once at 50% health',vfx=[('62 to 80','3 violet strings come down and go tight, the scene darkens'),(86,'Violet flash, 4 rings of bent air from the mouth, cracks 6 studs wide'),('86 to 118','Thin violet pressure rises around it'),('84','Dark violet pressure starts to pour off the body and stays'),('122, 126, 130','The strings snap')],sfx=[('12 to 56','Laugh that keeps getting louder'),(60,'Cut to silence'),(86,'Scream that breaks into a laugh, low pressure hum'),('122, 126, 130','String snaps')]),
 copies=dict(do='Gemelos Sonido. It bows, vanishes, and five of them stand around the target. Four are afterimages: they jump one after another and pass through. The fifth is real.',dmg='24 from the real one. The copies do nothing. 14 second cooldown. Open to hits from 104 to 126. How to tell: only the real one has a shadow and glowing eyes',vfx=[('28 to 39','Body breaks into slices. Hide the model from 32 to 36'),('36 to 62','4 copies of the model fade in around the target at 58, 116, 174 and 268 degrees from the real one. Play this same clip on them, without shadows'),('52, 60, 67, 73','Each copy starts its jump: play the clip from frame 84. Weak red lane under it'),('62, 70, 77, 83','Each copy passes through and breaks into violet mist'),('72 to 97','Full red lane, 4.4 studs wide, under the real one'),('88 to 114','3 violet claw lines behind the right hand'),(94,'One inverted frame, violet flash and sparks'),('124 to 135','Vanishes and appears back at home. Hide the model from 128 to 132')],sfx=[(31,'Sonido: a short static buzz'),('36 to 40','5 quick buzzes, one from every side'),('62, 70, 77, 83','Air rush and a giggle'),(94,'Claws hit'),(128,'Buzz'),(150,'Laugh')]),
 tumble=dict(do='Skips sideways, cartwheels at the target, turns the landing into a handspring and brings both heels down. Then it holds its arms up and waits for applause.',dmg='12 from the cartwheel and a push of 7 studs, 26 from the heels. 9 second cooldown. Open to hits from 80 to 114. Root moves 18.6 studs ahead',vfx=[('3 to 46','Red lane, 6.8 studs wide, 2 to 15 studs ahead'),('29, 36, 45, 50, 63','Dust and small stones under each hand and foot'),('25 to 55','Thin violet line behind both feet'),('46 to 78','Red circle of 6 studs, 21.4 studs ahead'),(75,'Violet flash, dust ring, 32 stones, cracks 7.4 studs wide'),('92 to 116','Short rays around the head while it poses')],sfx=[('4 and 6','Two light hops'),('22 to 50','Joints click in a fast rhythm'),(75,'Heavy impact'),(94,'It hums a small fanfare')]),
 cards=dict(do='Fans five painted mask cards and throws them wide past both sides of the target. It turns away and admires its claws while they turn round and come back through the middle. It catches all five without looking.',dmg='6 for each card on the way out, 8 for each on the way back. 9 second cooldown. Dodge the way back by stepping out of the middle lane',vfx=[('9 to 42','5 cards of 1.7 by 2.5 studs open like a fan in the right hand: grinning mask in front, hollow hole on the back'),('24 to 50','4 thin red lanes to both sides. The middle card goes over the head'),(43,'Violet flash and sparks'),('42 to 104','Cards spin on their loops with a violet trail. They hang far out from 68 to 74'),('54 to 101','Red lane, 6.4 studs wide, 4 to 29 studs ahead'),('92, 94, 96, 98, 100','Violet flash for each card that hits from behind'),('138 to 146','Cards crumble to sparks')],sfx=[(10,'Card riffle'),(43,'Five sharp whips'),('50 to 76','Spinning cards get quieter'),('76 to 98','Spinning cards get louder, now from behind'),('98 to 105','Five quick catches')]),
 strings=dict(do='Throws threads from all of its claws, ties up the target and lifts it. It makes the target dance, slams it down on one side and then on the other. At the end it cuts the threads and dusts off its hands.',dmg='grab: 6, then 16 and 22 from the slams. 15 second cooldown. If the threads miss they fall on the sand and it is open to hits from 40 to 110',vfx=[('12 to 28','Loose violet threads hang from the claws'),('8 to 35','Red lane, 5.2 studs wide, 6 to 19 studs ahead'),('28 to 147','8 threads from the finger claws to the arms, legs, head and body of the target. Small lights run along them'),('35 to 98','Target is lifted 6.4 studs and swings every 16 frames'),('80 to 107','Red circle of 4.2 studs on its left'),('105 to 129','Red circle of 4.8 studs on its right'),('104 and 126','Dust ring, stones and cracks under the target'),(147,'Threads snap at the claws')],sfx=[(12,'Threads creak'),(28,'Whip crack'),('58 to 98','Music box, one note on every swing'),('104 and 126','Heavy slams'),(147,'Threads snap')]),
 juggle=dict(do='Juggles three small Ceros. It throws one overarm, sends one up in a high lob and kicks the last one when it falls back down. The lob lands last.',dmg='12, 12, then 20 from the lob. 11 second cooldown. Hit it while it juggles, from 12 to 70, and all three go off in its hands: use the stagger',vfx=[('2 to 32','3 dark violet orbs grow in its hands'),('12 to 67','One orb leaves a hand every 11 frames and flies for 23'),('67 to 118','The third orb is thrown up 17 studs high'),('58 to 88','Red circle of 3.4 studs at the target'),('77 to 85','First orb flies'),('98 to 138','Red circle of 5 studs for the lob'),('118 to 125','Kicked orb flies'),('85, 125, 135','Each orb bursts: flash, air ring, dust, stones and cracks')],sfx=[('12 to 67','Soft hum that passes from hand to hand'),(77,'Throw'),(100,'Lob, falling whistle'),(118,'Kick'),('85, 125, 135','Cero burst, the last one deeper')]),
 fake=dict(do='Clutches its chest, puts a hand to its brow, sinks to its knees and falls on its face. It plays dead. When someone comes close, strings yank it up and both claws rip upward. Then it wags a finger.',dmg='34 inside the box and throws the target 11 studs up. 16 second cooldown. Takes double damage from 62 to 108. How to tell: the mask does not dissolve, and one claw drums on the sand at 88',vfx=[(9,'A few bone chips, far too few for a real break'),(61,'Dust where it falls'),('68 to 104','A little ash and a few spirit particles rise, copied from the real death'),('88 to 97','3 tiny dust puffs under the left claw'),('88 to 117','Red area, 8.8 studs wide, 2 to 10.6 studs ahead'),('104 to 124','3 violet strings come down to its back and wrists'),(114,'One inverted frame, 3 violet claw waves going up, 3 cracks, 24 stones')],sfx=[(9,'Badly acted groan'),(61,'Body hits sand'),('62 to 88','Silence'),('88, 91, 94','Three claw taps'),(109,'Strings pull tight'),(114,'Claws tear upward'),(150,'Laugh')]))
if __name__=='__main__':
    k.check(); k.save(H+'/../preview/motion.json',dict(states=S))
