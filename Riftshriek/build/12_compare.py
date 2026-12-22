"""review/sheet_vs_model.jpg: sheet on top, model below, same scale."""
from PIL import Image,ImageDraw,ImageFont; import os
D=os.path.dirname(os.path.abspath(__file__))+'/../'; sh=Image.open(D+'ref/sheet.jpg').convert('RGB'); bg=(221,221,221)
def ref(cx,cy,h,k,n): return sh.crop((int(cx-h*k),int(cy-h*k),int(cx+h*k),int(cy+h*k))).resize((n,n),Image.LANCZOS)
def mod(n,w): i=Image.open(D+f'.work/r_{n}_1.png').convert('RGBA').resize((w,w),Image.LANCZOS); b=Image.new('RGB',i.size,bg); b.paste(i,mask=i.split()[3]); return b
def pair(n,r,w,cw): a,b=r,mod(n,w); o=(w-cw)//2; im=Image.new('RGB',(cw,2*w),bg); im.paste(a.crop((o,0,o+cw,w)),(0,0)); im.paste(b.crop((o,0,o+cw,w)),(0,w)); return im
A=[pair(n,ref(cx,265,205,1,1000),1000,660) for n,cx in(('front',307),('side',575),('back',847),('tq',1147))]; B=[pair('skullf',ref(168.33,505+(387.5-337)*2.12,56,2.12,880),880,880),pair('skulls',ref(309+(-112+162.5)*1.93,678.33-(337-301)*1.93,56,1.93,880),880,880),pair('chest',ref(1184,616.3-4,46,2.,880),880,880)]
W=4*660; im=Image.new('RGB',(W,2000+1760),bg); [im.paste(a,(i*660,0)) for i,a in enumerate(A)]; [im.paste(b,(i*880,2000)) for i,b in enumerate(B)]; d=ImageDraw.Draw(im); 
f=ImageFont.load_default(34)
for y,t in((14,'SHEET'),(1014,'MODEL'),(2014,'SHEET'),(2894,'MODEL')): d.text((18,y),t,fill=(70,60,75),font=f)
os.makedirs(D+'review',exist_ok=True); im.save(D+'review/sheet_vs_model.jpg',quality=92)
