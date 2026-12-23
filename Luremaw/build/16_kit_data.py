"""Reads every clip from Luremaw_animated.blend and writes compact motion data for the Roblox install kit.
Keeps only the keyframes that matter (straight blends between them stay within TOL studs everywhere on the skeleton)."""
import bpy,sys,os,json,base64,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import spec_data as sd
D=os.path.abspath(H+'/..')+'/'; TOL=.06; bpy.ops.wm.open_mainfile(filepath=D+'Luremaw_animated.blend'); s=bpy.context.scene; rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
NM=dict(idle='Idle',walk='Walk',run='Run',flinch='Flinch',stagger='Stagger',death='Death',swipe='HeavyClawSwipe',slam='GroundPoundSlam',whip='LureWhip_Hit',whip_miss='LureWhip_Miss',pounce='PredatorPounce_Hit',pounce_miss='PredatorPounce_Miss',roar='MimicBaitRoar',rage='EnragedIdle')
B=[b.name for b in rg.data.bones]; PA=[B.index(b.parent.name) if b.parent else -1 for b in rg.data.bones]; assert all(p<i for i,p in enumerate(PA))
C=np.array([[-1,0,0],[0,0,1],[0,1,0]],float)                       # Blender (its left, back, up) to Roblox (right, up, back)
W=np.array(rg.matrix_world); rest=np.array([W@np.array(b.matrix_local) for b in rg.data.bones]); R0=C@rest[:,:3,:3]; P0=rest[:,:3,3]@C.T
def q2m(q):
    x,y,z,w=np.moveaxis(q/np.linalg.norm(q,axis=-1,keepdims=True),-1,0); return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(q.shape[:-1]+(3,3))
LEN=np.array([max([np.linalg.norm(P0[c]-P0[i]) for c in range(len(B)) if PA[c]==i]+[3.]) for i in range(len(B))])
def fk(q,l):
    M=q2m(q); GR=np.zeros_like(M); GP=np.zeros(M.shape[:-1])
    for i,p in enumerate(PA):
        r=R0[i] if p<0 else R0[p].T@R0[i]; t=P0[i] if p<0 else R0[p].T@(P0[i]-P0[p]); Rp=np.eye(3)[None] if p<0 else GR[:,p]; Tp=0 if p<0 else GP[:,p]
        A=Rp@r; GP[:,i]=Tp+Rp@t+np.einsum('nij,nj->ni',np.broadcast_to(A,M[:,i].shape),l[:,i]); GR[:,i]=A@M[:,i]
    return GP,GR
def ends(q,l): P,R=fk(q,l); return np.concatenate([P]+[P+R[...,k]*LEN[:,None] for k in range(3)],1)
def mix(q,l,a,b,t):
    d=(q[a]*q[b]).sum(-1,keepdims=True); q1=np.where(d<0,-q[b],q[b]); o=np.arccos(np.clip(abs(d),0,1)); u=t[:,None,None]; so=np.where(o<1e-5,1,np.sin(o)); wa=np.where(o<1e-5,1-u,np.sin((1-u)*o)/so); wb=np.where(o<1e-5,u,np.sin(u*o)/so); return wa*q[a]+wb*q1,l[a]*(1-u)+l[b]*u
out=dict(bones=B,parent=[p+1 for p in PA],restPos=[[round(float(x),5) for x in p] for p in P0],restRot=[[round(float(x),6) for x in m.ravel()] for m in R0],clips={}); truth={}
byname={x['k']:x for x in sd.ST}; tot=[0,0]
for k,nm in NM.items():
    a=bpy.data.actions['Luremaw_'+nm]; rg.animation_data.action=a; n=int(round(a.frame_range[1]))+1; q=np.zeros((n,len(B),4)); l=np.zeros((n,len(B),3)); tw=np.zeros((n,len(B),3))
    for f in range(n):
        s.frame_set(f)
        for i,b in enumerate(B):
            pb=rg.pose.bones[b]; lo,ro,_=pb.matrix_basis.decompose(); q[f,i]=(ro.x,ro.y,ro.z,ro.w); l[f,i]=lo; tw[f,i]=C@np.array(rg.matrix_world@pb.matrix)[:3,3]
    assert abs(fk(q,l)[0]-tw).max()<2e-3,(nm,abs(fk(q,l)[0]-tw).max()); full=ends(q,l)
    sp=byname.get(k) or byname.get(k.split('_')[0]) or {}; mk=[(f,e) for f,e in sp.get('mk',[]) if f<n]
    if k=='whip_miss': mk=[m for m in mk if m[0]<=50]
    if k=='pounce_miss': mk=[m for m in mk if m[1] in('EyeGlint','AimLock','Launch','Dive_On','Land_On','Land_Off')]
    if k=='rage': mk=[]
    keep=sorted({0,n-1,*[f for f,_ in mk]}); fin=[keep[0]]
    for b in keep[1:]:                                             # longest straight stretch that stays in tolerance
        while fin[-1]<b:
            a0=fin[-1]; best=a0+1
            for e in range(a0+2,b+1):
                g=np.arange(a0+1,e); qq,ll=mix(q,l,a0,e,(g-a0)/(e-a0))
                if np.linalg.norm(ends(qq,ll)-full[g],axis=-1).max()>TOL: break
                best=e
            fin.append(best)
    has=[i for i in range(len(B)) if abs(l[:,i]).max()>1e-3]; assert abs(l).max()<32
    prio={'idle':'Idle','walk':'Movement','run':'Movement','rage':'Idle','flinch':'Action2','stagger':'Action3','death':'Action4','roar':'Action4'}.get(k,'Action')
    out['clips'][nm]=dict(length=(n-1)/60,loop=k in('idle','walk','run','rage'),priority=prio,frames=fin,moving=[i+1 for i in has],marks=mk,endRoot=[round(float(x),2) for x in (fk(q,l)[0][-1,0]-P0[0])],
        rot=base64.b64encode((q[fin]*32767).round().astype('<i2').tobytes()).decode(),pos=base64.b64encode((l[fin][:,has]*1000).round().astype('<i2').tobytes()).decode())
    g=sorted({0,(n-1)//5,2*(n-1)//5,3*(n-1)//5,4*(n-1)//5,n-1}); truth[nm]={str(f):tw[f].round(4).tolist() for f in g}; tot[0]+=n; tot[1]+=len(fin); print(nm,'frames',n,'kept',len(fin),'prio',prio,'marks',len(mk),'pos bones',[B[i] for i in has],'end offset',out['clips'][nm]['endRoot'])
print('total',tot,'rest root',P0[0]); os.makedirs(D+'.work/kit',exist_ok=True); json.dump(out,open(D+'.work/kit/motion.json','w')); json.dump(truth,open(D+'.work/kit/truth.json','w'))
