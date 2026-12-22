"""Skeleton and skin weights in plain numpy (units: reference pixels, x=its left, -y=front, z=up; ground at 0)."""
import numpy as np, os, sys, importlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
A=np.array; D=os.path.dirname(os.path.abspath(__file__))+'/../'; W=D+'.work/'; GZ=1.5; S=5/110
SM=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def _b():
    B=[('Root',None,(0,0,0),(0,0,40)),('Torso','Root',(0,2,92),(0,2,200)),('Head','Torso',(0,-46,290),(0,-46,325)),('Jaw','Head',(0,-60,236),(0,-104,205)),
     ('Lure1','Head',(0,-57,312),(0,-82.5,350)),('Lure2','Lure1',(0,-82.5,350),(0,-116,373)),('Lure3','Lure2',(0,-116,373),(0,-160,352)),('Lure4','Lure3',(0,-161,349),(0,-161,322)),('Lure5','Lure4',(0,-161,322),(0,-162,274))]
    for n,s in(('Left',1),('Right',-1)):
        B+=[(n+'Arm','Torso',(84*s,3,241),(117*s,4,150)),(n+'Hand',n+'Arm',(117*s,4,150),(132*s,-22,92)),(n+'Fingers',n+'Hand',(134*s,-22,90),(118*s,-22,45)),(n+'Leg','Root',(54*s,-2,90),(54*s,10,26)),(n+'Foot',n+'Leg',(54*s,10,26),(74*s,-36,6))]
    return {n:dict(parent=p,head=A(h,float)+[0,0,GZ if n!='Root' else 0],tail=A(t,float)+[0,0,GZ]) for n,p,h,t in B}
BONES=_b(); NAMES=list(BONES)
def weights(g,v,side=1):
    """dict bone -> weight array for group g; v already mirrored for side -1, without the ground lift"""
    s='Left' if side>0 else 'Right'; x,y,z=v.T; ax=np.abs(x); one=np.ones(len(v))
    if g=='torso': return {'Torso':one}
    if g=='arm': return {s+'Arm':one}
    if g=='leg': return {s+'Leg':one}
    if g=='foot': return {s+'Foot':one}
    if g=='hand':
        F=importlib.import_module('02_sculpt').FING; p=np.stack([ax,y,z],-1)              # the thumb stays with the palm, the three fingers close together
        def dist(j): return np.min([np.linalg.norm(p-(A(u[:3],float)+np.clip(((p-A(u[:3]))@(A(w[:3],float)-A(u[:3])))/np.sum((A(w[:3],float)-A(u[:3]))**2),0,1)[:,None]*(A(w[:3],float)-A(u[:3]))),axis=1) for u,w in zip(j[:-1],j[1:])],axis=0)
        fd=np.min([dist(j) for n,j in F[:3]],axis=0); td=dist(F[3][1]); k=SM(96,80,z)*(fd<td); return {s+'Hand':1-k,s+'Fingers':k}
    if g=='eyes': return {'Head':one}
    if g in('mask','teeth'):
        MK=importlib.import_module('03_mask'); xx=np.clip(ax,0,41); mid=MK.PI(MK.cx([600,712,801,874,925,975]),MK.cz([1038,1030,1009,988,971,952]))(xx); mid=mid+SM(38,52,ax)*(246-mid)
        if g=='teeth':
            n=len(v)//20; k=A([1. if (i%10)>=5 else 0. for i in range(20)]).repeat(n); return {'Head':1-k,'Jaw':k}
        a=1.6+11*SM(40,54,ax); k=SM(a,-a,z-mid); k=k*(1-.75*SM(-66,-52,y)*SM(205,235,z)); return {'Head':1-k,'Jaw':k}
    if g=='lure':
        q=np.load(W+'low_lure.npz'); kd=np.zeros(len(v),int); ls=q['ls']; lv=q['lv']
        for i in range(len(ls)-1): kd[lv[ls[i]:ls[i+1]]]=q['kind'][i]
        w={n:np.zeros(len(v)) for n in('Lure1','Lure2','Lure3','Lure4','Lure5')}
        P=A([(-57,312),(-82.5,350),(-116,373),(-160,352)],float); best=np.full(len(v),1e9); t=np.zeros(len(v)); L=0; J=[0]
        for a,b in zip(P[:-1],P[1:]):
            d=b-a; l=np.linalg.norm(d); h=np.clip(((v[:,1:]-a)@d)/l**2,0,1); e=np.linalg.norm(v[:,1:]-a-h[:,None]*d,axis=1); m=e<best; best=np.where(m,e,best); t=np.where(m,L+h*l,t); L+=l; J.append(L)
        k1=SM(J[1]-10,J[1]+10,t); k2=SM(J[2]-10,J[2]+10,t); st=kd==6; w['Lure1']=(1-k1)*st; w['Lure2']=k1*(1-k2)*st; w['Lure3']=k1*k2*st+(kd==7); w['Lure4']=1.*(kd==8)
        rb=(kd==9); u=SM(325,300,z); w['Lure4']+=rb*(1-u); w['Lure5']=rb*u+(kd==10); return w
def R(axis,deg):
    c,s=np.cos(np.radians(deg)),np.sin(np.radians(deg)); return {'x':A([[1,0,0],[0,c,-s],[0,s,c]]),'y':A([[c,0,s],[0,1,0],[-s,0,c]]),'z':A([[c,-s,0],[s,c,0],[0,0,1]])}[axis]
def body(p=0,y=0,r=0): return R('z',y)@R('x',p)@R('y',r)                     # pitch forward, turn to its left, lean to its left
def limb(f=0,o=0,a=0,s=1): return R('z',-a*s)@R('x',-f)@R('y',-o*s)         # raise forward, raise outward, swing across the chest
def local(pose):
    """readable pose -> local rotation per bone. keys: T(p,y,r) H(p,y,r) J(open) U[5 lure pitches] Us(sway) LA/RA(f,o,a) LH/RH(curl fwd) LC/RC(finger curl) LL/RL(f,o) LF/RF(toe down)"""
    q={n:np.eye(3) for n in NAMES}; g=pose.get
    q['Torso']=body(*g('T',(0,0,0))); q['Head']=body(*g('H',(0,0,0))); q['Jaw']=R('x',g('J',0)); u=list(g('U',(0,)*5)); sw=g('Us',0)
    for i in range(5): q[f'Lure{i+1}']=R('y',sw*(.25,.5,.8,1,1.2)[i])@R('x',u[i])
    for n,k,s in(('Left','L',1),('Right','R',-1)):
        q[n+'Arm']=limb(*g(k+'A',(0,0,0)),s=s); q[n+'Hand']=R('x',-g(k+'H',0)); q[n+'Fingers']=R('y',s*g(k+'C',0)); l=g(k+'L',(0,0)); q[n+'Leg']=limb(l[0],l[1],0,s); q[n+'Foot']=q[n+'Leg'].T@R('x',g(k+'F',0))
    return q
def world(pose):
    q=local(pose); M={}
    for n in NAMES:
        b=BONES[n]; h=b['head']; m=np.eye(4); m[:3,:3]=q[n]; m[:3,3]=h-q[n]@h
        if n=='Root': m[:3,:3]=body(*pose.get('G',(0,0,0))); m[:3,3]=0; m[1,3]-=pose.get('fwd',0)/S; m[2,3]+=pose.get('up',0)/S
        if n in('LeftLeg','RightLeg'): o=pose.get(n[0]+'o',(0,0)); m[1,3]-=o[0]/S; m[2,3]+=o[1]/S       # hip slides inside the fur (forward, up)
        M[n]=m if b['parent'] is None else M[b['parent']]@m
    return M
_C={}
def geo():
    """all parts once: name -> (v incl ground lift, weights matrix)"""
    if _C: return _C
    for g in('torso','arm','leg','hand','foot','mask','teeth','eyes','lure'):
        q=np.load(W+f'low_{g}.npz')
        for s in((1,-1) if g in('arm','leg','hand','foot') else (0,)):
            v=q['v'].copy(); v[:,0]*=(-1 if s<0 else 1); w=weights(g,v,s or 1); Wm=np.zeros((len(v),len(NAMES)))
            for n,k in w.items(): Wm[:,NAMES.index(n)]=k
            assert np.allclose(Wm.sum(1),1,atol=1e-6),(g,Wm.sum(1).min()); _C[g+{1:'.L',-1:'.R',0:''}[s]]=(v+[0,0,GZ],Wm)
    return _C
def skin(v,Wm,M):
    m=np.stack([M[n] for n in NAMES]); T=np.einsum('vb,bij->vij',Wm,m); return np.einsum('vij,vj->vi',T[:,:3,:3],v)+T[:,:3,3]
def solve(pose):
    """sit the lowest named contact on the ground unless the pose is airborne. returns (pose, world matrices)"""
    p=dict(pose); c=p.get('on','LR')
    if c:
        M=world(p); G=geo(); lo=[]
        for k,part in(('L','foot.L'),('R','foot.R'),('l','hand.L'),('r','hand.R'),('b','torso'),('k','leg.R'),('m','mask')):
            if k in c: lo.append(skin(*G[part],M)[:,2].min())
        p['up']=p.get('up',0)-min(lo)*S
    return p,world(p)
def at(M,bone,pt): return (M[bone]@np.r_[A(pt,float)+[0,0,GZ],1])[:3]*S       # studs
