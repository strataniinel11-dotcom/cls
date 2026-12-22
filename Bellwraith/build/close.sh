# close-ups beside the callouts of the sheet -> .work/close.png
P=${P:-python3}; cd "$(dirname "$0")"; O=../.work
$P shot.py $O/k0.png 0 0 0 -70 178 112 800 800 12 >/dev/null 2>&1 & $P shot.py $O/k1.png 33 0 0 -66 178 112 800 800 12 >/dev/null 2>&1 & $P shot.py $O/k2.png 0 0 0 0 309 240 1000 640 12 >/dev/null 2>&1 & $P shot.py $O/k3.png 180 0 0 0 227 116 800 800 12 >/dev/null 2>&1 & wait
$P -c "
from PIL import Image
O='../.work/'; s=Image.open('../ref/sheet.jpg'); b=Image.new('RGB',(3200,1500),(221,221,221)); f=lambda x,y,w,h,W,H:s.crop((x,y,x+w,y+h)).resize((W,H),3)
b.paste(f(83,500,200,220,727,800),(0,0)); b.paste(Image.open(O+'k0.png'),(800,0)); b.paste(f(330,500,200,220,727,800),(1600,0)); b.paste(Image.open(O+'k1.png'),(2400,0)); b.paste(f(700,515,350,205,1050,615),(0,840)); b.paste(Image.open(O+'k2.png').resize((950,608)),(1060,840)); b.paste(f(1060,520,212,185,700,611),(2020,840)); b.paste(Image.open(O+'k3.png').crop((0,60,800,700)).resize((480,384)).resize((760,608)),(2440+0,840)) if 0 else b.paste(Image.open(O+'k3.png').crop((50,90,750,700)).resize((460,401)),(2730,900)); b.resize((2000,938),1).save(O+'close.png')"
