"""Small numpy SDF kit. Units are reference pixels (converted to studs at assembly)."""
import numpy as np
from skimage import measure
A=np.array
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def rot(rx=0,ry=0,rz=0):
    rx,ry,rz=np.radians([rx,ry,rz]); cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz)
    return A([[cz,-sz,0],[sz,cz,0],[0,0,1]])@A([[cy,0,sy],[0,1,0],[-sy,0,cy]])@A([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def ell(P,c,r,R=None):
    q=P-A(c,float)
    if R is not None: q=q@R           # world->local (R columns = local axes)
    r=A(r,float); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/r**2,axis=-1)
    return k0*(k0-1)/np.maximum(k1,1e-6)
def cone(P,a,b,ra,rb):
    """rounded cone between a and b"""
    a=A(a,float);b=A(b,float);ba=b-a;l=np.linalg.norm(ba);t=ba/l
    q=P-a; h=np.clip((q@t)/l,0,1)
    d=np.linalg.norm(q-h[...,None]*ba,axis=-1)
    return d-(ra+(rb-ra)*(h*h*(3-2*h)*.35+h*.65))
def chain(P,pts,k=3):
    """pts: list of (x,y,z,r)"""
    d=None
    for p,q in zip(pts[:-1],pts[1:]):
        c=cone(P,p[:3],q[:3],p[3],q[3]); d=c if d is None else smin(d,c,k)
    return d
def grid(lo,hi,h):
    ax=[np.arange(l,u+h,h) for l,u in zip(lo,hi)]
    return np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32),A(lo,float)
def mesh(f,lo,hi,h):
    P,o=grid(lo,hi,h); D=f(P).astype(np.float32)
    v,t,_,_=measure.marching_cubes(D,0); return v*h+o,t[:,::-1]
def raster_sil(vs,shape,ax,col,row,flip=1):
    """silhouette from dense triangle meshes: list of (v,t); ax horizontal axis index"""
    from PIL import Image,ImageDraw
    S=3; im=Image.new('L',(shape[1]*S,shape[0]*S)); d=ImageDraw.Draw(im)
    for v,t in vs:
        u=(col+flip*v[:,ax]+.5)*S; w=(row-v[:,2]+.5)*S
        q=np.stack([u,w],-1)[t].reshape(-1,6)
        for r in q: d.polygon(list(r),fill=255)
    return A(im.resize((shape[1],shape[0]),Image.BOX))>127
