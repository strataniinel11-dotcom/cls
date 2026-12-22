"""Turns the pose renders into web pictures and fades the soft ground shadow at the picture edges."""
import glob,os,sys,numpy as np; from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+'/../'
for f in glob.glob(D+'.work/final/*.png')+[D+'.work/hero/roar_158.png']:
    a=np.asarray(Image.open(f)).astype(float); h,w=a.shape[:2]; x=np.arange(w); y=np.arange(h); e=np.clip(np.minimum(x,w-1-x)/(w*.16),0,1); e=e*e*(3-2*e); b=np.clip((h-1-y)/(h*.1),0,1); sh=(a[...,:3].max(2)<45)&(a[...,3]<150)
    a[...,3]=np.where(sh,a[...,3]*e[None,:]*b[:,None],a[...,3]); n='hero' if 'hero' in f else os.path.basename(f)[:-4]; Image.fromarray(a.round().astype('uint8')).save(D+f'spec/poses/{n}.webp',quality=88,method=5)
