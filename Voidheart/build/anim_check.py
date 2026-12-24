"""Looks for pops, loops and joins that do not meet, feet that slide while planted, and skin under the floor. Writes .work/anim.pkl for the exporter."""
from anim_moves import *; import pickle
bakeall(); write(); pickle.dump(dict(O),open(r.W+'anim.pkl','wb'))
K=list(TIPS)+['Hips','Chest','Head','LeftToes','RightToes','LeftFoot','RightFoot','LeftHand','RightHand']; P=[TIPS[k] if k in TIPS else (k,H[k]) for k in K]
V=[]; 
for g in('leg','arm'):
    q=np.load(r.W+f'low_{g}.npz'); q={k:q[k] for k in q.files}
    for sd in(1,-1): w=r.weights(g,q,sd); v=q['v']*S*A(sd,1,1); m=v[:,2]<(3 if g=='leg' else 6.5); V.append((g+('L' if sd>0 else 'R'),v[m],w[m]))
for n in O:
    Ms=[fk(l) for l in O[n]]; X=np.array([[ap(M[b],p) for b,p in P] for M in Ms]); X[:,:,1]-=[[C[n].trav(i)] for i in range(len(X))]; Y=np.concatenate([X,X[:1]]) if n in LOOPS else X
    a=np.linalg.norm(np.diff(Y,2,axis=0),axis=-1); a[:, :]*=1; i=np.argsort(-a.ravel())[:4]; print(f'{n:9s} biggest change of speed:',' '.join(f'{K[j%len(K)]}@{j//len(K)+1}:{a.ravel()[j]:.2f}' for j in i),end='  ')
    lo=[]
    for f in range(0,len(Ms),2):
        T=np.stack([Ms[f][b] for b in N])
        for g,v,w in V: z=np.einsum('vb,bj,vj->v',w,T[:,2,:],np.c_[v,np.ones(len(v))]).min(); lo.append((z,g,f))
    bad={}
    for z,g,f in lo:
        if z<-.12 and z<bad.get(g,(0,))[0]: bad[g]=(round(float(z),2),f)
    print('under floor',bad,end='  ')
    if n not in LOOPS:
        s=0; at=''
        for sd,k in(('Left','LeftToes'),('Right','RightToes')):
            j=K.index(k); low=(X[:-1,j,2]<BALL[sd][2]+.02)&(X[1:,j,2]<BALL[sd][2]+.02); d=np.linalg.norm(np.diff(X[:,j,:2],axis=0),axis=1)*low
            if d.max()>s: s=d.max(); at=f'{sd}@{d.argmax()}'
        print(f'planted foot slides {s:.3f} a frame {at}',end=' ')
        if n!='death': b=np.array([[ap(M[b],p) for b,p in P] for M in [fk(O['idle'][0])]])[0]; b0=X[0]; e=X[-1].copy(); e[:,1]+=C[n].trav(len(X)-1); print('gap to idle: start %.3f end %.3f'%(0 if n=='entrance' else np.abs(b0-b).max(),np.abs(e-b).max()))
        else: print()
    else: print()
