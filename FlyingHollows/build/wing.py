"""Bat wing shared by the Seeker and the Garg-Flyer: arm and finger bones for the sculpt, claws and skin as thin parts."""
from kit import *
def bones_sdf(P,w):
    """w: dict(shoulder, elbow, wrist, f1,f2,f3 -> point lists with radii)"""
    d=chain(P,w['arm'],.5,4)
    for a in w.get('muscle',()): d=smin(d,cone(P,a[0],a[1],a[2],a[3]),4)
    for k in('f1','f2','f3'):
        q=w[k]; d=smin(d,chain(P,q,.5),2.2)
        for p in q[1:-1]: d=smin(d,ell(P,(p[0],p[1],p[2]),(p[3]*1.3,)*3),1.4)                     # knuckle
    d=smin(d,ell(P,w['wrist'],(w['wr'],w['wr']*.9,w['wr'])),3.5); return smin(d,cone(P,w['wrist'],w['thumb'][0][:3],w['wr']*.8,w['thumb'][0][3]*1.05),2)
def claw(pts,kind='claw',nu=12,nv=14,tag=0):
    """horn sheath: a small swollen collar, then a long curved taper"""
    q=smooth([list(p[:3])+[p[3]] for p in pts],nv); s=np.linspace(0,1,nv); q[:,3]=pts[0][3]*np.clip(1-s**1.55,0,1)*(1+.12*np.exp(-((s-.08)/.07)**2)); q[-1,3]=0; return sweep(q,kind,nu,sm=False,flat=.86,tag=tag)
def surface(w,billow,sig): return wing_surface([w['arm'],w['f1'],w['f2'],w['f3'],w['root']],billow,sig)
def parts(w,skin,holes=(),billow=5.,sig=15.,th=.5,tag=0,inner=5.):
    Y=surface(w,billow,sig); o=[membrane(skin,Y,'skin',th,holes,2.2,inner,tag=tag)]
    for i,k in enumerate(('thumb','c1','c2','c3')): o.append(claw(w[k],tag=i))
    return o
