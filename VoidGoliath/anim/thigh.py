"""How far each thigh lifts from straight down, seen from the hips. Over about 70 degrees it shows through the front of the cloak."""
import moves,numpy as np; from rig import *; k=moves.k; r=k.r; h=r.i['Hips']
for n,o in k.out.items():
    s=[]
    for N in('Left','Right'):
        d=nrm(ap(T(o['W'][:,h]),o['X'][:,r.i[N+'Shin']]-o['X'][:,r.i[N+'Thigh']])); a=np.degrees(np.arctan2(-d[:,1],-d[:,2])); bad=np.where(a>70)[0]; s.append('%s max %3.0f @%d%s'%(N,a.max(),a.argmax(),' over: %s'%(' '.join('%d-%d'%(g[0],g[-1]) for g in np.split(bad,np.where(np.diff(bad)>1)[0]+1))) if len(bad) else ''))
    print('%-12s'%n,' | '.join(s))
