"""Skeleton and skin weights in plain numpy (sheet pixels, x = its left, -y = front, z = up). At most 4 bones per point."""
import numpy as np, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import A,D,W,SM; S=2/52
nz=lambda v: v/np.linalg.norm(v); _d=nz(A([1,.68,.366])); _p=nz(A([.68,-1,0.])); _u=np.cross(_d,_p); _u=_u if _u[2]>0 else -_u
def G(x,ph,R): a=np.radians(ph); return A([x,31+.68*x,315+.366*x])+R*(np.cos(a)*_p+np.sin(a)*_u)            # a point round the axe shaft
FN=('Index','Middle','Ring','Pinky','Thumb')
LF=[[(76.0,3.0,151.8),(73.6,1.4,144.2),(69.6,1.4,135.6)],[(80.0,8.4,151.4),(77.6,7.4,143.0),(72.8,7.8,133.4)],[(83.6,13.6,151.8),(81.4,13.4,144.2),(76.6,13.8,135.8)],[(86.4,18.6,152.8),(84.8,18.9,146.6),(80.8,19.2,139.6)],[(67.8,.6,160.8),(64.8,-1.8,153.8),(62.8,-2.2,148.0)]]
RF=[[G(x+.6,160,11.6),G(x,86,11.6*(1-.04*j)),G(x-.2,-30,9.4)] for j,x in enumerate((-86.4,-92.,-97.6,-103.))]+[[G(-79.6,-34,11.8),G(-78.2,14,11.6),G(-81.8,50,11.)]]
F_=dict(Left=[[A(p,float) for p in f] for f in LF],Right=[[A(p,float) for p in f] for f in RF])
J=dict(Left=dict(sh=(40,14,257),el=(65.5,24,216),wr=(78.6,13.6,172.5),kn=(75,3,150)),Right=dict(sh=(-40,12,256),el=(-70,-12,206),wr=(-90,-31.6,265.5),kn=(-92,-33,280)))
LEG=dict(hp=(24,14,182),kn=(42.6,13.4,82),an=(45,23.5,17),ba=(56.5,-6,5)); PAN=dict(Left=95.,Back=180.,Right=265.); CZ=14.
def _b():
    B=[('Root',None,(0,0,0)),('Hips','Root',(0,15,190)),('Spine','Hips',(0,20,210)),('Chest','Spine',(0,20,240)),('Neck','Chest',(0,8,292)),('Head','Neck',(0,3,303)),('Jaw','Head',(0,1.5,312))]
    for n,s in(('Left',1),('Right',-1)):
        j=J[n]; B+=[(n+'UpperArm','Chest',j['sh']),(n+'LowerArm',n+'UpperArm',j['el']),(n+'Hand',n+'LowerArm',j['wr']),(n+'Sleeve',n+'LowerArm',(92,33,190) if s>0 else (-86,-6,212))]
        for f,p in zip(FN,F_[n]): B+=[(n+f+'1',n+'Hand',p[0]),(n+f+'2',n+f+'1',p[1])]
        m=lambda p: p if s>0 else (9-p[0],p[1],p[2]); B+=[(n+'UpperLeg','Hips',m(LEG['hp'])),(n+'LowerLeg',n+'UpperLeg',m(LEG['kn'])),(n+'Foot',n+'LowerLeg',m(LEG['an'])),(n+'Toes',n+'Foot',m(LEG['ba']))]
    B.append(('Axe','RightHand',tuple(A([-94,31-.68*94,315-.366*94]))))
    for k,(r1,r2,r3) in dict(Left=(50,72,130),Back=(52,72,100),Right=(48,62,84)).items():
        a=np.radians(PAN[k]); at=lambda r,z: (r*np.sin(a),CZ-r*np.cos(a),z); B+=[(f'Coat{k}1','Hips',at(r1,196)),(f'Coat{k}2',f'Coat{k}1',at(r2,130)),(f'Robe{k}1','Hips',at(r1*.8,184)),(f'Robe{k}2',f'Robe{k}1',at(r2*.85,100))]
    B+=[('Sash1','Hips',(-10,-33,186)),('Sash2','Sash1',(-9,-36,142)),('SashSide1','Hips',(-36,-6,184)),('SashSide2','SashSide1',(-58,0,140)),('Chain1','Hips',(25,-32,184)),('Chain2','Chain1',(30,-34,146))]
    return {n:dict(parent=p,head=A(h,float)) for n,p,h in B}
BONES=_b(); NAMES=list(BONES); I={n:i for i,n in enumerate(NAMES)}
def cut(p,j,a,b,w): j,a,b=A(j,float),A(a,float),A(b,float); return SM(-w,w,(p-j)@nz(nz(j-a)+nz(b-j)))
def seg(p,a,b): h=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(p-a-h[:,None]*(b-a),axis=1)
def body(p,O):
    z=p[:,2]; a=SM(196,212,z); b=SM(222,246,z); c=SM(284,293,z); O('Hips',1-a); O('Spine',a*(1-b)); O('Chest',b*(1-c)); O('Neck',c)
def arm(p,O,n):
    j=J[n]; e=cut(p,j['el'],j['sh'],j['wr'],2.5); w=cut(p,j['wr'],j['el'],j['kn'],1.6)*e; w=np.where(p[:,2]<150,1,w) if n=='Left' else w; F=F_[n]; d=np.stack([np.minimum(seg(p,f[0],f[1]),seg(p,f[1],f[2])) for f in F],1)
    q=np.zeros_like(d); q[np.arange(len(p)),d.argmin(1)]=1; w0=A(j['wr'],float); base=[w0]*4+[A(F[4][0])+(w0-F[4][0])*.6]; f1=np.stack([cut(p,f[0],base[i],f[1],1.3) for i,f in enumerate(F)],1)*q*w[:,None]; f2=np.stack([cut(p,f[1],f[0],f[2],1.1) for f in F],1)*f1
    O(n+'UpperArm',1-e); O(n+'LowerArm',e-w); O(n+'Hand',w-f1.sum(1)); [(O(n+f+'1',(f1-f2)[:,i]),O(n+f+'2',f2[:,i])) for i,f in enumerate(FN)]
def panel(p,O,kind,z0,z1,z2,z3):
    """skirts of coat and robe: three hanging panels of two bones each, blended round the body"""
    th=np.degrees(np.arctan2(p[:,0],-(p[:,1]-CZ)))%360; th=np.where(th>322,th-360,th); z=p[:,2]; k=SM(z0,z1,z); g=SM(z2,z3,z); l=1-SM(105,172,th); r=SM(188,255,th); O('Hips',1-k)
    for n,w in(('Left',l),('Back',1-l-r),('Right',r)): O(f'{kind}{n}1',k*(1-g)*w); O(f'{kind}{n}2',k*g*w)
def weights(g,q,side=1):
    """q = low mesh; returns points x bones"""
    v=q['v']; Wm=np.zeros((len(v),len(NAMES))); kd=np.zeros(len(v),int); kd[q['f'].ravel()]=np.repeat(q['kind'],3); nm=q['names'].astype(str)[kd]; at=q['att']
    def on(m):
        def O(b,w): Wm[m,I[b]]+=np.broadcast_to(w,(m.sum(),))
        return O
    al=np.ones(len(v),bool)
    if g in('skull','crown'): on(al)('Head',1.)
    elif g=='jaw': on(al)('Jaw',1.)
    elif g=='axe': on(al)('Axe',1.)
    elif g=='ribs': body(v,on(al))
    elif g in('armL','armR'): arm(v,on(al),'Left' if g=='armL' else 'Right')
    elif g=='leg':
        n='Left' if side>0 else 'Right'; k=cut(v,LEG['kn'],LEG['hp'],LEG['an'],3.); a=cut(v,LEG['an'],LEG['kn'],(50,-6,4),3.)*k; t=cut(v,LEG['ba'],LEG['an'],(62,-18,2),2.)*a; O=on(al); O(n+'UpperLeg',1-k); O(n+'LowerLeg',k-a); O(n+'Foot',a-t); O(n+'Toes',t)
    elif g in('collar','mantle'):
        x=np.abs(v[:,0]); a=.55*SM(40,72,x)*SM(272,240,v[:,2]); O=on(al); O('Chest',1-a); s=v[:,0]>0; Wm[s,I['LeftUpperArm']]=a[s]; Wm[~s,I['RightUpperArm']]=a[~s]
    elif g=='gold':
        for i in np.unique(kd):
            m=kd==i; c=v[m].mean(0); O=on(m); n=nm[m][0]
            if n in('medal','star','clasp') or c[2]>205: O('Chest',1.)
            elif n=='hook': O('Hips',1.)
            else: b=float(np.round(SM(158,134,c[2]),2)); O('Chain1',1-b); O('Chain2',b)
    else:
        for n in np.unique(nm):
            m=nm==n; p=v[m]; O=on(m); t=at[m,1]
            if n=='coat':
                k=SM(212,186,p[:,2]); Q=np.zeros((m.sum(),len(NAMES))); OQ=lambda b,w: Q.__setitem__((slice(None),I[b]),Q[:,I[b]]+w); panel(p,OQ,'Coat',206,180,150,108); U=np.zeros_like(Q); OU=lambda b,w: U.__setitem__((slice(None),I[b]),U[:,I[b]]+w); body(np.c_[p[:,:2],np.minimum(p[:,2],283)],OU); Wm[m]=Q*k[:,None]+U*(1-k[:,None])
            elif n=='skirt': panel(p,O,'Robe',196,168,128,84)
            elif n in('sleeveL','sleeveR'): s='Left' if n[-1]=='L' else 'Right'; L=84. if s=='Left' else 66.; u=t/L; c=SM(.0,.22,u); e=SM(.42,.78,u) if s=='Left' else SM(.5,.85,u); f=SM(.85,1.3,u)*.75; O('Chest',1-c); O(s+'UpperArm',c*(1-e)); O(s+'LowerArm',c*e*(1-f)); O(s+'Sleeve',c*e*f)
            elif n=='tail': b=SM(162,124,p[:,2]); a=SM(182,170,p[:,2]); O('Hips',1-a); O('Sash1',a*(1-b)); O('Sash2',a*b)
            elif n=='sidetail': d=np.linalg.norm(p-A([-36,-6,184]),axis=1); a=SM(4,18,d); b=SM(38,72,d); O('Hips',1-a); O('SashSide1',a*(1-b)); O('SashSide2',a*b)
            elif n in('belt','knot'): O('Hips',1.)
            else: body(np.c_[p[:,:2],np.minimum(p[:,2],283)],O)
    o=np.argsort(-Wm,1)[:,4:]; np.put_along_axis(Wm,o,0,1); return Wm/Wm.sum(1,keepdims=True)
def R(axis,deg):
    c,s=np.cos(np.radians(deg)),np.sin(np.radians(deg)); return {'x':A([[1,0,0],[0,c,-s],[0,s,c]]),'y':A([[c,0,s],[0,1,0],[-s,0,c]]),'z':A([[c,-s,0],[s,c,0],[0,0,1]])}[axis]
def world(pose):
    """pose: bone -> (pitch about x, lean about y, turn about z) in degrees"""
    M={}
    for n in NAMES: b=BONES[n]; a=pose.get(n,(0,0,0)); q=R('z',a[2])@R('y',a[1])@R('x',a[0]); m=np.eye(4); m[:3,:3]=q; m[:3,3]=b['head']-q@b['head']; M[n]=m if b['parent'] is None else M[b['parent']]@m
    return M
def pose(v,Wm,M): T=np.einsum('vb,bij->vij',Wm,np.stack([M[n] for n in NAMES])); return np.einsum('vij,vj->vi',T[:,:3,:3],v)+T[:,:3,3],T[:,:3,:3]
TEST=dict(
 step={'LeftUpperLeg':(-22,0,0),'LeftLowerLeg':(20,0,0),'RightUpperLeg':(16,0,0),'RightLowerLeg':(14,0,0),'RobeLeft1':(-16,0,0),'RobeRight1':(8,0,0),'RobeBack1':(10,0,0),'RobeBack2':(10,0,0),'CoatBack1':(12,0,0),'CoatBack2':(10,0,0),'CoatLeft1':(0,-8,0),'CoatRight1':(6,6,0),'Spine':(6,0,6),'Head':(0,0,18),'Jaw':(12,0,0),'LeftUpperArm':(18,0,0),'LeftLowerArm':(-28,0,0),'Sash1':(-12,0,0),'SashSide1':(8,6,0),'SashSide2':(6,8,0),'Chain1':(-8,0,0),'Chain2':(-6,0,0)},
 roar={'LeftUpperArm':(-15,-38,0),'LeftLowerArm':(-42,0,0),**{'Left'+f+'1':(-14,12,0) for f in FN[:4]},**{'Left'+f+'2':(-10,16,0) for f in FN[:4]},'Chest':(-8,0,0),'Head':(-14,0,-10),'Jaw':(24,0,0),'RightUpperArm':(0,14,0),'CoatLeft1':(0,-14,0),'CoatRight1':(0,12,0),'CoatBack1':(18,0,0),'RobeLeft1':(0,-6,0),'Sash1':(-8,6,0)})
