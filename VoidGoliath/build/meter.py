"""Brightness of the cloth in the sheet views and in the renders beside them (10th, 50th, 90th percentile, by height)."""
import os,numpy as np; from PIL import Image; H=os.path.dirname(os.path.abspath(__file__))+'/../.work/'
for f in('s1','s2'):
    a=np.asarray(Image.open(H+f+'.png').convert('L')).astype(float); w=a.shape[1]//4
    for v in range(4): b=a[:,v*w:(v+1)*w]; print(f,v//2,'model' if v%2 else 'sheet',[tuple(int(np.percentile(q[q<110],i)) for i in(10,50,90)) for q in(b[30:150],b[170:220],b[360:440],b[460:560],b[580:690],b[735:775])])
