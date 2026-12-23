"""Fast textured views of the finished game meshes. usage: shots.py out.png sheet | callouts | "az,el,x,y,z,span;..." [pose]"""
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *; from low_names import NAME
from scipy.ndimage import binary_erosion as er
def load(ps=None):
    if ps: import rig as r; Mx=r.world(r.TEST[ps])
    V=[];N=[];U=[];T=[];G_=[];TX=[];o=0
    for gi,g in enumerate(NAME):
        q=np.load(W+f'low_{g}.npz'); t=q['f']; TX.append(A(Image.open(D+f'textures/CryptEmperor_{NAME[g]}_Color.png')).astype('f'))
        for s in((1,-1) if g=='leg' else (1,)):
            v,n=(q['v'],q['n']) if s>0 else (q['v']*[-1,1,1]+[9,0,0],q['n']*[-1,1,1])
            if ps: v,Tm=r.pose(v,r.weights(g,q,s),Mx); n=np.einsum('vij,vj->vi',Tm,n)
            lv=t.ravel(); L=np.arange(len(lv)).reshape(-1,3); V.append(v[lv]);N.append(n[lv]);U.append(q['uv']);T.append((L if s>0 else L[:,::-1])+o);G_.append(np.full(len(t),gi));o+=len(lv)
    return tuple(map(np.concatenate,(V,N,U,T,G_)))+(TX,)
def view(M,az,el,c,span,res,ss=3,lit=.5):
    V,N,U,T,G_,TX=M; r,u,d=cam(az,el); H=res*ss; s=H/span; q=V-A(c,float); S=np.stack([(q@r)*s+H/2,H/2-(q@u)*s,-(q@d)],-1); fn=np.cross(S[T[:,1]]-S[T[:,0]],S[T[:,2]]-S[T[:,0]])[:,2]; T=T[fn<0]; G_=G_[fn<0]; z,ti,B=zras(S,T.astype(np.int64),H,H); m=ti>=0; tt=T[ti[m]]; b=B[m]; w=np.stack([1-b.sum(1),b[:,0],b[:,1]],-1)[...,None]
    n=nrm((N[tt]*w).sum(1)); uv=(U[tt]*w).sum(1); g=G_[ti[m]]; col=np.zeros((len(uv),3))
    for i,t in enumerate(TX): k=g==i; R=t.shape[0]; col[k]=np.stack([mc(t[...,j],[(1-uv[k,1])*R-.5,uv[k,0]*R-.5],order=1,mode='nearest') for j in range(3)],-1)
    key=nrm(-r*.4+u*.8+d*.7); l=1-lit+lit*(.45+.85*np.clip(n@key,0,1)); im=np.full((H,H,3),221.); im[m]=np.clip(col*l[:,None]*1.08,0,255); f=lambda a:A(Image.fromarray(a.astype('uint8')).resize((res,res),Image.LANCZOS)); return f(im),f(m*255.)>127
if __name__=='__main__':
    M=load(sys.argv[3] if len(sys.argv)>3 else None); a=sys.argv[2]; R=[]; im=Image.open(D+'ref/sheet.jpg').convert('RGB')
    if a=='sheet':
        for n,cx in(('front',0),('side',20),('back',0),('tq',8)):
            r,_,_=cam(AZ[n]); res=1000; span=432; X=VX[n]+cx; ref=A(im.crop((int(X-216),88,int(X+216),520)).resize((res,res),Image.LANCZOS)); g=view(M,AZ[n],0,r*cx+A([0,0,502.5-304]),span,res)[0]; k=130 if n!='tq' else 120; R.append(np.vstack([ref[:,k:-k],g[:,k:-k]]))
    elif a=='callouts':
        for az,sx,px,wx,Yf,cx,cz,h in((0,2.49,151.7,0,lambda z:719-(z-290)*2.533,0,320,46),(90,2.55,409.7,0,lambda z:715.7-(z-290)*2.5,4,320,46),(0,1.9,1192,0,lambda z:594.9+(257.8-z)*1.85,0,242,48)):
            r,_,_=cam(az); X=px+cx*sx; Y=Yf(cz); R.append(np.vstack([A(im.crop((int(X-h*sx),int(Y-h*sx),int(X+h*sx),int(Y+h*sx))).resize((900,900),Image.LANCZOS)),view(M,az,0,r*cx+A([0,0,cz]),2*h,900)[0]]))
    else:
        R=[view(M,*[float(x) for x in s.split(',')][:2],[float(x) for x in s.split(',')][2:5],float(s.split(',')[5]),800)[0] for s in a.split(';')]; k=3 if len(R)!=4 else 2; R+= [np.full((800,800,3),221,'uint8')]*(-len(R)%k); R=[np.vstack([R[i] for i in range(j,len(R),k)]) for j in range(k)]
    Image.fromarray(np.hstack(R)).save(sys.argv[1])
