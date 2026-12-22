"""Fast textured views of the finished low meshes. usage: shots.py out.png sheet | callouts | "az,el,x,y,z,span;..." """
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import look; from PIL import Image
from scipy.ndimage import map_coordinates as mc, binary_erosion as er
A=np.array; D=look.D; W=look.W; NAME=dict(torso='Torso',arm='Arm',leg='Leg',skull='Skull',jaw='Jaw',wing='Wing')
def load(ps=None):
    import rig as r; Mx=r.world(r.TEST[ps]) if ps else None
    V=[];N=[];U=[];T=[];G=[];TX=[];o=0
    for gi,g in enumerate(NAME):
        q=np.load(W+f'low_{g}.npz'); ls=q['ls']; t=A([(a,k,k+1) for a,b in zip(ls[:-1],ls[1:]) for k in range(a+1,b-1)]); TX.append(A(Image.open(D+f'textures/Riftshriek_{NAME[g]}_Color.png')).astype('f'))
        for s in((1,-1) if g in('arm','leg','wing') else (1,)):
            v,n=q['v']*[s,1,1],q['n']*[s,1,1]
            if ps: v,Tm=r.pose(v,r.weights(g,q,s),Mx); n=np.einsum('vij,vj->vi',Tm,n)
            V.append(v[q['lv']]);N.append(n[q['lv']]);U.append(q['uv']);T.append((t if s>0 else t[:,::-1])+o);G.append(np.full(len(t),gi));o+=len(q['lv'])
    return tuple(map(np.concatenate,(V,N,U,T,G)))+(TX,)
def view(M,az,el,c,span,res,ss=3,lit=.55):
    V,N,U,T,G,TX=M; r,u,d=look.cam(az,el); H=res*ss; s=H/span; q=V-A(c,float); S=np.stack([(q@r)*s+H/2,H/2-(q@u)*s,-(q@d)],-1); z,ti,B=look.zras(S,T.astype(np.int64),H,H); m=ti>=0; tt=T[ti[m]]; b=B[m]; w=np.stack([1-b.sum(1),b[:,0],b[:,1]],-1)[...,None]
    n=look.nrm((N[tt]*w).sum(1)); uv=(U[tt]*w).sum(1); g=G[ti[m]]; col=np.zeros((len(uv),3))
    for i,t in enumerate(TX):
        k=g==i; R=t.shape[0]; col[k]=np.stack([mc(t[...,j],[(1-uv[k,1])*R-.5,uv[k,0]*R-.5],order=1,mode='nearest') for j in range(3)],-1)
    key=look.nrm(-r*.4+u*.8+d*.7); l=1-lit+lit*(.45+.85*np.clip(n@key,0,1)); im=np.full((H,H,3),221.); im[m]=np.clip(col*l[:,None],0,255); f=lambda a:A(Image.fromarray(a.astype('uint8')).resize((res,res),Image.LANCZOS)); return f(im),f(m*255.)>127
if __name__=='__main__':
    M=load(sys.argv[3] if len(sys.argv)>3 else None); a=sys.argv[2]; R=[]
    if a=='sheet':
        res=1000; im=Image.open(D+'ref/sheet.jpg').convert('RGB')
        for n,(az,cx,_) in(('front',(0,307,0)),('side',(90,615,0)),('back',(180,847,0)),('tq',(30,1137,0))):
            w=132; c0=dict(front=307,side=575,back=847,tq=1147)[n]; r,_,_=look.cam(az,0); g,m=view(M,az,0,r*(c0-cx)*1.+A([0,0,192.5]),410,res); x0=int((205-w)/410*res); ref=A(im.crop((c0-205,60,c0+205,470)).resize((res,res),Image.LANCZOS)); R.append(np.vstack([ref[:,x0:-x0],g[:,x0:-x0]]))
            if n!='tq': al=A(Image.open(D+f'ref/{n}.png'))[...,3]>127; bx=dict(front=180,side=445,back=720)[n]; g1,m1=view(M,az,0,r*(bx+al.shape[1]/2-cx)+A([0,0,397.5-al.shape[0]/2]),al.shape[0],al.shape[0]); k=(al.shape[0]-al.shape[1])//2; m1=m1[:,k:k+al.shape[1]]; e=er(al,iterations=1); print(n,'IoU %.3f, ink line removed %.3f'%((al&m1).sum()/(al|m1).sum(),(e&m1).sum()/(e|m1).sum()))
    elif a=='callouts':
        im=Image.open(D+'ref/sheet.jpg').convert('RGB')
        for az,k,px,py,wx,wz,cw,cz,h in((0,2.12,168.33,505,0,387.5,0,337,56),(90,1.93,309,678.33,-162.5,301,-112,337,56),(0,2.,1184,616.3,0,271,0,273,46)):
            r,_,_=look.cam(az,0); X=px+(cw-wx)*k; Y=py+(wz-cz)*k; R.append(np.vstack([A(im.crop((int(X-h*k),int(Y-h*k),int(X+h*k),int(Y+h*k))).resize((900,900),Image.LANCZOS)),view(M,az,0,r*cw+A([0,0,cz]),2*h,900)[0]]))
    else: R=[view(M,*[float(x) for x in s.split(',')][:2],[float(x) for x in s.split(',')][2:5],float(s.split(',')[5]),900)[0] for s in a.split(';')]
    Image.fromarray(np.hstack(R)).save(sys.argv[1])
