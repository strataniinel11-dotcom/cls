# renders the four views and lays them under the sheet -> .work/cmp.png
P=${P:-python3}; cd "$(dirname "$0")"; O=../.work; N=${1:-10}; i=0
for az in 0 90 180 33; do $P shot.py $O/s$i.png $az 0 0 0 186.4 384 768 1152 $N >/dev/null 2>&1 & i=$((i+1)); done; wait
$P - <<'P'
from PIL import Image
s=Image.open('../ref/sheet.jpg').convert('RGB'); O='../.work/'; b=Image.new('RGB',(3072,2304))
for i,cx in enumerate((274.2,555.2,840.4,1130.6)): b.paste(s.crop((round(cx-128),86,round(cx+128),470)).resize((768,1152),3),(i*768,0)); b.paste(Image.open(f'{O}s{i}.png'),(i*768,1152))
b.save(O+'cmp.png'); b.resize((2000,1500),1).save(O+'cmps.png')
P
