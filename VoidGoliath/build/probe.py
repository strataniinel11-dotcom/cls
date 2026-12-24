"""What the painter needs to know about every texel: nearest part, neighbours, cuts, how sharply the form bends, how close the other pieces are.
python probe.py <creature> <group>"""
import sys,importlib; from lib import *
c,gn=sys.argv[1:3]; M=importlib.import_module(c); g=[q for q in M.G if q.name==gn][0]; n=f'{c}_{gn}'; R=1024 if gn in('Jaw','Spikes') else 2048
o,m=texels(n,R); q=o[m]; P=q[:,:3].astype(float); N=nz(q[:,3:6].astype(float)); K=60000; ch=lambda f,X:[f(X[i:i+K]) for i in range(0,len(X),K)]
I=ch(g.ids,P); pid=np.concatenate([i[0] for i in I]).astype(np.int16); d,d2,D3=[np.concatenate([i[k] for i in I]).astype(np.float32) for k in(1,2,5)]; C=np.concatenate([i[3] for i in I]).astype(np.float32)
yy,xx=np.where(m); lo=(yy%2==0)&(xx%2==0); X=P[lo]; h=1.0; f0=np.concatenate(ch(g.field,X)); L=-6*f0
for a in range(3):
    for s in(1,-1): e=np.zeros(3); e[a]=s*h; L+=np.concatenate(ch(g.field,X+e))
cv=np.zeros((R//2,R//2),np.float32); mk=np.zeros_like(cv,bool); cv[yy[lo]//2,xx[lo]//2]=L; mk[yy[lo]//2,xx[lo]//2]=True; ix=edt(~mk,return_distances=False,return_indices=True); cv=cv[ix[0],ix[1]]; w=gf(mk*1.,.7); cv=np.where(mk,gf(cv*mk,.7)/np.maximum(w,1e-3),cv); curv=mc(cv,[yy/2,xx/2],order=1,mode='nearest').astype(np.float32)
x=np.full(len(P),20,np.float32)                      # nearest other piece of the creature
for G_ in M.G:
    if G_ is g: continue
    b0,b1=G_.bounds(); b0=b0.copy(); b0[0]=min(b0[0],0) if G_.sym else b0[0]; A_=P.copy(); A_[:,0]=np.abs(P[:,0]) if G_.sym else P[:,0]; i=np.where(((A_>b0-4)&(A_<b1+4)).all(1))[0]
    if len(i): x[i]=np.minimum(x[i],np.concatenate(ch(G_.field,P[i])))
s=np.full(len(P),-1,np.float32)                      # how far along a horn, claw or tooth
for k in np.unique(pid):
    f=getattr(g.parts[k].fn,'c',None)
    if f is None or g.parts[k].mat not in('horn','claw','tooth'): continue
    i=np.where(pid==k)[0]; Q=P[i] if g.warp is None else g.warp(P[i]); Q=Q.copy(); Q[:,0]=np.abs(Q[:,0]) if g.parts[k].sym else Q[:,0]; s[i]=KD(f[:,:3]).query(Q)[1]/(len(f)-1)
np.savez(W+n+'_probe.npz',m=m,P=P.astype(np.float32),N=N.astype(np.float32),pid=pid,d=d,d2=d2,d3=D3,C=C,curv=curv,x=x,s=s); print(n,'probed',len(P),flush=True)
