"""Animation engine for Voidheart: sparse keys per channel, arms solved from hand targets, legs solved from planted feet.
Everything is in studs. x = its left, -y = front, z = up. Nothing here changes the model: it only turns and moves the bones that are already there.
Spaces: chest, head = move with that bone. body = moves with the hips but stays upright. world = stands still on the ground, also while the script carries the boss forward."""
import numpy as np, rig as r
from scipy.spatial.transform import Rotation as Ro
A=lambda *a: np.array(a[0] if len(a)==1 else a,float); S=r.S; N=r.NAMES; PAR={n:r.BONES[n]['parent'] for n in N}; H={n:r.BONES[n]['head']*S for n in N}; FN=r.FN; SD=('Left','Right'); SG=dict(Left=1,Right=-1)
nz=lambda v: np.asarray(v,float)/max(np.linalg.norm(v),1e-9); cl=lambda x,a=0.,b=1.: min(b,max(a,x)); ap=lambda M,p: M[:3,:3]@p+M[:3,3]; mx=lambda v: A(v)*A(-1,1,1)
E=dict(lin=lambda u:u,sine=lambda u:.5-.5*np.cos(np.pi*u),qo=lambda u:1-(1-u)**2,qi=lambda u:u*u,co=lambda u:1-(1-u)**3,ci=lambda u:u**3,xi=lambda u:u**4,xo=lambda u:1-(1-u)**5,back=lambda u:1+2.6*(u-1)**3+1.6*(u-1)**2,io=lambda u:u*u*(3-2*u),hold=lambda u:0.,sn=lambda u:1-(1-u**1.6)**3)
def eul(a): return Ro.from_euler('xyz',a,degrees=True).as_matrix()          # x first, then y, then z about fixed axes, like rig.py
def T4(R=None,t=None,piv=None):
    m=np.eye(4); m[:3,:3]=np.eye(3) if R is None else R; m[:3,3]=0 if t is None else t
    if piv is not None: m[:3,3]+=piv-m[:3,:3]@piv
    return m
def basis(a,b): a=nz(a); b=nz(b-a*(a@b)); return np.stack([a,b,np.cross(a,b)],1)
def swing(a,b):
    a,b=nz(a),nz(b); c=np.cross(a,b); s=np.linalg.norm(c); d=a@b
    return np.eye(3) if s<1e-7 else Ro.from_rotvec(c/s*np.arctan2(s,d)).as_matrix()
def slerp(R0,R1,u): return R0@Ro.from_rotvec(Ro.from_matrix(R0.T@R1).as_rotvec()*u).as_matrix()
# ---------- hands: finger direction f, palm direction n
FP={s:[[p*S*A(SG[s],1,1) for p in q] for q in r.FJ] for s in SD}; HF={}
for s in SD:
    w=H[s+'Hand']; k=[FP[s][i][0] for i in range(4)]; f=nz(np.mean(k,0)-w); a=k[0]-k[3]; a=nz(a-f*(a@f)); n=np.cross(f,a) if s=='Left' else np.cross(a,f); HF[s]=dict(w=w,f=f,a=a,n=n,B=basis(f,n))
def flexrest(s):
    h=HF[s]; o=[]
    for i,(a,b,c) in enumerate(FP[s]):
        t=nz(h['f']+(.9*h['a'] if i==4 else 0)); ang=lambda v:np.degrees(np.arctan2(v@h['n'],v@t)); d1=ang(b-a); d2=ang(c-b); o+=[d1,(d2-d1+180)%360-180]
    return A(o+[0.])
RESTF={s:flexrest(s) for s in SD}
def curl(c,claw=0,spread=0,thumb=None):
    """c: 0 straight .. 1 fist, one number or four; claw bends only the tips; returns the 11 finger numbers"""
    c=[c]*4 if np.isscalar(c) else list(c); o=[]
    for x in c: o+=[78*x-claw*.35,96*x+claw]
    th=c[1]*.6 if thumb is None else thumb; return A(o+[60*th-10,70*th+claw*.3,spread])
def fingers(L,s,v):
    h=HF[s]; ax=np.cross(h['f'],h['n']); d=v-RESTF[s]
    for i,f in enumerate(FN):
        t=nz(np.cross(nz(h['f']+.9*h['a']),h['n'])) if i==4 else ax; sp=Ro.from_rotvec(h['n']*np.radians(v[10]*[1.1,.3,-.4,-1.1,1.4][i])*(1 if s=='Left' else -1)).as_matrix() if v[10] else np.eye(3)
        for j in(0,1): b=s+f+str(j+1); L[b]=T4((sp if j==0 else np.eye(3))@Ro.from_rotvec(t*np.radians(d[2*i+j])).as_matrix(),piv=H[b])
def hand(p,f,n,space='body'): return dict(sp=space,p=A(p),f=A(f),n=A(n))
def handM(s,k): h=HF[s]; R=basis(k['f'],k['n'])@h['B'].T; return T4(R,k['p']-R@h['w'])
def mir(k): return hand(mx(k['p']),mx(k['f']),mx(k['n']),k['sp'])
rp=lambda s: (lambda sh,el,wr: nz(el-sh-nz(wr-sh)*((el-sh)@nz(wr-sh))))(H[s+'UpperArm'],H[s+'LowerArm'],H[s+'Hand'])
# ---------- channels
E3=('Hips','Spine','Chest','Neck','Head'); LAG=dict(Hips=-3,Spine=-2,Chest=-2,Neck=-1,Head=1,Lc=2,Rc=2,Lp=-1,Rp=-1,Jaw=1)
def evt(tr,f):
    f=min(max(f,tr[0][0]),tr[-1][0]); i=max(j for j,k in enumerate(tr) if k[0]<=f)
    if i==len(tr)-1: return tr[i][2],tr[i][2],0.
    a,b=tr[i],tr[i+1]; return a[2],b[2],float(E[b[1]]((f-a[0])/(b[0]-a[0])))
def val(tr,f): a,b,u=evt(tr,f); return a+(b-a)*u
class Clip:
    def __init__(s,name,n,base,loop=False,end=True): s.name,s.n,s.base,s.loop,s.end=name,n,base,loop,end; s.tr={k:[(0,'lin',v)] for k,v in base.items()}; s.lag=dict(LAG); s.post=[]; s.steps=dict(Left=[],Right=[]); s.trav=lambda f:0.; s.fin=8
    def k(s,f,e='io',**ch):
        for c,v in ch.items(): s.tr[c].append((f,e,v if isinstance(v,dict) else (A(v) if not np.isscalar(v) else float(v)))); s.tr[c].sort(key=lambda q:q[0])
        return s
    def hold(s,f,skip=()):
        """every channel keeps its loaded value until f, so nothing slides into the strike early; the body leads by its lag"""
        for c,tr in s.tr.items():
            t=f; b=[k for k in tr if k[0]<=t]
            if c in skip or b[-1][0]>=t-.6: continue
            tr.append((t,'sine',b[-1][2])); tr.sort(key=lambda q:q[0])
    def step(s,side,f0,f1,x,y,yaw=0.,lift=1.3,**k): s.steps[side].append(dict(f0=f0,f1=f1,x=x,y=y,yaw=yaw,lift=lift,**k)); return s
    def foot(s,side,f):
        """ball of the foot on the ground (x, y, turn), height, pitch of the foot, pitch of the toes"""
        b=s.base['LF' if side=='Left' else 'RF']; p=A(b[0],b[1],b[2]); z=pi=to=0.
        for q in s.steps[side]:
            if f<=q['f0']: break
            u=cl((f-q['f0'])/(q['f1']-q['f0'])); v=E['io'](cl((u-.12)/.80)); p=p+(A(q['x'],q['y'],q['yaw'])-p)*v; z=q['lift']*np.sin(np.pi*cl((u-.08)/.92))**1.15; k=q.get('roll',1.); pi=k*(38*np.exp(-((u-.22)/.17)**2)-14*np.exp(-((u-.86)/.12)**2))*np.sin(np.pi*u)**.35; to=k*(24*np.exp(-((u-.36)/.15)**2)-9*np.exp(-((u-.86)/.12)**2))*np.sin(np.pi*u)**.4
        return p,z,pi,to
    def pose(s,f):
        P={}; w=E['io'](cl(min(f/9,(s.n-f)/9 if s.end else 1)))          # the lags fade in and out, so a move starts and ends exactly on the idle
        for c,tr in s.tr.items():
            if c in('LF','RF'): continue
            P[c]=(evt if c in('L','R') else val)(tr,f-s.lag.get(c,0)*w)
        if s.lag:                                                       # the mask keeps looking where it is meant to, however late or early the body bends
            g=sum(val(s.tr[c],f) for c in E3[:4])-sum(P[c] for c in E3[:4]); P['Head']=P['Head']+g*A(1,.6,1)
        for c,sd in(('LF','Left'),('RF','Right')): p,z,pi,to=s.foot(sd,f); P[c]=dict(x=p[0],y=p[1],yaw=p[2],z=z,pitch=pi,toe=to)
        for q in s.post: q(f,P)
        return P
BALL={s:H[s+'Toes'] for s in SD}; HV={}
def _hv():
    q=np.load(r.W+'low_arm.npz'); v=q['v'][::3]; w=r.weights('arm',{k:q[k] for k in q.files})[::3]; m=v[:,2]<175; v=v[m]*S; w=w[m]
    for s in SD: c=[(r.I[n],r.I[n.replace('Left',s)]) for n in N if n.startswith('Left') and w[:,r.I[n]].any()]; HV[s]=(np.c_[v*A(SG[s],1,1),np.ones(len(v))],[N[b] for a,b in c],w[:,[a for a,b in c]])
_hv()
def handlow(M,L,s):
    v,n,w=HV[s]; W={**{k:M[k] for k in n if k in M}}
    for f in FN: W[s+f+'1']=M[s+'Hand']@L[s+f+'1']; W[s+f+'2']=W[s+f+'1']@L[s+f+'2']
    return np.einsum('vb,bj,vj->v',w,np.stack([W[k][2] for k in n]),v).min()
def limb(M,L,b,sh,w,pole,top):
    """two bones from sh to w; b = (upper, lower, end) bone names; pole is where the joint points"""
    s0,el,wr=(H[x] for x in b); l1,l2=np.linalg.norm(el-s0),np.linalg.norm(wr-el); v=w-sh; D=np.linalg.norm(v); Dm=(l1+l2)*top; gap=max(0,D-Dm); D=min(max(D,abs(l1-l2)*1.05,.42*(l1+l2)),Dm); d=nz(v); w=sh+d*D
    pole=nz(pole-d*(pole@d)); x=(l1*l1-l2*l2+D*D)/(2*D); e=sh+d*x+pole*np.sqrt(max(l1*l1-x*x,0)); nr=np.cross(el-s0,wr-el); nn=np.cross(e-sh,w-e)
    R1=basis(e-sh,nn)@basis(el-s0,nr).T; R2=basis(w-e,nn)@basis(wr-el,nr).T; M[b[0]]=T4(R1,sh-R1@s0); M[b[1]]=T4(R2,e-R2@el); return w,gap
def solve(P,trav=0.):
    """one frame -> world and local matrices. trav: how far the script has carried the boss forward"""
    L={n:np.eye(4) for n in N}; L['Root']=T4(eul((0,0,P['turn'])),t=P['root'])
    for c in E3: L[c]=T4(eul(P[c]),piv=H[c])
    L['Jaw']=T4(eul((P['Jaw'],0,P['jz'])),piv=H['Jaw']); M={}; gap={}
    for n in('Root',)+E3+('Jaw',): M[n]=L[n] if PAR[n] is None else M[PAR[n]]@L[n]
    hp=ap(M['Hips'],H['Hips']); SP=dict(chest=M['Chest'],head=M['Head'],body=M['Root'],world=T4(t=A(0,trav,0)))
    for s,c in zip(SD,'LR'):
        k0,k1,u=P[c]; a=SP[k0['sp']]@handM(s,k0); b=SP[k1['sp']]@handM(s,k1); R=slerp(a[:3,:3],b[:3,:3],u); sh=ap(M['Chest'],H[s+'UpperArm']); W=HF[s]['w']; pa,pb=ap(a,W)-sh,ap(b,W)-sh; la,lb=np.linalg.norm(pa),np.linalg.norm(pb); q=Ro.from_matrix(swing(pa,pb)).as_rotvec(); w=sh+Ro.from_rotvec(q*u).as_matrix()@nz(pa)*(la+(lb-la)*u)
        nm=[s+x for x in('UpperArm','LowerArm','Hand')]; w,gap[c]=limb(M,L,nm,sh,w,M['Chest'][:3,:3]@A(P[c+'p']),.985); M[nm[2]]=T4(R,w-R@H[nm[2]])
        fingers(L,s,P[c+'c'])
        for _ in range(3):                                              # no hand goes through the floor; fists may dig in a little
            z=handlow(M,L,s)+P.get('dig',.08)
            if z>-.01: break
            w=w+A(0,0,-z); w,gap[c]=limb(M,L,nm,sh,w,M['Chest'][:3,:3]@A(P[c+'p']),.985); M[nm[2]]=T4(R,w-R@H[nm[2]])
        for b_ in nm: L[b_]=np.linalg.inv(M[PAR[b_]])@M[b_]
        # leg: the ball of the foot stays where it is planted; the heel lifts by itself when the leg gets too short
        F=P[c+'F']; nm=[s+x for x in('UpperLeg','LowerLeg','Foot')]; sh=ap(M['Hips'],H[nm[0]]); t=A(F['x'],F['y']+trav,F['z']+2.05*np.sin(np.radians(max(0,-F['pitch'])))*(F['z']<.6)); Y=eul((0,0,F['yaw'])); lm=np.linalg.norm(H[nm[1]]-H[nm[0]])+np.linalg.norm(H[nm[2]]-H[nm[1]]); pt=F['pitch']
        hk=lambda q: BALL[s]+t+Y@eul((q,0,0))@(H[nm[2]]-BALL[s])
        while np.linalg.norm(hk(pt)-sh)>.975*lm and pt<62: pt+=1.
        lo=np.linalg.norm(hk(pt)-sh)
        if lo>.94*lm: pt+=min(6,(lo/lm-.94)*160)*(1 if pt<62 else 0)                       # eases in instead of snapping
        R=Y@eul((pt,0,0)); yb=np.degrees(np.arctan2(M['Hips'][0,1]*-1,M['Hips'][1,1])); pole=eul((0,0,.5*F['yaw']+.5*yb))@A(SG[s]*F.get('out',.30),-1,F.get('up',.05)); w,gap[c+'F']=limb(M,L,nm,sh,hk(pt),pole,.99); M[nm[2]]=T4(R,w-R@H[nm[2]])
        Rt=Y@eul((min(0,F['pitch']) if F['z']<.02 else F['toe'],0,0)); M[s+'Toes']=T4(Rt,ap(M[nm[2]],BALL[s])-Rt@BALL[s])
        for b_ in nm+[s+'Toes']: L[b_]=np.linalg.inv(M[PAR[b_]])@M[b_]
    return L,M,gap
def fk(L):
    M={}
    for n in N: M[n]=L[n] if PAR[n] is None else M[PAR[n]]@L[n]
    return M
def bake(c):
    """every frame of a clip as local matrices. A move that is no loop ends exactly on its base pose"""
    out=[]; gp={}
    if not c.loop and c.end:
        for ch,v in c.base.items():
            if ch not in('LF','RF') and c.tr[ch][-1][0]<c.n: c.k(c.n,'io',**{ch:v})
    for i in range(c.n if c.loop else c.n+1):
        P=c.pose(i); L,M,g=solve(P,c.trav(i)); out.append(L)
        for k,x in g.items():
            if x>gp.get(k,(0,0))[0]: gp[k]=(x,i)
    b={k:(round(float(x),2),i) for k,(x,i) in gp.items() if x>.12}
    if b: print('  reach',c.name,b)
    return out
