"""review/sheet_vs_model.jpg: sheet on top, model below, same scale."""
from PIL import Image,ImageDraw,ImageFont; import os
D=os.path.dirname(os.path.abspath(__file__))+'/../'; sh=Image.open(D+'ref/sheet.png').convert('RGB'); bg=(221,221,221)
def ref(cx,cy,hx,hy,n): return sh.crop((int(cx-hx),int(cy-hy),int(cx+hx),int(cy+hy))).resize((n,n),Image.LANCZOS)
def mod(n,w): i=Image.open(D+f'.work/r_{n}_1.png').convert('RGBA').resize((w,w),Image.LANCZOS); b=Image.new('RGB',i.size,bg); b.paste(i,mask=i.split()[3]); return b
def pair(n,r,w,cw): a,b=r,mod(n,w); o=(w-cw)//2; im=Image.new('RGB',(cw,2*w),bg); im.paste(a.crop((o,0,o+cw,w)),(0,0)); im.paste(b.crop((o,0,o+cw,w)),(0,w)); return im
P=[pair(n,ref(cx,295,210,210,1240),1240,cw) for n,cx,cw in(('front',278.5,1000),('side',552.5,720),('back',826.5,1010),('tq',1160,960))]; W=sum(p.width for p in P); w4=W//4
Q=[pair('maskf',ref(158.875,533+57*1.71,58*1.69,58*1.71,w4),w4,w4),pair('masks',ref(335.75+47.5*1.75,530.5+57.5*1.71,58*1.75,58*1.71,w4),w4,w4),pair('chest',ref(1185,617.7+3.75*1.76,56*1.76,56*1.76,w4),w4,w4),pair('fur',ref(672,628,80*1.24,80*1.24,w4),w4,w4)]
im=Image.new('RGB',(W,2480+2*w4),bg); x=0
for p in P: im.paste(p,(x,0)); x+=p.width
for i,p in enumerate(Q): im.paste(p,(i*w4,2480))
d=ImageDraw.Draw(im); f=ImageFont.load_default(40)
for y,t in((14,'SHEET'),(1254,'MODEL'),(2494,'SHEET'),(2494+w4,'MODEL')): d.text((18,y),t,fill=(70,60,75),font=f)
os.makedirs(D+'review',exist_ok=True); im.save(D+'review/sheet_vs_model.jpg',quality=91)
