"""Ground and noise textures for the effects: streak noise, fractured ground, dirt."""
import os,numpy as np; from scipy.ndimage import gaussian_filter as gf,label; from scipy.spatial import cKDTree; from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+'/../preview/tex/'; r=np.random.default_rng(3); n1=lambda a:(a-a.min())/(a.max()-a.min()); eq=lambda a:np.argsort(np.argsort(a.ravel())).reshape(a.shape)/a.size
def fr(n,s,seed=0,ax=1,oct=5):
    q=np.random.default_rng(seed); o=0
    for k in range(oct): m=gf(q.standard_normal((n,n)),(s/2**k,s*ax/2**k),mode='wrap'); o=o+m/m.std()*.55**k
    return o
def save(a,f,q=90): Image.fromarray((np.clip(a,0,1)*255).round().astype('u1')).save(D+f,quality=q,method=4,exact=True); print(f,os.path.getsize(D+f)//1024)
N=512; save(np.stack([eq(fr(N,3.2,1,14)),eq(fr(N,26,2)),eq(fr(N,7,3))],-1),'noise.webp',92)
# fractured ground: radial shards, thin toward the edge. R depth, G lit rim, B broken plate shade, A mask
def crack(seed,name):
    N=1024; q=np.random.default_rng(seed); yx=np.mgrid[:N,:N]/(N/2)-1; wx=yx+np.stack([fr(N,38,seed+1),fr(N,38,seed+2)])*.012+np.stack([fr(N,7,seed+3),fr(N,7,seed+4)])*.0028; P=[]
    for R,c in((.10,6),(.24,10),(.42,13),(.64,15),(.9,17),(1.25,18)): a=(np.arange(c)+q.uniform(0,1)+q.uniform(-.34,.34,c))/c*2*np.pi; R=R*q.uniform(.84,1.16,c); P+=list(zip(R*np.sin(a),R*np.cos(a)))
    P=np.array(P); d,i=cKDTree(P).query(np.moveaxis(wx,0,-1).reshape(-1,2),k=2); p0,p1=P[i[:,0]],P[i[:,1]]; X=np.moveaxis(wx,0,-1).reshape(-1,2); e=(((p0+p1)/2-X)*(p1-p0)).sum(1)/np.linalg.norm(p1-p0,axis=1); e=e.reshape(N,N); pid=i[:,0].reshape(N,N)
    R=np.hypot(*yx); mid=((p0+p1)/2); ang=abs(((p1-p0)*mid).sum(1)/np.linalg.norm(p1-p0,axis=1)/(np.linalg.norm(mid,axis=1)+1e-6)).reshape(N,N); pair=(np.minimum(i[:,0],i[:,1])*131+np.maximum(i[:,0],i[:,1])).reshape(N,N); ln=np.random.default_rng(9).uniform(.45,1.0,40000)[pair%40000]
    reach=ln*(1-.55*ang**1.5); w=.021*np.clip(1-R/reach,0,1)**.75*(.75+.35*n1(fr(N,16,seed+7))*1.4); dep=np.clip((w-e)/.006,0,1)*(w>.0012); lb,_=label(dep>.25,np.ones((3,3))); keep=np.unique(lb[N//2-60:N//2+60,N//2-60:N//2+60]); dep*=np.isin(lb,keep[keep>0]); tilt=np.random.default_rng(seed+5).uniform(-1,1,(len(P),2)); c=P[pid]; sl=((wx[0]-c[...,0])*tilt[pid][...,0]+(wx[1]-c[...,1])*tilt[pid][...,1])*5
    h=-gf(dep,1.1)*1.0+.18*gf(np.exp(-(e/.03))*(1-dep),1.5)*np.clip(1-R/.7,0,1)+sl*.10*np.clip(1-R/.6,0,1); gy,gx=np.gradient(h); lit=np.clip(.5+(gx*.8+gy*1.0)*3.2,0,1); core=np.clip(1-R/.55,0,1)**1.3; dust=core*(.35+.65*eq(fr(N,20,seed+9)))
    m=np.clip(np.maximum.reduce([gf(dep,.7),abs(lit-.5)*2*np.clip(1.1-R,0,1),dust*.55]),0,1)*np.clip((1-R)*8,0,1); save(np.stack([gf(dep,.6),lit,np.clip(dust,0,1),m],-1),name,88)
crack(21,'crack.webp')
# dirt: colour and normal, tileable
N=1024; big=eq(fr(N,70,31)); mid=eq(fr(N,16,32)); fine=eq(fr(N,2.4,33)); peb=eq(gf(r.standard_normal((N,N)),3.4,mode='wrap')); st=np.clip((peb-.935)/.03,0,1); h=.55*big+.40*mid+.16*fine+.38*st; a=np.array([.205,.180,.128])[None,None]; b=np.array([.345,.312,.225])[None,None]; t=np.clip(.45*big+.35*mid+.2*fine,0,1)[...,None]; col=a+(b-a)*t; col=col*(1-.5*st[...,None])+np.array([.40,.375,.31])*st[...,None]*.5*(.7+.6*fine[...,None]); col*=(.86+.28*fine[...,None])
save(col**(1/1.0),'dirt.webp',86); gx=(np.roll(h,-1,1)-np.roll(h,1,1))*7; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*7; nn=np.stack([-gx,gy,np.ones_like(h)],-1); nn/=np.linalg.norm(nn,axis=-1,keepdims=True); save(nn*.5+.5,'dirt_n.webp',88)
