"""Skeleton and skin weights in plain numpy (sheet pixels, x = its left, -y = front, z = up).
Weights depend only on position, so the cut borders between torso, arms and legs always move together."""
import numpy as np, os, sys, importlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); A=np.array; D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/..')+'/'; W=D+'.work/'; S=5/146
B2=importlib.import_module('02_body'); SM=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); FN=('Index','Middle','Ring','Thumb')
SH,EL,WR=A([57.,-15,291]),A([88.5,-14.5,222]),A([105.,-60,159]); HP,KN,HK,BL=A([30.,3,184]),A([47.5,-20,112]),A([39.6,19,62]),A([54.5,-13,12]); WA,WB=A([17.,9,302]),A([53.,24,350])
FJ=[[A(j[0][:3],float),A(j[1][:3],float),A(j[3][:3],float)] for _,j in B2.FING]; FJ[3][0]=A([97.,-66,151.5])
def _b():
    B=[('Root',None,(0,0,0)),('Hips','Root',(0,4,200)),('Spine','Hips',(0,6,222)),('Neck','Spine',(0,-24,318)),('Head','Neck',(0,-74,348)),('Jaw','Head',(0,-81,342))]
    for n,s in(('Left',1),('Right',-1)):
        m=lambda p: tuple(p*A([s,1,1])); B+=[(n+'UpperArm','Spine',m(SH)),(n+'LowerArm',n+'UpperArm',m(EL)),(n+'Hand',n+'LowerArm',m(WR))]
        for f,j in zip(FN,FJ): B+=[(n+f+'1',n+'Hand',m(j[0])),(n+f+'2',n+f+'1',m(j[1]))]
        B+=[(n+'UpperLeg','Hips',m(HP)),(n+'LowerLeg',n+'UpperLeg',m(KN)),(n+'Foot',n+'LowerLeg',m(HK)),(n+'Toes',n+'Foot',m(BL)),(n+'Wing1','Spine',m(WA)),(n+'Wing2',n+'Wing1',m(WB))]
    return {n:dict(parent=p,head=A(h,float)) for n,p,h in B}
BONES=_b(); NAMES=list(BONES); I={n:i for i,n in enumerate(NAMES)}
def nz(v): return v/np.linalg.norm(v)
def cut(p,j,a,b,w): return SM(-w,w,(p-j)@nz(nz(j-a)+nz(b-j)))
def seg(p,a,b): h=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(p-a-h[:,None]*(b-a),axis=1)
def skin_w(v):
    Wm=np.zeros((len(v),len(NAMES))); p=v*[1,1,1]; ax=np.abs(v[:,0]); p=np.c_[ax,v[:,1:]]; x,y,z=p.T; L=v[:,0]>=0
    arm=np.where(z>195,SM(41,63,x),SM(63,70,x)*(z>50)); leg=(1-arm)*SM(15,-15,z-(150+1.1*np.minimum(x,40))); tr=1-arm-leg
    ch=SM(204,236,z); t=(p-[0,-24,320])@A([0,-.6,.8]); nk=SM(-3,27,t)*SM(46,30,x); hd=SM(38,54,t)*nk
    Wm[:,I['Hips']]=tr*(1-ch); Wm[:,I['Spine']]=tr*ch*(1-nk); Wm[:,I['Neck']]=tr*ch*(nk-hd); Wm[:,I['Head']]=tr*ch*hd
    e=cut(p,EL,SH,WR,11); w=cut(p,WR,EL,A([108.,-68,130]),8)*e; k=cut(p,KN,HP,HK,11); h=cut(p,HK,KN,BL,8)*k; to=cut(p,BL,HK,A([60.,-32,8]),6)*h
    d=np.stack([np.minimum(seg(p,j[0],j[1]),seg(p,j[1],j[2])) for j in FJ],1); q=np.exp(-(d-d.min(1,keepdims=True))/1.0); q/=q.sum(1,keepdims=True)
    f1=np.stack([cut(p,j[0],WR if i<3 else A([103.,-62,156]),j[1],5) for i,j in enumerate(FJ)],1)*q*w[:,None]; f2=np.stack([cut(p,j[1],j[0],j[2],3.6) for j in FJ],1)*f1
    for n,m in(('Left',L),('Right',~L)):
        P=dict(UpperArm=arm*(1-e),LowerArm=arm*(e-w),Hand=arm*(w-f1.sum(1)),UpperLeg=leg*(1-k),LowerLeg=leg*(k-h),Foot=leg*(h-to),Toes=leg*to)
        for i,f in enumerate(FN): P[f+'1']=arm*(f1-f2)[:,i]; P[f+'2']=arm*f2[:,i]
        for b,c in P.items(): Wm[m,I[n+b]]=c[m]
    return Wm
def weights(g,q,side=1):
    """q = low mesh; returns len(v) x bones"""
    v=q['v']; Wm=np.zeros((len(v),len(NAMES))); n='Left' if side>0 else 'Right'; ls=q['ls']; lv=q['lv']; kd=np.zeros(len(v),int); fi=q['att'][:,2].astype(int)
    for a,b,k in zip(ls[:-1],ls[1:],q['kind']): kd[lv[a:b]]=k
    if g in('skull','jaw'): Wm[:,I['Head' if g=='skull' else 'Jaw']]=1; return Wm
    if g=='wing':
        x=np.abs(v[:,0]); z=v[:,2]
        a=34+12*SM(318,338,z); k=SM(a,a+13-4*SM(318,338,z),x)
        lf=v[:,0]>0; Wm[:,I[n+'Wing1']]=1-k; Wm[:,I[n+'Wing2']]=k; return Wm
    s=kd==0; Wm[s]=skin_w(v[s])
    for i in np.unique(fi[~s]):                                                    # claws and spikes ride rigidly on one spot of the skin
        m=(~s)&(fi==i)
        if g=='arm' and i<4: r=np.zeros(len(NAMES)); r[I['Left'+FN[i]+'2']]=1
        elif g=='leg' and i<3: r=np.zeros(len(NAMES)); r[I['LeftToes']]=1
        elif g=='leg': r=np.zeros(len(NAMES)); r[I['LeftFoot']]=1
        else: r=skin_w(v[m][q['att'][m,0]<.35].mean(0)[None])[0]
        Wm[m]=r
    if side<0 and g in('arm','leg'):
        M=Wm.copy(); Wm[:]=0
        for b in NAMES: Wm[:,I[b.replace('Left','Right') if b.startswith('Left') else b]]+=M[:,I[b]]
    o=np.argsort(-Wm,1)[:,4:]; np.put_along_axis(Wm,o,0,1); return Wm/Wm.sum(1,keepdims=True)
def R(axis,deg):
    c,s=np.cos(np.radians(deg)),np.sin(np.radians(deg)); return {'x':A([[1,0,0],[0,c,-s],[0,s,c]]),'y':A([[c,0,s],[0,1,0],[-s,0,c]]),'z':A([[c,-s,0],[s,c,0],[0,0,1]])}[axis]
def world(pose):
    """pose: bone -> (pitch about x, lean about y, turn about z) in degrees"""
    M={}
    for n in NAMES: b=BONES[n]; a=pose.get(n,(0,0,0)); q=R('z',a[2])@R('y',a[1])@R('x',a[0]); m=np.eye(4); m[:3,:3]=q; m[:3,3]=b['head']-q@b['head']; M[n]=m if b['parent'] is None else M[b['parent']]@m
    return M
def pose(v,Wm,M): T=np.einsum('vb,bij->vij',Wm,np.stack([M[n] for n in NAMES])); return np.einsum('vij,vj->vi',T[:,:3,:3],v)+T[:,:3,3],T[:,:3,:3]
TEST=dict(reach={'LeftUpperArm':(-55,0,0),'LeftLowerArm':(-45,0,0),'RightUpperArm':(25,18,0),'RightLowerArm':(-60,0,0),'Spine':(10,0,-14),'Neck':(-16,0,14),'Head':(-8,0,0),'Jaw':(16,0,0),'LeftUpperLeg':(-35,0,0),'LeftLowerLeg':(30,0,0),'RightUpperLeg':(22,0,0),'RightLowerLeg':(14,0,0),'LeftWing1':(0,-25,0),'LeftWing2':(0,-30,0),'RightWing1':(0,25,0),'RightWing2':(0,30,0),**{'Right'+f+'1':(-25,0,0) for f in FN[:3]},**{'Right'+f+'2':(-35,0,0) for f in FN[:3]}},
 fold={'LeftUpperArm':(0,-70,0),'RightUpperArm':(0,70,0),'LeftLowerArm':(-70,0,0),'RightLowerArm':(-70,0,0),'LeftWing1':(0,20,0),'LeftWing2':(0,45,0),'RightWing1':(0,-20,0),'RightWing2':(0,-45,0),'Head':(18,0,20),'Jaw':(20,0,0),'LeftUpperLeg':(-50,-15,0),'RightUpperLeg':(-50,15,0),'LeftLowerLeg':(55,0,0),'RightLowerLeg':(55,0,0),'LeftFoot':(-20,0,0),'RightFoot':(-20,0,0),'LeftToes':(15,0,0),'RightToes':(15,0,0)})
