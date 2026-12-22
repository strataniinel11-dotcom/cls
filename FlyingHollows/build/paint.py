"""Texture painter. Every texel knows its place on the sculpt, its curvature and its occlusion, so ink and cel planes follow the forms.
python paint.py name [group ...]  -> textures/<Name>_<Group>_Color.png"""
import sys,os,pickle,importlib,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *; import view; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt as edt
rs=np.random.RandomState(11); V3=[gf(rs.rand(64,64,64),1.,mode='wrap') for _ in range(4)]; V3=[(v-v.mean())/v.std() for v in V3]
def noise(p,s,i=0): return mc(V3[i%4],(p/s).T%64,order=1,mode='wrap')
def ramp(t,cols):
    c=A(cols,float); x=np.linspace(0,1,len(c)); t=np.clip(t,0,1); return np.stack([np.interp(t,x,c[:,i]) for i in range(3)],-1)
def cel(t,n=6,soft=.30,mix=.72):
    t=np.clip(t,0,1); q=t*n; f=np.floor(q); return ((f+SM(.5-soft,.5+soft,q-f))/n)*mix+t*(1-mix)
def over(c,col,a): a=np.clip(a,0,1)[:,None]; return c*(1-a)+A(col,float)*a
def G(d,w): return np.exp(-(d/w)**2)
class Tx:                                                                                              # texels of one group
    def __getitem__(s,k): q=Tx(); q.__dict__.update({a:(v[k] if isinstance(v,np.ndarray) and len(v)==s.n else v) for a,v in s.__dict__.items()}); q.n=int(k.sum()) if k.dtype==bool else len(k); return q
def stroke(p2,line,w,taper=(.35,1.),sm=True):
    """ink line in a 2D projection: distance to a smooth path, width tapering to both ends -> 0..1"""
    c=A(line,float); c=curve(c,.15) if sm and len(c)>2 else dense3_2(c); L=np.linspace(0,1,len(c)); d,i=cKDTree(c).query(p2,distance_upper_bound=w*3+2,workers=4); i=np.minimum(i,len(c)-1); s=L[i]; k=w*np.minimum(SM(-.02,taper[0],s),SM(1.02,1-taper[0]*taper[1],s)); d=np.where(np.isfinite(d),d,99); return np.clip((k-d)/.30+.5,0,1)*(k>.05)*np.clip(k/.25,0,1)
def lin4(q,step=.8):
    q=A(q,float); return np.concatenate([a+(b-a)*np.linspace(0,1,max(2,int(np.linalg.norm((b-a)[:3])/step)))[:,None] for a,b in zip(q[:-1],q[1:])])
def dense3_2(c):
    n=lambda a,b:max(2,int(np.linalg.norm(b-a)/.15)+1); return np.concatenate([a+(b-a)*np.linspace(0,1,n(a,b))[:,None] for a,b in zip(c[:-1],c[1:])])
def crack(seed,a,b,wob,n=9):
    """jagged crack from a to b"""
    r=np.random.RandomState(seed); a,b=A(a,float),A(b,float); t=np.linspace(0,1,n); d=(b-a); m=A([-d[1],d[0]]); return a+d*t[:,None]+m*(r.uniform(-1,1,n)*wob*np.sin(np.pi*np.clip(t,.12,1)))[:,None]
LS=nrm(A([0,-.50,.86])); LA=nrm(A([-.38,-.55,.74]))
def tone(T,L=LS,b=.47,l=.22,a=.34,c1=.10,c2=.13,c3=.12,n=.045):
    """painted value of a form: sky light, occlusion, ridges up and hollows down at three sizes, a little brush wobble"""
    q=lambda c,k:np.clip(c/k,-1,1); return b+l*(T.N@L)+a*(T.ao-.72)+c1*q(T.c1,.16)+c2*q(T.c2,.42)+c3*q(T.c3,1.1)+n*noise(T.P,9,0)+n*.55*noise(T.P,3.6,1)
def creases(T,lo=.10,hi=.26): return SM(lo,hi,-T.c1)
def brush(T,d,s=2.2,L=9,i=2):
    """streaks dragged along direction d over the surface"""
    d=nrm(d-T.N*(d*T.N).sum(-1,keepdims=True)); return sum(noise(T.P+d*k,s,i) for k in np.linspace(-L/2,L/2,7))/7*1.9
BONE=[(38,30,25),(82,70,59),(128,115,97),(163,149,125),(191,177,149),(211,198,169),(226,214,186),(237,227,203)]; SOCKET=(33,26,23); INK=(24,19,18); CLAWC=[(24,23,24),(52,51,52),(82,80,80),(108,105,102),(136,132,126),(164,159,150)]
def bone(T,cracks=(),pits=None,L=LA,b=.49,aged=1.):
    """old bone: warm shade, yellowed hollows, hairline cracks drawn front on"""
    t=tone(T,L,b,.24,.40,.11,.14,.12,.030); st=brush(T,A([0,.3,1.])*np.ones((T.n,1)),1.6,8); t=t+.018*st; c=ramp(cel(t,8,.34,.62),BONE); y=np.clip(.9-T.ao,0,1)*.5+.10*SM(.3,1.6,noise(T.P,7,2)); c=c*(1-aged*y[:,None]*A([.05,.12,.26]))
    c=over(c,(92,74,60),.55*creases(T,.05,.16)); c=over(c,INK,.80*creases(T,.15,.34)); p2=T.P[:,[0,2]]
    for ln,w in cracks: k=stroke(p2,ln,w,(.15,2.5),False)*(T.N[:,1]<.05); c=over(c,(92,75,60),k*.85)
    sp=SM(1.7,2.3,noise(T.P,1.9,3))*SM(.2,1.,noise(T.P,14,1)); return over(c,(150,134,114),.45*sp)
def horn(T,ramp_=CLAWC,rings=9.,b=.50):
    """claws, spikes, horns: s runs root to tip, u around"""
    t=b+.24*(T.N@LA)+.20*(T.ao-.7)+.05*np.sin(T.s*rings*6.28+2*noise(T.P,5,1))*(1-T.s)+.10*G(((T.u-.62+.5)%1-.5),.09)+.05*noise(T.P*[1,1,.4],1.5,2)-.30*SM(.10,0,T.s)-.12*SM(.75,1,T.s); return ramp(cel(t,6,.3,.7),ramp_)
def maw(T): return ramp(.25+.35*(T.N@LA)+.3*(T.ao-.6),[(16,10,10),(30,20,19),(48,33,30),(62,44,40)])
def skin2(T,w,cols,wr,lines=(),b=.60,seed=3,edge=.6,dark=(20,18,22)):
    """wing skin: darker where it hangs off the bones, drag lines fanning out of the wrist, nicked and inked rim"""
    P=T.P; p2=np.stack([np.abs(P[:,0]),P[:,2]],-1); Bn=np.concatenate([smooth(w['arm'],40)]+[lin4(w[k]) for k in('f1','f2','f3')]); d,ib=cKDTree(Bn[:,[0,2]]).query(p2,workers=4); d=np.clip(d-Bn[ib,3],0,None); r=p2-A(wr); R=np.hypot(*r.T); ph=np.arctan2(r[:,1],r[:,0])
    t=b+.10*(T.N@LS)*np.sign(-T.N[:,1])*0+.10*(T.ao-.8)-.34*np.exp(-(d/5.5)**1.2)+.10*SM(15,85,R)-.10*SM(28,4,R)+.055*noise(P,15,0)+.03*noise(P,5,1)
    f=noise(np.stack([ph*46,R*.045,0*R],-1),1.9,2); t=t+.050*f*SM(8,30,R)+.028*noise(np.stack([ph*110,R*.06,0*R],-1),2.,3); t-=.06*SM(9,2,T.s); c=ramp(cel(t,7,.33,.66),cols)
    for ln,wd in lines: c=over(c,dark,.72*stroke(p2,ln,wd,(.5,1.)))
    c=over(c,dark,.92*np.exp(-(np.clip(d-.45,0,None)/.65)**2)); return over(c,dark,.92*SM(edge,edge*.45,T.s))
def bore_ring(T,rb,c,dark=(17,16,19),deep=(38,38,43),w=1.1,reach=1.3):
    """chest hole: dark tunnel with a lit lower wall, inked rim. rb = distance outside the bore surface"""
    ins=SM(reach,reach*.35,rb)*(np.abs(T.N[:,1])<.80); up=.5+.5*T.N[:,2]; t=.20+.62*up**1.4+.10*noise(T.P*[1,.2,1],2.5,1)-.25*SM(12,-4,np.abs(T.P[:,1])); w_=ramp(cel(t,5,.3),[dark,tuple(A(dark)*.5+A(deep)*.5),deep,tuple(A(deep)*1.45),tuple(A(deep)*1.8)]); a=ins[:,None]; c=c*(1-a)+w_*a
    return over(c,(10,9,11),.88*G(rb-reach-.35,w*.62)*(np.abs(T.P[:,1])>4))
# ------------------------------------------------------------------ driver
def texels(q,nm,g):
    R=q['res']*1; ln=[len(f) for f in q['f']]; nu=q['nu']; T=[];FI=[];o=0
    for i,l in enumerate(ln[:nu]):
        for k in range(1,l-1): T.append((o,o+k,o+k+1)); FI.append(i)
        o+=l
    T=A(T); FI=A(FI); lv=np.concatenate(q['f']); uv=q['uv']; kp=q['bake'][FI]|A([q['kind'][i] not in('skin','glass') for i in FI]); T=T[kp]; FI=FI[kp]
    px=np.stack([uv[T][...,0]*R,uv[T][...,1]*R],-1); ti,b1,b2=view.uvraster(px.astype('f'),R,R); m=ti>=0; t=ti[m]; w=np.stack([1-b1[m]-b2[m],b1[m],b2[m]],-1); w=np.clip(w,0,1); w/=w.sum(1,keepdims=True); vi=lv[T[t]]; f=lambda a:(a[vi]*(w[...,None] if a.ndim==3 or a[vi].ndim==3 else w)).sum(1)
    X=Tx(); X.n=len(t); X.P=f(q['P0']); X.N=nrm(f(q['n'])); X.s=f(q['s']); X.tag=np.round(f(q['tag'])); u=q['u'][vi]; X.u=(u*w).sum(1); X.face=FI[t]; X.kind=A(q['kind'])[X.face]; pi=q['pi'][X.face]
    ao=np.load(W+f'ao_{nm}_{g}.npy').astype('f'); ao=gf(ao,.8); r=ao.shape[0]; yy,xx=np.where(m); X.ao=mc(ao,[(yy+.5)*r/R-.5,(xx+.5)*r/R-.5],order=1,mode='nearest'); X.c1=np.zeros(X.n); X.c2=np.zeros(X.n); X.c3=np.zeros(X.n); X.g=g
    vols=q['vols']
    for v in sorted({a for a in vols if a}):
        k=np.isin(pi,[i for i,a in enumerate(vols) if a==v]); V=Vol.load(W+f'vol_{v}.npz'); P=X.P[k]; sx=np.sign(P[:,0]); P=V.project(P,2); X.P[k]=P; Q=P.copy()
        X.c1[k]=V.at(Q,.75); X.c2[k]=V.at(Q,1.9); X.c3[k]=V.at(Q,4.2); n=nrm(V.grad(Q,.45,.5)); 
        X.N[k]=n
    return X,m
def finish(C,m,path):
    """bleed colour outwards so mip levels never pick up background"""
    R=m.shape[0]; im=np.zeros((R,R,3),np.float32); im[m]=C; i=edt(~m,return_distances=False,return_indices=True); im=im[i[0],i[1]]; Image.fromarray(np.clip(im[::-1],0,255).astype('uint8')).save(path,optimize=True)
def run(nm,only=()):
    M=importlib.import_module(nm); H=importlib.import_module(nm+'_paint'); L=pickle.load(open(W+nm+'_low.pkl','rb')); os.makedirs(D+f'{M.NAME}/textures',exist_ok=True)
    for g,q in L.items():
        if only and g not in only: continue
        X,m=texels(q,nm,g); C=np.zeros((X.n,3))
        for k in np.unique(X.kind): s=X.kind==k; C[s]=H.paint(X[s],str(k),g)
        finish(C,m,D+f'{M.NAME}/textures/{M.NAME}_{g}_Color.png'); print('painted',g,m.mean().round(2),flush=True)
def painted(nm):
    M=importlib.import_module(nm); L=pickle.load(open(W+nm+'_low.pkl','rb')); o=[]
    for g,q in L.items():
        T=[];k=0
        for f in q['f']: T+=[(k,k+i,k+i+1) for i in range(1,len(f)-1)]; k+=len(f)
        im=A(Image.open(D+f'{M.NAME}/textures/{M.NAME}_{g}_Color.png').convert('RGB')).astype('f'); d=dict(v=q['v'],n=q['n'],t=A(T),lv=np.concatenate(q['f']),uv=q['uv'],img=im); o.append(d)
        if q['pair']: o.append(dict(d,v=q['v']*[-1,1,1],n=q['n']*[-1,1,1]))
    return M,o
if __name__=='__main__': run(sys.argv[1],sys.argv[2:])
