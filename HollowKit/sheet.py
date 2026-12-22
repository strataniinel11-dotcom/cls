"""python3 sheet.py out.jpg cols file... : contact sheet with frame names"""
import sys,os; from PIL import Image,ImageDraw
o,c=sys.argv[1],int(sys.argv[2]); L=[Image.open(f) for f in sys.argv[3:]]; w,h=L[0].size; r=-(-len(L)//c); S=Image.new('RGB',(w*c,h*r))
for i,(m,f) in enumerate(zip(L,sys.argv[3:])): S.paste(m,(i%c*w,i//c*h)); ImageDraw.Draw(S).text((i%c*w+6,i//c*h+4),os.path.basename(f)[:-4],fill=(255,255,90))
S.save(o,quality=88)
