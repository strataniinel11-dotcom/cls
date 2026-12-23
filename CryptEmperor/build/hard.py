"""Axe, crown, medallion, clasps, hook and chains. The axe lies in the upright plane y = 31 + .68 x so it reads as drawn from the front."""
import numpy as np, sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import cloth
AXY=lambda x: 31+.68*A(x,float); AXZ=lambda x: 315+.366*A(x,float); O_=A([0.,31,315]); L_=np.sqrt(1+.68**2+.366**2); DS=A([1,.68,.366])/L_; PN=nrm(A([.68,-1,0.]))      # shaft direction, blade plane normal (towards the front)
def bz(P,step=1.6): return spl(np.asarray(P,float),max(4,int(np.linalg.norm(np.diff(A(P,float),axis=0),axis=1).sum()/step)))
UP_OUT=np.concatenate([bz([(9.5,358),(15,369),(22,379.5),(31,389),(42,397),(55.5,402)]),[(57.8,398.5),(60,402.6)],bz([(62,402.6),(72,401.8),(83,397.5),(94,389),(104.5,378)])])
UP_IN1=bz([(104.5,378),(98,380.8),(91,381.2),(84,378.5),(78,372),(75,362),(75.2,352),(77.5,341)]); UP_IN2=bz([(49.5,331),(49.3,341),(46.5,351),(40.5,359.5),(32,364.5),(24,364.8),(16.5,362),(9.5,358)])
LO_OUT=np.concatenate([bz([(117,331.5),(115,317),(110,303.5),(102,292),(92.5,284)]),[(90.6,286.5),(89.3,281.8)],bz([(87,280.3),(76,275),(63,272),(50,273),(38,278),(29,285)])])
LO_IN1=bz([(29,285),(38,285.5),(45,290),(51,298),(54,308),(54,318),(51.5,330)]); LO_IN2=bz([(80.5,342),(82.5,331),(87.5,323),(95,318.3),(103,318.6),(111,324),(117,331.5)])
def blade(outer,in1,in2,name):
    from scipy.spatial import cKDTree as KD
    out=np.concatenate([outer,in1[1:],in2[:-1]]); o=dens(outer,.5,False); ko=KD(o); ki=KD(dens(np.concatenate([in1,in2]),.5,False)); pos=lambda p: np.stack([p[...,0],AXY(p[...,0]),p[...,1]],-1)
    BW=11.
    def th(p): d=ko.query(p)[0]; e=ki.query(p)[0]; return np.minimum(np.interp(d,[0,BW,BW+1.2,40],[.25,3.0,4.4,5.4]),np.interp(e,[0,1.6],[1.2,9]))
    # extra vertices along the bevel line so the edge of the ground steel stays crisp
    import kit; T0=kit.tess
    def tess(out,holes,h,step):
        import bpy, mathutils.geometry as mg; from mathutils import Vector as V_; from skimage.measure import points_in_poly as pip
        ob=dens(out,step); gx=np.stack(np.meshgrid(np.arange(0,125,.8),np.arange(265,410,.8),indexing='ij'),-1).reshape(-1,2); gx=gx[pip(gx,ob)]; from skimage.measure import find_contours
        X,Z=np.arange(0,125,.5),np.arange(265,410,.5); G=ko.query(np.stack(np.meshgrid(X,Z,indexing='ij'),-1).reshape(-1,2))[0].reshape(len(X),len(Z)); rings=[]
        for lv in(BW,BW+1.2):
            for c in find_contours(G,lv):
                q=np.stack([c[:,0]*.5,265+c[:,1]*.5],-1); q=q[pip(q,ob)&(KD(ob).query(q)[0]>.9)]
                if len(q)>8: rings.append(q[::6])
        R=np.concatenate(rings); g=np.stack(np.meshgrid(np.arange(0,125,h),np.arange(265,410,h),indexing='ij'),-1).reshape(-1,2); g=g[pip(g,ob)&(KD(np.concatenate([ob,R])).query(g)[0]>h*.55)]
        inn=dens(out,step); P=np.concatenate([ob,R,g]); E=[(i,(i+1)%len(ob)) for i in range(len(ob))]; r=mg.delaunay_2d_cdt([V_(p) for p in P.tolist()],E,[],0,1e-4); p=A([q[:] for q in r[0]]); t=A(r[2]); t=t[pip(p[t].mean(1),ob)]; ar=cross2(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); t=t[np.abs(ar)>1e-4]; ar=ar[np.abs(ar)>1e-4]; t[ar<0]=t[ar<0][:,::-1]; u=np.unique(t); mp=-np.ones(len(p),int); mp[u]=np.arange(len(u)); p=p[u]; t=mp[t]
        e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); w,iv,cn=np.unique(np.sort(e,1),axis=0,return_inverse=True,return_counts=True); return p,t,e[cn[iv.ravel()]==1],ko.query(p)[0]
    kit.tess=tess; m=kit.shell(out,pos,'axe',h=7,step=2.4,th=th,name=name); kit.tess=T0
    # bevel shading: tilt normals on the ground strip away from the outer edge
    p=m['att'][:,:2]; e=.5; gr=np.stack([(ko.query(p+[e,0])[0]-ko.query(p-[e,0])[0])/(2*e),(ko.query(p+[0,e])[0]-ko.query(p-[0,e])[0])/(2*e)],-1); s=m['att'][:,3]; d=m['att'][:,2]; k=np.where(s<2,np.interp(d,[0,BW-.3,BW+1.6,BW+5],[.16,.16,.06,.0]),0)[:,None]; g3=np.stack([gr[:,0],gr[:,0]*0,gr[:,1]],-1); m['n']=nrm(m['n']-g3*k); return m
def axe():
    at=lambda x: O_+A([1,.68,.366])*x; seg=[]
    def lat(prof,kind,k=20,hard=(),name='shaft'): seg.append(lathe([(x*L_,r) for x,r in prof],O_,DS,k,kind,(0,0,1),name,hard))
    lat([(-147.6,.01),(-147.6,7.6),(-146.9,8.5),(-143,8.3),(-138.6,7.2),(-136.6,7.0),(-136.2,7.7),(-134.6,7.7),(-134.2,6.6),(-134.1,5.4)],'gold',24,(1,5,8),'pommel')
    lat([(-134.6,5.9),(-134,6.15),(-110,6.05),(-85,6.0),(-60.5,6.1),(-60,7.0),(-57,7.0),(-56.4,5.2)],'wrap',20,(5,),'grip')
    lat([(-57,5.0),(-20,4.9),(29.5,4.9),(30,6.6),(31,7.2),(33.5,7.2),(34.4,6.6),(34.8,5.8),(44,5.9),(44.4,7.6),(45.2,8.2),(48.2,8.2),(49,7.4),(49.6,7.5),(77.6,7.5),(78.4,8.2),(81.6,8.2),(82.4,7.2),(83,6.0),(92.5,.05)],'axe',22,(2,6,7,8,12,14,17,18),'shaft')
    return seg+[blade(UP_OUT,UP_IN1,UP_IN2,'bladeU'),blade(LO_OUT,LO_IN1,LO_IN2,'bladeL')]
# ---------------------------------------------------------------- crown: eight horns, round openings, raised rims, diamond studs
def cring(th,z):
    """band radius: half axes 21.9 x 23.6, flaring upward"""
    k=1+.0034*(z-331)+.00016*np.clip(z-340,0,99)**2; a=21.3*k; b=23.7*k; r=1/np.sqrt((np.sin(th)/a)**2+(np.cos(th)/b)**2); return r
KC=22.5
def cpos(off): 
    def f(p): th=p[...,0]/KC; z=p[...,1]; r=cring(th,z)+off; return np.stack([r*np.sin(th),.7-r*np.cos(th),z],-1)
    return f
def crown():
    H=[362.8,355.2,357.5,354.,356.5,354.,357.5,355.2]; st=2*np.pi*KC/8; out=[]; top=[]
    for i_ in range(-4,4):                                                 # the seam sits at the back
        i=i_%8; c=i_*st; h=H[i]; w=4.5 if i==0 else 3.7; ho=[(c-w,347.2),(c-w*.92,348.6),(c-w*.60,350.2),(c-.32*w,h*.45+350.2*.55),(c-.06,h),(c+.06,h),(c+.32*w,h*.45+350.2*.55),(c+w*.60,350.2),(c+w*.92,348.6),(c+w,347.2)]; top+=ho
        g0=(c+w,347.2); wn=4.5 if (i+1)%8==0 else 3.7; g1=(c+st-wn,347.2); m=(g0[0]+g1[0])/2; hw=(g1[0]-g0[0])/2; R=hw*1.16; zc=347.2-np.sqrt(max(R*R-hw*hw,0)); a0=np.arctan2(347.2-zc,-hw); a=np.linspace(a0,a0+2*np.pi-2*(np.pi/2-(np.pi-a0) if 0 else (np.pi-a0)+0)-0,3)
        an=np.linspace(np.pi-np.arcsin((347.2-zc)/R),2*np.pi+np.arcsin((347.2-zc)/R),15); top+=[(m+R*np.cos(x),zc+R*np.sin(x)) for x in an[1:-1]]
    W0=2*np.pi*KC; x0=-w if 0 else top[0][0]; bot=[(x0+W0*k/48,331.2) for k in range(49)]; o=np.concatenate([A(top),[(x0+W0,347.2)],A(bot)[::-1]]); 
    def thick(p):
        """spikes swell to a ridge down their middle, front and back, so they keep their body from every side"""
        k=np.round(p[:,0]/st); d=np.abs(p[:,0]-k*st); top_=A(H)[k.astype(int)%8]; q=np.clip((top_-p[:,1])/(top_-350.2),0,1.6); hw=np.where(p[:,1]>350.2,np.interp(q,[0,.55,1],[.1,1.3,2.5]),2.6); return np.interp(p[:,1],[349,357,363.],[1.5,1.35,.35])+np.minimum(hw*1.2,2.5)*np.clip(1-d/np.maximum(hw,.1),0,1)*SM(343.5,349.5,p[:,1])
    ln=[np.stack([np.full(40,k*st),np.linspace(333.4,H[k%8]-1.3,40)],-1)[::3 if 0 else 2] for k in range(-5,5)]+[np.stack([np.full(5,(k+f)*st),np.linspace(333.4+(f==.5)*0,345,5)],-1) for k in range(-5,5) for f in(.18,.34,.5,.66,.82)]
    band=shell(o,cpos(0),'gold',h=4,step=1.15,th=thick,flip=False,name='crown',lines=ln); f_=band['f']; s_=band['att'][:,3]; v_=band['v']; ff=f_[(s_[f_]<2).all(1)]; fn=np.cross(v_[ff[:,1]]-v_[ff[:,0]],v_[ff[:,2]]-v_[ff[:,0]]); m=np.zeros_like(v_); [np.add.at(m,ff[:,q],fn) for q in range(3)]; ok=s_<2; m=nrm(m); m*=np.sign((m*band['n']).sum(1,keepdims=True)+1e-9); band['n']=np.where(ok[:,None],nrm(m),band['n'])
    parts=[band]; th=np.linspace(0,2*np.pi,65)[:-1]
    for z,r,q in((331.4,1.15,.55),(334.3,.62,.5)): C=cpos(q)(np.stack([th*KC,np.full(64,z)],-1)); parts.append(sweep(C,r,8,'gold',closed=True,name='crownrim'))
    for i in range(8):                                                     # studs: four sided pyramids with a bevelled foot
        c=i*st; big=1.35 if i==0 else 1.; zc=340.4; e=[(0,2.9*big),(1.9*big,0),(0,-2.9*big),(-1.75*big,0)]; P=cpos(.75)(A([[c+a,zc+b] for a,b in e])); T=cpos(2.1)(A([[c,zc]]))[0]
        for j in range(4): a,b=P[j],P[(j+1)%4]; n=nrm(np.cross(b-a,T-a)); n=n if n@nrm(T-[0,0,zc])>0 else -n; v=A([a,b,T]); parts.append(dict(name='stud',kind='gold',v=v,n=np.tile(n,(3,1)),f=A([[0,1,2]]),uv=A([[0,0],[3,0],[1.5,2.4]],float),att=np.c_[np.zeros((3,2)),[0,0,1],[5,5,5]]))
    return parts
# ---------------------------------------------------------------- medallion
MO=A([0,-30.5,257.8]); MN=nrm(A([0,-1,.32]))
def medallion():
    ex=A([1.,0,0]); ez=nrm(np.cross(ex,-MN)*1.); ez=ez if ez[2]>0 else -ez; pos=lambda p: MO+p[...,:1]*ex+p[...,1:]*ez; out=[]; n=12; Rm=[13.2,11.3,11.6,11.3,11.6,11.3,13.6,11.3,11.6,11.3,11.6,11.3]
    for i in range(n):
        a=np.pi/2-i*2*np.pi/n; out.append((Rm[i]*np.cos(a),Rm[i]*np.sin(a)))
        for f in(.28,.5,.72): b=a-f*2*np.pi/n; r=9.5+.5*abs(f-.5)*2; out.append((r*np.cos(b),r*np.sin(b)))
    P=[shell(out,pos,'gold',h=3,step=1.6,th=1.5,flip=True,name='star')]; P[0]['att'][:,3]+=0
    P.append(lathe([(-.5,9.0),(1.2,9.0),(1.9,8.6),(2.2,7.9),(1.9,7.2),(1.3,6.9),(1.2,6.4),(1.7,6.1),(1.9,5.7),(1.6,5.35),(1.7,5.2),(2.9,4.6),(3.8,3.4),(4.35,1.8),(4.5,.01)],MO,MN,32,'gold',(0,0,1),'medal',(1,9)))
    return P
CP=[A([26.2,-14.2,273.6]),A([-26.2,-14.2,273.6])]
def clasps():
    P=[]
    for c in CP: n=nrm(A([np.sign(c[0])*.62,-1.,.12])); P.append(lathe([(-2.4,5.6),(-.2,6.3),(.6,6.3),(1.3,5.9),(1.5,5.2),(1.1,4.6),(1.2,4.3),(2.3,3.6),(3.1,2.2),(3.4,.01)],c+n*1.,n,24,'gold',(0,0,1),'clasp',(2,6)))
    return P
# ---------------------------------------------------------------- chains
def link(c,d,up,L,Wd,r,k=8,m=20,square=0.):
    """oval link: centre, long direction, plane normal"""
    d=nrm(A(d,float)); up=nrm(A(up,float)-d*(A(up,float)@d)); s=np.cross(up,d); t=np.linspace(0,2*np.pi,m+1)[:-1]; ex=2/(2.6+square*3); C=np.cos(t); S_=np.sin(t); a=np.sign(C)*np.abs(C)**ex*(L/2-r); b=np.sign(S_)*np.abs(S_)**ex*(Wd/2-r); P=A(c,float)+a[:,None]*d+b[:,None]*s
    return sweep(P,r,k,'gold',up=up,closed=True,fix=True,name='link')
def run(P,n,L,Wd,r,nr,twist=0,**q):
    C=spl(P,n); T=nrm(np.gradient(C,axis=0)); return [link(C[i],T[i],(nr if i%2==0 else np.cross(T[i],nr)),L,Wd,r,**q) for i in range(n)]
def chains():
    P=[]
    for s in(1,-1):
        a=CP[0 if s>0 else 1]+A([-s*4.6,-1.6,-2.6]); b=MO+A([s*8.6,.6,5.4]); P+=run([a,(a+b)/2+A([0,-1.,-.9]),b],5,6.6,4.5,.95,nrm(A([s*.35,-1,.1])),k=6,m=14)
    # hook: a crescent through the sash
    hc=A([24.6,-31.6,188.4]); ux=nrm(A([1,.42,0.])); th=np.radians(np.linspace(112,392,22)); R=np.interp(np.linspace(0,1,22),[0,.12,.5,.88,1],[.12,.95,2.1,1.1,.45]); C=hc+np.outer(np.cos(th)*6.9,ux)+np.outer(np.sin(th)*7.4,[0,0,1.])-np.outer(np.sin(np.linspace(0,np.pi,22))*.6,[0,1,0]); C[:3]+=A([[0,1.8,0],[0,1.0,0],[0,.4,0]]); P.append(sweep(C,R,10,'gold',name='hook',up=(0,1,0)))
    nr=nrm(A([.35,-1,.05])); Y=lambda x,z,o=3.2: float(cloth.SKIRT(cloth.SKIRT.onto('front',[(x,z)],(0,85)))[0,1])-o
    L=[(26,181.5),(27.2,171),(28.2,162),(29.4,153),(30.4,144),(31.6,135),(32.8,126.5)]; T=nrm(A([.10,0,-1.])); 
    for i,(x,z) in enumerate(L): P.append(link((x,min(Y(x,z),-26.),z),T,nr if i%2==1 else np.cross(T,nr),13.4 if i%2 else 12.4,9.4 if i%2 else 7.0,1.75,k=8,m=20))
    P.append(link((34.6,min(Y(34.6,114),-26.),114.6),T,nr,18.5,12.6,2.05,k=8,m=28,square=1.6))
    Q=[(29.5,180.),(32.,172),(35.5,164),(40.5,155.5),(47,147.5)]; Q=[(x,min(Y(x,z,2.6),-19),z) for x,z in Q]; P+=run(Q,6,9.6,6.0,1.25,nr,k=6,m=16); return P
def build(): return [outward(p) for p in axe()+crown()+medallion()+clasps()+chains()]
if __name__=='__main__':
    import pickle; M=build(); pickle.dump(M,open(W+'hard.pkl','wb')); C=pickle.load(open(W+'cloth.pkl','rb')); print(tris(M),tris(C)); beside(C+M,W+'hard.png')
    H=np.hstack([clay(M+C,0,0,(0,0,258),70,900)[0],clay(M+C,25,12,(0,0,345),60,900)[0],clay(M+C,0,0,(30,0,150),110,900)[0]]); G=np.hstack([clay(M,-35,8,(62,75,338),150,900)[0],clay(M+C,90,0,(0,-10,260),80,900)[0],clay(M+C,215,10,(0,0,300),200,900)[0]]); Image.fromarray(np.vstack([H,G])).save(W+'hard2.png')
