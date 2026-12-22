"""Mask: conforming (theta,z) sheet fitted to the front callout outline and the side-view profile,
then lips, sockets, brows, nose, pits and cracks displaced from callout landmarks (6x crop pixels)."""
import numpy as np, os, sys
sys.path.insert(0,os.path.dirname(__file__)); from sdf import *
from scipy.interpolate import PchipInterpolator as PI
from PIL import Image
D=os.path.dirname(__file__)+'/../'; W=D+'.work/'
ZT,ZB=326.,187.
cx=lambda u:(np.asarray(u,float)-600)/9.02          # callout crop px -> model x
cz=lambda v:ZT-(np.asarray(v,float)-68)/9.32         # -> model z
def poly(l): l=A(l,float); return np.stack([cx(l[:,0]),cz(l[:,1])],-1)
def mirror(p): return p*[-1,1]
# --- outline measured from the callout matte, symmetrised
m=A(Image.open(D+'ref/mask.png'))[...,3]>0; rows=[i for i in range(m.shape[0]) if m[i].any()]
hv=A([(ZT-(i-rows[0])*(ZT-ZB)/(rows[-1]-rows[0]), m[i].sum()/2/1.504) for i in rows]); 
from scipy.ndimage import gaussian_filter1d as g1, distance_transform_edt as edt, gaussian_filter as gf, map_coordinates as mc
hv[:,1]=g1(hv[:,1],1.6,mode='nearest'); hv=hv[::-1]
HW=PI(hv[:,0],hv[:,1])
# midline front depth WITHOUT nose/lips, and mask rim depth, from the side view
YM=PI(*A(sorted([(187,-90),(188.5,-99),(191,-104),(195,-106.5),(200,-105),(208,-107.5),(216,-109),(226,-111),(238,-112),(248,-111.5),(258,-109.5),(268,-108),(276,-108.2),(284,-107),(294,-104),(304,-99),(312,-93),(318,-86),(323,-76),(326,-63)])).T)
YR=PI(*A(sorted([(187,-88),(189,-84),(192,-76),(196,-69),(205,-63),(214,-58.5),(226,-55.5),(240,-53.5),(249,-51.5),(259,-47),(268,-49),(280,-51),(301,-54),(315,-57.5),(326,-60)])).T)
def base_y(x,z):
    w=np.maximum(HW(np.clip(z,ZB,ZT)),.5); s=np.clip(np.abs(x)/w,0,1)
    # flat front plane, rounded cheeks
    e=2.35; return YR(z)+(YM(z)-YR(z))*(1-s**e)**(1/1.55)
# --- raster feature maps in front plane, 10 px per unit
SS=10; X0,X1,Z0,Z1=-62,62,184,329
nx=int((X1-X0)*SS)+1; nz=int((Z1-Z0)*SS)+1
from PIL import ImageDraw
def fill(p):
    im=Image.new('L',(nx,nz)); ImageDraw.Draw(im).polygon([((a-X0)*SS,(b-Z0)*SS) for a,b in p],fill=1); return A(im)>0
def smooth(p,n=12,closed=True):
    """Catmull-Rom through landmarks"""
    p=A(p); N=len(p); o=[]
    for i in range(N if closed else N-1):
        a,b,c,d=(p[(i+k)%N] for k in(-1,0,1,2)) if closed else (p[max(i-1,0)],p[i],p[i+1],p[min(i+2,N-1)])
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    if not closed: o.append(p[-1])
    return A(o)
def sd(mask): return (edt(~mask)-edt(mask))/SS       # signed distance in units, negative inside
def line_d(p):                                        # distance to an open polyline
    im=Image.new('L',(nx,nz)); ImageDraw.Draw(im).line([((a-X0)*SS,(b-Z0)*SS) for a,b in p],fill=1,width=1); return edt(~(A(im)>0))/SS
sym=lambda h:h+h[:,::-1] if h.dtype!=bool else h|h[:,::-1]
# landmarks, right half (viewer's right), callout crop pixels
EYE=poly([(968,546),(925,531),(870,524),(815,534),(765,562),(728,602),(698,648),(745,649),(800,648),(855,638),(905,612),(945,578)])
IRIS=poly([(902,560),(868,551),(822,555),(782,574),(752,600),(738,614),(775,622),(815,624),(858,612),(888,590)])
LIP_OUT=poly([(1068,790),(1020,816),(960,850),(880,866),(808,888),(740,872),(670,855),(635,858),(600,870)])
LIP_IN_U=poly([(1046,812),(990,866),(940,892),(880,908),(805,937),(750,930),(680,921),(600,930)])
LIP_IN_D=poly([(1046,812),(1010,860),(985,905),(958,960),(925,1012),(880,1050),(830,1084),(765,1118),(700,1133),(600,1140)])
LIP_LOW=poly([(1068,790),(1042,840),(1008,905),(985,955),(960,1012),(925,1078),(860,1116),(805,1160),(745,1206),(660,1215),(600,1215)])
def closed_lr(up,lo):
    """close a right half given upper & lower chains running from corner to midline"""
    u=smooth(up,10,False); l=smooth(lo,10,False); r=np.concatenate([u,l[::-1]]); return fill(r)|fill(mirror(r))
eye=fill(smooth(EYE)); eye|=eye[:,::-1]; iris=fill(smooth(IRIS)); iris|=iris[:,::-1]
lips_all=closed_lr(LIP_OUT,LIP_LOW); mouth=closed_lr(LIP_IN_U,LIP_IN_D)
dE,dI,dL,dM=sd(eye),sd(iris),sd(lips_all),sd(mouth)
xs=np.linspace(X0,X1,nx); zs=np.linspace(Z0,Z1,nz); X,Z=np.meshgrid(xs,zs); aX=np.abs(X)
def blob(u,v,ru,rv,ang=0,p=2.):
    x0,z0=cx(u),cz(v); c,s=np.cos(np.radians(ang)),np.sin(np.radians(ang)); a=(aX-x0)*c+(Z-z0)*s; b=-(aX-x0)*s+(Z-z0)*c
    return np.exp(-((np.abs(a)/(ru/9.02))**p+(np.abs(b)/(rv/9.32))**p))
S=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(np.clip((x-e0)/(e1-e0),0,1))
CR=[ # cracks: left group then right group (polyline, half width)
 ([(352,70),(350,150),(343,212),(350,260),(385,290),(407,332)],.5),([(296,168),(320,186),(345,212)],.38),
 ([(850,80),(846,142),(830,200),(842,244),(800,292),(752,326),(727,376)],.62),([(900,150),(880,166),(834,202)],.42),([(800,292),(822,340),(832,402),(821,492)],.34)]
crack=np.zeros((nz,nx)); 
for p,w in CR: crack=np.maximum(crack,np.clip(1.25-line_d(poly(p))/w,0,1))
PITS=[(836,773,38,39),(961,738,36,37),(1047,685,27,34)]
pit=np.full((nz,nx),9.); BY=base_y(X,Z)
for u,v,a,b in PITS:                                   # round on the surface itself, so they stay round from the side too
    x0,z0=cx(u),cz(v); y0=base_y(A([x0]),A([z0]))[0]; pit=np.minimum(pit,np.sqrt((aX-x0)**2+(Z-z0)**2+(BY-y0)**2)-4.35)
NOST=poly([(633,806),(640,785),(660,768),(684,764),(693,776),(684,792),(662,800)]); nost=fill(smooth(NOST)); nost|=nost[:,::-1]; dN=sd(nost)
FUR=[line_d(poly([(722,418),(690,440),(665,468),(652,490)])),line_d(poly([(640,545),(637,575),(655,592),(690,590)]))]
def nmir(d): return np.minimum(d,d[:,::-1])
furrow=nmir(np.minimum(FUR[0],FUR[1]+.15)); temple=nmir(line_d(poly([(948,320),(962,390),(985,450),(1002,490),(990,530),(968,546)])))
# --- displacement toward the viewer (+) in units
H=np.zeros((nz,nx))
nz_w=PI([200,240,246,252,257,262,268,274,280,286,300],[0,0,5.5,8.6,8.0,6.6,5.0,3.6,3.2,2.2,0])(Z)
nz_s=PI([200,244,250,256,262,270,276,284,300],[8,8,9.2,7.4,4.6,4.3,5.0,7,9])(Z)
H+=nz_w*np.exp(-(aX/nz_s)**2.6)                                                  # nose bridge and tip
H+=3.0*blob(672,778,48,46)                                                         # nostril wings
H-=2.6*S(.6,-1.3,dN)
brow=blob(820,470,165,62,-10,2.6)+.95*blob(672,540,52,58,-35,2.4)
H+=5.0*np.clip(brow,0,1.15)*S(-.2,1.2,dE)
H-=1.9*np.exp(-(furrow/.8)**2)
H-=2.0*blob(600,540,26,60)
H-=2.6*blob(1015,400,60,130)                                                       # temples
H-=.7*np.exp(-(temple/.8)**2)
H+=2.2*blob(985,705,130,70,18,2.2)                                                 # cheekbones
H+=1.2*blob(820,690,120,34,10)*S(0,1.5,dE)                                         # under-eye pouch
H-=3.2*S(.55,-.9,dE); H-=4.2*S(-.3,-3.2,dE)                                        # sockets
lipband=np.minimum(-dL,dM)                                                           # >0 inside lips
t=np.clip(lipband/2.1,0,1); H+=4.6*np.sqrt(np.clip(1-(1-t)**2,0,1))*S(0,6,55-aX)*(.62+.38*S(50,20,aX))
H-=1.3*np.exp(-((dL-.5)/.8)**2)                                                      # crease round the lips
H-=11.*S(.1,-1.6,dM)
H+=3.0*blob(600,1270,120,46,0,2.6)-1.8*blob(600,1222,150,16)                        # chin pad
H-=2.2*blob(960,1090,60,90,20)
H-=1.25*S(.75,-1.1,pit)
H+=.55*np.exp(-((pit-.55)/.5)**2)
H-=.75*crack
H=gf(H,1.6)
def fmap(M,x,z,o=1): return mc(M.astype(np.float32),[(np.asarray(z)-Z0)*SS,(np.asarray(x)-X0)*SS],order=o,mode='nearest')
def surf(th,z):
    """theta in [-1,1] -> position; |theta|>.9 rolls the rim back into the hood"""
    w=HW(np.clip(z,ZB,ZT)); x=w*np.sin(th*np.pi/2); y=base_y(x,z)
    s=np.abs(x)/np.maximum(w,.5); y=y-fmap(H,x,z)*np.clip((1-s)/.10,0,1)
    return np.stack([x,y,z],-1)
def sheet(nt,nv):
    # denser rows through eyes-mouth; ends collapse to closed caps
    q=np.linspace(0,1,nv); z=ZB+(ZT-ZB)*(q-.045*np.sin(2*np.pi*q)*0); z=ZB+.02+(ZT-ZB-.04)*(.5-.5*np.cos(np.pi*np.clip(q,0,1)))*.28+(ZT-ZB-.04)*q*.72
    th=np.linspace(-1,1,nt); T,ZZ=np.meshgrid(th,z); P=surf(T,ZZ)
    rim=[]                                                      # skirt going back into the fur
    Lq=P[:,:1]+[0,4,0]; Rq=P[:,-1:]+[0,4,0]; Lq[...,0]*=.80; Rq[...,0]*=.80
    P=np.concatenate([Lq,P,Rq],1)
    top=P[-1:]*[.55,1,1]+[0,4,.2]; bot=P[:1]*[.6,1,1]+[0,5,-.2]
    P=np.concatenate([bot,P,top],0); T=np.concatenate([[-1.06],th,[1.06]]); Zc=np.concatenate([[ZB-3],z,[ZT+3]])
    return P,T,Zc
def tris(n,m):
    i=np.arange(n*m).reshape(n,m); a,b,c,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel()
    return np.stack([a,b,c,d],-1)
if __name__=='__main__':
    P,T,Zc=sheet(330,400); n,k=P.shape[:2]; q=tris(n,k)
    uv=np.stack(np.meshgrid((T+1.06)/2.12,(Zc-Zc[0])/(Zc[-1]-Zc[0])),-1).reshape(-1,2)
    np.savez(W+'mask_hi.npz',v=P.reshape(-1,3),q=q,uv=uv)
    np.savez_compressed(W+'mask_maps.npz',dE=dE,dI=dI,dL=dL,dM=dM,crack=crack,pit=pit,dN=dN,furrow=furrow,temple=temple,H=H)
    print('mask',P.shape,P.reshape(-1,3).min(0),P.reshape(-1,3).max(0))
