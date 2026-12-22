"""Shared base for hollows that stand on two legs: channels for hips, spine, neck, jaw, arms, claws, wings and feet, plus walking, running, being hit and falling.
Channels: go, p (hips: ahead, left, up), h hips, s spine, n neck+head, j jaw; per side a upper arm, e elbow, w wrist, f fingers, F foot, t/k/b free thigh, shin, foot; v and x wings; tail."""
import numpy as np; from motion import *; from common import *
SW=lambda b:b.replace('Left','Right') if 'Left' in b else b[:-2]+'.R' if b.endswith('.L') else b
class Biped:
    def __init__(s,npz,hips,spine,neck,jaw,arm,leg,wings=None,tail=None,root='Root',extra={},springs=[],tips={},lift=.9,leg_o={},lag={},floor=.03,jawspring=.5):
        r=s.r=Rig(npz); own=r.owner(); s.S=[]; ch=dict(go=('pos',root),go_yaw=('body',[(root,1)]),p=('pos',hips),h=('body',[(hips,1)]),s=('body',spine),n=('body',neck))
        if jaw: ch['j']=('body',[(jaw,1)])
        T_={}; legs={}; far=lambda b:(lambda q:tuple(q[np.linalg.norm(q-r.head[r.i[b]],axis=1).argmax()]))(r.P[own==r.i[b]])
        for S_ in 'LR':
            f=(lambda b:b) if S_=='L' else SW; A=[f(b) for b in arm['bones']]; ch[S_+'a']=('limb',[(A[0],1)]+([(f(arm['pad'][0]),arm['pad'][1])] if 'pad' in arm else [])); ch[S_+'e']=('limb',[(A[1],1)]); ch[S_+'w']=('limb',[(A[2],1)]); L=[]
            for c in arm.get('fingers',[]):
                c=[f(b) for b in c]; pts=[r.head[r.i[b]] for b in c]+[np.array(far(c[-1]))]; 
                if len(c)>1: ax=nrm(np.cross(pts[1]-pts[0],pts[2]-pts[1]))
                else: ax=nrm(np.cross(pts[1]-pts[0],nrm(np.array([-1. if S_=='L' else 1.,0.,0.])*1.0+np.array([0,.3,0]))))
                L+=[(b,(.9,.7,.6)[i],i*.7,('curl',tuple(ax))) for i,b in enumerate(c)]
            if L: ch[S_+'f']=(('curl',(1,0,0)),L)
            else: ch[S_+'f']=(None,[])
            for i,c in enumerate(arm.get('fingers',[])): T_['c%s%d'%(S_,i)]=(f(c[-1]),far(f(c[-1])))
            T_['w'+S_]=(A[2],tuple(r.head[r.i[A[2]]])); T_['e'+S_]=(A[1],tuple(r.head[r.i[A[1]]])); T_['a'+S_]=(A[0],tuple(r.head[r.i[A[0]]]))
            q=r.P[np.isin(own,[r.i[b] for b in ([A[2]]+[f(b) for c in arm.get('fingers',[]) for b in c])])]; T_['m'+S_]=(A[2],tuple(q.mean(0)))          # middle of the hand
            G=[f(b) for b in leg['bones']]; legs[S_+'F']=dict(up=G[0],lo=G[1],end=G[2],toe=G[3] if len(G)>3 else None,lift=lift,grp=0 if S_=='L' else 1,**leg_o); ch[S_+'t']=('limb',[(G[0],1)]); ch[S_+'k']=('limb',[(G[1],1)]); ch[S_+'b']=('limb',[(G[2],1)])
            q=r.P[np.isin(own,[r.i[b] for b in G[2:]])]; T_['f'+S_]=(G[2],tuple([q[:,0].mean(),q[:,1].min()*.6+q[:,1].mean()*.4,q[:,2].min()])); T_['k'+S_]=(G[1],tuple(r.head[r.i[G[1]]]))
            if wings:
                for key,bs in wings.items(): ch[S_+key]=('wing',[(f(b[0]),)+tuple(b[1:]) for b in bs]); b=f(bs[-1][0]); T_['%s%s'%(key,S_)]=(b,far(b))
        if tail: ch['tail']=('tail',tail); springs=springs+[dict(bones=[b[0]],f=3.4+.5*i,z=.4,drag=.7,amt=.8) for i,b in enumerate(tail)]; T_['tail']=(tail[-1][0],far(tail[-1][0]))
        if jaw and jawspring: springs=springs+[dict(bones=[jaw],f=7,z=.35,drag=.1,amt=jawspring,end=tuple(np.array(far(jaw))-r.head[r.i[jaw]]))]
        ch.update(extra); s.hipname=hips; s.lie=dict(h=76,s=-16,n=-72,y=26,l=8,a=0,j=26); s.hz=r.head[r.i[hips]][2]; s.q=s.hz/6.85; hd=neck[-1][0]; T_.update(core=(spine[-1][0],tuple(r.head[r.i[spine[-1][0]]]*[1,1,.6]+np.array([0,0,.4])*r.head[r.i[hd]][2])),hips=(hips,tuple(r.head[r.i[hips]])),head=(hd,tuple(r.P[own==r.i[hd]].mean(0)))); T_.update(tips)
        s.k=Kit(npz,ch,legs,springs=springs,lag={**dict(n=1.5,j=.5,Le=1,Re=1,Lw=2,Rw=2,Lf=2,Rf=2,s=.6),**lag},tips=T_,body=hips,floor=dict(gap=floor)); s.N=Kit
        s.zero={n:tuple([0]*s.k.dim[n]) for n in ch if n not in legs}; s.zero.update(LF=(0,0,0),RF=(0,0,0)); s.base=dict(s.zero); s.breath=lambda C,f,w,a:None
    def bake(s,id,keys,N,post=None,hands=True,**kw):
        """bakes a clip, then lifts any hand that dips under the ground by moving that arm, not the body"""
        k=s.k; r=k.r; F=N if kw.get('loop') else N+1; add={q:np.zeros((F,2)) for q in 'LR'}; mode='wrap' if kw.get('loop') else 'nearest'
        def p(C,f):
            if post: post(C,f)
            for q in 'LR': C[q+'a'][:,0]+=add[q][:,0]; C[q+'e'][:,0]+=add[q][:,1]
        for it in range(6):
            o=k.bake(id,keys,N,post=p,**kw)
            if not hands or it==5: break
            worst=0
            for q in 'LR':
                b,h=r.i[k.tips['a'+q][0]],r.i[k.tips['m'+q][0]]; pts=k.cloud[np.isin(k.own,k.desc(h))]; z=r.skin(o['W'],o['X'],pts)[:,:,2].min(1); d=np.maximum(0,.04-z); worst=max(worst,d.max())
                if d.max()<.05: continue
                fw=-o['W'][:,r.i[s.hipname]][:,:,1]; v=o['X'][:,h]-o['X'][:,b]; ahead=(v*fw).sum(1); L=np.linalg.norm(v,axis=1); sg=np.where(ahead>-.15*L,1.,-1.); g=np.degrees(d/np.maximum(abs(ahead),.45*L)); e=np.degrees(d/np.maximum(L,1e-6))*.5
                sm=lambda x:np.maximum(gf(mxf(x,5,mode=mode),2,mode=mode),x*.6); add[q][:,0]+=np.clip(sg*sm(np.minimum(g,16)),-16,16)*1.05; add[q][:,1]+=sm(np.minimum(e,10))
            if worst<.05: break
        return o
    def state(s,id,name,atk,N,ph,keys,miss=None,**kw):
        s.bake(id,keys,N,**kw); x=dict(id=id,name=name,atk=atk,ph=ph,miss=None,keys=[(q.f,q.n) for q in keys if q.n])
        if miss: s.bake(id+'_miss',miss[1],miss[0],**kw); x['miss']=miss[2]
        s.S.append(x)
    # ---------- life between the keys
    def alive(s,per,c=1,a=1.,wing=0.,extra=None):
        """breathing that is at the same point on frame 0 of every clip"""
        def g(C,f):
            w=2*np.pi*f/per*c; q=s.q; C['p'][:,2]+=.05*q*a*np.sin(w); C['s'][:,0]+=1.5*a*np.sin(w-.4); C['h'][:,0]-=.5*a*np.sin(w-.4); C['n'][:,0]-=1.3*a*np.sin(w-1.); C['n'][:,1]+=1.0*a*np.sin(w/2)*(1 if c%2==0 else 0)
            for S_,i in(('L',1),('R',-1)):
                C[S_+'a'][:,1]+=1.5*a*np.sin(w-.8); C[S_+'a'][:,0]+=1.2*a*np.sin(w-.6+.4*i); C[S_+'e'][:,0]+=1.8*a*np.sin(w-1.3); C[S_+'w'][:,0]+=2.*a*np.sin(w-1.9)
                if S_+'f' in C: C[S_+'f'][:,0]+=3.*a*np.sin(w-2.4+.5*i)
                if S_+'v' in C: C[S_+'v'][:,0]+=wing*np.sin(w-.9); 
                if S_+'x' in C: C[S_+'x'][:,0]+=wing*1.2*np.sin(w-1.7)
            if 'tail' in C: C['tail'][:,1]+=6*a*np.sin(w/2 if c%2==0 else w); C['tail'][:,0]+=2.5*a*np.sin(w-1)
            if 'j' in C: C['j'][:,0]+=1.5*a*np.sin(w-.7)
            if extra: extra(C,f)
        return g
    def idle(s,N,c,keys,wing=4,extra=None,a=1.): s.state('idle','Idle',0,N,[['Loop','l',0,N]],keys,loop=True,post=s.alive(N,c,a,wing,extra))
    def rage(s,N,c,keys,wing=8,extra=None,a=2.): s.bake('rage',keys,N,loop=True,post=s.alive(N,c,a,wing,extra))
    def gait(s,id,name,N,duty,stride,lift,pose,bob=.12,sway=.18,hip=5,twist=9,lean=2.5,arm=20,elbow=10,out=0,center=0,heel=14,toe=26,wing=0,nod=1.5,extra=None,label=('Left foot lands','Right foot lands'),armout=0):
        q=s.q; fly=duty<.5
        def g(C,f):
            w=2*np.pi*f/N; ph=duty*np.pi if fly else (duty-.5)*2*np.pi; C['p'][:,2]+=-bob*q*np.cos(2*w-(2*ph if fly else ph)); C['p'][:,1]+=sway*q*np.sin(w-(duty-.5)*np.pi); C['p'][:,0]+=.05*q*np.sin(2*w)
            C['h'][:,1]-=hip*np.cos(w-.15); C['h'][:,2]+=lean*np.sin(w-.1)*(1 if not fly else .6); C['s'][:,1]+=twist*np.cos(w-.35); C['s'][:,2]-=lean*1.2*np.sin(w-.3); C['s'][:,0]+=nod*1.2*np.cos(2*w-.8); C['n'][:,1]-=(twist-hip)*.9*np.cos(w-.5); C['n'][:,0]-=nod*np.cos(2*w-1.4); C['n'][:,2]+=lean*.5*np.sin(w-.4)
            for S_,i in(('L',1),('R',-1)):
                c=np.cos(w-.25); C[S_+'a'][:,0]-=i*arm*c; C[S_+'e'][:,0]-=i*elbow*np.cos(w-.7); C[S_+'e'][:,0]+=elbow*.3; C[S_+'w'][:,0]-=i*elbow*.8*np.cos(w-1.1); C[S_+'a'][:,1]+=armout*np.cos(2*w-.6)
                if S_+'v' in C: C[S_+'v'][:,0]+=wing*np.cos(2*w-.9); 
                if S_+'x' in C: C[S_+'x'][:,0]+=wing*1.2*np.cos(2*w-1.7)
            if 'tail' in C: C['tail'][:,1]+=9*np.cos(w-1.2); C['tail'][:,0]+=3*np.cos(2*w-1)
            if 'j' in C: C['j'][:,0]+=nod*1.2*np.cos(2*w-1.6)
            if extra: extra(C,f,w)
        s.state(id,name,0,N,[['Loop','l',0,N]],[K(0,'sm',label[0],base=pose),K(N//2,'sm',label[1])],loop=True,post=g,gait=walk_gait(['LF','RF'],N,duty,stride*q,lift*q,center=center,heel=heel,toe=toe,out=out,phase=dict(LF=0,RF=.5)),speed=stride*q/(duty*N/60))
    def dash(s,C,f,f0,f1,P,duty=.45,lift=1.2,first='R',lead=.3,out=.2,toe=30):
        """running steps inside an attack: each foot stays where it lands while the body passes over it"""
        G=C['go'][:,0]; q=s.q; F=len(f)
        for S_ in 'LR':
            V=C[S_+'F']; t0=f0+(0 if S_==first else P/2); T0=[]; t=t0
            while t+P*duty<f1: T0.append(t); t+=P
            pos=[V[int(f0),0]]+[np.interp(c+P*duty*.5,f,G)+lead*q for c in T0]+[V[min(F-1,int(f1)),0]]; on=[(-1e9,min(f0+(0 if S_==first else P/2)-P*(1-duty),1e9))]+[(c,c+P*duty) for c in T0]+[(f1,1e9)]; on[0]=(-1e9,max(f0-P*.3,on[0][1]))
            for x in range(F):
                if x<=on[0][1] or x>=f1: continue
                for i,(a,b) in enumerate(on):
                    if a<=x<=b: V[x,:4]=[pos[i],V[x,1]*.3+out,0,toe*max(0,(x-(a+b)/2)/max(1,(b-a)/2)) if i else 0]; break
                    if x<a:
                        b0=on[i-1][1]; u=(x-b0)/max(1e-6,a-b0); g=u*u*(3-2*u); V[x,:4]=[pos[i-1]+(pos[i]-pos[i-1])*g,V[x,1]*.3+out,lift*q*np.sin(np.pi*u)**1.1,toe*(1-u)**1.2-10*u*u]; break
    # ---------- hurt
    def flinch(s,N=34,a=1.,side=1,**o):
        B=s.base; q=s.q; j=dict(j=(30*a,)) if 'j' in B else {}; j0=dict(j=B['j']) if 'j' in B else {}; ad=lambda n,*v:tuple(np.array(B[n],float)+np.array(v+(0,)*(len(B[n])-len(v)))*a)
        W=lambda x,y:{**({'Xv':ad('Lv',x)} if 'Lv' in B else {}),**({'Xx':ad('Lx',y)} if 'Lx' in B else {})}
        s.state('flinch','Flinch',0,N,[['Knocked back','s',0,7],['Recover','r',7,N-7]],[K(0,base=B),K(4,'co','Mask snaps aside',p=ad('p',-.5*q,.15*q*side,-.15*q),h=ad('h',-5,6*side,3*side),s=ad('s',-13,13*side,7*side),n=ad('n',-16,24*side,13*side),La=ad('La',22,20),Le=ad('Le',18),Lf=(-18,),Ra=ad('Ra',10,26),Re=ad('Re',26),Rf=(-18,),**j,**W(18,12)),
            K(9,'io',p=ad('p',-.42*q,.08*q*side,-.3*q),s=ad('s',-6,8*side,4*side),n=ad('n',-4,14*side,8*side),**({'j':(12*a,)} if j else {}),**W(-8,-6)),K(19,'io','Shakes it off',p=ad('p',-.12*q,0,-.12*q),h=ad('h',2,-2*side),s=ad('s',5,-5*side,-2*side),n=ad('n',7,-9*side,-4*side),La=ad('La',-3),Ra=ad('Ra',-3),**W(3,2)),K(N,'io',base=B)],post=s.alive(120,1),**o)
    def stagger(s,N=132,back=4.4,knee=None,side='R',hold=70,**o):
        """thrown back two steps, drops on one knee, gets up again"""
        B=s.base; q=s.q; O='L' if side=='R' else 'R'; sg=-1 if side=='R' else 1; z=knee if knee is not None else -s.hz*.36; J=lambda v:({'j':(v,)} if 'j' in B else {}); W=lambda x,y:{**({'Xv':(x,0,0)} if 'Lv' in B else {}),**({'Xx':(y,0,0)} if 'Lx' in B else {})}; g=-back*q
        D=lambda a,b,c=0,**k:{**dict(p=(a,0,b)),**k}
        s.state('stagger','Stagger',0,N,[['Thrown back','s',0,26],['On one knee, open to hits','l',26,hold],['Gets up','r',26+hold,N-26-hold]],[K(0,base=B),
            K(5,'co','Mask thrown back',go=(g*.3,0,0),p=(-.7*q,0,-.1*q),h=(-10,4*sg,2),s=(-20,-14*sg,-6),n=(-26,-16*sg,-8),La=(34,46),Le=(34,0),Ra=(24,52),Re=(44,0),Xf=(-22,),**J(36),**W(30,20),**{O+'F':(g*.35-.3,.2,.5,-14),side+'F':(g*.1,.1,0,20)}),
            K(13,'io',go=(g*.75,0,0),p=(-.5*q,.1,-.5*q),h=(2,0,3),s=(6,6*sg,4),n=(4,8*sg,6),La=(10,30),Ra=(14,34),Xe=(24,0),**J(14),**W(-6,-6),**{O+'F':(g*.95,.3,0,0),side+'F':(g*.55,.1,.5,18)}),
            K(26,'ci','Drops on one knee',go=(g,0,0),p=(-.1*q,0,z),h=(8,0,2),s=(26,-6*sg,-5),n=(18,6*sg,-8),**{O+'a':(48,16),O+'e':(18,0),side+'a':(30,22),side+'e':(8,0),O+'F':(g+1.5*q,.3,0,0),side+'F':(g-1.5*q,.1,.1,62)},Xw=(0,0),Xf=(6,),**J(20),**W(-14,-14)),
            K(33,'co',p=(-.05*q,0,z+.16*q),s=(21,-5*sg,-4),**W(-6,-8)),K(52,'sm','Heaves for breath',p=(0,.05,z+.06*q),s=(28,-8*sg,-6),n=(22,4*sg,-6),**J(12)),K(72,'sm',p=(0,.05,z+.18*q),s=(22,-5*sg,-3),n=(16,-8*sg,6),**J(22)),K(90,'sm',p=(0,.05,z+.04*q),s=(29,-7*sg,-5),n=(24,2*sg,-3),**J(8)),
            K(26+hold+13,'io','Pushes itself up',p=(.1*q,0,-.7*q),h=(6,0,0),s=(16,0,0),n=(2,0,0),Xa=(22,14),Xe=(16,0),**J(10),**{side+'F':(g-.2,.1,0,12),O+'F':(g+.9*q,.2,0,0)},**W(4,2)),K(N,'io',base={**s.shift(g)})],post=s.alive(120,1),**o)
    def shift(s,g,**o): B=dict(s.base); B['go']=(g,0,0); [B.__setitem__(n,(B[n][0]+g,)+tuple(B[n][1:])) for n in('LF','RF')]; return {**B,**o}
    def death(s,kind='front',N=176,**o):
        """front: knees, then face down. back: arms wide, onto its back"""
        B=s.base; q=s.q; J=lambda v:({'j':(v,)} if 'j' in B else {}); W=lambda x,y,z=0:{**({'Xv':(x,z,0)} if 'Lv' in B else {}),**({'Xx':(y,0,0)} if 'Lx' in B else {})}; z=-s.hz; Y=s.lie
        def dd(C,f): s.alive(120,1)(C,f); u=win(f,6,12,34,44); C['n'][:,1]+=u*2.6*shake(f,1); C['n'][:,2]+=u*2.6*shake(f,4); C['s'][:,1]+=u*1.4*shake(f,7); [C[x].__setitem__((slice(None),0),C[x][:,0]+u*2.4*shake(f,i*3)) for i,x in enumerate(['La','Ra','Le','Re'])]
        a=[K(0,base=B),K(6,'co','Mask is split',p=(-.6*q,0,-.2*q),h=(-8,-6,-2),s=(-18,-14,-8),n=(-20,-24,-16),La=(20,40),Ra=(40,30),Xe=(40,0),Xf=(-20,),**J(30),**W(20,12),LF=(-.5,.1,0,0),RF=(-1.2*q,.3,.1,0)),
            K(20,'io','Screams at the sky',p=(-.5*q,0,-.35*q),h=(-6,4,0),s=(-24,6,3),n=(-40,8,6),Xa=(18,64),Xe=(52,0),Xw=(-24,0),Xf=(-30,),**J(44),**W(44,30,-10)),K(34,'sm',s=(-27,-4,-3),n=(-44,-6,-5),**W(48,34,-10))]
        if kind=='front': a+=[K(46,'ci','Falls on its knees',p=(-.1*q,0,z*.42),h=(4,0,2),s=(14,3,4),n=(20,8,8),Xa=(4,14),Xe=(12,0),Xw=(0,0),Xf=(4,),**J(16),**W(-10,-12),LF=(-1.7*q,.1,.1,64),RF=(-1.9*q,.2,.1,64)),K(53,'co',p=(-.1*q,0,z*.42+.14*q),s=(10,4,5),n=(24,6,10)),
            K(64,'sm','Sways',p=(-.2*q,.1*q,z*.42+.1*q),h=(-3,0,-2),s=(4,-4,-3),n=(12,-8,-8),**J(26)),K(82,'ci','Falls on its face',p=(1.0*q,0,z*.86),h=(Y['h']-4,4,4),s=(Y['s'],5,3),n=(Y['n'],Y['y']*.5,Y['l']),La=(Y['h']+Y['s']+80+Y['a'],30),Ra=(Y['h']+Y['s']+64+Y['a'],54),Le=(10,0),Re=(34,0),Xw=(-8,0),Xf=(-8,),**J(20),**W(24,10),LF=(-3.4*q,.1,.2,80,0,0,0),RF=(-3.6*q,.2,.2,80,0,0,0),Lt=(Y['h']-88,8),Rt=(Y['h']-94,12),Lk=(-8,0),Rk=(-16,0),Xb=(-30,0)),K(87,'co',p=(1.05*q,0,z*.82),s=(Y['s']-4,5,4),**W(4,-6)),K(95,'io','Lies still',p=(1.05*q,0,z*.9),h=(Y['h'],4,4),s=(Y['s'],6,3),n=(Y['n'],Y['y'],Y['l']),**J(Y['j']),**W(-16,-18)),K(N,'io','Gone',**W(-22,-24))]
        else: a+=[K(44,'io','Rocks back',p=(-1.2*q,0,-.5*q),h=(-16,0,2),s=(-18,2,2),n=(-24,0,0),Xa=(40,40),LF=(-.4,.2,.3,-20),RF=(-1.4*q,.3,0,16)),K(64,'ci','Crashes onto its back',p=(-3.0*q,0,z*.84),h=(-82,3,3),s=(-4,4,2),n=(10,16,8),La=(30,78),Ra=(20,86),Xe=(20,0),Xw=(-10,0),Xf=(-6,),**J(36),**W(50,30,0),LF=(1.,.3,1.5,-60,0,0,0),RF=(1.,.4,1.5,-60,0,0,0),Lt=(44,10),Rt=(26,16),Lk=(-60,0),Rk=(-34,0),Xb=(10,0)),K(70,'co',p=(-3.05*q,0,z*.78),n=(-6,16,8),Lt=(56,12),Rt=(38,18)),K(80,'io','Lies still',p=(-3.05*q,0,z*.84),h=(-86,3,3),n=(6,24,10),Lt=(24,14),Rt=(12,20),Lk=(-40,0),Rk=(-20,0),**J(24)),K(N,'io','Gone',Xf=(10,))]
        s.state('death','Death',0,N,[['Last blow','s',0,36],['Falls','a',36,50],['Breaks into spirit dust','r',84,N-84]],a,post=dd,**o)
