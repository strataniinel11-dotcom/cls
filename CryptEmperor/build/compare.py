"""review/sheet_vs_model.jpg: sheet on top, model below, same scale. Also prints how well the outlines overlap."""
from PIL import Image,ImageDraw,ImageFont; import os, math, numpy as np
D=os.path.dirname(os.path.abspath(__file__))+'/../'; sh=Image.open(D+'ref/sheet.jpg').convert('RGB'); bg=(221,221,221)
def ref(cx,cy,h,k,n): return sh.crop((int(cx-h*k),int(cy-h*k),int(cx+h*k),int(cy+h*k))).resize((n,n),Image.LANCZOS)
def mod(n,w): i=Image.open(D+f'.work/r_{n}_1.png').convert('RGBA').resize((w,w),Image.LANCZOS); b=Image.new('RGB',i.size,bg); b.paste(i,mask=i.split()[3]); return b
def pair(n,r,w,cw): a,b=r,mod(n,w); o=(w-cw)//2; im=Image.new('RGB',(cw,2*w),bg); im.paste(a.crop((o,0,o+cw,w)),(0,0)); im.paste(b.crop((o,0,o+cw,w)),(0,w)); return im
A=[pair(n,ref(cx,304,216,1,1000),1000,660) for n,cx in(('front',251),('side',536),('back',842),('tq',1149))]; B=[pair('skullf',ref(151.7,719-30*2.533,46,2.49,880),880,880),pair('skulls',ref(409.7+4*2.55,715.7-75,46,2.55,880),880,880),pair('chest',ref(1192,594.9+15.8*1.74,48,1.9,880),880,880)]
W=4*660; im=Image.new('RGB',(W,2000+1760),bg); [im.paste(a,(i*660,0)) for i,a in enumerate(A)]; [im.paste(b,(i*880,2000)) for i,b in enumerate(B)]; d=ImageDraw.Draw(im); f=ImageFont.load_default(34)
for y,t in((14,'SHEET'),(1014,'MODEL'),(2014,'SHEET'),(2894,'MODEL')): d.text((18,y),t,fill=(70,60,75),font=f)
os.makedirs(D+'review',exist_ok=True); im.save(D+'review/sheet_vs_model.jpg',quality=92); h=mod('hero',1400); h.save(D+'review/hero.jpg',quality=93)
from scipy.ndimage import binary_fill_holes as bf, label
for n,cx in(('front',251),('back',842),('side',536),('tq',1149)):
    a=np.asarray(ref(cx,304,216,1,432)).astype(int); m=(a.min(-1)<185)|((a.max(-1)-a.min(-1))>26); l,k=label(m); s=np.bincount(l.ravel()); s[0]=0; m=l==s.argmax(); b=np.asarray(Image.open(D+f'.work/r_{n}_1.png').resize((432,432)))[...,3]>110; m[402:]=0; b[402:]=0; print(n,'outline overlap %.3f'%((m&b).sum()/(m|b).sum()))
