"""Shared base for hollows that fly: wings that push down and fold on the way up, a body that rides on every beat, dangling legs, gliding, chasing, being knocked out of the air and falling.
Channels: go, go_yaw, p (body: ahead, left, up), b body, n neck+head, j jaw, fa how strongly the wings beat by themselves (1 = hover, 0 = wings follow the keys); per side v wing (up, forward, leading edge up), x fold 0..100 (minus = stretched), t/k/f leg; tail; any extra channel."""
import numpy as np; from motion import *; from common import *
SW=lambda b:b[:-2]+'.R' if b.endswith('.L') else b
BAT=dict(v=[('WingUpper.L',.72),('WingLower.L',.30,1.5),('WingFinger1A.L',.22,3),('WingFinger2A.L',.22,3.4),('WingFinger3A.L',.16,3.6),('WingFinger1B.L',.30,5),('WingFinger2B.L',.30,5.4),('WingFinger3B.L',.24,5.6)],
 x=[('WingUpper.L',(-.34,.10)),('WingLower.L',(-.10,.05)),('WingFinger1A.L',(-.72,0)),('WingFinger1B.L',(-.42,0)),('WingFinger2A.L',(-.48,0)),('WingFinger2B.L',(-.10,0)),('WingFinger3A.L',(-.16,0)),('WingFinger3B.L',(.02,0))])
class Flyer:
    def __init__(s,npz,torso,neck,jaw=None,wings=BAT,leg=None,tail=None,spine=[],extra={},springs=[],tips={},lag={},root='Root',per=48,fly=1.6,amp=34,fold=38,sweep=6,gap=.06,jawspring=.5,ride=1.,waves=()):
        r=s.r=Rig(npz); own=r.owner(); s.S=[]; s.per=per; s.ride=ride; s.waves=waves; s.amp=amp; s.foldamt=fold; s.sw=sweep; s.far=far=lambda b,c=None:(lambda q:tuple(q[np.linalg.norm(q-(r.head[r.i[b]] if c is None else c),axis=1).argmax()]))(r.P[own==r.i[b]])
        ch=dict(go=('pos',root),go_yaw=('body',[(root,1)]),p=('pos',torso),b=('body',[(torso,1)]+spine),n=('body',neck),fa=(None,[])); T_={}
        ch['j']=('body',[(jaw,1)]) if jaw else (None,[])
        for S_ in 'LR':
            f=(lambda b:b) if S_=='L' else SW
            if wings:
                ch[S_+'v']=('wing',[(f(b[0]),)+tuple(b[1:]) for b in wings['v']]); ch[S_+'x']=(None,[])
                for i,(b,(up,fw)) in enumerate(wings['x']): ch[S_+'y%d'%i]=('wing',[(f(b),1)])
                e=f(wings.get('tip',wings['v'][-3 if wings is BAT else -1][0])); T_['v'+S_]=(e,far(e)); e=f(wings['v'][min(1,len(wings['v'])-1)][0]); T_['w'+S_]=(e,tuple(r.head[r.i[f(wings.get('wrist','WingFinger1A.L'))]]) if wings is BAT else far(e))
            for q,b in zip('tkf',leg or []): ch[S_+q]=('limb',[(f(b),1)])
            for i,(b,am,ph) in enumerate(waves): ch[S_+'z%d'%i]=('wing',[(f(b),1)])
            if not leg: ch.update({S_+q:(None,[]) for q in 'tkf'})
            if leg: e=f(leg[-1]); q=r.P[np.isin(own,[r.i[e]]+r.kids[r.i[e]])]; T_['f'+S_]=(e,tuple([q[:,0].mean(),q[:,1].min()*.6+q[:,1].mean()*.4,q[:,2].min()])); T_['k'+S_]=(f(leg[1]),tuple(r.head[r.i[f(leg[1])]])); springs=springs+[dict(bones=[f(b) for b in leg],f=4.2,z=.42,drag=.9,amt=.55)]
        if tail: ch['tail']=('tail',tail); springs=springs+[dict(bones=[b[0] for b in tail],f=3.2,z=.42,drag=1.1,amt=.8)]; T_['tail']=(tail[-1][0],far(tail[-1][0]))
        if jaw and jawspring: springs=springs+[dict(bones=[jaw],f=7,z=.35,drag=.1,amt=jawspring,end=tuple(np.array(far(jaw))-r.head[r.i[jaw]]))]
        ch.update(extra); s.wx=wings['x'] if wings else []; hd=neck[-1][0]; T_.update(core=(torso,tuple(r.head[r.i[torso]]*.45+r.head[r.i[hd]]*.55)),hips=(torso,tuple(r.head[r.i[torso]])),head=(hd,tuple(r.P[own==r.i[hd]].mean(0)))); T_.update(tips); s.torso=torso
        s.tips=T_; s.k=Kit(npz,ch,{},springs=springs,lag={**dict(n=1.5,j=.5,b=.6,Lk=1.5,Rk=1.5,Lf=3,Rf=3,tail=2),**lag},tips=T_,body=torso,floor=dict(gap=gap)); s.zero={n:tuple([0]*s.k.dim[n]) for n in ch if not(n[0] in 'LR' and n[1:2]=='y')}; s.zero['fa']=(1,); s.base=dict(s.zero); s.tl=50; s.fly=fly; s.base['p']=(0,0,fly)
    # ---------- wings
    def beat(s,C,w,a=1.,fold=1.,bob=.45,body=1.):
        """w = phase. The push is fast, the lift is slower with the wing half folded"""
        g=C['fa'][:,0]*a; h=g*s.ride; u=w+.45*np.sin(w); st=np.cos(u); lift=np.maximum(0,np.sin(u+.35))**1.4
        for S_ in 'LR':
            if S_+'v' in C: C[S_+'v'][:,1]+=-g*s.amp*st+g*s.sw; C[S_+'v'][:,0]+=g*7*np.sin(u); C[S_+'v'][:,2]+=g*9*np.sin(u); C[S_+'x'][:,0]+=g*fold*s.foldamt*(1-(1-st)/2)**1*0+g*fold*s.foldamt*np.maximum(0,-np.sin(u))**1.2
            for i,(b,am,ph) in enumerate(s.waves): z_=w-ph; z_=z_+.35*np.sin(z_); C[S_+'z%d'%i][:,1]-=g*am*np.cos(z_); C[S_+'z%d'%i][:,2]+=g*am*.3*np.sin(z_)
            if S_+'t' in C: C[S_+'t'][:,0]+=h*4*np.sin(u-1+(.5 if S_=='L' else 0)); C[S_+'k'][:,0]+=h*5*np.sin(u-1.6)
        C['p'][:,2]+=-h*bob*np.sin(u-.5); C['b'][:,0]+=h*body*3*np.cos(u-.9); C['n'][:,0]-=h*body*2.6*np.cos(u-1.2)
        if 'tail' in C: C['tail'][:,0]+=h*6*np.sin(u-1.8)
    def fold(s,C):
        for S_ in 'LR':
            for i,(b,(up,fw)) in enumerate(s.wx): C[S_+'y%d'%i][:,0]+=C[S_+'x'][:,0]*up; C[S_+'y%d'%i][:,1]+=C[S_+'x'][:,0]*fw
    def alive(s,N,a=1.,extra=None,per=None,bob=.45):
        """beats a whole number of times in every clip, so it starts and ends on Idle frame 0"""
        def g(C,f):
            n=max(1,round(N/(per or s.per))); s.beat(C,2*np.pi*n*f/N,a,bob=bob)
            if extra: extra(C,f)
            s.fold(C)
        return g
    def state(s,id,name,atk,N,ph,keys,miss=None,extra=None,a=1.,per=None,**kw):
        s.k.bake(id,keys,N,post=s.alive(N,a,extra,per),**kw); x=dict(id=id,name=name,atk=atk,ph=ph,miss=None,keys=[(q.f,q.n) for q in keys if q.n])
        if miss: s.k.bake(id+'_miss',miss[1],miss[0],post=s.alive(miss[0],a,extra,per),**kw); x['miss']=miss[2]
        s.S.append(x)
    def loop(s,id,name,N,keys,per=None,a=1.,extra=None,bob=.45,**kw):
        s.k.bake(id,keys,N,loop=True,post=s.alive(N,a,extra,per,bob),**kw)
        if id!='rage': s.S.append(dict(id=id,name=name,atk=0,ph=[['Loop','l',0,N]],miss=None,keys=[(q.f,q.n) for q in keys if q.n]))
    def at(s,g,**o): return {**s.base,'go':(g,0,0),**o}
    # ---------- hurt, the same story for every flyer: o changes single keys
    def flinch(s,N=40,g=1.,**o):
        b=s.base; z=s.fly; s.state('flinch','Flinch',0,N,[['Knocked back','s',0,7],['Recover','r',7,N-7]],[K(0,base=b),K(5,'co','Mask snaps aside',**{**dict(p=(-1.1*g,.3,z+.5),b=(b['b'][0]-16*g,12*g,9*g),n=(-14*g,20*g,10*g),Lv=(12,-26,0),Rv=(4,-40,0),Xx=(10,),fa=.2),**o}),K(14,'io',p=(-.9*g,.2,z-.3),b=(b['b'][0]+4,5*g,3),n=(b['n'][0]+4,6,4),Xv=(0,10,0),fa=1),K(26,'sm','Steadies itself',p=(-.2,0,z-.1),b=(b['b'][0]+3,-2,-1),n=(b['n'][0]+3,-3,-2)),K(N,'io',base=b)])
    def stagger(s,N=144,back=5,low=0.,pit=8,side=14,**o):
        """low = body height on the ground compared to the drawn pose"""
        b=s.base; z=s.fly; h=lambda C,f:(lambda q:[osc(C,'n',1,q*3*shake(f,3,.6))])(win(f,96,99,104,112))
        s.state('stagger','Stagger',0,N,[['Knocked out of the air','s',0,30],['Grounded, open to hits','l',30,70],['Takes off','r',100,N-100]],[K(0,base=b),K(5,'co','Thrown back',go=(-1.4,0,0),p=(-.6,0,z+1.0),b=(-34,-10,10),n=(-24,-14,-8),Xv=(18,-46,0),Xx=(0,),j=(30,),Xt=(24,12),fa=0),K(17,'qo','Tumbles',go=(-back*.8,0,0),p=(-.4,.2,z+.2),b=(-12,14,-26),n=(6,10,10),Lv=(24,30,0),Rv=(-10,-30,0),Xx=(35,)),
         K(27,'ci','Hits the sand',go=(-back,0,0),p=(0,0,low),b=(pit+14,8,-side*.5),n=(26,6,-8),j=(10,),**({'tail':(s.tl,0,0)} if 'tail' in s.base else {}),Lv=(-22,28,0),Rv=(-34,14,0),Xx=(30,),Xt=(24,26),Xk=(-20,)),K(33,'co',p=(0,0,low+.35),b=(pit+4,6,-side*.4),n=(10,4,-6)),K(41,'io',p=(0,0,low),b=(pit+12,5,-side*.6),n=(24,4,-8),Lv=(-26,20,0),Rv=(-38,8,0)),
         K(64,'sm','Fights for breath',p=(.1,.1,low+.18),b=(pit+6,-4,-side*.3),n=(12,-10,4),j=(22,)),K(88,'sm',p=(0,0,low),b=(pit+12,4,-side*.5),n=(24,6,-6),j=(8,)),K(102,'sm','Shakes its head',n=(0,0,0),b=(pit+4,0,0),Xv=(4,-24,0),Xx=(16,)),K(110,'qi','Crouches',p=(0,0,low-.1),b=(pit+16,0,0),Xv=(20,-52,0),Xx=(0,),Xk=(-40,)),K(118,'xo','One hard beat lifts it',**({'tail':b['tail']} if 'tail' in b else {}),p=(0,0,z+1.0),b=(b['b'][0]-6,0,0),n=(-10,0,0),Xv=(-14,44,0),Xt=(-10,4),Xk=(-10,)),K(N,'io','Back in the air',base=s.at(-back))],extra=h)
    def death(s,N=190,low=-.2,pit=72,fall=4.,twist=26,**o):
        b=s.base; z=s.fly; h=lambda C,f:(lambda q:[osc(C,'n',1,q*4*shake(f,1)),osc(C,'n',2,q*3*shake(f,4)),osc(C,'Lx',0,q*7*shake(f,6)),osc(C,'Rx',0,q*7*shake(f,8))])(win(f,10,16,54,62))
        s.state('death','Death',0,N,[['Last blow','s',0,20],['Falls','a',20,54],['Turns to ash','r',74,N-74]],[K(0,base=b),K(6,'co','Mask splits',p=(-1.0,0,z+1.2),b=(-30,-8,8),n=(-30,-8,-6),j=(44,),Xv=(16,-48,0),Xx=(-8,),Xt=(20,14),fa=0),K(24,'sm','Beats its wings in vain',p=(-.8,.2,z+2.0),b=(-14,10,-10),n=(-24,12,8),Lv=(10,30,0),Rv=(4,10,0),Xx=(20,),fa=.5),K(44,'sm','Screams at the sky',p=(-.4,0,z+2.4),b=(-24,-6,6),n=(-38,-6,-4),j=(52,),Lv=(14,-30,0),Rv=(18,-44,0),Xx=(6,),fa=.6),K(56,'sm','Goes limp',p=(-.1,0,z+2.2),b=(0,4,8),n=(24,4,10),j=(12,),Xv=(26,-20,0),Xx=(50,),fa=0),
         K(74,'qi','Drops out of the sky',go=(fall*.55,0,0),p=(0,0,low+.6),b=(pit*.9,twist*.6,18),n=(-10,10,12),Xv=(30,-34,0),Xx=(24,),Xt=(-24,12)),K(79,'co',go=(fall*.7,0,0),p=(0,0,low+1.0),b=(pit-6,twist*.8,8),n=(-26,14,10),Xv=(6,-14,0)),K(88,'ci','Skids to a stop',go=(fall,0,0),p=(0,0,low),b=(pit,twist,-4),n=(-34,22,12),j=(24,),Lv=(-6,-6,0),Rv=(-22,-12,0),Xx=(30,),Xt=(-20,18),Xk=(-14,)),K(104,'io','Lies still',n=(-30,24,14),b=(pit+2,twist,-6),Lv=(-12,-2,0),Rv=(-28,-8,0),Xx=(36,)),K(N,'io','Gone',Xx=(38,))],extra=h)
def surf(r,x,z,bone,d=.35,back=.2):
    """front of a bone's surface at side x and height z"""
    own=r.owner(); q=r.P[own==r.i[bone]]; q=q[(abs(q[:,0]-x)<d)&(abs(q[:,2]-z)<d)]; return (x,float(q[:,1].min())+back,z)
