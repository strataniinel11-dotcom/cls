"""Cut the model sheet into clean per-view mattes and measure them.
World window: 1 unit = 1 reference pixel while modelling; x=0 body axis, z=0 ground line."""
import numpy as np, json, sys
from PIL import Image
from scipy import ndimage as ni
R=__file__.rsplit('/',2)[0]+'/ref/'
im=np.array(Image.open(R+'sheet.jpg').convert('RGB')).astype(float)
views=dict(front=(115,70,435,475),side=(396,70,670,475),back=(680,70,1000,475),tq=(1010,70,1315,475),
           mask=(75,495,275,730),maskside=(345,495,490,730))
for n,(a,b,c,d) in views.items():
    p=im[b:d,a:c]; bg=np.median(np.concatenate([p[:8].reshape(-1,3)]),0)
    dist=np.abs(p-bg).max(2); m=dist>26
    if n in('front','side','back','tq'):           # erase floor line (thin, grey)
        for y in range(d-b):
            if 455-b<=y<=462-b:
                sat=p[y].max(1)-p[y].min(1); m[y]&=(sat>18)|(p[y].mean(1)<70)
    m=ni.binary_closing(m,iterations=1)
    l,k=ni.label(m); sz=ni.sum(m,l,range(1,k+1)); keep=np.zeros_like(m)
    big=np.argmax(sz)+1
    for i in range(1,k+1):
        ys,xs=np.where(l==i)
        if i==big or (sz[i-1]>60 and n in('side','tq') and xs.min()>20 and xs.max()<(c-a)-3): keep|=l==i
    if n=='front': keep[:, :12]=False
    # only the background and the see-through chest hole are real gaps; the ink line encloses the rest
    inv,k2=ni.label(~keep); real={inv[2,2],inv[2,-3]}
    seed=dict(front=(274,316),back=(838,316),tq=(1160,316)).get(n)
    if seed: real.add(inv[seed[1]-b,seed[0]-a])
    for i in range(1,k2+1):
        ys,xs=np.where(inv==i); edge=ys.min()==0 or xs.min()==0 or ys.max()==d-b-1 or xs.max()==c-a-1
        if i not in real and not edge: keep[inv==i]=True
    Image.fromarray(np.dstack([p.astype('uint8'),(keep*255).astype('uint8')])).save(R+n+'.png')
    ys,xs=np.where(keep); print(n,'bbox',xs.min()+a,xs.max()+a,ys.min()+b,ys.max()+b)
    if n=='front':
        for z in range(340,-6,-10):
            r=np.where(keep[459-z-70])[0]
            if len(r):
                s=np.split(r,np.where(np.diff(r)>1)[0]+1); print(z,[(round(q[0]+115-274.5),round(q[-1]+115-274.5)) for q in s])
    if n=='side':
        for z in range(380,-6,-10):
            r=np.where(keep[459-z-70])[0]
            if len(r):
                s=np.split(r,np.where(np.diff(r)>1)[0]+1); print(z,[(round(q[0]+396-575),round(q[-1]+396-575)) for q in s])
