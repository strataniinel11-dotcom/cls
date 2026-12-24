"""Skeleton and skin weights in plain numpy (sheet pixels, x = its left, -y = front, z = up).
Weights depend only on position, so the cut borders between torso, arms and legs always move together."""
import numpy as np, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); A=np.array; D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/..')+'/'; W=D+'.work/'; S=5/117
import body, look; SM=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
FN=('Index','Middle','Ring','Pinky','Thumb'); SH,EL,WR=A([80.,-4,300]),A([126.,4,214]),A([134.,-31,137]); HP,KN,HK,BL=A([38.,2,162]),A([57.,-13,94]),A([52.,20,49]),A([64.,-20,13])
FJ=[[A(j[0][:3],float),A(j[1][:3],float),A(j[3][:3],float)] for _,j in body.FING]
def _b():
    B=[('Root',None,(0,0,0)),('Hips','Root',(0,4,172)),('Spine','Hips',(0,6,198)),('Chest','Spine',(0,6,236)),('Neck','Chest',(0,-18,322)),('Head','Neck',(0,-62,342)),('Jaw','Head',(0,-83,331))]
    for n,s in(('Left',1),('Right',-1)):
        m=lambda p: tuple(p*A([s,1,1])); B+=[(n+'UpperArm','Chest',m(SH)),(n+'LowerArm',n+'UpperArm',m(EL)),(n+'Hand',n+'LowerArm',m(WR))]
        for f,j in zip(FN,FJ): B+=[(n+f+'1',n+'Hand',m(j[0])),(n+f+'2',n+f+'1',m(j[1]))]
        B+=[(n+'UpperLeg','Hips',m(HP)),(n+'LowerLeg',n+'UpperLeg',m(KN)),(n+'Foot',n+'LowerLeg',m(HK)),(n+'Toes',n+'Foot',m(BL))]
    return {n:dict(parent=p,head=A(h,float)) for n,p,h in B}
BONES=_b(); NAMES=list(BONES); I={n:i for i,n in enumerate(NAMES)}
def nz(v): return v/np.linalg.norm(v)
def cut(p,j,a,b,w): return SM(-w,w,(p-j)@nz(nz(j-a)+nz(b-j)))
def seg(p,a,b): h=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(p-a-h[:,None]*(b-a),axis=1)
def skin_w(v,g=None):
    Wm=np.zeros((len(v),len(NAMES))); p=np.c_[np.abs(v[:,0]),v[:,1:]]; x,y,z=p.T; L=v[:,0]>=0
    arm=SM(np.interp(z,[90,150,200,240,275,335],[83,78,68,67,68,66]),np.interp(z,[90,150,200,240,275,335],[91,86,80,84,100,98]),x)*(z>47); arm=np.where(z<205,0. if g in('leg','torso') else 1. if g in('arm','cuff') else arm,arm)              # hands hang beside the thighs: never share weights
    leg=(1-arm)*SM(17,-17,z-(144+.62*np.minimum(x,58)))*SM(0,14,x+np.maximum(0,118-z)); tr=1-arm-leg
    sp=SM(180,206,z); ch=SM(214,248,z); t=(p-[0,-24,324])@nz(A([0,-1.,.42])); nk=SM(-6,18,t)*SM(60,40,x)*SM(292,312,z+.25*np.minimum(0,y+60)); hd=SM(14,34,t)*nk
    for b,c in(('Hips',1-sp),('Spine',sp*(1-ch)),('Chest',ch*(1-nk)),('Neck',ch*(nk-hd)),('Head',ch*hd)): Wm[:,I[b]]=tr*c
    e=cut(p,EL,SH,WR,13); w=cut(p,WR,EL,A([137.,-41,115]),10)*e; k=cut(p,KN,HP,HK,13); h=cut(p,HK,KN,BL,9)*k; to=cut(p,BL,HK,A([68.,-34,9]),6)*h
    d=np.stack([np.minimum(seg(p,j[0],j[1]),seg(p,j[1],j[2])) for j in FJ],1); q=np.exp(-(d-d.min(1,keepdims=True))/1.1); q/=q.sum(1,keepdims=True)
    f1=np.stack([cut(p,j[0],WR if i<4 else A([124.,-46,133]),j[1],6) for i,j in enumerate(FJ)],1)*q*w[:,None]; f2=np.stack([cut(p,j[1],j[0],j[2],4) for j in FJ],1)*f1
    for n,m in(('Left',L),('Right',~L)):
        P=dict(UpperArm=arm*(1-e),LowerArm=arm*(e-w),Hand=arm*(w-f1.sum(1)),UpperLeg=leg*(1-k),LowerLeg=leg*(k-h),Foot=leg*(h-to),Toes=leg*to)
        for i,f in enumerate(FN): P[f+'1']=arm*(f1-f2)[:,i]; P[f+'2']=arm*f2[:,i]
        for b,c in P.items(): Wm[m,I[n+b]]=c[m]
    return Wm
def comps(q):
    """pieces that share vertices, so every lock and claw is found"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    ls,lv=q['ls'],q['lv']; a=np.concatenate([lv[i:j] for i,j in zip(ls[:-1],ls[1:])]); b=np.concatenate([np.roll(lv[i:j],-1) for i,j in zip(ls[:-1],ls[1:])]); return cc(coo_matrix((np.ones(len(a)),(a,b)),shape=(len(q['v']),)*2),directed=False)[1]
def weights(g,q,side=1):
    """q = low mesh; returns len(v) x bones"""
    v=q['v']; Wm=np.zeros((len(v),len(NAMES))); ls=q['ls']; lv=q['lv']; kd=np.zeros(len(v),int)
    for a,b,k in zip(ls[:-1],ls[1:],q['kind']): kd[lv[a:b]]=k
    if g in('mask','jaw','eyes'): Wm[:,I['Jaw' if g=='jaw' else 'Head']]=1; return Wm
    s=np.isin(kd,(0,7)); Wm[s]=skin_w(v[s],g); seed=np.round(q['att'][:,2]*1000).astype(int)*10+kd
    if (~s).any():                                                    # claws and locks ride rigidly on one spot of the skin
        if g in('mane','cuff'):
            root=np.zeros(len(v),int); i=0; idx=np.where(kd==2)[0]; half=np.where((np.diff(q['att'][idx,1])<-9.5)&(q['att'][idx,1][:-1]>5))[0]; cu=np.r_[0,half+1,len(idx)]
            for a,b in zip(cu[:-1],cu[1:]): m=idx[a:b]; Wm[m]=skin_w(v[m][q['att'][m,0]<.1].mean(0)[None],g)[0]
        else:
            for k_ in np.unique(seed[~s]):
                m=(~s)&(seed==k_); i=int(round(q['att'][m,2][0])); k=kd[m][0]; r=np.zeros(len(NAMES))
                if k==3 and g=='arm': r[I['Left'+FN[i]+'2']]=1
                elif k==3: r[I['LeftToes']]=1
                else: r=skin_w(v[m][q['att'][m,0]<.35].mean(0)[None],g)[0]
                Wm[m]=r
    if side<0:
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
G4=lambda s,a,b:{**{s+f+'1':(a,0,0) for f in FN[:4]},**{s+f+'2':(b,0,0) for f in FN[:4]}}
TEST=dict(smash={'LeftUpperArm':(-100,-12,0),'RightUpperArm':(-100,12,0),'LeftLowerArm':(-40,0,0),'RightLowerArm':(-40,0,0),'Spine':(-6,0,0),'Chest':(-8,0,0),'Head':(-10,0,0),'Jaw':(18,0,0),**G4('Left',-25,-35),**G4('Right',-25,-35)},
 step={'LeftUpperArm':(-38,0,0),'RightUpperArm':(30,8,0),'LeftLowerArm':(-30,0,0),'RightLowerArm':(-45,0,0),'Spine':(6,0,-10),'Neck':(0,0,8),'Head':(0,0,10),'Jaw':(8,0,0),'LeftUpperLeg':(24,0,0),'LeftLowerLeg':(16,0,0),'RightUpperLeg':(-38,0,0),'RightLowerLeg':(34,0,0),'RightFoot':(-8,0,0),'LeftToes':(-12,0,0)},
 roar={'LeftUpperArm':(10,-48,0),'RightUpperArm':(10,48,0),'LeftLowerArm':(-50,0,0),'RightLowerArm':(-50,0,0),'Chest':(-12,0,0),'Neck':(-10,0,0),'Head':(-14,0,0),'Jaw':(24,0,0),'LeftUpperLeg':(-22,-8,0),'RightUpperLeg':(-22,8,0),'LeftLowerLeg':(30,0,0),'RightLowerLeg':(30,0,0),'LeftFoot':(-8,0,0),'RightFoot':(-8,0,0)})
