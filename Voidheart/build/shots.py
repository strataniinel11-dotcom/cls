"""Fast textured views of the finished low meshes. usage: shots.py out.png sheet | callouts | "az,el,x,y,z,span;..." """
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import look; from PIL import Image
from scipy.ndimage import map_coordinates as mc, binary_erosion as er
A=np.array; D=look.D; W=look.W; from groups import *
def load(ps=None):
    import rig as r; Mx=r.world(r.TEST[ps]) if ps else None
    V=[];N=[];U=[];T=[];G=[];TX=[];o=0
    for gi,g in enumerate(NAME):
        q=np.load(W+f'low_{g}.npz'); ls=q['ls']; t=A([(a,k,k+1) for a,b in zip(ls[:-1],ls[1:]) for k in range(a+1,b-1)]); TX.append(A(Image.open(D+f'textures/Voidheart_{NAME[g]}_Color.png')).astype('f'))
        for s in((1,-1) if g in SYM else (1,)):
            v,n=q['v']*[s,1,1],q['n']*[s,1,1]
            if ps: v,Tm=r.pose(v,r.weights(g,q,s),Mx); n=np.einsum('vij,vj->vi',Tm,n)
            V.append(v[q['lv']]);N.append(n[q['lv']]);U.append(q['uv']);T.append((t if s>0 else t[:,::-1])+o);G.append(np.full(len(t),gi));o+=len(q['lv'])
    return tuple(map(np.concatenate,(V,N,U,T,G)))+(TX,)
def view(M,az,el,c,span,res,ss=3,lit=.55):
    V,N,U,T,G,TX=M; r,u,d=look.cam(az,el); H=res*ss; s=H/span; q=V-A(c,float); S=np.stack([(q@r)*s+H/2,H/2-(q@u)*s,-(q@d)],-1); a_,b_,c_=(S[T[:,i],:2] for i in range(3)); T_=T; k_=((b_-a_)[:,0]*(c_-a_)[:,1]-(b_-a_)[:,1]*(c_-a_)[:,0])<0; T=T[k_]; G=G[k_]; z,ti,B=look.zras(S,T.astype(np.int64),H,H); m=ti>=0; tt=T[ti[m]]; b=B[m]; w=np.stack([1-b.sum(1),b[:,0],b[:,1]],-1)[...,None]
    n=look.nrm((N[tt]*w).sum(1)); uv=(U[tt]*w).sum(1); g=G[ti[m]]; col=np.zeros((len(uv),3))
    for i,t in enumerate(TX):
        k=g==i; R=t.shape[0]; col[k]=np.stack([mc(t[...,j],[(1-uv[k,1])*R-.5,uv[k,0]*R-.5],order=1,mode='nearest') for j in range(3)],-1)
    key=look.nrm(-r*.4+u*.8+d*.7); l=1-lit+lit*(.45+.85*np.clip(n@key,0,1)); im=np.full((H,H,3),221.); im[m]=np.clip(col*l[:,None],0,255); f=lambda a:A(Image.fromarray(a.astype('uint8')).resize((res,res),Image.LANCZOS)); return f(im),f(m*255.)>127
AXS=dict(front=(0,278.5,0),side=(90,580,0),back=(180,826,0),tq=(30,1160,0))
if __name__=='__main__':
    M=load(sys.argv[3] if len(sys.argv)>3 else None); a=sys.argv[2]; R=[]; im=Image.open(D+'ref/sheet.png').convert('RGB')
    if a=='sheet':
        for n,(az,cx,_) in AXS.items():
            al=A(Image.open(D+f'ref/{n}.png'))[...,3]>127; h,w=al.shape; x0=dict(front=110,side=440,back=655,tq=1000)[n]; r,_,_=look.cam(az,0); g,m=view(M,az,0,r*(x0+w/2-cx)+A([0,0,493-85-h/2]),h,1240); k=int((1240-1240*w/h)/2); g=g[:,k:1240-k]; ref=A(im.crop((x0,85,x0+w,85+h)).resize((g.shape[1],1240),Image.LANCZOS)); R.append(np.vstack([ref,g])); m1=A(Image.fromarray(m).resize((h,h))); k=(h-w)//2; m1=m1[:,k:k+w]; print(n,'IoU %.3f'%((al&m1).sum()/(al|m1).sum()))
    elif a=='callouts':
        for az,kx,kz,px,py,wx,wz,cw,cz,h in((0,1.69,1.71,158.875,533,0,392,0,335,58),(90,1.75,1.71,335.75,530.5,-127.5,392.5,-80,335,58),(0,1.76,1.76,1185,617.7,0,258.75,0,255,56),(180,1.24,1.24,672,0,0,0,0,322,80)):
            r,_,_=look.cam(az,0); X=px+(cw-wx)*kx*(1 if az!=180 else -1); Y=py+(wz-cz)*kz if az!=180 else 628; R.append(np.vstack([A(im.crop((int(X-h*kx),int(Y-h*kz),int(X+h*kx),int(Y+h*kz))).resize((900,900),Image.LANCZOS)),view(M,az,0,r*cw*1.+A([0,0,cz]),2*h,900)[0]]))
    else: R=[view(M,*[float(x) for x in s.split(',')][:2],[float(x) for x in s.split(',')][2:5],float(s.split(',')[5]),900)[0] for s in a.split(';')]
    Image.fromarray(np.hstack(R)).save(sys.argv[1])
