P=${P:-python3}; O=../.work
$P shot.py $O/k0.png 0 0 0 -70 125 105 800 800 12 >/dev/null 2>&1 & $P shot.py $O/k1.png 72 0 0 -73 125 105 800 800 12 >/dev/null 2>&1 & $P shot.py $O/k2.png 90 0 0 -73 125 105 800 800 12 >/dev/null 2>&1 & $P shot.py $O/k3.png 0 0 0 0 63 75 800 800 12 >/dev/null 2>&1 & wait
$P -c "
from PIL import Image
O='../.work/'; s=Image.open('../ref/sheet.jpg'); b=Image.new('RGB',(2400,1600),(221,221,221))
f=lambda x,y,w:s.crop((x,y,x+w,y+w)).resize((800,800),3).crop((100,0,700,800))
for i,(a,c) in enumerate([(f(48,440,268),'k0'),(f(290,440,268),'k1')]): b.paste(a,(i*1200,0)); b.paste(Image.open(O+c+'.png').crop((100,0,700,800)),(i*1200+600,0))
b.paste(f(400,200,105),(0,800)); b.paste(Image.open(O+'k2.png').crop((100,0,700,800)),(600,800)); b.paste(s.crop((1076,490,1269,683)).resize((600,600),3),(1200,900)); b.paste(Image.open(O+'k3.png').crop((100,0,700,800)),(1800,800)); b.save(O+'close.png')"
