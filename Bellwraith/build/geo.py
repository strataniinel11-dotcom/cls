"""All geometry of the Bellwraith. Numbers are sheet pixels (ground z=0, front = -y, +x = the creature's left).
usage: python geo.py [bell core skull tent]  ->  .work/<object>.npz"""
from kit import *
from scipy.interpolate import PchipInterpolator as PI, CubicSpline as CS
from PIL import Image, ImageDraw
# ============================================================ BELL: one profile, eight lobes
PROF=A([(0,372),(7,371.9),(14,371.2),(24,368.4),(33,364),(40,359),(45.5,354),(50.5,349.5),(57,345.8),(66.5,341.2),(75,336.8),(80.5,333),(83.2,328.8),(83.0,325.6),(80,323.8),(75,322.6),(71.8,319.6),(71.4,314.4),(75.5,310.2),(82,307),(91.8,302.2),(99.3,297.2),(104.3,292.2),(108,287.2),(111.3,282.2),(113.8,277),(114.4,272.6),(113,268.6),(109.5,266),(104,264.6),(96,262.2),(88,259.4),(80,256.8),(70,254.2),(63.5,251.4),(58,247.6),(55,243.2),(53.6,238),(53.8,231),(55,222),(53,212),(47.5,200),(41.5,188),(33.5,178),(20.5,170.5),(0,168)])
_L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PROF,axis=0),axis=1))]; pr=PI(_L,PROF[:,0]); pz=PI(_L,PROF[:,1])
Lat=lambda i:_L[i]
L_RIM1,L_NECK,L_RIM2,L_WAIST=Lat(12)+1.5,Lat(17),Lat(26),Lat(37)
AMP=PI([0,Lat(4),Lat(7),Lat(12),Lat(17),Lat(21),Lat(26),Lat(31),Lat(37),Lat(39),Lat(40),_L[-1]],[0,0,.008,.180,.13,.15,.115,.12,.115,.05,0,0])
LIFT=lambda r,up:np.where(up,2.6*SM(58,80,r),5.2*SM(62,108,r))
YS=.96                                                     # the side view is a touch narrower than the front
def wu(u): return 1-(1-np.clip(np.abs(u),0,1)**2.3)**.62    # 0 on the crown of a lobe, 1 in the crease
def polar(x,y):
    y=y/YS; r=np.hypot(x,y); th=np.arctan2(x,-y); k=np.round(th/(np.pi/4)); return r,k.astype(int)%8,(th-k*np.pi/4)/(np.pi/8)
_pt=np.linspace(0,_L[-1],6000); from scipy.spatial import cKDTree
_tree=cKDTree(np.stack([pr(_pt),pz(_pt)],-1))
def unlobe(x,y,z,up=None):
    """back from a surface point to its place on the profile: arc length L, lobe number, signed position across the lobe"""
    r,k,u=polar(x,y); w=wu(u); up=z>314 if up is None else up; r0=r; L=None
    for _ in range(4): a=0 if L is None else AMP(L); r0=r/(1-a*w); z0=z-LIFT(r,up)*w; L=_pt[_tree.query(np.stack([r0,z0],-1))[1]]
    return L,k,u
def bell():
    o=Obj(); un=A([0,.2,.4,.57,.71,.82,.905,.965,1.]); u=np.r_[-un[::-1],un[1:]]; e=Lat(29)
    q=np.r_[np.linspace(0,Lat(6),9),np.linspace(Lat(6),Lat(10),7)[1:],np.linspace(Lat(10),Lat(16),14)[1:],np.linspace(Lat(16),Lat(24),13)[1:],np.linspace(Lat(24),Lat(28),11)[1:],np.linspace(Lat(28),e,4)[1:],[e+.6,e+1.2]]
    R,Z=pr(q)[:,None],pz(q)[:,None].copy(); Z[-2]+=1.6; Z[-1]+=5; w=wu(u)[None]; a=AMP(q)[:,None]; r=R*(1-a*w); z=Z+LIFT(r,q[:,None]<L_NECK)*w
    for k in range(8):
        th=(k+u[None]/2)*np.pi/4; P=np.stack([r*np.sin(th),-r*np.cos(th)*YS,np.broadcast_to(z,r.shape)],-1); d=np.linalg.norm(np.diff(P,axis=1),axis=-1); x=np.c_[np.zeros(len(q)),np.cumsum(d,1)]; x=x-x[:,8:9]; y=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,8],axis=0),axis=-1))]
        o.grid(P,10+k,a=q[:,None],b=u[None],c=k,flip=True,group=0,uv=np.stack([x,np.broadcast_to(y[:,None],x.shape)],-1))
    d=o.save('bell'); m=d['at'][:,0]<Lat(9); s=(d['n'][m][:,2]).mean(); assert s>.3,'bell inside out'
# ============================================================ WAIST with the crossed holes, sockets and the dark underside
HZ=237.2; HF=(19.6,15.6); HS=(18.2,14.8)
fl=lambda t,k=.27:1+k*np.clip((np.abs(t)-35)/18,0,1)**1.7     # trumpet mouths, wider than tall
eF=lambda P:np.hypot(P[...,0]/HF[0]/fl(P[...,1]),(P[...,2]-HZ)/HF[1]/fl(P[...,1],.12))
eS=lambda P:np.hypot(P[...,1]/HS[0]/fl(P[...,0]),(P[...,2]-HZ)/HS[1]/fl(P[...,0],.12))
class M2:
    """signed distance raster of a 2D polygon"""
    def __init__(s,poly,pad=14,k=8,blur=2.5):
        poly=A(poly,float); s.o=poly.min(0)-pad; n=np.ceil((poly.max(0)+pad-s.o)*k).astype(int); im=Image.new('L',(n[0],n[1])); ImageDraw.Draw(im).polygon([tuple(q) for q in (poly-s.o)*k],fill=1); a=A(im)>0; s.d=gf(((edt(~a)-edt(a))/k).astype(np.float32),blur); s.k=k
    def __call__(s,u,v): return mc(s.d,[(v-s.o[1])*s.k,(u-s.o[0])*s.k],order=1,mode='nearest')
_c=np.linspace(Lat(28),_L[-1],180); _core=np.r_[[(0,274),(110,274)],np.stack([pr(_c),pz(_c)],-1)]; PF=M2(np.r_[_core,_core[::-1]*[-1,1]])
# tentacles, left side: path points
T=dict(
 FI=[(24,-31,212),(27.5,-31,190),(30.5,-32.5,168),(31.5,-36,150),(32,-41,126),(29.5,-45,105),(26,-45,85),(21.5,-42,66),(19,-37,48),(19,-36,31),(23,-39,15),(31,-44,2.5)],
 FO=[(49,-27,211),(55,-29.5,188),(61,-32,168),(67,-35.5,150),(70,-40,130),(67,-44.5,108),(59,-45,86),(51,-42,66),(49.5,-38,50),(53,-36.5,35),(61,-41,20)],
 S=[(56,0,209),(62,0,196.5),(72.5,0,180.5),(85,0,164.5),(97,0,148.5),(105.5,0,130.5),(108.5,-.5,110.5),(105,-1,94),(96,-1.5,75)],
 BO=[(43,32,210),(51,36,182),(61,38.5,162),(67,38,144.5),(68.5,36,127),(66,31,109),(63,24.5,91),(65,20,74),(72,20,59),(83,25,47),(97,33,38)],
 BI=[(18.5,53,208),(23,61,181),(28,64.5,157),(31,64,135),(31,60,113),(26.5,56.5,92),(21.5,57.5,72),(20,63,54),(23,74,38),(29,90,24)])
NS=dict(FI=10,FO=9,S=7,BO=9,BI=9); KS=list(T); RT=dict(FI=10.2,FO=10.0,S=9.4,BO=10.0,BI=10.2)
def path(k):
    p=A(T[k],float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; return CS(s,p),s[-1]
def joints(k):
    f,L=path(k); n=NS[k]; w=np.linspace(1.08,.86,n); w[-1]*=1.34; t=np.r_[0,np.cumsum(w)]/w.sum()*L; return f(t),t
def core(P):
    x,y,z=(P[...,i].astype(float) for i in range(3)); sh=x.shape; r,k,u=polar(x,y); w=wu(np.abs(u)*.985); a=.085*SM(208,226,z)+.0325*SM(236,250,z); r0=r/(1-a*w); lf=5.2*SM(62,108,r0*(1-a*w))*w; d=PF(r0.ravel(),(z-lf).ravel()).reshape(sh)
    d=d-.35+2.0*SM(99.5,103.5,r0)
    for sx in(1,-1):
        for kk in KS:                                      # knuckle over the root of every tentacle
            J,_=joints(kk); p=J[0]*[sx,1,1]; t=nz((J[1]-J[0])*[sx,1,1]); R0=RT[kk]; q=P-p; 
            R0-=dict(FI=.6,S=.9).get(kk,0)
            b=p-t*22+A([-p[0]*.10,-p[1]*.10,7.]); d=smin(d,cone(P,b,p+t*.6,9.6,R0+2.6),5.5)
            h=q@t; rad=np.linalg.norm(q-h[...,None]*t,axis=-1); d=smax(d,-np.maximum(rad-RT[kk]-.35,-(h+3.5)),1.3); d=smax(d,-np.maximum(rad-R0-4.6,-(h-1.6)),1.0)   # mouth cut square, tentacle seated inside
    e=eF(P); g=eS(P); d=d-.9*np.exp(-((e-1.25)/.13)**2)*SM(30,42,np.abs(y))*SM(34,24,np.abs(x))-.9*np.exp(-((g-1.25)/.13)**2)*SM(30,42,np.abs(x))*SM(34,24,np.abs(y))
    return smax(smax(d,(1-e)*16,1.8),(1-g)*15,1.8)
def field_mesh(f,lo,hi,h,ntri,keep=None,ang=58,snap=2):
    import bpy; from concurrent.futures import ThreadPoolExecutor
    bpy.ops.wm.read_factory_settings(use_empty=True); P,o=grid(lo,hi,h); c=np.array_split(np.arange(len(P)),16)
    with ThreadPoolExecutor(4) as ex: D=np.concatenate(list(ex.map(lambda i:f(P[i]).astype(np.float32),c)))
    v,t,_,_=measure.marching_cubes(D,0); v=v*h+o; t=t[:,::-1]
    from scipy.sparse.csgraph import connected_components as cc; from scipy.sparse import coo_matrix as cm
    k,l=cc(cm((np.ones(len(t)*2),(t[:,[0,1]].ravel(),t[:,[1,2]].ravel())),shape=(len(v),)*2),directed=False); b=np.bincount(l).argmax(); print('pieces',k,np.sort(np.bincount(l))[::-1][:5]); kp=l==b
    if keep is not None: kp&=keep(v)
    t=t[kp[t].all(1)]; us=np.unique(t); ix=np.full(len(v),-1); ix[us]=np.arange(len(us)); v=v[us]; t=ix[t]
    m=bpy.data.meshes.new('s'); m.from_pydata(v.tolist(),[],t.tolist()); ob=bpy.data.objects.new('s',m); bpy.context.scene.collection.objects.link(ob); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    dm=ob.modifiers.new('d','DECIMATE'); dm.ratio=ntri/len(t); bpy.ops.object.modifier_apply(modifier='d'); return finish(ob,f,h=.4,it=snap,ang=ang)
def do_core():
    o=Obj(); keep=lambda v:v[:,2]-5.2*SM(62,108,polar(v[:,0],v[:,1])[0])*wu(polar(v[:,0],v[:,1])[2])<267.5
    o.raw(*field_mesh(core,(-112,-108,164),(112,108,276),1.0,17600,keep),0); o.save('core')
# ============================================================ TENTACLES
def tent(nu=20):
    o=Obj(); ph=circ(nu)
    for ti,k in enumerate(KS):
        f,L=path(k); J,t=joints(k); n=NS[k]; q=np.linspace(0,1,n+1); rad=PI([0,.25,.5,.75,.9,1],A([1,.98,.88,.72,.60,.52])*RT[k]); D=[nz(J[i+1]-J[i]) for i in range(n)]; out=nz(A([J[0][0],J[0][1],0.])); R=[];a=[];c=[];rows=[]
        def ring(cn,nv,r):
            u1=nz(out-nv*(out@nv)); u2=np.cross(nv,u1); R.append(cn+r*(np.cos(ph)[:,None]*u1+np.sin(ph)[:,None]*u2))
        for i in range(n):
            na=D[0] if i==0 else nz(D[i-1]+D[i]); l=np.linalg.norm(J[i+1]-J[i]); r0,r1=rad(q[i]),rad(q[i+1])
            if i==n-1:                                      # pointed tip follows the curve
                for s,kr in((0,.80),(.02,.93),(.06,1.0),(.15,1.0),(.3,.91),(.46,.76),(.62,.59),(.77,.41),(.89,.24),(.965,.11),(1,.004)):
                    ts=t[i]+(t[i+1]-t[i])*s; dv=nz(f(ts,1)); cn=f(ts); ring(cn,nz(na*(1-s*3)+dv*s*3) if s<.33 else dv,r0*kr); a.append(s); c.append(i-.5 if s==0 else i)
                continue
            nb=nz(D[i]+D[i+1]); rs=[(0,.80),(.35,.90),(1.0,.965),(2.3,1.0)]
            if i==0: rs=[(-3.4,.96),(0,1.0)]
            for h,kr in rs: s=h/l; ring(J[i]+D[i]*h,nz(na*(1-min(1,h/4))+D[i]*min(1,max(h,0)/4)) if i else D[0],r0*kr); a.append(max(s,0)); c.append(i-.5 if h==0 and i else i)
            for s in(.36,.64): ring(J[i]+D[i]*l*s,D[i],(r0+(r1-r0)*s)*.965); a.append(s); c.append(i)
            for h,kr in((2.6,1.01),(1.1,1.0),(.4,.92)): ring(J[i+1]-D[i]*h,nz(nb*(1-h/4)+D[i]*h/4),r1*kr*1.02); a.append(1-h/l); c.append(i)
        o.grid(R,30+ti,a=A(a)[:,None],b=ph[None],c=A(c,float)[:,None],flip=False,group=30+ti)
    d=o.save('tent')
    for p in range(30,35): F=d['q'][d['pt'][d['q'][:,0]]==p]; V=d['v'][F]; V=V-V.reshape(-1,3).mean(0); vol=sum(np.einsum('ij,ij->i',V[:,0],np.cross(V[:,i],V[:,i+1])).sum() for i in(1,2)); assert vol>0,(p,'inside out')
# ============================================================ SKULL
def do_skull():
    import skull as K; o=Obj(); o.raw(*field_mesh(K.skull,(-52,-93,138),(52,-39,230),.55,17200),0); nn=14; ph=circ(nn)
    for ti,(x,y,zt,zb,hw,hd,an,lean,kind) in enumerate(K.TEETH):
        if kind=='fang': pf=((0,.03),(.05,.36),(.13,.70),(.24,.95),(.36,1.0),(.5,.92),(.64,.75),(.78,.51),(.9,.26),(.97,.11),(1,.004))
        else: pf=((0,.03),(.06,.34),(.16,.66),(.3,.90),(.5,1.0),(.72,.98),(.88,.88),(.96,.66),(1,.30),(1,.004))
        for sd in(1,-1):
            g=np.radians(an); tx=A([np.cos(g),np.sin(g),0.]); nx=A([np.sin(g),-np.cos(g),0.]); R=[]
            for s,k in pf: cen=A([x+lean[0]*s**1.6,y+lean[1]*s**1.6,zt+(zb-zt)*s]); R.append(cen+k*(hw*np.cos(ph)[:,None]*tx+hd*np.sin(ph)[:,None]*nx)*1.0)
            P=A(R)*[sd,1,1]; o.grid(P,1+ti,a=A([s for s,_ in pf])[:,None],b=ph[None],c=1.*(kind=='fang'),flip=sd<0,group=100+ti*2+(sd>0))
    d=o.save('skull')
    for p in range(1,1+len(K.TEETH)): F=d['q'][(d['pt'][d['q'][:,0]]==p)&(d['v'][d['q'][:,0],0]>0)]; V=d['v'][F]; V=V-V.reshape(-1,3).mean(0); vol=sum(np.einsum('ij,ij->i',V[:,0],np.cross(V[:,i],V[:,i+1])).sum() for i in(1,2)); assert vol>0,(p,'tooth inside out')
if __name__=='__main__':
    w=sys.argv[1:] or ['bell','core','skull','tent']; [dict(bell=bell,core=do_core,skull=do_skull,tent=tent)[k]() for k in w]
