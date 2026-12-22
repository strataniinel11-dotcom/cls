"""Pale desert sand, tiling, with wind ripples. Writes web/tex/sand.webp and sand_n.webp"""
import numpy as np
from PIL import Image
N=1024; rng=np.random.default_rng(4); fx=np.fft.fftfreq(N)[:,None]*N; fy=np.fft.rfftfreq(N)[None]*N; k=np.hypot(fx,fy)
def noise(lo,hi,p,s): 
    r=np.random.default_rng(s); a=np.fft.rfft2(r.standard_normal((N,N))); m=np.where((k>=lo)&(k<hi),1/np.maximum(k,1)**p,0); n=np.fft.irfft2(a*m,s=(N,N)); return n/n.std()
x,y=np.meshgrid(np.arange(N)/N,np.arange(N)/N); w=noise(1,7,1.2,1); ph=2*np.pi*(17*y+2*x)+w*1.5; r=(.5+.5*np.sin(ph+.55*np.sin(ph)))**1.3; amp=np.clip(.55+.4*noise(1,5,1,2),.05,1)
g=noise(120,500,.2,3); h=r*amp*1.0+.22*noise(4,40,1.1,5)+.085*g; peb=noise(40,120,.6,7); h+=np.clip(peb-2.5,0,1)*.9
gx=(np.roll(h,-1,1)-np.roll(h,1,1))*2.6; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*2.6; n=np.stack([-gx,gy,np.ones_like(gx)*1.6],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
v=.47+.055*(r*amp-.4)+.020*noise(2,14,1.2,8)+.022*g-.05*np.clip(peb-2.5,0,1); c=np.clip(v,0,1)[...,None]*np.array([1.0,.965,.90])
Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save('web/tex/sand.webp',quality=86); Image.fromarray(((n*.5+.5)*255).astype('u1')).save('web/tex/sand_n.webp',quality=88)
