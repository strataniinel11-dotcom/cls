"""point in polygon with holes (even odd rule)"""
import numpy as np
def _in(c,p):
    p=np.asarray(p,float); q=np.roll(p,-1,0); r=np.zeros(len(c),bool)
    for a,b in zip(p,q):
        k=(a[1]>c[:,1])!=(b[1]>c[:,1]); 
        if a[1]!=b[1]: r^=k&(c[:,0]<(b[0]-a[0])*(c[:,1]-a[1])/(b[1]-a[1])+a[0])
    return r
def inside(c,poly,holes=()):
    r=_in(c,poly)
    for h in holes: r&=~_in(c,h)
    return r
