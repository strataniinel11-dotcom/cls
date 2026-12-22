"""Silhouette match of the finished low meshes against the sheet (front, side, back). Writes .work/diff.png: grey=both, red=model only, blue=sheet only."""
import numpy as np, os, sys
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sdf import *
D=os.path.dirname(os.path.abspath(__file__))+'/../'; W=D+'.work/'; vs=[]
for g in('torso','arm','leg','hand','foot','mask','teeth','lure'):
    q=np.load(W+f'low_{g}.npz'); v,lv,ls=q['v'],q['lv'],q['ls']; t=A([(lv[a],lv[k],lv[k+1]) for a,b in zip(ls[:-1],ls[1:]) for k in range(a+1,b-1)]); vs.append((v,t))
    if g in('arm','leg','hand','foot'): vs.append((v*[-1,1,1],t))
from scipy.ndimage import binary_erosion as er
O=[]
for n,ax,col,fl in(('front',0,159.5,1),('side',1,179.,1),('back',0,158.5,-1)):
    r=A(Image.open(D+f'ref/{n}.png').convert('RGBA'))[...,3]>127; h,w=r.shape; m=raster_sil(vs,(h,w),ax,col,389,fl); r[390:]=0; m[390:]=0
    # the sheet's ink line sits outside the form: compare with half its width removed
    r1=er(r,iterations=1); print(n,'IoU %.3f'%((r&m).sum()/(r|m).sum()),'IoU without ink line %.3f'%((r1&m).sum()/(r1|m).sum()),'size sheet',np.ptp(np.where(r.any(0))[0])+1,np.ptp(np.where(r.any(1))[0])+1,'model',np.ptp(np.where(m.any(0))[0])+1,np.ptp(np.where(m.any(1))[0])+1)
    c=np.full((h,w,3),255,np.uint8); c[r&m]=170; c[m&~r]=(230,60,50); c[r&~m]=(40,90,230); O.append(c)
H=max(o.shape[0] for o in O); X=np.full((H,sum(o.shape[1] for o in O),3),255,np.uint8); x=0
for o in O: X[:o.shape[0],x:x+o.shape[1]]=o; x+=o.shape[1]
Image.fromarray(X).resize((X.shape[1]*2,H*2),0).save(W+'diff.png')
