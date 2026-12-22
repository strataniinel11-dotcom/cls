"""Fast software renderer for checking work against the sheet (numba z-buffer, painted texture or clay, ink outline)."""
import numpy as np, numba as nb
from PIL import Image
@nb.njit(cache=True)
def zraster(uv,z,H,W):
    ti=np.full((H,W),-1,np.int32); zb=np.full((H,W),1e9,np.float32); b1=np.zeros((H,W),np.float32); b2=np.zeros((H,W),np.float32)
    for t in range(uv.shape[0]):
        ax,ay,bx,by,cx,cy=uv[t,0,0],uv[t,0,1],uv[t,1,0],uv[t,1,1],uv[t,2,0],uv[t,2,1]; d=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
        if abs(d)<1e-9: continue
        x0=max(int(np.floor(min(ax,bx,cx)-.5)),0); x1=min(int(np.ceil(max(ax,bx,cx)+.5)),W-1); y0=max(int(np.floor(min(ay,by,cy)-.5)),0); y1=min(int(np.ceil(max(ay,by,cy)+.5)),H-1)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                X=x+.5;Y=y+.5; w1=((X-ax)*(cy-ay)-(cx-ax)*(Y-ay))/d; w2=((bx-ax)*(Y-ay)-(X-ax)*(by-ay))/d; w0=1-w1-w2
                if w0<-1e-4 or w1<-1e-4 or w2<-1e-4: continue
                q=w0*z[t,0]+w1*z[t,1]+w2*z[t,2]
                if q<zb[y,x]: zb[y,x]=q; ti[y,x]=t; b1[y,x]=w1; b2[y,x]=w2
    return ti,zb,b1,b2
@nb.njit(cache=True)
def uvraster(uv,H,W):
    """texel -> triangle, with a slightly fat edge so islands have no gaps"""
    ti=np.full((H,W),-1,np.int32); b1=np.zeros((H,W),np.float32); b2=np.zeros((H,W),np.float32); best=np.full((H,W),-1e9,np.float32)
    for t in range(uv.shape[0]):
        ax,ay,bx,by,cx,cy=uv[t,0,0],uv[t,0,1],uv[t,1,0],uv[t,1,1],uv[t,2,0],uv[t,2,1]; d=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
        if abs(d)<1e-10: continue
        x0=max(int(np.floor(min(ax,bx,cx)-1.)),0); x1=min(int(np.ceil(max(ax,bx,cx)+1.)),W-1); y0=max(int(np.floor(min(ay,by,cy)-1.)),0); y1=min(int(np.ceil(max(ay,by,cy)+1.)),H-1); e=.8/max(.6,np.sqrt(abs(d)))
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                X=x+.5;Y=y+.5; w1=((X-ax)*(cy-ay)-(cx-ax)*(Y-ay))/d; w2=((bx-ax)*(Y-ay)-(X-ax)*(by-ay))/d; w0=1-w1-w2; m=min(w0,w1,w2)
                if m<-e: continue
                if m>=0: m=1.
                if m>best[y,x]: best[y,x]=m; ti[y,x]=t; b1[y,x]=w1; b2[y,x]=w2
    return ti,b1,b2
def cam(az,el):
    a,e=np.radians([az,el]); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); r=np.array([np.cos(a),np.sin(a),0]); return r,np.cross(d,r)*1.,d
def draw(meshes,az,el,c,span,size,bg=222,ink=True,ss=2,clay=False,lit=1.):
    """meshes: list of dict(v,t(tri idx per loop),lv,uv,n,img)"""
    Wd,H=size[0]*ss,size[1]*ss; r,u,d=cam(az,el); k=Wd/span; c=np.array(c,float); U=[];Z=[];off=[0]
    for m in meshes:
        P=m['v'][m['lv'][m['t']]]-c; U.append(np.stack([P@r*k+Wd/2,H/2-P@u*k],-1)); Z.append(-(P@d)); off.append(off[-1]+len(P))
    ti,zb,b1,b2=zraster(np.concatenate(U).astype('f'),np.concatenate(Z).astype('f'),H,Wd); im=np.full((H,Wd,3),float(bg)); L1=np.array([-.45,-.62,.64]); L1/=np.linalg.norm(L1); NN=np.zeros((H,Wd,3),'f'); ID=np.full((H,Wd),-1)
    for i,m in enumerate(meshes):
        k_=(ti>=off[i])&(ti<off[i+1]); 
        if not k_.any(): continue
        T=m['t'][ti[k_]-off[i]]; w=np.stack([1-b1[k_]-b2[k_],b1[k_],b2[k_]],-1); n=(m['n'][m['lv'][T]]*w[...,None]).sum(1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6); NN[k_]=n; ID[k_]=i
        if m.get('img') is not None and not clay:
            uv=(m['uv'][T]*w[...,None]).sum(1); I=m['img']; h_,w_=I.shape[:2]; from scipy.ndimage import map_coordinates as mc
            y=(1-uv[:,1])*h_-.5; x=uv[:,0]*w_-.5; col=np.stack([mc(I[...,j],[y,x],order=1,mode='nearest') for j in range(3)],-1); sh=.86+.24*np.clip(n@L1,-1,1)*lit
        else: col=np.array(m.get('clay',(175,172,168)),float)[None]*np.ones((k_.sum(),1)); sh=.42+.62*np.clip(n@L1,0,1)+.12*np.clip(n@-L1,0,1)
        im[k_]=col*sh[:,None]
    if ink:
        from scipy.ndimage import maximum_filter as mx, minimum_filter as mn, binary_dilation as bd
        z=np.where(ti>=0,zb,1e4); j=2.2; e=(z-mn(z,3)>j*max(1,span/250)); im[bd(e,iterations=max(1,ss//2))]=[18,16,20]
    return Image.fromarray(np.clip(im,0,255).astype('uint8')).resize(size,Image.LANCZOS)
