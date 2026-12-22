"""Shared base for hollows on four legs: walking, galloping, being hit, falling, plus life between the keys.
Channels: go, go_yaw, p (hips: ahead, left, up), h hips (nose down, turn left, lean left), s spine and chest, n neck and head, j jaw, tail.
Planted feet LF RF LH RH = (ahead, out, up, pitch, yaw, knee, weight). Weight 0 = the leg hangs free and follows a/e/w (front) and t/k/b (hind)."""
import numpy as np; from motion import *; from common import *
FEET=('LF','RF','LH','RH'); SW=lambda b:b.replace('Left','Right')
class Quad:
    def __init__(s,npz,tail=('Tail1','Tail2'),tips={},springs=[],lift=.7,lag={},spine=(('Spine',.45),('Chest',.55,1)),neck=(('Neck',.4),('Head',.6,1)),jaw='Jaw',extra={},floor=.03,front=('LeftFrontUpperLeg','LeftFrontLowerLeg','LeftFrontPaw','LeftFrontToes'),hind=('LeftHindThigh','LeftHindShin','LeftHindHock','LeftHindPaw')):
        r=s.r=Rig(npz); own=r.owner(); s.S=[]; far=s.far=lambda b:(lambda q:tuple(q[np.linalg.norm(q-r.head[r.i[b]],axis=1).argmax()]))(r.P[own==r.i[b]])
        ch=dict(go=('pos','Root'),go_yaw=('body',[('Root',1)]),p=('pos','Hips'),h=('body',[('Hips',1)]),s=('body',list(spine)),n=('body',list(neck)),j=('body',[(jaw,1)]),tail=('tail',[(b,1/len(tail)*1.5,i*2) for i,b in enumerate(tail)])); legs={}; T_={}
        s.hz=r.head[r.i['Hips']][2]; q=s.q=s.hz/2.2
        for S_ in 'LR':
            f=(lambda b:b) if S_=='L' else SW; F=[f(b) for b in front]; H=[f(b) for b in hind]; pj=r.head[r.i[H[3]]]
            legs[S_+'F']=dict(up=F[0],lo=F[1],end=F[2],toe=F[3],lift=lift*q,grp=0 if S_=='L' else 1); legs[S_+'H']=dict(up=H[0],lo=H[1],end=H[2],toe=H[3],lift=lift*q,grp=1 if S_=='L' else 0,ball=(pj[0],pj[1]-.1*q,0.),heel=(pj[0],pj[1]+.1*q,0.))
            for k,b in zip('aew',F): ch[S_+k]=('limb',[(b,1)])
            for k,b in zip('tkb',H): ch[S_+k]=('limb',[(b,1)])
            for n,b in(('f',F),('b',H)): e=r.P[np.isin(own,[r.i[x] for x in b[2:]])]; T_[n+S_]=(b[3],(e[:,0].mean(),e[:,1].min(),.1*q)); T_['k'+n+S_]=(b[1],tuple(r.head[r.i[b[1]]]))
        T_.update(core=('Spine',tuple(r.head[r.i['Spine']])),hips=('Hips',tuple(r.head[r.i['Hips']])),chest=('Chest',tuple(r.P[own==r.i['Chest']].mean(0))),head=('Head',tuple(r.P[own==r.i['Head']].mean(0))),tail=(tail[-1],far(tail[-1]))); T_.update(tips); ch.update(extra)
        s.k=Kit(npz,ch,legs,springs=[*springs,*[dict(bones=[b],f=3.6+.6*i,z=.4,drag=.6,amt=.75) for i,b in enumerate(tail)],dict(bones=[jaw],f=8,z=.35,drag=.1,amt=.4,end=tuple(np.array(far(jaw))-r.head[r.i[jaw]]))],lag={**dict(n=1.5,j=.5,tail=2,s=.5),**lag},tips=T_,body='Hips',floor=dict(gap=floor))
        s.base={n:tuple([0]*s.k.dim[n]) for n in ch}; s.base.update({n:(0,0,0,0,0,0,1) for n in FEET})
    def bake(s,id,keys,N,**kw): return s.k.bake(id,keys,N,**kw)
    def state(s,id,name,atk,N,ph,keys,miss=None,**kw):
        s.bake(id,keys,N,**kw); x=dict(id=id,name=name,atk=atk,ph=ph,miss=None,keys=[(q.f,q.n) for q in keys if q.n])
        if miss: s.bake(id+'_miss',miss[1],miss[0],**kw); x['miss']=miss[2]
        s.S.append(x)
    def at(s,g,**o):
        B=dict(s.base); B['go']=(g,0,0); [B.__setitem__(n,(B[n][0]+g,)+tuple(B[n][1:])) for n in FEET]; return {**B,**o}
    @staticmethod
    def feet(g,F=(0,0),H=(0,0),out=.0,**o):
        """all four planted: F and H = how far left and right foot stand ahead of their rest spot"""
        return {**dict(LF=(g+F[0],out),RF=(g+F[1],out),LH=(g+H[0],out),RH=(g+H[1],out)),**o}
    @staticmethod
    def up(g,h=1,front=True,hind=True): return {n:(g,0,h,0,0,0,0) for n in FEET if (n[1]=='F' and front) or (n[1]=='H' and hind)}
    def alive(s,per=120,c=1,a=1.,extra=None):
        def g(C,f):
            w=2*np.pi*f/per*c; q=s.q; C['p'][:,2]+=.035*q*a*np.sin(w); C['s'][:,0]+=1.3*a*np.sin(w-.4); C['n'][:,0]-=1.6*a*np.sin(w-1.); C['n'][:,1]+=(1.2*a*np.sin(w/2) if c%2==0 else 0); C['j'][:,0]+=1.8*a*np.sin(w-.7); C['tail'][:,1]+=7*a*np.sin(w/2 if c%2==0 else w); C['tail'][:,0]+=3*a*np.sin(w-1)
            if extra: extra(C,f)
        return g
    def idle(s,N,c,keys,extra=None): s.state('idle','Idle',0,N,[['Loop','l',0,N]],keys,loop=True,post=s.alive(N,c,1,extra))
    def rage(s,N,c,keys,extra=None,a=2.): s.bake('rage',keys,N,loop=True,post=s.alive(N,c,a,extra))
    def walk(s,id,name,N,stride,lift,pose,duty=.66,bob=.05,sway=.10,lean=3,yaw=5,nod=3,out=0,extra=None,toe=(12,34),label='Left hind foot lands'):
        q=s.q; ph=dict(LH=0,LF=.25,RH=.5,RF=.75)
        def g(C,f):
            w=2*np.pi*f/N; C['p'][:,2]+=bob*q*np.cos(2*w+.6); C['p'][:,1]+=sway*q*np.sin(w-.9); C['h'][:,1]+=yaw*np.cos(w-.3); C['h'][:,2]-=lean*np.sin(w-.6); C['s'][:,1]-=yaw*1.7*np.cos(w-.7); C['s'][:,2]+=lean*1.6*np.sin(w-1.4); C['s'][:,0]+=nod*.5*np.cos(2*w-.5); C['n'][:,1]+=yaw*.9*np.cos(w-.9); C['n'][:,2]-=lean*.7*np.sin(w-1.5); C['n'][:,0]+=nod*np.cos(2*w-1.3); C['j'][:,0]+=nod*.7*np.cos(2*w-1.6); C['tail'][:,1]-=12*np.cos(w-1.4); C['tail'][:,0]+=4*np.cos(2*w-1)
            if extra: extra(C,f,w)
        gt=s.mix(N,duty,stride*q,lift*q,ph,out,toe); s.state(id,name,0,N,[['Loop','l',0,N]],[K(0,'sm',label,base=pose),K(N//2,'sm')],loop=True,post=g,gait=gt,speed=stride*q/(duty*N/60))
    def gallop(s,id,name,N,stride,lift,pose,duty=.28,flex=9,bob=.22,pitch=5,ph=dict(RH=0,LH=.11,RF=.43,LF=.54),center=(.35,.1),toe=(10,50),out=0,extra=None,nod=5):
        """gathers its hind legs under the body, throws itself forward, lands on the front paws"""
        q=s.q
        def g(C,f):
            w=2*np.pi*f/N; c=np.cos(w+.35); C['h'][:,0]+=-flex*c+pitch*np.cos(w-2.6); C['s'][:,0]+=2*flex*c; C['n'][:,0]-=flex*.9*np.cos(w-.1)+pitch*np.cos(w-2.8)*.8; C['p'][:,2]+=bob*q*np.cos(w-2*np.pi*.86); C['p'][:,0]+=.06*q*np.sin(w); C['h'][:,2]+=3*np.sin(w-.4); C['h'][:,1]+=3*np.sin(w); C['s'][:,1]-=4*np.sin(w-.3); C['j'][:,0]+=nod*np.cos(w-1.8); C['tail'][:,0]+=16*np.cos(w-1.6); C['tail'][:,1]+=6*np.sin(w-1)
            if extra: extra(C,f,w)
        gt=s.mix(N,duty,stride*q,lift*q,ph,out,toe,dict(LF=center[1],RF=center[1],LH=center[0],RH=center[0])); s.state(id,name,0,N,[['Loop','l',0,N]],[K(0,'sm','Hind legs strike',base=pose),K(N//2,'sm','Lands on its front paws')],loop=True,post=g,gait=gt,speed=stride*q/(duty*N/60))
    def mix(s,N,duty,stride,lift,ph,out,toe,center=None):
        A=walk_gait(['LF','RF'],N,duty,stride,lift*1.05,center={n:(center or {}).get(n,0)*s.q for n in FEET},heel=4,toe=toe[1]*.8,out=out,phase=ph); B=walk_gait(['LH','RH'],N,duty,stride,lift,center={n:(center or {}).get(n,0)*s.q for n in FEET},heel=toe[0],toe=toe[1],out=out,phase=ph); return lambda C,f:(A(C,f),B(C,f))
    # ---------- hurt
    def flinch(s,N=34,a=1.,side=1,**o):
        q=s.q; b=s.base; ad=lambda n,*v:tuple(np.array(b[n][:3],float)+np.array(v+(0,)*(3-len(v)))*a)
        s.state('flinch','Flinch',0,N,[['Knocked back','s',0,7],['Recover','r',7,N-7]],[K(0,base=b),K(4,'co','Mask snaps aside',p=ad('p',-.35*q,.10*q*side,-.10*q),h=ad('h',-5,-4*side,5*side),s=ad('s',-9,14*side,9*side),n=ad('n',-14,30*side,18*side),j=(28*a,),tail=(26,-20*side,0)),K(9,'io',p=ad('p',-.30*q,.06*q*side,-.22*q),s=ad('s',6,8*side,4*side),n=ad('n',10,16*side,10*side),j=(10,)),K(18,'io','Shakes it off',p=ad('p',-.1*q,0,-.1*q),h=ad('h',1,2*side,-2*side),s=ad('s',3,-5*side,-3*side),n=ad('n',5,-14*side,-9*side),tail=(-6,8*side,0)),K(N,'io',base=b)],post=s.alive(120,1),**o)
    def stagger(s,N=130,back=3.4,drop=.95,pit=17,**o):
        """thrown back on its hind legs, front legs buckle, chest in the sand"""
        q=s.q; b=s.base; g=-back*q; E=(1.0*q,.25*q)
        s.state('stagger','Stagger',0,N,[['Thrown back','s',0,26],['Front legs buckle, open to hits','l',26,66],['Gets up','r',92,N-92]],[K(0,base=b),K(5,'co','Mask thrown back',go=(g*.3,0,0),p=(-.3*q,0,.15*q),h=(-16,5,4),s=(-14,12,8),n=(-26,18,12),j=(38,),tail=(30,0,0),**{**s.feet(g*.2,H=(.2,.0)),'LF':(g*.3,.1,.8*q,-10,0,0,.0),'RF':(g*.3,.1,.6*q,-10,0,0,.0)},La=(46,14),Le=(-30,0),Ra=(30,18),Re=(-40,0)),
            K(14,'io',go=(g*.75,0,0),p=(-.1*q,0,-.15*q),h=(-6,-3,-3),s=(-2,-8,-4),n=(4,-12,-8),j=(14,),**s.feet(g*.75,F=(.5*q,.2*q),H=(-.1*q,.2*q),out=.1*q)),K(26,'ci','Front legs buckle',go=(g,0,0),p=(-.35*q,0,-drop*.38*q),h=(pit,0,4),s=(10,6,5),n=(-19,10,14),j=(8,),tail=(-10,0,0),**s.feet(g,F=(.85*q,.5*q),H=(-.1*q,.25*q),out=.22*q)),K(32,'co',p=(-.35*q,0,-drop*.28*q),h=(pit-3,0,3),n=(-22,8,10)),
            K(50,'sm','Heaves for breath',p=(-.35*q,.04,-drop*.40*q),s=(12,4,3),n=(-17,4,6),j=(0,)),K(70,'sm','Shakes the blood out of its mask',p=(-.35*q,0,-drop*.28*q),s=(8,-5,-3),n=(-22,-14,-12),j=(8,)),K(78,'sm',n=(-20,16,12)),K(86,'sm',p=(-.35*q,0,-drop*.38*q),n=(-18,-8,-6),j=(-4,)),K(104,'io','Pushes itself up',p=(-.1*q,0,-.3*q),h=(4,0,0),s=(2,0,0),n=(-6,0,0)),K(N,'io',base=s.at(g))],post=s.alive(120,1),**o)
    def death(s,N=176,side=1,low=.86,lie=90,**o):
        """rears up and screams, legs give way, falls on its side"""
        q=s.q; b=s.base; z=-s.hz*low; d=side
        def dd(C,f): s.alive(120,1)(C,f); u=win(f,6,12,36,44); C['n'][:,1]+=u*3*shake(f,1); C['n'][:,2]+=u*3*shake(f,4); C['s'][:,1]+=u*1.6*shake(f,7); u=win(f,84,86,92,112); C['Lt'][:,0]+=u*7*shake(f,2,.6); C['Ra'][:,0]+=u*7*shake(f,5,.6)
        s.state('death','Death',0,N,[['Last blow','s',0,42],['Falls','a',42,38],['Breaks into spirit dust','r',80,N-80]],[K(0,base=b),K(6,'co','Mask is split',p=(-.4*q,0,0),h=(-10,8,6),s=(-12,16,10),n=(-20,28,18),j=(34,),tail=(20,-16,0)),
            K(20,'io','Screams at the sky',p=(-.55*q,0,.0),h=(-34,0,0),s=(-20,-4,-3),n=(-30,-6,-6),j=(46,),tail=(-24,0,0),LF=(.2,.2,1.5*q,0,0,0,0),RF=(.2,.2,1.3*q,0,0,0,0),LH=(-.1,.15),RH=(.25,.15),La=(34,18),Le=(-52,0),Ra=(14,22),Re=(-70,0),Xw=(-20,0)),K(36,'sm',h=(-39,3,3),s=(-22,4,3),n=(-34,6,6),La=(16,20),Ra=(36,20)),
            K(50,'ci','Front legs hit the sand',p=(-.2*q,0,-.25*q),h=(10,0,0),s=(8,3,4),n=(16,6,8),j=(18,),LF=(.5*q,.2,0),RF=(.1*q,.3,0),Xe=(0,0),Xa=(0,0),Xw=(0,0)),K(62,'sm','Sways',p=(-.2*q,.12*q*d,-.45*q),h=(7,2*d,9*d),s=(8,-6*d,4*d),n=(18,-14*d,-10*d)),
            K(80,'ci','Falls on its side',p=(-.1*q,.5*q*d,z),h=(2,6*d,lie*d),s=(6,8*d,5*d),n=(6,14*d,8*d),j=(26,),tail=(-6,10,0),**s.up(0),La=(34,-20*d),Ra=(10,-14*d),Le=(-40,0),Re=(-50,0),Lt=(20,-20*d),Rt=(-6,-12*d),Lk=(-16,0),Rk=(-4,0),Xb=(10,0)),K(85,'co',p=(-.1*q,.5*q*d,z+.12*q),h=(1,6*d,(lie-9)*d)),K(94,'io','Lies still',p=(-.1*q,.5*q*d,z),h=(2,6*d,lie*d),n=(12,8*d,12*d),j=(14,),Lt=(30,-20*d),La=(22,-20*d)),K(N,'lin',base={})],post=dd,**o)
