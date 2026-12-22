import sys; from PIL import Image
o,h=sys.argv[1],int(sys.argv[2]); I=[Image.open(p).convert('RGB') for p in sys.argv[3:]]; I=[i.resize((int(i.width*h/i.height),h),1) for i in I]
W=Image.new('RGB',(sum(i.width for i in I),h)); x=0
for i in I: W.paste(i,(x,0)); x+=i.width
W.save(o)
