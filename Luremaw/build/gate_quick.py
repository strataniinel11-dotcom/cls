"""fast world-registered silhouette check of the raw sculpt"""
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(__file__)); from sdf import *; from PIL import Image
D=os.path.dirname(__file__)+'/../'; ms=[]
for n in['torso','arm','leg','hand','foot']:
    q=np.load(D+f'.work/{n}_hi.npz'); v,t=q['v'],q['t']; ms.append((v,t))
    if n!='torso': ms.append((v*[-1,1,1],t))
for name,ax,col in[('front',0,159.5),('side',1,179)]:
    m=np.array(Image.open(D+f'ref/{name}.png'))[...,3]>0; s=raster_sil(ms,m.shape,ax,col,389)
    print(name,'IoU %.3f'%((m&s).sum()/(m|s).sum()))
    o=np.full(m.shape+(3,),255,'uint8'); o[m&s]=(150,150,150); o[m&~s]=(230,40,40); o[s&~m]=(40,80,230)
    Image.fromarray(o).resize((m.shape[1]*3,m.shape[0]*3),0).save(D+f'.work/q_{name}.png')
