#!/bin/bash
# review images: every sheet view beside the model, and the re-imported FBX standing and posed
P=${P:-hxpy}; cd "$(dirname "$0")"; W=../.work; O=../review; mkdir -p $O
j(){ $P "$@" 2>&1 | grep -E "Error|line [0-9]|tris|influ"; }
j shot.py void $W/v1.png 640 960 sheet=0,1 samples=12 & j shot.py void $W/v2.png 640 960 sheet=2,3 samples=12 & j shot.py void $W/v3.png 1000 800 sheet=4,5 samples=12 & wait
j check_export.py VoidGoliath rest $W/c1.png 0,0,0,0,12.9,28 35,5,0,0,12.9,28 90,0,0,1.5,12.9,28 & j check_export.py VoidGoliath posed $W/c2.png 25,5,0,0,12.9,29 -60,8,0,1,12.9,29 150,8,0,1,12.9,29 & j check_export.py VoidGoliath rest $W/c3.png 25,-25,0,0,3,17 30,15,3.2,-1.5,1.2,7 60,20,0,0,21,13 & wait
$P - <<'Y'
from PIL import Image; W='../.work/'; O='../review/'
def stack(n,w,out):
    I=[Image.open(W+k+'.png').convert('RGB') for k in n]; I=[i.resize((w,round(i.height*w/i.width)),3) for i in I]; o=Image.new('RGB',(w,sum(i.height for i in I)+12*(len(I)-1)),(40,40,44)); y=0
    for i in I: o.paste(i,(0,y)); y+=i.height+12
    o.save(O+out,quality=92); print(out,o.size)
stack(['v1','v2','v3'],2200,'sheet_vs_model.jpg'); stack(['c1','c2','c3'],2100,'import_check.jpg')
Y
