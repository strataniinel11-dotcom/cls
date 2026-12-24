"""Cut the model sheet into clean per-view mattes. 1 unit = 1 sheet pixel while modelling; x=0 body axis, z=0 floor line, side view y=0 at sheet x 580 (front of the creature is -y)."""
import numpy as np, os
from PIL import Image
from scipy import ndimage as ni
R=os.path.dirname(os.path.abspath(__file__))+'/../ref/'; im=np.array(Image.open(R+'sheet.png').convert('RGB')).astype(float); FLOOR=493
V=dict(front=(110,85,447,505),side=(440,85,655,505),back=(655,85,998,505),tq=(1000,85,1320,505))
for n,(a,b,c,d) in V.items():
    p=im[b:d,a:c]; bg=np.array([221.,222,221]); m=np.abs(p-bg).max(2)>26
    for y in range(d-b):
        if FLOOR-3<=y+b<=FLOOR+3: sat=p[y].max(1)-p[y].min(1); m[y]&=p[y].mean(1)<105
    m=ni.binary_closing(m,iterations=1); l,k=ni.label(m); sz=ni.sum(m,l,range(1,k+1)); keep=l==1+np.argmax(sz); keep=ni.binary_fill_holes(keep) if n in('side','back') else keep
    inv,k2=ni.label(~keep)
    for i in range(1,k2+1):
        q=inv==i; ys,xs=np.where(q); edge=ys.min()==0 or xs.min()==0 or ys.max()==d-b-1 or xs.max()==c-a-1
        if not edge and not(p[q].min(1).mean()>232 and n in('front','tq') and ys.mean()>120 and q.sum()>25): 
            if p[q].mean()<205 or ys.mean()<120: keep[q]=True
    Image.fromarray(np.dstack([p.astype('uint8'),(keep*255).astype('uint8')])).save(R+n+'.png'); ys,xs=np.where(keep); print(n,'x',xs.min()+a,xs.max()+a,'y',ys.min()+b,ys.max()+b)
