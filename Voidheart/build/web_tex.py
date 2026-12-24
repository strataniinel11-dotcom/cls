"""Sand for the preview: wind ripples that bend and fork, fine grain, a few half buried pebbles. Tiles without a seam."""
import numpy as np; from PIL import Image; import os; D=os.path.dirname(os.path.abspath(__file__))+'/../preview/tex/'
n=1024; rg=np.random.default_rng(7); fx,fy=np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n); k=np.hypot(fx,fy)
def band(lo,hi,p=0.): a=np.fft.ifft2(np.fft.fft2(rg.standard_normal((n,n)))*np.exp(-(k/hi)**2)*(1-np.exp(-(k/lo)**2))/(1+k)**p).real; return a/a.std()
u,v=np.meshgrid(np.arange(n)/n,np.arange(n)/n); w=band(1,4,.5)*.42+band(3,9,.6)*.16; ph=2*np.pi*(v*17+3*u)+w*2.1; amp=np.clip(.55+.42*band(1,5,.4),0,1.15); s=np.sin(ph); rip=((.5+.5*s)**1.6+.10*np.sin(2*ph+1))*amp
g=band(60,300)*.055+band(18,70)*.05; peb=np.zeros((n,n)); 
for i in range(260):
    x,y,r0=rg.integers(0,n),rg.integers(0,n),rg.uniform(1.6,4.6)**1.15; q=int(r0*2+3); yy,xx=np.mgrid[-q:q+1,-q:q+1]; e=rg.uniform(.6,1); b=np.sqrt(np.clip(1-(xx**2+(yy/e)**2)/r0**2,0,1))*r0*.12; I=np.ix_((y+yy[:,0])%n,(x+xx[0])%n); peb[I]=np.maximum(peb[I],b)
h=rip*.95+g+peb*.9+band(2,8,.3)*.10; dx=(np.roll(h,-1,1)-np.roll(h,1,1))*3.2; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*3.2; N=np.stack([-dx,dy,np.ones_like(h)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); Image.fromarray(((N*.5+.5)*255).round().astype('u1')).save(D+'sand_n.webp',quality=90)
a=.60+.10*(rip-.4)+.05*band(1,7,.3)*.6+.045*band(80,400)-.22*(peb>.05)*rg.uniform(.6,1.1,(1,1)); a+=.07*np.clip(peb,0,1); a=np.clip(a,0,1); Image.fromarray((np.clip(np.stack([a*1.0,a*.985,a*.955],-1),0,1)*255).astype('u1')).save(D+'sand.webp',quality=88)
