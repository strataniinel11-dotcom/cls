"""Looks for pops: sudden jumps of any bone between frames, loops and joins that do not meet, and points under the floor."""
from anim_moves import *; import pickle
bakeall()
pickle.dump(({k:v for k,v in O.items()}),open(r.W+'anim.pkl','wb'))
pts={n:H[n] for n in N}; pts.update({n+'*':DY[n]['t'] for n in DN}); pts['tip']=TIPS['tip'][1]; par={**{n:n for n in N},**{n+'*':n for n in DN},'tip':'Axe'}
def path(F): Ms=[fk(l) for l in F]; return np.array([[ap(M[par[k]],p) for k,p in pts.items()] for M in Ms])
K=list(pts)
for c in ORDER:
    X=path(O[c]); X=np.concatenate([X,X[:1]]) if c in LOOPS else X; V=np.diff(X,axis=0); a=np.linalg.norm(np.diff(V,axis=0),axis=-1); i=np.argsort(-a.ravel())[:5]; print(f'{c:9s} biggest change of speed (studs/frame^2):',' '.join(f'{K[j%len(K)]}@{j//len(K)+1}:{a.ravel()[j]:.2f}' for j in i))
    if c not in LOOPS and c!='death': b=path(O['idle2' if c in('change','slam','storm','light') else 'idle1'][:2]); print('          end gap %.4f'%np.abs(X[-1]-b[0]).max(),K[int(np.abs(X[-1]-b[0]).max(-1).argmax())],'speed jump %.3f'%np.abs((X[-1]-X[-2])-(b[1]-b[0])).max(), 'start gap %.4f'%(0 if c in('entrance',) else np.abs(X[0]-path(O['idle1' if c in('flick','cut','spears','change') else 'idle2'][:1])[0]).max()))
