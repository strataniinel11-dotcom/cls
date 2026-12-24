"""Texture bleed check: neighbouring texels of a map that lie far apart on the model. python seams.py <group> ..."""
import sys; from lib import *; import void as M
for gn in sys.argv[1:] or [g.name for g in M.G]:
    Z=np.load(W+f'void_{gn}_probe.npz'); m=Z['m']; P=np.zeros(m.shape+(3,),np.float32); P[m]=Z['P']; n=b=0
    for k in(1,2,3):
        for ax in(0,1): q=m&np.roll(m,-k,ax); d=np.linalg.norm(P-np.roll(P,-k,ax),axis=-1)[q]; n+=len(d); b+=(d>6).sum()
    print(gn,'texel pairs',n,'far apart on the model',b,flush=True)
