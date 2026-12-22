#!/bin/bash
# renders the review images: every sheet view beside the model, the four callouts, and the re-imported FBX files posed
P=${P:-python3}; cd "$(dirname "$0")"; W=../.work; O=../review; mkdir -p $O
job(){ case $1 in
 v) $P shot.py $2 $W/v_$2.png $3 $4 sheet=0,1 samples=12;;
 c) $P shot.py $2 $W/c_$2.png 900 600 sheet=2 samples=12;;
 q) $P check_export.py $2 posed $W/q_$2.png $3 $4;; esac 2>&1 | grep -E "Error|line [0-9]"; }
export -f job; export P W
printf '%s\n' "v sentinel 560 940" "v beastmast 640 560" "v jestermask 500 840" "v brute 600 760" "c sentinel" "c beastmast" "c jestermask" "c brute" \
 "q MaskedSentinel 25,8,0,0,5.9,13.5 180,8,0,0,5.9,13.5" "q Beastmast 50,10,0,0,3.9,12.5 200,20,0,0,3.9,12.5" "q Jestermask 25,8,0,0,5.3,12.5 180,8,0,0,5.3,12.5" "q IronmaskBrute 25,8,0,0,5.3,12.5 180,8,0,0,5.3,12.5" | xargs -P 4 -I{} bash -c 'job {}'
$P - <<'Y'
from PIL import Image; W='../.work/'; O='../review/'
def grid(names,cols,w,out,h=None):
    I=[Image.open(W+n+'.png').convert('RGB') for n in names]; I=[i.resize((w,round(i.height*w/i.width)),3) for i in I]; R=[I[k:k+cols] for k in range(0,len(I),cols)]; H=[max(i.height for i in r) for r in R]; o=Image.new('RGB',(w*cols+12*(cols-1),sum(H)+12*(len(R)-1)),(40,40,44)); y=0
    for r,h in zip(R,H):
        for k,i in enumerate(r): o.paste(i,(k*(w+12),y))
        y+=h+12
    o.save(O+out,quality=90); print(out,o.size)
C=['sentinel','beastmast','jestermask','brute']; grid(['v_'+c for c in C],1,1900,'sheet_vs_model.jpg'); grid(['c_'+c for c in C],2,1100,'closeups.jpg'); grid(['q_MaskedSentinel','q_Beastmast','q_Jestermask','q_IronmaskBrute'],2,1100,'posed.jpg')
Y
