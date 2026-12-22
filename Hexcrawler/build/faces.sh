P=${P:-python3}; O=../.work
$P clay.py $O/f0.png 0 0 0 125 105 700 700 skull >/dev/null 2>&1 & $P clay.py $O/f1.png 72 0 -73 125 105 700 700 skull >/dev/null 2>&1 & wait
$P -c "
from PIL import Image
import sys; sys.path.insert(0,'.')
a=[Image.open(f'$O/f{k}.png').convert('RGB') for k in range(2)]
s=Image.open('../ref/sheet.jpg'); b=Image.new('RGB',(2100,700),(220,220,220))
f=s.crop((48,440,316,708)).resize((700,700),3); g=s.crop((290,440,558,708)).resize((700,700),3)
b.paste(f.crop((90,0,610,700)),(0,0)); b.paste(a[0].crop((90,0,610,700)),(520,0)); b.paste(g.crop((90,0,610,700)),(1040,0)); b.paste(a[1].crop((90,0,610,700)),(1560,0)); b.save('$O/faces.png')"
