"""Hand-paint style colour maps. Every texel knows its place on the creature, so lines and spots cross UV seams cleanly.
usage: python paint.py bell|core|skull|tent [size]"""
from kit import *
from PIL import Image
import geo as G, skull as K
TX=H+'/../textures/'; NAME=dict(bell='Bell',core='Body',skull='Skull',tent='Tentacle')
CREAM=[(0,(50,47,68)),(.2,(86,84,106)),(.38,(126,126,140)),(.54,(163,163,163)),(.7,(193,192,185)),(.85,(218,215,205)),(1,(236,233,223))]
MAUVE=[(0,(50,42,64)),(.22,(82,70,96)),(.42,(112,95,120)),(.6,(143,121,142)),(.78,(174,153,168)),(1,(208,193,199))]
TEAL=[(0,(33,38,56)),(.25,(50,62,79)),(.45,(68,86,98)),(.62,(86,108,115)),(.8,(108,131,132)),(1,(140,159,155))]
GREY=[(0,(48,44,64)),(.2,(78,74,97)),(.38,(111,108,126)),(.54,(143,141,149)),(.7,(172,171,169)),(.85,(201,199,191)),(1,(224,221,211))]
BONE=[(0,(52,43,36)),(.18,(98,86,73)),(.36,(152,139,120)),(.52,(188,176,156)),(.68,(216,207,188)),(.84,(236,230,215)),(1,(249,246,237))]
INK=(42,38,56); BINK=(50,41,34)
g_=lambda d,w:np.exp(-(d/w)**2)
blend=lambda a,b,k:a*(1-k[:,None])+b*k[:,None]
tone=lambda t,n=7,s=.36:.55*cel(np.clip(t,0,1),n,s)+.45*np.clip(t,0,1)
def spikes(x,k,cs,hs,ws,seed):
    """pointed brush marks: how far each one reaches at sideways position x (pixels), jittered per lobe"""
    r=np.random.RandomState(seed); J=r.uniform(-1,1,(8,len(cs),3)); h=np.zeros(len(x))
    for i,(c,hh,w) in enumerate(zip(cs,hs,ws)): j=J[k,i].T; h=np.maximum(h,hh*(1+.35*j[1])*np.clip(1-np.abs(x-c-3.5*j[0])/(w*(1+.25*j[2])),0,1)**.85)
    return h
def bell(P,N,at,pt,ao):
    L,u=at[:,0],at[:,1]; k=(pt-10).astype(int); lat=lambda i:np.interp(i,np.arange(len(G._L)),G._L); r=np.hypot(P[:,0],P[:,1]/G.YS); x=u*np.pi/8*r; e=(1-np.abs(u))*np.pi/8*r; n0,n1=noise(P,14,0),noise(P,5,1); st=strokes(P,N,nz(np.stack([P[:,0],P[:,1],-60+0*r],-1)),7,2); LU,LD=lat(12.6),lat(26.7)   # where the two lips turn under
    l=light(nz(N+.06*np.stack([n0,n1,noise(P,9,2)],-1)),(0,0,1),.55); t=.30+.50*l+.36*(ao-.72)-.13*np.clip(u,-.3,1)*SM(20,60,r)+.035*n0+.02*st
    low=L>lat(18); dome=~low
    # broad light patches
    t=t-.05*SM(lat(3),lat(10),L)+.13*SM(.25,.55,g_(L-lat(5.5),15)*g_(u+.3+.12*n1,.55))*SM(10,30,r)+.20*g_(L-lat(23),9.0)*g_(u+.18,.40)
    t=t-.15*SM(.45,1,np.abs(u))*SM(lat(7),lat(11),L)
    c=ramp(tone(t),CREAM)
    blue=ramp(tone(t-.06),[(0,(44,46,70)),(.3,(84,92,116)),(.55,(122,130,150)),(.8,(160,170,178)),(1,(190,199,200))]); c=blend(c,blue,np.clip((.80*SM(.10,.9,u+.12*n0)+.45*SM(-.5,-1,u))*SM(lat(6.5),lat(10.5),L)+.22*SM(.3,1.2,n0),0,.85))
    # upper rim: mauve hem with little upward licks
    hem=lat(11.8)-5.0-2.5*u**2-spikes(x,k,(-13,-4,7,15),(2,4,2,4),(5,4,4.5,4),3)-1.2*n1; mv=SM(-4.0,3.0,L-hem)*dome*.78; mt=t+.02+.20*g_(L-lat(11),2.4)*g_(u+.2,.6)
    # neck: teal hollow, purple shoulder dripping on to the lower lobes
    nk=SM(LU,LU+.8,L)*SM(lat(19.4),lat(18.2),L+.9*n1)
    dr=lat(19.6)+7*u**2+spikes(x,k,(-17,-7,6,16,25),(4,6,8,6,4),(6,3.6,4,4.5,5),5)+1.0*n1; sh=SM(lat(18)-1,lat(19),L)*SM(2.6,-2.4,L-dr)
    # lower rim: wide mauve hem with long licks
    hb=LD-10.5-9*u**2-1.0*n1; he=hb-spikes(x,k,(-22,-11,13,24),(9,15,17,8),(4.2,3.0,3.2,4.2),9); mh=np.maximum(SM(-4.5,3.5,L-hb)*.86,SM(-1.2,1.4,L-he)*.66)*low; mt=mt+.17*g_(L-lat(25.3),2.6)*g_(u+.15,.55)
    crease=SM(5.0,1.0,e)*SM(lat(9),lat(11.5),L)*.75; m=np.maximum.reduce([mv,sh*.92,mh,crease*.8]); mc=ramp(tone(mt-.11,6),MAUVE); c=blend(c,mc,m)
    lick=g_(L-he-.8,.9)*low*SM(1.5,5,hb-he)*.30; c=blend(c,ramp(np.full(len(P),.36),MAUVE),lick)
    ln=spikes(x,k,(-16,-9,6,12),(1,1,1,1),(1.0,.8,.9,.8),13); tt=.60+.42*(l-.45)+.50*(ao-.62)-.16*u-.25*ln+.04*n1; tc=ramp(tone(tt,6),TEAL); c=blend(c,tc,nk*.95)
    un=SM(LD-.3,LD+.5,L); tu=.27+.5*(ao-.4)-.12*u+.03*n1; c=blend(c,ramp(tone(tu,6),TEAL),un)
    # ink: lobe creases tapering on to the dome, lip shadows
    j=.5*noise(P,3,3)*.3; seam=SM(lat(7.6),lat(10.5),L+3*noise(np.stack([k*7.,k*0.,k*0.],-1),1,1)); w=.35+.62*seam; k1=seam*g_(e+j,w)*1.0; k1=np.where(np.isfinite(k1),k1,0)
    k2=.92*g_(L-LU-.6,1.0); k3=.95*g_(L-LD-.3,1.0); c=blend(c,A([INK])*1.,np.clip(np.maximum.reduce([k1*.95,k2,k3]),0,1)); return c
def core(P,N,at,pt,ao):
    x,y,z=P.T; r,kk,u=G.polar(x,y); w=G.wu(np.abs(u)*.985); a=.085*SM(208,226,z)+.0325*SM(236,250,z); r0=r/(1-a*w); e=(1-np.abs(u))*np.pi/8*r; n0,n1=noise(P,12,0),noise(P,4.5,1); st=strokes(P,N,nz(np.stack([-x,-y,0*x-90],-1)),7,2)
    l=light(nz(N+.05*np.stack([n0,n1,n0],-1)),(0,0,1),.75); eF,eS=G.eF(P),G.eS(P); er=np.minimum(np.where(np.abs(y)>np.abs(x),eF,9),np.where(np.abs(x)>np.abs(y),eS,9)); near=np.minimum(np.where(np.abs(x)<40,eF,9),np.where(np.abs(y)<40,eS,9))
    Nr=nz(np.stack([x,y,0*x],-1)); fac=(N*Nr).sum(1); side=N[:,0]*Nr[:,1]*-1+N[:,1]*Nr[:,0]                     # side>0: turned to the viewer's right
    t=.335+.18*l+.45*(ao-.42)-.16*SM(240,253,z)+.10*fac-.20*side-.30*SM(.30,.95,np.abs(u))*SM(212,226,z)+.09*g_(u,.35)*(np.abs(np.abs(x)-np.abs(y))<np.hypot(x,y)*.5)*SM(204,214,z)+.025*n0+.05*st; t=t+.10*g_(near-1.34,.13)*SM(250,240,z)
    c=ramp(tone(t),GREY); lav=ramp(tone(t-.02),MAUVE); c=blend(c,lav,np.clip(.34*SM(-.1,.5,side+.12*n0)+.85*SM(.35,.95,np.abs(u))*SM(212,224,z)+.72*SM(236,250,z+3*n1)+.10*SM(.4,1.4,n1),0,.85)); c=blend(c,ramp(tone(t-.03),[(0,(40,40,64)),(.35,(84,88,116)),(.65,(124,130,152)),(1,(170,178,190))]),.35*SM(.1,.7,side)*SM(252,240,z))
    # teal underside: fades to purple towards the waist, streaked along the lobes
    s=u*np.pi/8*np.maximum(r0,60); stripe=sum(q*g_(s-c0*r0/80-1.0*n0,wd) for c0,wd,q in((-15,.9,.5),(-6,.6,.35),(5,.8,.45),(13,1.1,.55),(20,.8,.4))); lim=67+7*np.abs(u)**2+2.5*n1+3*np.clip(noise(np.stack([s*.8,kk*9.,0*s],-1),3,2),-1,1.5)
    tl=SM(-5,6,r0-lim)*(z>240); tt=.13+.50*(ao-.35)+.20*SM(70,92,r0)-.16*SM(96,103,r0)-.13*u-.24*stripe+.12*g_(u+.1,.4)+.04*n1; c=blend(c,ramp(tone(tt,6),TEAL),tl*.95); c=blend(c,ramp(tone(tt-.1,6),MAUVE),SM(104,109,r0)*.0+.55*SM(5,1,e)*tl)
    # bores
    bor=np.minimum(eF,eS); ins=SM(1.19,1.13,bor); deep=SM(56,30,np.hypot(x,y)); bc=A([[70,63,82.]])*(1-deep[:,None])+A([[60,56,76.]])*deep[:,None]; bc=bc*(1+.16*(l-.5)+.05*n1+.25*(ao-.4))[:,None]; c=blend(c,bc,ins)
    # sockets of the tentacles, dark belly beneath them
    best=np.full(len(P),1e9); hh=np.zeros(len(P)); rd=np.zeros(len(P))
    for sx in(1,-1):
        for k in G.KS:
            J,_=G.joints(k); p=J[0]*[sx,1,1]; tq=nz((J[1]-J[0])*[sx,1,1]); q=P-p; h=q@tq; rad=np.linalg.norm(q-h[:,None]*tq,axis=-1)-G.RT[k]; m=np.hypot(rad,np.clip(h-1,0,99)*.6)<best; best=np.where(m,np.hypot(rad,np.clip(h-1,0,99)*.6),best); hh=np.where(m,h,hh); rd=np.where(m,rad,rd)
    knob=g_(hh+4.5,3.6)*SM(7,3,rd)*SM(1,2,rd)*SM(.1,.6,fac); c=blend(c,ramp(np.clip(t+.24,0,1),GREY),knob*.55)
    hull=np.maximum(SM(1.5,4.5,hh)*SM(216,211,z),SM(200,194,z)); hc=A([[61,57,76.]])*(.60+.75*(ao-.15)+.10*l+.05*n1+.05*st)[:,None]; c=blend(c,hc,hull*.92)
    k1=.92*g_(e+.1*n1,.78)*SM(243,251,z); k1=np.maximum(k1,.45*g_(e-.3,1.5)*SM(228,247,z)); k1=np.maximum(k1,.85*g_(e-.2,.85)*SM(214,230,z))*(1-ins); k2=.9*g_(bor-1.175,.024)*(1-hull); k3=.92*g_(hh-.2,.75)*SM(5.2,3.6,rd)*(z<222); k4=.95*SM(.9,.1,rd)*(hh<1.2)*(hh>-9)*(z<222); c=blend(c,A([INK])*1.,np.clip(np.maximum.reduce([k1,k2,k3,k4]),0,1)); return c
def toothline(P):
    """distance from a gum point to the outline of the nearest tooth"""
    d=np.full(len(P),9.); ax=np.abs(P[:,0])
    for(X,Y,zt,zb,hw,hd,an,lean,kind) in K.TEETH:
        g=np.radians(an); q=(ax-X)*np.cos(g)+(P[:,1]-Y)*np.sin(g); s=(zt-P[:,2])/(zt-zb); kf=np.interp(s,[0,.05,.13,.24,.36,.6,1],[0,.36,.68,.92,1,.95,.8]); d=np.minimum(d,np.where((s>-.12)&(s<1),np.where(s>0,np.abs(np.abs(q)-hw*kf)*.86,np.hypot(q,s*(zt-zb))),9))
    return d
def skull(P,N,at,pt,ao):
    x,y,z=P.T; ax=np.abs(x); q=np.stack([ax,z],-1); n0,n1=noise(P,9,0),noise(P,3.5,1); st=strokes(P,N,(.15,.2,1),5,2); X,Z=x,z; fr=SM(.05,.3,-N[:,1]); on=lambda d:onsurf(d,ax,Z,N,0,2)
    Nn=nz(N+.07*np.stack([n0,noise(P,8,2),noise(P,8,3)],-1)); l=light(Nn,(0,-.55,.80),.35); t=.325+.52*l+.42*(ao-.72)-.05*np.sign(x)*N[:,0]*0-.06*N[:,0]+.03*n0+.025*st
    t=t+.10*SM(.55,.9,np.abs(N[:,0]))-.15*SM(.42,.80,np.abs(N[:,0]))*SM(24,33,ax)*SM(166,176,z)*SM(-48,-60,y)-.13*SM(-.05,-.5,N[:,2])                                   # side planes and undersides
    sd=np.minimum(K.D['temple'](ax,z),K.D['under'](ax,z))+.35*n1; t=t-.27*SM(.7,-.5,sd)-.05*g_(sd,.7)
    t=t-.08*g_(np.hypot((ax-30)/7,(z-161)/8.5),1)                                                                     # hollow under the cheekbone
    rm=K.D['rim'](ax,z); ey=K.D['eye'](ax,z); fv=K.front(ax,z); deep=y-fv
    t=t+.10*g_(poly2(q,[(8,189.5),(14,195.5),(22,200.5),(30,202)]),2.6)*fr
    t=t-.08*SM(172,150,z)*np.clip(noise(np.stack([x*2.6,0*x,z*.25],-1),3,2),0,1.6)*SM(27,22,ax)*fr; t=t-.12*g_(np.abs(ax-7)-0,1.4)*SM(182,176,z)*SM(158,166,z)*0
    c=ramp(tone(t,8,.34),BONE)
    wall=SM(.35,-.35,rm)*SM(.8,1.8,deep)*(ax>5); c=blend(c,ramp(np.clip(.36+.35*(ao-.4)+.10*l+.03*n1,0,1),BONE),wall*.85)
    dk=SM(.55,-.1,ey)*SM(3.0,4.6,deep)*(ax>5); gr=np.clip((z-172)/20,0,1); sock=A([[80,72,63.]])*(1-gr[:,None])+A([[48,42,37.]])*gr[:,None]; c=blend(c,sock+3*n1[:,None],dk)
    ns=K.D['nose'](x,z); nd=SM(.2,-.25,ns)*SM(-83.3,-82,y)*SM(9,8,ax)*(y>-83.8+0*y); nd=np.maximum(nd,SM(.1,-.5,ns)*(ao<.45))*SM(-62,-66,y); c=blend(c,A([[45,41,37.]])+0*c,nd)
    k=np.zeros(len(P)); ln=lambda d,w,s:s*g_(d,w)
    k=np.maximum(k,ln(on(lambda a,b:K.D['eye'](a,b))-.35,.34,.85)*(ax>4)*SM(4.4,2.6,deep)); k=np.maximum(k,ln(on(lambda a,b:K.D['rim'](a,b))-.1,.28,.50)*SM(6,13,ax)*(deep<3.4))
    k=np.maximum(k,ln(onsurf(K.D['nose'],X,Z,N,0,2)-.15,.38,.80)*SM(9,7.5,ax)*SM(.2,.45,-N[:,1]))
    cr=lambda a,b:poly2(np.stack([a,b],-1),K.CRACK)+.10*noise(P,1.4,3); s_=SM(196.5,206,z); k=np.maximum(k,ln(onsurf(cr,X,Z,N,0,2),.10+.32*s_,.95)*fr)
    k=np.maximum(k,ln(poly2(q,curve(K.BROWL)),.36,.62)*fr); k=np.maximum(k,ln(poly2(q,curve(K.FROWN)),.30,.45*SM(191,196,z)*SM(203,198,z))*fr)
    g=np.where(pt==0,toothline(P),9); k=np.maximum(k,ln(g,.42,.92)*(z<158)*SM(-.1,.3,-N[:,1]+.5*np.abs(N[:,0])))
    c=blend(c,A([BINK])*1.,np.clip(k,0,1)); c=blend(c,ramp(np.clip(t-.24,0,1),BONE),np.clip(SM(12,30,deep)*(1-dk)*.5,0,1))
    # teeth
    s,ph=at[:,0],at[:,1]; f=np.sin(ph); th=.53+.22*f+.16*g_(np.cos(ph)+.15,.4)*SM(0,.5,f)+.10*n0*.4-.16*SM(.65,1,s)*(at[:,2]>.5)+.30*(ao-.7)-.12*SM(.22,.0,s)+.03*st; tc=ramp(tone(th,7),BONE); edge=SM(.80,.97,np.abs(np.cos(ph)))*SM(1.02,.8,s); tc=blend(tc,A([BINK])*1.,np.clip(.72*edge+.6*SM(-.1,-.6,f)*.5,0,1)); return np.where((pt>0)[:,None],tc,c)
def tent(P,N,at,pt,ao):
    a,ph,c0=at.T; i=np.round(c0+1e-4); k=(pt-30).astype(int); n=A([G.NS[q] for q in G.KS])[k]; gv=SM(.03,.22,np.abs(c0-i)); ph=np.angle(np.exp(1j*ph)); q=np.cos(ph); ap=np.abs(ph); tip=i>=n-1; pos=(i+a)/n
    v=np.stack([np.cos(ph)*6,np.sin(ph)*6,pos*150+k*70],-1); n0,n1=noise(v,9,0),noise(v,3.5,1); st=np.clip(sum(noise(v+A([0,0,d]),1.7,2) for d in np.linspace(-6,6,9))/4.5,-1.5,1.5)
    t=.455+.17*q+.24*(ao-.55)+.04*n0+.05*st; t=t+.17*g_(ph-.42,.30)*SM(.08,.2,a)*SM(.95,.78,a)+.08*g_(ph+.75,.16)*SM(.1,.25,a)*SM(.9,.7,a)-.10*g_(ph+.35,.16); t=t+.10*g_(a-.13,.045)*SM(-.2,.5,q)-.09*SM(.62,.95,a)*~tip-.16*SM(.2,-.6,q); t=np.where(tip,.37+.17*q+.15*g_(ph-.35,.34)*SM(.9,.4,a)+.2*(ao-.6)+.04*st-.14*SM(.5,1,a),t)
    c=ramp(tone(t,7),GREY); m=np.clip(.02+.30*SM(.6,1.0,pos)+.28*SM(.55,-.5,q)+.14*n0*.6+tip*.42,0,.92); c=blend(c,ramp(tone(t+.04,7),MAUVE),m)
    lp=SM(.865,.885,a)*~tip*(1-gv); c=blend(c,ramp(np.clip(t+.02+.08*g_(ph-.4,.4),0,1),MAUVE),lp*.78)                # purple cuff at the foot of every segment
    e=np.minimum(np.where((i<.5),1,a),np.where(tip,1,1-a)); c=blend(c,A([INK])*1.,np.clip(np.maximum.reduce([gv,.95*SM(.060,.022,e),.55*g_(a-.872,.011)*~tip]),0,1)); return c
if __name__=='__main__':
    n=sys.argv[1]; R=int(sys.argv[2]) if len(sys.argv)>2 else 2048; o,m=texels(n,R); q=o[m].astype(float); ao=np.load(W+'ao_'+n+'.npy'); k=R//ao.shape[0]; cv=m[:ao.shape[0]*k,:ao.shape[1]*k].reshape(ao.shape[0],k,ao.shape[1],k).all((1,3)); ii=edt(~cv,return_distances=False,return_indices=True); ao=ao[ii[0],ii[1]]; ao=gf(ao*cv,1.0)/np.maximum(gf(cv*1.,1.0),1e-3)*cv+ao*(~cv); ao=ao[ii[0],ii[1]]; yy,xx=np.where(m); a=mc(ao,[(yy+.5)*1024/R-.5,(xx+.5)*1024/R-.5],order=1,mode='nearest'); f=dict(bell=bell,core=core,skull=skull,tent=tent)[n]
    from concurrent.futures import ThreadPoolExecutor as TE
    pt=np.round(q[:,9]); job=lambda i:f(q[i:i+400000,:3],nz(q[i:i+400000,3:6]),q[i:i+400000,6:9],pt[i:i+400000],a[i:i+400000]); c=np.concatenate(list(TE(2).map(job,range(0,len(q),400000)))); assert np.isfinite(c).all(); im=np.zeros((R,R,3)); im[m]=np.clip(c,0,255)
    ix=edt(~m,return_distances=False,return_indices=True); im=im[ix[0],ix[1]]; os.makedirs(TX,exist_ok=True); Image.fromarray(im[::-1].round().astype(np.uint8)).save(TX+f'Bellwraith_{NAME[n]}_Color.png'); print(n,'painted',round(m.mean(),2))
