"""Fast software viewer: orthographic clay renders beside the sheet, plus silhouette scores. Used while sculpting."""
import numpy as np, numba as nb, os, sys
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+'/../'; W=D+'.work/'; A=np.array
@nb.njit(fastmath=True)
def zras(S,T,H,Wd):
    zb=np.full((H,Wd),1e9); ti=np.full((H,Wd),-1,np.int64); B=np.zeros((H,Wd,2))
    for t in range(len(T)):
        a=S[T[t,0]]; b=S[T[t,1]]; c=S[T[t,2]]; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-12: continue
        x0=max(int(np.floor(min(a[0],b[0],c[0])-.5)),0); x1=min(int(np.ceil(max(a[0],b[0],c[0])+.5)),Wd-1); y0=max(int(np.floor(min(a[1],b[1],c[1])-.5)),0); y1=min(int(np.ceil(max(a[1],b[1],c[1])+.5)),H-1)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                X=x+.5-a[0]; Y=y+.5-a[1]; u=(X*(c[1]-a[1])-(c[0]-a[0])*Y)/d; v=((b[0]-a[0])*Y-X*(b[1]-a[1]))/d
                if u<-1e-6 or v<-1e-6 or u+v>1+1e-6: continue
                z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2])
                if z<zb[y,x]: zb[y,x]=z; ti[y,x]=t; B[y,x,0]=u; B[y,x,1]=v
    return zb,ti,B
def cam(az,el):
    a,e=np.radians(az),np.radians(el); d=A([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); r=A([np.cos(a),np.sin(a),0]); u=np.cross(d,r)*1.; u=np.cross(d,r) if np.cross(d,r)[2]>0 else -np.cross(d,r); return r,u,d
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def vn(v,t):
    f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); n=np.zeros_like(v)
    for i in range(3): np.add.at(n,t[:,i],f)
    return nrm(n)
def view(M,az,el,c,span,res,ss=2):
    """M: list of (v,t,n,rgb). returns image and mask"""
    r,u,d=cam(az,el); H=int(res*ss); s=H/span; V=[];T=[];N=[];C=[];o=0
    for v,t,n,col in M: V.append(v);T.append(t+o);N.append(n);C.append(np.broadcast_to(A(col,float),(len(v),3)));o+=len(v)
    V,T,N,C=map(np.concatenate,(V,T,N,C)); q=V-A(c,float); S=np.stack([(q@r)*s+H/2,H/2-(q@u)*s,-(q@d)],-1); z,ti,B=zras(S,T.astype(np.int64),H,H); m=ti>=0; tt=T[ti[m]]; b=B[m]; w=np.stack([1-b.sum(1),b[:,0],b[:,1]],-1)[...,None]
    n=nrm((N[tt]*w).sum(1)); cc=(C[tt]*w).sum(1); fl=(n@d)<0; n[fl]*=-1; key=nrm(-r*.45+u*.75+d*.75); l=np.clip(n@key,0,1)*.72+.30+.16*np.clip(n@nrm(r*.9+u*.1+d*.2),0,1); im=np.full((H,H,3),221.); im[m]=np.clip(cc*l[:,None],0,255)
    zz=np.where(m,z,1e4); e=np.zeros((H,H),bool)
    for ax in(0,1): g=np.abs(np.diff(zz,axis=ax))>3.2; e[tuple(slice(0,-1) if a==ax else slice(None) for a in(0,1))]|=g
    im[e]=im[e]*.25; I=lambda a:A(Image.fromarray(a.astype('uint8')).resize((res,res),Image.BOX)); return I(im),I(m*255.)>127
def load(names):
    M=[]
    for n in names:
        q=np.load(W+n+'_hi.npz'); v,t=q['v'],q['t']; col=(214,203,180) if n.startswith(('skull','jaw','teeth')) else (228,214,190) if 'claw' in n else (150,136,150); M.append((v,t,vn(v,t),col))
        if n.startswith(('wing','claws','teeth')) and v[:,0].mean()>1: v2=v*[-1,1,1]; t2=t[:,::-1]; M.append((v2,t2,vn(v2,t2),col))
    return M
AX=dict(front=(0,127,307-180),side=(90,170,615-445),back=(180,127,847-720),tq=(33,133,1143-1010))
def sheet(M,out,views=('front','side','back','tq'),res=820):
    R=[]
    for n in views:
        im=Image.open(D+f'ref/{n}.png').convert('RGBA'); w,h=im.size; az,_,cx=AX[n]; z=397.5-h/2; dx=(w/2-cx); r,u,d=cam(az,0); span=h; c=r*dx+A([0,0,z]); g,m=view(M,az,0,c,span,res); x0=int((res-res*w/h)/2); x1=res-x0; g=g[:,x0:x1]; m=m[:,x0:x1]
        a=im.resize((x1-x0,res),Image.LANCZOS); ra=A(a)[...,3]>127; ov=A(a.convert('RGB')).copy(); from scipy.ndimage import binary_erosion as er
        e=m^er(m,iterations=2); ov[e]=(255,40,40); print(n,'IoU %.3f'%((ra&m).sum()/(ra|m).sum())); R.append(np.vstack([np.hstack([ov,g])]))
    H=np.hstack(R); Image.fromarray(H.astype('uint8')).save(out)
def callouts(M,out,res=760):
    R=[]; im=Image.open(D+'ref/sheet.jpg').convert('RGB')
    for az,k,px,py,wx,wz in((0,2.12,168.33,505,0,387.5),(90,1.93,309,678.33,-162.5,301)):
        half=60; r,u,d=cam(az,0); cw,cz=(0,337) if az==0 else (-112,337); X=px+(cw-wx)*k; Yy=py+(wz-cz)*k; a=im.crop((int(X-half*k),int(Yy-half*k),int(X+half*k),int(Yy+half*k))).resize((res,res),Image.LANCZOS)
        g,m=view(M,az,0,r*cw+A([0,0,cz]),2*half,res); ov=A(a).copy(); from scipy.ndimage import binary_erosion as er; e=m^er(m,iterations=2); ov[e]=(255,40,40); R+=[ov,g]
    Image.fromarray(np.hstack(R).astype('uint8')).save(out)
if __name__=='__main__':
    names=sys.argv[2].split(','); M=load(names)
    if len(sys.argv)>3 and sys.argv[3]=='callouts': callouts(M,sys.argv[1])
    elif len(sys.argv)>3 and ',' in sys.argv[3]:
        P=[view(M,*[float(x) for x in s.split(',')][:2],[float(x) for x in s.split(',')][2:5],float(s.split(',')[5]),760)[0] for s in sys.argv[3].split(';')]; Image.fromarray(np.hstack(P)).save(sys.argv[1])
    else: sheet(M,sys.argv[1],*( [sys.argv[3].split('+')] if len(sys.argv)>3 else []))
