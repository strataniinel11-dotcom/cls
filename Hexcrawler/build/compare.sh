P=${P:-python3}; O=../.work; N=${1:-10}
$P shot.py $O/s0.png 0 0 0 0 83 310 1100 710 $N >/dev/null 2>&1 & $P shot.py $O/s1.png 90 0 0 20 83 270 1100 815 $N >/dev/null 2>&1 & $P shot.py $O/s2.png 180 0 0 0 83 310 1100 710 $N >/dev/null 2>&1 & $P shot.py $O/s3.png 35 3 -2 0 83 320 1100 687 $N >/dev/null 2>&1 & wait
$P - <<'P'
from PIL import Image
s=Image.open('../ref/sheet.jpg').convert('RGB'); O='../.work/'; b=Image.new('RGB',(2200,2922),(221,221,221)); y=0
C=[(261,310,710),(553,270,815),(838.7,310,710),(1156,320,687)]
for k,(cx,sp,h) in enumerate(C):
    hh=sp*h/1100; r=s.crop((int(cx-sp/2),int(295-hh/2),int(cx+sp/2),int(295+hh/2))).resize((1100,h),3); b.paste(r,(0,y)); b.paste(Image.open(f'{O}s{k}.png'),(1100,y)); y+=h
b=b.crop((0,0,2200,y)); b.save(O+'cmp.png'); b.crop((0,0,2200,1525)).save(O+'cmpA.png'); b.crop((0,1525,2200,y)).save(O+'cmpB.png')
P
