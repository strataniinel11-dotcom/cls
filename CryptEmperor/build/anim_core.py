"""Animation engine for the Crypt Emperor: sparse keys per channel, arms solved from hand and axe targets, cloth, sash and chain simulated.
Everything is in studs. x = its left, -y = front, z = up. Nothing here changes the model: it only turns and moves the bones that are already there."""
import numpy as np, rig as r
from scipy.spatial.transform import Rotation as Ro
A=lambda *a: np.array(a[0] if len(a)==1 else a,float); S=r.S; N=r.NAMES; PAR={n:r.BONES[n]['parent'] for n in N}; H={n:r.BONES[n]['head']*S for n in N}; FN=r.FN
nz=lambda v: np.asarray(v,float)/max(np.linalg.norm(v),1e-9); cl=lambda x,a=0.,b=1.: min(b,max(a,x))
E=dict(lin=lambda u:u,sine=lambda u:.5-.5*np.cos(np.pi*u),qo=lambda u:1-(1-u)**2,qi=lambda u:u*u,co=lambda u:1-(1-u)**3,ci=lambda u:u**3,xi=lambda u:u**4,xo=lambda u:1-(1-u)**5,back=lambda u:1+2.6*(u-1)**3+1.6*(u-1)**2,io=lambda u:u*u*(3-2*u),hold=lambda u:0.)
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
ap=lambda M,p: M[:3,:3]@p+M[:3,3]
# ---------- hands: finger direction f, palm direction n
HF={}
for s in('Left','Right'):
    w=H[s+'Hand']; k=[H[s+f+'1'] for f in FN[:4]]; f=nz(np.mean(k,0)-w); a=k[0]-k[3]; a=nz(a-f*(a@f)); n=np.cross(f,a) if s=='Left' else np.cross(a,f); HF[s]=dict(w=w,f=f,a=a,n=n,B=basis(f,n))
FP={s:[[p*S for p in q] for q in r.F_[s]] for s in('Left','Right')}
def flexrest(s):
    h=HF[s]; o=[]
    for i,(a,b,c) in enumerate(FP[s]):
        t=nz(h['f']+(.9*h['a'] if i==4 else 0)); ang=lambda v:np.degrees(np.arctan2(v@h['n'],v@t)); d1=ang(b-a); d2=ang(c-b); o+=[d1,(d2-d1+180)%360-180]
    return A(o+[0.])
RESTF={s:flexrest(s) for s in('Left','Right')}
def curl(c,claw=0,spread=0,thumb=None,**k):
    """c: 0 straight .. 1 fist, one number or four; claw bends only the tips; returns the 11 finger numbers"""
    c=[c]*4 if np.isscalar(c) else list(c); o=[]
    for x in c: o+=[78*x-claw*.35,96*x+claw]
    th=c[1]*.6 if thumb is None else thumb; return A(o+[60*th-10,70*th+claw*.3,spread])
def fingers(L,s,v):
    h=HF[s]; ax=np.cross(h['f'],h['n']); d=v-RESTF[s]
    for i,f in enumerate(FN):
        t=nz(np.cross(nz(h['f']+.9*h['a']),h['n'])) if i==4 else ax; sp=Ro.from_rotvec(h['n']*np.radians(v[10]*[1.1,.3,-.4,-1.1,1.4][i])*(1 if s=='Left' else -1)).as_matrix() if v[10] else np.eye(3)
        for j in(0,1): b=s+f+str(j+1); L[b]=T4(( sp if j==0 else np.eye(3))@Ro.from_rotvec(t*np.radians(d[2*i+j])).as_matrix(),piv=H[b])
def hand(p,f,n,space='chest'): return dict(sp=space,p=A(p),f=A(f),n=A(n))
def handM(s,k): h=HF[s]; R=basis(k['f'],k['n'])@h['B'].T; return T4(R,k['p']-R@h['w'])
# ---------- axe: g = middle of the right hand's grip, d = towards the blade, e = one cutting edge
AX=dict(g=H['Axe'],d=r._d,e=A(-.31016,-.21091,.92699)); AX['d']=nz(AX['d']); AX['e']=nz(AX['e']-AX['d']*(AX['e']@AX['d'])); AX['n']=nz(np.cross(AX['d'],AX['e'])); AX['B']=basis(AX['d'],AX['e']); TIP=9.96; HEADT=6.96; BUTT=-2.6
def axe(p,d,e,space='chest',piv=None): return dict(sp=space,p=A(p),d=A(d),e=A(e),piv=piv)
def axec(c,d,e,space='root'): return dict(sp=space,p=A(c)-nz(d)*HEADT,d=A(d),e=A(e),cen=True)          # placed and moved by the middle of its blades
def axeM(k): R=basis(k['d'],k['e'])@AX['B'].T; return T4(R,k['p']-R@AX['g'])
AXV=np.load(r.W+'low_axe.npz')['v'][::3]*S
def lay(p,d,e,sink=0.): k=axe(p,d,e,'world'); z=(AXV@axeM(k)[:3,:3].T+axeM(k)[:3,3])[:,2].min(); k['p'][2]-=z+sink; return k       # rests on the floor
_mir=lambda v: v-2*AX['n']*(v@AX['n'])
def lgrip(roll,slide):
    h=HF['Right']; w=AX['g']+_mir(h['w']-AX['g']); R=basis(_mir(h['f']),_mir(h['n']))@HF['Left']['B'].T; m=T4(R,w-R@HF['Left']['w']); return T4(Ro.from_rotvec(AX['d']*np.radians(roll)).as_matrix(),AX['d']*slide,AX['g'])@m
def rgrip(roll,slide): return T4(Ro.from_rotvec(AX['d']*np.radians(roll)).as_matrix(),AX['d']*slide,AX['g'])
# ---------- cloth, sash, chain: bones with a point at the end that lags, swings, overshoots and rests on the floor
CZ=r.CZ; at=lambda a,rr,z: A(rr*np.sin(np.radians(a)),CZ-rr*np.cos(np.radians(a)),z)*S
DY={}
for k,rr in dict(Left=130,Back=110,Right=100).items():
    o=at(r.PAN[k],1,0)-at(r.PAN[k],0,0); o=nz(A(o[0],o[1],0))
    DY[f'Coat{k}1']=dict(t=H[f'Coat{k}2'],k=.075,d=.84,g=.45,o=o,fl=.6); DY[f'Coat{k}2']=dict(t=at(r.PAN[k],rr,46),k=.05,d=.87,g=.3,o=o,fl=.12)
    DY[f'Robe{k}1']=dict(t=H[f'Robe{k}2'],k=.10,d=.82,g=.5,o=o,fl=.5); DY[f'Robe{k}2']=dict(t=at(r.PAN[k],rr*.85,14),k=.07,d=.85,g=.35,o=o,fl=.10)
f_=A(0,-1,0)
DY.update(Sash1=dict(t=H['Sash2'],k=.06,d=.88,g=.7,o=f_,fl=.4),Sash2=dict(t=A(-9,-39,78)*S,k=.035,d=.91,g=.6,o=f_,fl=.12),SashSide1=dict(t=H['SashSide2'],k=.06,d=.88,g=.6,o=A(-1,0,0),fl=.4),SashSide2=dict(t=A(-80,6,84)*S,k=.035,d=.91,g=.5,o=A(-1,0,0),fl=.12),Chain1=dict(t=H['Chain2'],k=.07,d=.94,g=.95,o=f_,fl=.3),Chain2=dict(t=A(33,-36,80)*S,k=.06,d=.945,g=.95,o=f_,fl=.12),LeftSleeve=dict(t=A(106,50,150)*S,k=.06,d=.86,g=.75,o=A(1,0,0),fl=.2),RightSleeve=dict(t=A(-104,12,164)*S,k=.06,d=.86,g=.75,o=A(-1,0,0),fl=.2))
DN=[n for n in N if n in DY]; FL=['CoatLeft1','CoatLeft2','CoatBack1','CoatBack2','CoatRight1','CoatRight2','RobeLeft1','RobeLeft2','RobeBack1','RobeBack2','RobeRight1','RobeRight2','LeftSleeve','RightSleeve','Sash1','Sash2']
def flare(coat=0,robe=0,sleeve=0,sash=0,**k):
    """outward swing in degrees: number or (left, back, right); the lower half opens a little more"""
    t=lambda v:[v]*3 if np.isscalar(v) else v; o=[]; [o.extend((x,x*.45)) for x in t(coat)]; [o.extend((x,x*.45)) for x in t(robe)]; q=[sleeve]*2 if np.isscalar(sleeve) else list(sleeve); return A(o+q+[sash,sash*.5])
# ---------- channels
E3=('Hips','Spine','Chest','Neck','Head','LUL','LLL','LFo','LTo','RUL','RLL','RFo','RTo'); LEGB=dict(LUL='LeftUpperLeg',LLL='LeftLowerLeg',LFo='LeftFoot',LTo='LeftToes',RUL='RightUpperLeg',RLL='RightLowerLeg',RFo='RightFoot',RTo='RightToes')
LAG=dict(Hips=-5,Spine=-4,Chest=-3,Neck=-1,Head=1,Lc=2,Rc=2,Lp=-1,Rp=-1,Jaw=1)
def evt(tr,f):
    f=min(max(f,tr[0][0]),tr[-1][0]); i=max(j for j,k in enumerate(tr) if k[0]<=f)
    if i==len(tr)-1: return tr[i][2],tr[i][2],0.
    a,b=tr[i],tr[i+1]; return a[2],b[2],float(E[b[1]]((f-a[0])/(b[0]-a[0])))
def val(tr,f): a,b,u=evt(tr,f); return a+(b-a)*u
class Clip:
    def __init__(s,name,n,base,loop=False,end=True,endbase=None): s.name,s.n,s.base,s.loop=name,n,base,loop; s.tr={k:[(0,'lin',v)] for k,v in base.items()}; s.end=end; s.eb=endbase or base; s.lag=dict(LAG); s.post=[]; s.settle=14; s.fix=None
    def k(s,f,e='io',**ch):
        for c,v in ch.items(): s.tr[c].append((f,e,v if isinstance(v,dict) else (A(v) if not np.isscalar(v) else float(v)))); s.tr[c].sort(key=lambda q:q[0])
        return s
    def hold(s,f,skip=()):
        """every channel keeps its loaded value until f, so nothing slides into the strike early; the body may lead by two frames"""
        for c,tr in s.tr.items():
            t=f-s.lag.get(c,0)*(.6 if s.lag.get(c,0)<0 else 0); b=[k for k in tr if k[0]<=t]
            if c in skip or b[-1][0]>=t-.6 or len(b)==len(tr) and not s.end: continue
            tr.append((t,'sine',b[-1][2])); tr.sort(key=lambda q:q[0])
    def pose(s,f):
        P={}; w=E['io'](cl(min(f/9,(s.n-f)/9 if s.end else 1)))          # the lags fade in and out, so a move starts and ends exactly on the idle
        for c,tr in s.tr.items(): P[c]=(evt if c in('L','R','A') else val)(tr,f-s.lag.get(c,0)*w)
        for q in s.post: q(f,P)
        return P
def solve(P):
    """one frame without cloth -> world and local matrices"""
    L={n:np.eye(4) for n in N}; L['Root']=T4(t=P['root'])
    for c in E3[:5]: L[c]=T4(eul(P[c]),piv=H[c])
    L['Jaw']=T4(eul((P['Jaw'],0,P['jz'])),piv=H['Jaw'])
    for c,b in LEGB.items(): L[b]=T4(eul(P[c]),piv=H[b])
    L['Head'][:3,3]+=P['headT']; M={}
    for n in('Root','Hips','Spine','Chest','Neck','Head','Jaw'): M[n]=L[n] if PAR[n] is None else M[PAR[n]]@L[n]
    SP=dict(chest=M['Chest'],root=M['Root'],world=np.eye(4),head=M['Head'],hips=M['Hips'])
    def mix(k0,k1,u,mk,piv=None):
        a=SP[k0['sp']]@mk(k0); b=SP[k1['sp']]@mk(k1); R=slerp(a[:3,:3],b[:3,:3],u); return a,b,R
    # axe
    k0,k1,u=P['A']; a,b,R=mix(k0,k1,u,axeM); X=AX['g']+AX['d']*HEADT if k1.get('cen') else AX['g']; pa,pb=ap(a,X),ap(b,X); pv=k1.get('piv')
    if pv is not None: c=ap(SP[k1['sp']],A(pv)); va,vb=pa-c,pb-c; la,lb=np.linalg.norm(va),np.linalg.norm(vb); q=Ro.from_matrix(swing(va,vb)).as_rotvec(); p=c+Ro.from_rotvec(q*u).as_matrix()@nz(va)*(la+(lb-la)*u)
    else: p=pa+(pb-pa)*u
    MA=T4(R,p-R@X); bal=AX['g']+AX['d']*P['spc']; MA=MA@T4(Ro.from_rotvec(AX['n']*np.radians(P['spin'])).as_matrix(),piv=bal)@T4(Ro.from_rotvec(AX['d']*np.radians(P['roll'])).as_matrix(),piv=bal); MA[:3,3]+=P['At']; gap={}
    for s,c,g in(('Left','L',lgrip),('Right','R',rgrip)):
        k0,k1,u=P[c]; a,b,R=mix(k0,k1,u,lambda k:handM(s,k)); sh=ap(M['Chest'],H[s+'UpperArm']); W=HF[s]['w']; pa,pb=ap(a,W)-sh,ap(b,W)-sh; la,lb=np.linalg.norm(pa),np.linalg.norm(pb); q=Ro.from_matrix(swing(pa,pb)).as_rotvec(); w=sh+Ro.from_rotvec(q*u).as_matrix()@nz(pa)*(la+(lb-la)*u); gw=P[c+'g']
        if gw>0: G=MA@g(*P[c+'r']); w=w+(ap(G,W)-w)*gw; R=slerp(R,G[:3,:3],gw)
        el,wr=H[s+'LowerArm'],H[s+'Hand']; s0=H[s+'UpperArm']; l1,l2=np.linalg.norm(el-s0),np.linalg.norm(wr-el); v=w-sh; D=np.linalg.norm(v); Dm=(l1+l2)*.997; gap[s]=max(0,D-Dm); D=min(max(D,abs(l1-l2)*1.05),Dm); d=nz(v); w=sh+d*D
        pole=M['Chest'][:3,:3]@A(P[c+'p']); pole=nz(pole-d*(pole@d)); x=(l1*l1-l2*l2+D*D)/(2*D); e=sh+d*x+pole*np.sqrt(max(l1*l1-x*x,0)); nr=np.cross(el-s0,wr-el); nn=np.cross(e-sh,w-e); nn=nn if np.linalg.norm(nn)>1e-6 else np.cross(d,pole)
        R1=basis(e-sh,nn)@basis(el-s0,nr).T; R2=basis(w-e,nn)@basis(wr-el,nr).T; M[s+'UpperArm']=T4(R1,sh-R1@s0); M[s+'LowerArm']=T4(R2,e-R2@el); M[s+'Hand']=T4(R,w-R@wr)
        if s=='Right' and gw==1 and gap[s]>0: MA=MA.copy(); MA[:3,3]+=w-ap(MA@g(*P[c+'r']),W)          # the axe stays in the hand
        for b_ in(s+'UpperArm',s+'LowerArm',s+'Hand'): L[b_]=np.linalg.inv(M[PAR[b_]])@M[b_]
        fingers(L,s,P[c+'c'])
    M['Axe']=MA; L['Axe']=np.linalg.inv(M['RightHand'])@MA; return L,M,gap
class Cloth:
    def __init__(s): s.p={}; s.q={}
    def step(s,L,M,P,first=False):
        fl=dict(zip(FL,P['flare'])); st=P['stiff']
        for n in DN:
            c=DY[n]; Mp=M[PAR[n]]; o=c['o']; ax=np.cross(o,A(0,0,1)); hd=ap(Mp,H[n]); v=c['t']-H[n]; ln=np.linalg.norm(v); a=fl.get(n,0.); v=Ro.from_rotvec(ax*np.radians(a)).as_matrix()@v if a else v; v=eul((P['rx2'],0,0))@v if n in('RobeLeft2','RobeRight2') and P['rx2'] else v; v=eul((P['rx'],0,0))@v if n.startswith('Robe') and n[4]!='B' and n[-1]=='1' and P['rx'] else v; gd=nz(nz(Mp[:3,:3]@v)*(1-c['g'])+nz(v)*c['g']+P['wind']*(1.25 if n[-1]=='2' else .8)); goal=hd+gd*ln
            if first or n not in s.p: s.p[n]=goal.copy(); s.q[n]=goal.copy()
            p=s.p[n]; q=p+(p-s.q[n])*c['d']+(goal-p)*c['k']*st; d=nz(q-hd); ow=Mp[:3,:3]@o; m=gd@ow-.16; e=d@ow
            if e<m: d=nz(d+ow*(m-e))
            q=hd+d*ln
            if q[2]<c['fl'] and hd[2]>0: dz=(c['fl']-hd[2])/ln; h=A(d[0],d[1],0); h=h if np.linalg.norm(h)>.05 else ow*[1,1,0]; dz=cl(dz,-1,.98); d=nz(h)*np.sqrt(1-dz*dz)+A(0,0,dz); q=hd+d*ln
            s.q[n]=p+(q-(p+(p-s.q[n])*c['d']+(goal-p)*c['k']*st))*.6; s.p[n]=q; rest=Mp[:3,:3]@(c['t']-H[n]); R=swing(rest,d); M[n]=T4(R@Mp[:3,:3],hd-R@Mp[:3,:3]@H[n]); L[n]=np.linalg.inv(Mp)@M[n]
def fk(L):
    M={}
    for n in N: M[n]=L[n] if PAR[n] is None else M[PAR[n]]@L[n]
    return M
def bake(c,start=None,prev=None):
    """start: first frame of the idle this clip begins and ends on, (locals, cloth)"""
    out=[]; cloth=Cloth()
    if prev is not None: cloth.p={k:v.copy() for k,v in prev.p.items()}; cloth.q={k:v.copy() for k,v in prev.p.items()}
    if not c.loop and c.end:
        for ch,v in c.eb.items():
            if c.tr[ch][-1][0]<c.n: c.k(c.n,'io',**{ch:v})
    reps=4 if c.loop else 1; gp=0; per=c.n
    for i in range(per*reps if c.loop else per+1):
        P=c.pose(i%per if c.loop else i); L,M,g=solve(P); gp=max(gp,*[g[s]*P[s[0]+'g'] for s in g]); 
        for n in N:
            if n not in M and n not in DY: M[n]=M[PAR[n]]@L[n]
        if c.fix: c.fix(i,L,M)
        cloth.step(L,M,P,first=(i==0 and prev is None))
        if not c.loop or i>=per*(reps-1): out.append(L)
        if c.loop and i==per*(reps-1): snap=Cloth(); snap.p={k:v.copy() for k,v in cloth.p.items()}
    if not c.loop and start is not None and c.end:            # land exactly on the idle
        for i in range(c.settle+1):
            u=E['io'](i/c.settle); f=per-c.settle+i
            for n in DN: out[f][n]=T4(slerp(out[f][n][:3,:3],start[n][:3,:3],u),piv=H[n])
    if gp>.05: print('  reach',c.name,round(gp,2))
    return (out,snap) if c.loop else out
def fit(k,s='Right',pole=None,slide=0.):
    """turns the hand round the shaft until the arm reaches it with the straightest wrist (keys in chest space)"""
    g=rgrip if s=='Right' else lgrip; h=HF[s]; sh=H[s+'UpperArm']; MA=axeM(k); el,wr=H[s+'LowerArm'],H[s+'Hand']; l1,l2=np.linalg.norm(el-sh),np.linalg.norm(wr-el); best=None
    for ro in range(-180,180,5):
        G=MA@g(ro,slide); w=ap(G,h['w']); f=G[:3,:3]@h['f']; v=w-sh; D=np.linalg.norm(v); over=max(0,D-(l1+l2)); D=min(D,(l1+l2)*.997); d=nz(v); po=nz(pole-d*(pole@d)); x=(l1*l1-l2*l2+D*D)/(2*D); e=sh+d*x+po*np.sqrt(max(l1*l1-x*x,0)); b=np.degrees(np.arccos(np.clip(nz(sh+d*D-e)@f,-1,1))); c=b+over*120
        if best is None or c<best[0]: best=(c,ro,round(b),round(over,2))
    return best
def skin_low(M,names=('axe','leg','armL','armR','skull','coat','robe')):
    o={}
    for g in names: q=np.load(r.W+f'low_{g}.npz'); o[g]=q
    return o
