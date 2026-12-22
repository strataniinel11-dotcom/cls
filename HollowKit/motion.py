"""Turns key poses into 60 FPS motion: eased keys, late limbs, stepping feet that stay planted, springy tails and jaws, weight that settles on the legs."""
import numpy as np, json, base64, os, zlib
from rig import *
from scipy.ndimage import gaussian_filter1d as gf, maximum_filter1d as mxf
from scipy.interpolate import CubicSpline, PchipInterpolator
SIDE=lambda n:-1 if n[0]=='R' else 1
# ---------- easing: how a pose ARRIVES at its key
EASE=dict(lin=lambda u:u,sine=lambda u:.5-.5*np.cos(np.pi*u),io=lambda u:u*u*(3-2*u),ss=lambda u:u**3*(u*(6*u-15)+10),qo=lambda u:1-(1-u)**2,qi=lambda u:u*u,co=lambda u:1-(1-u)**3,ci=lambda u:u**3,xo=lambda u:1-(1-u)**5,xi=lambda u:u**4,
 back=lambda u:1+2.2*(u-1)**3+1.2*(u-1)**2,el=lambda u:1-np.exp(-5.2*u)*np.cos(9.5*u)*(1-u)**.3,hold=lambda u:(u>=1)*1.)
class K(dict):
    """one key: frame, easing, then channels. Prefix X sets both sides. n = the name shown in the preview"""
    def __init__(s,f,e='io',n=None,/,base=None,**c):
        c={**(base or {}),**c}; super().__init__(); s.f=f; s.e=e; s.n=n; s.flag={q for q in('together','slide') if c.pop(q,0)}
        for k,v in c.items():
            v=tuple(v) if isinstance(v,(tuple,list,np.ndarray)) else (v,)
            for q in ([ 'L'+k[1:],'R'+k[1:]] if k[0]=='X' else [k]): s[q]=v
class Kit:
    DEF=dict(pos=3,body=3,limb=4,wing=3,tail=3,hang=2,curl=1,leg=7)
    def __init__(s,npz,ch,legs={},springs=[],lag={},tips={},body=None,floor=None):
        s.r=Rig(npz); s.ch=ch; s.legs=legs; s.springs=springs; s.lag=lag; s.tips=tips; s.body=body; s.floor=floor or {}; s.out={}; s.info={}; s.dim={}
        for n,(kd,to) in ch.items(): s.dim[n]=3 if kd is None else s.DEF[kd if isinstance(kd,str) else kd[0]]
        for n,l in legs.items():
            s.dim[n]=7; r=s.r; l['s']=SIDE(n); u,k,e=[r.i[x] for x in(l['up'],l['lo'],l['end'])]; l.update(ui=u,ki=k,ei=e,ti=r.i[l['toe']] if l.get('toe') else None); a,b=r.head[k]-r.head[u],r.head[e]-r.head[k]; l['a'],l['b']=a,b; l['la'],l['lb']=np.linalg.norm(a),np.linalg.norm(b); c=a+b; l['c']=c; l['lc']=np.linalg.norm(c)
            x=np.cross(a,b); l['n']=nrm(x) if 'bend' not in l else nrm(np.cross(nrm(c),nrm(np.asarray(l['bend'],float)*[l['s'],1,1])))*-1
            if 'bend' in l and (x@l['n'])<0: x=-x
            l['al0']=np.arctan2(np.linalg.norm(np.cross(a,c)),a@c)*np.sign(np.cross(a,c)@l['n'] or 1); l['be0']=np.arctan2(np.linalg.norm(x),a@b)*np.sign(np.cross(a,b)@l['n'] or 1)
            own=r.owner(); sel=np.isin(own,[q for q in(e,l['ti']) if q is not None]+[q for q in range(r.n) if r.par[q]==(l['ti'] or e)]); q=r.P[sel]; lo=q[q[:,2]<q[:,2].min()+.35*max(.5,np.ptp(q[:,2])*.3)]
            l['ball']=np.array(l.get('ball') or [lo[:,0].mean(),np.percentile(lo[:,1],20),lo[:,2].min()]); l['heel']=np.array(l.get('heel') or [lo[:,0].mean(),np.percentile(lo[:,1],92),lo[:,2].min()])
            l['ball'][0]=l['heel'][0]=lo[:,0].mean()
        rng=np.random.default_rng(1); own=s.r.owner(); s.cloud=np.sort(np.concatenate([rng.permutation(np.where(own==b)[0])[:90] for b in range(s.r.n)])); s.own=own[s.cloud]
    def fill(s,c,n):
        v=np.zeros(s.dim[n]); 
        if n in s.legs: v[6]=1
        x=c.get(n,()); v[:len(x)]=x; return v
    # ---------- keys to channel curves
    def curves(s,keys,N,loop=False):
        F=np.arange(N+(0 if loop else 1)); used=[]; cur={}
        full=[]                                                              # a channel left out keeps its last value
        for k in keys: cur={**cur,**k}; full.append(dict(cur))
        names=list(dict.fromkeys([x for k in keys for x in k])); C={}; t=np.array([k.f for k in keys],float)
        for n in names:
            V=np.array([s.fill(k,n) for k in full]); lag=s.lag.get(n,0)
            if loop:
                cs=CubicSpline(np.r_[t,t[0]+N],np.vstack([V,V[:1]]),bc_type='periodic'); C[n]=cs((F-lag-t[0])%N+t[0]); continue
            m=np.array([PchipInterpolator(t,V[:,j]).derivative()(t) if len(t)>1 else 0*V[:,j] for j in range(V.shape[1])]).T
            x=np.clip(F-lag,t[0],t[-1]) if n not in s.legs else np.clip(F,t[0],t[-1]); i=np.clip(np.searchsorted(t,x,'right')-1,0,len(t)-2); o=np.empty((len(F),V.shape[1]))
            for f,(q,j) in enumerate(zip(x,i)):
                h=t[j+1]-t[j]; u=(q-t[j])/h; e=keys[j+1].e; A,B=V[j],V[j+1]
                if n in s.legs:
                    w=s.stepwin(n,A,B,u,h,keys[j+1]); g=EASE['sine' if e=='sm' else e](w) if h<=9 or e in('ci','co','qo','qi','xo','xi') else EASE['io'](w); o[f]=A+(B-A)*g; dv=np.hypot(B[0]-A[0],B[1]-A[1])
                    if dv>.12 and A[6]>.5 and B[6]>.5 and not 'slide' in keys[j+1].flag: o[f,2]+=min(s.legs[n].get('lift',.9),.12+.32*dv)*np.sin(np.pi*w)**.9; o[f,3]+=min(16,5*dv)*np.sin(np.pi*min(1,w*1.6))*(w<.625)
                elif e=='sm': o[f]=(2*u**3-3*u**2+1)*A+(u**3-2*u**2+u)*h*m[j]+(3*u**2-2*u**3)*B+(u**3-u**2)*h*m[j+1]
                else: o[f]=A+(B-A)*EASE[e](u)
            C[n]=o
        return C
    def stepwin(s,n,A,B,u,h,k):
        """legs step in groups, one group after the other, when there is time for it"""
        g=s.legs[n].get('grp'); 
        if g is None or h<=9 or 'together' in k.flag or np.hypot(*(B-A)[:2])<.12 or max(A[2],B[2])>.6 or min(A[6],B[6])<.5: return u
        w=.62; a=g*(1-w); return np.clip((u-a)/w,0,1)
    # ---------- legs
    def ik(s,W,X,n,V,root,go):
        l=s.legs[n]; r=s.r; sd=l['s']; u,k,e,t=l['ui'],l['ki'],l['ei'],l['ti']; F=len(V); p=r.par[u]
        Re,A,pit=s.foot(n,V,root,X[:,u])
        if l.get('pre'):                                                    # the hip piece turns part of the way with the leg
            b,fr=l['pre']; q=r.i[b]; c0=r.head[e]-r.head[q]; d=ap(T(W[:,r.par[q]]),A-X[:,q]); dy=np.degrees(np.arctan2(d[:,1],d[:,0])-np.arctan2(c0[1],c0[0])); dy=(dy+180)%360-180; W[:,q]=W[:,r.par[q]]@Rz(dy*fr*np.clip(V[:,6],0,1))@s.pre.setdefault(n,T(W[:,r.par[q]])@W[:,q]); X[:,u]=X[:,q]+ap(W[:,q],r.off[u])
        H=X[:,u]; d=A-H; L=np.linalg.norm(d,axis=1); mx=(l['la']+l['lb'])*.997; mn=abs(l['la']-l['lb'])+.06*mx; over=np.maximum(0,L-mx); q=np.clip(L,mn,mx); la,lb=l['la'],l['lb']
        al=np.arccos(np.clip((la*la+q*q-lb*lb)/(2*la*q),-1,1)); be=np.pi-np.arccos(np.clip((la*la+lb*lb-q*q)/(2*la*lb),-1,1)); 
        if l['al0']<0: al=-al
        if l['be0']<0: be=-be
        Rb=W[:,p]; S=swing(ap(Rb,l['c']),d); KT=rod(nrm(d),V[:,5]*sd); da=np.degrees(al-l['al0']); db=np.degrees(be-l['be0']); G=KT@S@Rb; Ru=G@rod(l['n'],-da); Rk=G@rod(l['n'],-da+db); w=np.clip(V[:,6],0,1)[:,None]
        mix=lambda a,b:np.where(w[...,None]>=.999,b,a@exp(w*log(T(a)@b))); Lf={j:T(W[:,r.par[j]])@W[:,j] for j in s.desc(u)}
        W[:,u]=mix(W[:,u],Ru); W[:,k]=mix(W[:,k],Rk); W[:,e]=mix(W[:,e],Re)
        if t is not None: W[:,t]=mix(W[:,t],W[:,e]@Rx(-np.clip(pit,0,60)*l.get('flat',1.)))
        for j in s.desc(u):                                                 # everything below follows
            if j not in(u,k,e,t): W[:,j]=W[:,r.par[j]]@Lf[j]
            if j!=u: X[:,j]=X[:,r.par[j]]+ap(W[:,r.par[j]],r.off[j])
        return over*w[:,0]
    def desc(s,b): 
        o=[b]; [o.append(j) for i in o for j in s.r.kids[i]]; return sorted(o)
    # ---------- one clip
    def bake(s,name,keys,N,loop=False,post=None,gait=None,settle=True,ground=True,speed=0,smooth=.6,spring=1.,wind=None,spin=None):
        s.pre={}; r=s.r; C=s.curves(keys,N,loop); F=N if loop else N+1; f=np.arange(F)
        for n in s.ch: C.setdefault(n,np.zeros((F,s.dim[n])))
        for n in s.legs: C.setdefault(n,np.tile(s.fill({},n),(F,1)))
        if gait: gait(C,f)
        if post: post(C,f)
        R=np.tile(np.eye(3),(F,r.n,1,1)); t=np.zeros((F,r.n,3))
        for n,(kd,to) in s.ch.items():
            if kd is None: continue
            if kd=='pos': k=r.i[to]; t[:,k]+=np.stack([C[n][:,1],-C[n][:,0],C[n][:,2]],-1); continue
            for q in to:
                b,w=q[0],q[1]; v=C[n]*w
                if len(q)>2 and q[2]: v=(np.roll(v,int(q[2]),0) if loop else np.vstack([np.repeat(v[:1],int(q[2]),0),v[:F-int(q[2])]]))
                k=r.i[b]; R[:,k]=R[:,k]@turn(q[3] if len(q)>3 else kd,v,SIDE(n) if n[0] in 'LR' and n not in s.legs else 1)
        root=C['go_yaw'][:,1] if 'go_yaw' in C else np.zeros(F); mode='wrap' if loop else 'nearest'
        bk=r.i[s.body] if s.body else None
        def solve(t):
            W,X=r.fk(R,t); return W,X
        legpts=np.isin(s.own,[j for l in s.legs.values() for j in s.desc(l['ui'])])
        # the body comes up off the floor, and down when the planted legs cannot reach
        if ground and bk is not None:
            for _ in range(2):
                W,X=solve(t); z=r.skin(W,X,s.cloud[~legpts])[:,:,2].min(1); up=np.maximum(0,s.floor.get('gap',.06)-z); 
                if up.max()<1e-3: break
                up=np.maximum(gf(mxf(up,5,mode=mode),1.6,mode=mode),up); t[:,bk,2]+=up
        if settle and s.legs and bk is not None:
            for _ in range(3):
                W,X=solve(t); drop=np.zeros(F)
                for n,l in s.legs.items():
                    if l.get('arm'): continue
                    V=C[n]; W2,X2=W.copy(),X.copy(); ov=s.ik(W2,X2,n,V,root,None); A=X2[:,l['ei']]; H=X2[:,l['ui']]; pl=(V[:,6]>.6)&(V[:,2]<.25); tg=s.target(n,V,root,H); rr=np.hypot(*(tg-H)[:,:2].T); mx=(l['la']+l['lb'])*.985; lim=tg[:,2]+np.sqrt(np.maximum(0,mx*mx-rr*rr)); drop=np.maximum(drop,np.where(pl,H[:,2]-lim,0))
                if drop.max()<.004: break
                t[:,bk,2]-=np.maximum(gf(mxf(drop,3,mode=mode),1.4,mode=mode),drop*.9)
        W,X=solve(t)
        U=Rz(-C[spin][:,1]) if spin else None                               # a spinning body: springs work in the frame that turns with it
        if spin: o=X[:,bk].copy(); W=U[:,None]@W; X=ap(U[:,None],X-o[:,None])+o[:,None]
        for sp in s.springs: s.spring(W,X,sp,loop,spring,speed,wind)
        if spin: W=T(U)[:,None]@W; X=ap(T(U)[:,None],X-o[:,None])+o[:,None]
        s.refk(W,X,t,R); over={}
        for n in s.legs: o=s.ik(W,X,n,C[n],root,None); over[n]=round(float(o.max()),2)
        Lq=r.local(W)
        if smooth:
            from scipy.spatial.transform import Rotation as Q
            q=Q.from_matrix(Lq.reshape(-1,3,3)).as_quat().reshape(F,r.n,4)
            for i in range(1,F): sg=(q[i]*q[i-1]).sum(-1)<0; q[i][sg]*=-1
            free=[j for j in range(r.n) if not any(j in s.desc(l['ui']) for l in s.legs.values())]
            q[:,free]=gf(q[:,free],smooth,axis=0,mode='nearest') if not loop else q[:,free]; Lq=Q.from_quat(q.reshape(-1,4)).as_matrix().reshape(F,r.n,3,3)
            W,X=r.fk(Lq,t)
            for n in s.legs: s.ik(W,X,n,C[n],root,None)
            Lq=r.local(W)
        if ground and bk is not None and not s.legs:                       # trailing parts must not sink in after the springs either
            up=np.maximum(0,s.floor.get('gap',.06)*.5-r.skin(W,X,s.cloud)[:,:,2].min(1))
            if up.max()>.01: up=np.maximum(gf(mxf(up,7,mode=mode),2.2,mode=mode),up); t[:,bk,2]+=up; W,X=r.fk(Lq,t)
        if ground and bk is not None and s.legs:                           # legs that hang free or lie down must not sink in
            fr=np.max([1-C[n][:,6] for n in s.legs],0); up=np.maximum(0,s.floor.get('gap',.06)*.5-r.skin(W,X,s.cloud)[:,:,2].min(1))*(fr>.35)
            if up.max()>.02: up=gf(mxf(up,5,mode=mode),1.5,mode=mode); t[:,bk,2]+=up; W,X=r.fk(Lq,t)
        s.out[name]=dict(L=Lq,t=t,W=W,X=X,C=C,loop=loop,N=N,speed=speed,keys=[(k.f,k.n) for k in keys if k.n]); lz=r.skin(W,X,s.cloud)[:,:,2].min(1); s.info[name]=dict(over={k:v for k,v in over.items() if v>.02},low=round(float(lz.min()),2),at=int(lz.argmin())); return s.out[name]
    def foot(s,n,V,root,H):
        """where the ankle goes and how it is turned, from the foot channel"""
        l=s.legs[n]; r=s.r; sd=l['s']; pit=V[:,3]; yaw=root+V[:,4]*sd; h=r.head[l['ei']]; go=np.stack([V[:,1]*sd,-V[:,0],V[:,2]],-1)
        if l.get('insect'):
            tip=l['ball']; p=go+tip; h0=r.head[l['ui']]; d=nrm((tip-h0)*[1,1,0]); ax=np.array([-d[1],d[0],0]); Rr=Rz(root); S=exp(l['insect']*log(swing(h0-tip,ap(T(Rr),H-p)))); Re=Rr@rod(ax,pit)@S; return Re,p+ap(Re,h-tip),pit*0
        Re=Rz(yaw)@Rx(pit); piv=np.where(pit[:,None]>0,l['ball'],l['heel']); return Re,go+piv+ap(Re,h-piv),pit
    def target(s,n,V,root,H=None): return s.foot(n,V,root,np.tile(s.r.head[s.legs[n]['ui']],(len(V),1)) if H is None else H)[1]
    def refk(s,W,X,t,R):
        for k,p in enumerate(s.r.par):
            if p>=0: X[:,k]=X[:,p]+ap(W[:,p],s.r.off[k]+t[:,k])
    def spring(s,W,X,sp,loop,gain,speed,wind):
        """each bone in the chain chases its pose a little late and overshoots; air and gravity pull on it"""
        from spring import run
        r=s.r; bs=[r.i[b] for b in sp['bones']]; F=len(W); Lc={j:T(W[:,r.par[j]])@W[:,j] for b in bs for j in s.desc(b)}; done=set()
        for b in bs:
            p=r.par[b]; tgt=W[:,p]@Lc[b]; hd=X[:,p]+ap(W[:,p],r.off[b]) ; kid=r.kids[b]; u=(r.off[kid[0]] if kid else np.asarray(sp.get('end',r.tail[b]-r.head[b]),float)); 
            hd=hd.copy(); hd[:,1]-=speed*np.arange(F)/60
            out=run(tgt,hd,u,sp.get('f',3.),sp.get('z',.4),sp.get('drag',0.),sp.get('sag',0.),np.zeros((F,3)) if wind is None else np.broadcast_to(np.asarray(wind,float),(F,3)).copy(),3 if loop else 1); a=sp.get('amt',1.)*gain
            W[:,b]=out if abs(a-1)<1e-6 else tgt@exp(a*log(T(tgt)@out))
            for j in s.desc(b)[1:]: W[:,j]=W[:,r.par[j]]@Lc[j]; X[:,j]=X[:,r.par[j]]+ap(W[:,r.par[j]],r.off[j])
    # ---------- checks and files
    def check(s):
        bad=0
        for n,o in s.out.items():
            r=s.r; W,X=o['W'],o['X']; q=log(T(o['L'][:-1])@o['L'][1:]); sp=np.linalg.norm(q,axis=-1); j=np.linalg.norm(q[1:]-q[:-1],axis=-1) if len(q)>1 else sp; k=np.unravel_index(j.argmax(),j.shape); m=''
            if o['loop']: g=np.linalg.norm(log(T(o['L'][-1])@o['L'][0]),axis=-1); m=' seam %.1f vs step %.1f'%(g.max(),sp.max())
            print('%-14s %4d f  low %5.2f @%d  fastest %.0f deg/f %s  jolt %.0f @%d %s%s %s'%(n,o['N'],s.info[n]['low'],s.info[n]['at'],sp.max(),r.names[sp.max(0).argmax()],j.max(),k[0]+1,r.names[k[1]],m,s.info[n]['over'] or ''))
    def save(s,path,extra):
        r=s.r; from scipy.spatial.transform import Rotation as Q; mv=sorted({int(k) for o in s.out.values() for k in range(r.n) if abs(o['t'][:,k]).max()>1e-4}|{0}); b64=lambda a:base64.b64encode(a.tobytes()).decode(); J=dict(bones=r.names,rest=[[round(float(v),4) for v in (r.off[k][0],r.off[k][2],-r.off[k][1])] for k in range(r.n)],move=mv,clips={},**extra)
        for n,o in s.out.items():
            q=Q.from_matrix(o['L'].reshape(-1,3,3)).as_quat().reshape(-1,r.n,4)[...,[0,2,1,3]]*[1,1,-1,1]
            for i in range(1,len(q)): g=(q[i]*q[i-1]).sum(-1)<0; q[i][g]*=-1
            t=o['t'][:,mv][...,[0,2,1]]*[1,1,-1]; tp={}
            for k,(b,p) in s.tips.items(): v=r.at(o['W'],o['X'],b,p); tp[k]=b64((np.stack([v[:,0],v[:,2],-v[:,1]],-1)*100).round().astype('<i2'))
            J['clips'][n]=dict(n=len(q),loop=int(o['loop']),speed=o['speed'],q=b64((q*32767).round().astype('<i2')),t=b64(t.astype('<f4')),tips=tp)
        os.makedirs(os.path.dirname(path),exist_ok=True); json.dump(J,open(path,'w'),separators=(',',':')); print(path,os.path.getsize(path)//1024,'KB')
def walk_gait(legs,N,duty,stride,lift,center=0.,heel=14,toe=22,out=0.,phase={},swing_out=.0,air=1.):
    """feet travel at one constant speed while planted, so they never slide. stride in studs per planted phase"""
    def g(C,f):
        for n in legs:
            ph=((f/N-phase[n])%1.); V=C[n]; st=ph<duty; u=np.where(st,ph/duty,(ph-duty)/(1-duty)); c=center if np.isscalar(center) else center[n]; o=out if np.isscalar(out) else out[n]
            v=stride/duty; h=1-duty                                          # swing leaves and lands at ground speed, so nothing snaps
            m0=-v*h; x=np.where(st,stride/2-stride*u,(2*u**3-3*u**2+1)*(-stride/2)+(u**3-2*u**2+u)*m0*air+(3*u**2-2*u**3)*(stride/2)+(u**3-u**2)*m0*air)
            z=np.where(st,0,lift*np.sin(np.pi*u**.85)**1.25); roll=np.where(st,toe*np.clip((u-.62)/.38,0,1)**1.6-heel*np.clip(1-u/.18,0,1),toe*np.clip(1-u*2.0,0,1)**1.0-heel*(3*np.clip((u-.45)/.55,0,1)**2-2*np.clip((u-.45)/.55,0,1)**3))
            V[:,0]+=c+x; V[:,2]+=z; V[:,3]+=roll; V[:,1]+=o+np.where(st,0,swing_out*np.sin(np.pi*u))
    return g
