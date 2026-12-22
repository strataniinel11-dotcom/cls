"""Cut the model sheet into clean per-view mattes.
World window: 1 unit = 1 sheet pixel while modelling; x=0 body axis, z=0 floor line, side view y=0 at sheet x 615 (front of the creature is -y)."""
import numpy as np, os
from PIL import Image
from scipy import ndimage as ni
R=os.path.dirname(os.path.abspath(__file__))+'/../ref/'
im=np.array(Image.open(R+'sheet.jpg').convert('RGB')).astype(float); FLOOR=457.5
V=dict(front=(180,60,435,470),side=(445,60,705,470),back=(720,60,975,470),tq=(1010,60,1285,475),skull=(100,497,240,725),skullside=(300,512,526,705),chest=(1075,520,1293,703),spine=(810,520,1050,703),hand=(575,520,772,715))
HOLE=dict(front=(307,186),back=(847,187),tq=(1143,184))
if __name__=='__main__':
    for n,(a,b,c,d) in V.items():
        p=im[b:d,a:c]; bg=np.median(p[:6].reshape(-1,3),0) if n in('front','side','back','tq','skull','skullside') else np.array([221.,221,221]); m=np.abs(p-bg).max(2)>24
        if n in('front','side','back','tq'):
            for y in range(d-b):                                   # floor line: thin, neutral grey
                if 455<=y+b<=461: sat=p[y].max(1)-p[y].min(1); m[y]&=(sat>14)|(p[y].mean(1)<95)
        m=ni.binary_closing(m,iterations=1); l,k=ni.label(m); sz=ni.sum(m,l,range(1,k+1)); keep=np.isin(l,[i+1 for i in range(k) if sz[i]>25])
        inv,k2=ni.label(~keep)
        for i in range(1,k2+1):
            q=inv==i; ys,xs=np.where(q); edge=ys.min()==0 or xs.min()==0 or ys.max()==d-b-1 or xs.max()==c-a-1
            if not edge and ((p[q][:,0]-p[q][:,2]).mean()>7 or p[q].mean()<205): keep[q]=True         # enclosed paint, not sky
        Image.fromarray(np.dstack([p.astype('uint8'),(keep*255).astype('uint8')])).save(R+n+'.png'); ys,xs=np.where(keep); print(n,'x',xs.min()+a,xs.max()+a,'y',ys.min()+b,ys.max()+b)
        if n in('front','back','side'):
            ax={'front':307,'back':847,'side':615}[n]
            for z in range(385,-10,-15):
                r=np.where(keep[int(round(FLOOR-z))-b])[0]
                if len(r): s=np.split(r,np.where(np.diff(r)>1)[0]+1); print(z,[(int(q[0]+a-ax),int(q[-1]+a-ax)) for q in s])
