"""Hand-paint style colour maps in the manner of the sheet. python paint.py void <group>"""
import sys; from lib import *; import void as M
TX=H+'/../textures/'
CLOTH=[(0,(9,9,11)),(.16,(20,20,23)),(.32,(33,33,36)),(.48,(45,45,48)),(.64,(57,58,60)),(.80,(71,72,74)),(1,(92,93,96))]
BONE=[(0,(34,30,27)),(.14,(74,65,55)),(.28,(118,107,92)),(.42,(160,148,130)),(.56,(191,180,161)),(.70,(214,205,188)),(.84,(230,223,208)),(1,(243,238,226))]
TOOTH=[(0,(58,50,42)),(.3,(150,138,118)),(.6,(210,200,180)),(.85,(236,229,212)),(1,(248,243,232))]
INK=A([[8,8,10.]]); BINK=A([[26,22,21.]])
g_=lambda d,w:np.exp(-np.clip(np.abs(d)/w,0,9)**2)
tone=lambda t,n=7,s=.36:.38*cel(np.clip(t,0,1),n,s)+.62*np.clip(t,0,1)
#   bone markings from the close ups: (x,z) lines, width, strength
LN=lambda *l:[((441-u)*.19,404.3-(v-211)*.19) for u,v in l]
MARK=[(LN((398,122),(410,133),(408,146),(420,155),(424,168)),.16,.09),(LN((410,133),(423,128),(432,133)),.14,.07),(LN((352,176),(361,166),(359,154),(369,144)),.16,.09),(LN((356,226),(366,236),(384,243),(404,241),(418,232)),.22,.20)]
CHEEK=[(18.2,392.3),(15.4,391.6),(13.9,389.2),(12.9,385.6),(11.9,382.6),(10.4,379.4),(9.0,377.0)]      # the dark corner of the mouth, from the cheekbone down behind the teeth
def cloth(P,N,ao,l,cv,n0,n1,n2,cave,vex):
    st=strokes(P,N,(.03,.03,1),7,2); return .10+.40*l+.30*(ao-.62)+.13*vex-.17*cave+.007*st+.003*n1
def gums(X,Z,T,up):
    """distance in the front view to the arches where the teeth leave the bone"""
    o=np.full(len(X),99.)
    for x,zt,zb,w,_ in T:
        g=zt if up else zb; s=1 if up else -1; v=(Z-(g-s*w))*s; o=np.minimum(o,np.where(v>0,np.hypot(X-x,v),np.abs(X-x))-w)
    return o
def ray(u,s=.30):
    """a painted wedge of light: one crisp edge, one that melts away"""
    return SM(-1,-1+s,u)*SM(1.15,-.35,u)
def wedge(pp,poly,soft=9):
    """a painted patch: crisp at the rim, brighter inside"""
    q=A(poly,float); c=np.r_[q,q[:1]]; d=poly2(pp,c); i=np.zeros(len(pp),bool); X_,Z_=pp.T
    for (x0,z0),(x1,z1) in zip(c[:-1],c[1:]):
        if z0!=z1: i^=((z0>Z_)!=(z1>Z_))&(X_<(x1-x0)*(Z_-z0)/(z1-z0)+x0)
    d=np.where(i,-d,d); return .55*SM(.9,-.9,d)+.45*SM(1,-soft,d)
#   the light on the cloth as the sheet paints it: (|x|,z) on front and back, (y,z) on the sides
CRES=[(38.5,270),(35,252),(30,236),(23.5,224),(16,216),(8,210.5),(0,208.5),(-1,208.5),(-1,217),(0,217),(8,222),(16,231),(22,241),(27,253),(33,262)]
FW=[(32.5,203),(30.5,180),(26,150),(20,110),(12,72),(4,28),(4,10),(56,10),(53,50),(47,95),(41,140),(36,180)]; DW=[(29,190),(26.5,155),(21,112),(14,74),(6,28),(6,10),(-1,10),(-1,60),(6,95),(14,130),(22,165)]
SW=[([(-26,214),(-29,150),(-38,80),(-50,20),(-30,20),(-24,80),(-21,150),(-24,190)],.13),([(-6,216),(-9,150),(-8,90),(-3,20),(31,20),(20,80),(9,140),(1,190)],.19),([(34,196),(33,150),(38,100),(52,20),(92,20),(72,75),(52,130),(41,170)],.13),([(-18,222),(-20,185),(-21,150),(-22,90),(-26,20),(-6,20),(-10,90),(-12,150),(-15,195)],-.08),([(13,222),(11,185),(14,140),(23,80),(34,20),(50,20),(36,95),(27,150),(18,192)],-.10)]
def job(g,q,ao):
    P,N,pid,d,d2,d3,C,cv,x,s=q; P=P.astype(float); N=N.astype(float); names=A([p.name for p in g.parts])[pid]; mats=A([p.mat for p in g.parts])[pid]; cu=[(j,g.parts[i]) for j,i in enumerate([i for i,p in enumerate(g.parts) if p.op!='+'])]
    n0,n1,n2,n3=noise(P,16,0),noise(P,5,1),noise(P,1.8,2),noise(P,8,3); cz=.0 if g.name in('Cloak','Hood') else .05; l=light(nz(N+cz*np.stack([n0,n1,n3],-1)),(0,-.50,.80),.45); vex=SM(.10,.65,cv); cave=SM(.10,.75,-cv); col=np.zeros((len(P),3)); ink=np.zeros(len(P)); lid=g_((d2-d)+.10*n2,dict(Skull=.36,Jaw=.34).get(g.name,.55))*(d2-d<4)
    if g.name=='Hood': vex=vex*SM(431,425,P[:,2])
    if g.name=='Cloak':          # beside the two deep folds take the slope and the shade from the sculpt itself, so no polygon edge shows
        t=M.polar(P)[0]; us=[(t-tc)*(60+.55*(200-np.clip(P[:,2],30,200)))*sg for tc,sg in((M.T1,1),(M.T2,-1))]; ut=np.where(np.abs(us[0])<np.abs(us[1]),us[0],us[1]); q=np.where((np.abs(ut)<16)&(P[:,2]<205)&(C[:,0]>1.2))[0]
        if len(q):
            G_=np.stack([M.sh(P[q]+e_)-M.sh(P[q]-e_) for e_ in np.eye(3)*.5],-1); G_=nz(G_); w=(SM(16,12,np.abs(ut[q]))*SM(205,190,P[q,2]))[:,None]; N[q]=nz(N[q]*(1-w)+G_*w); w=w[:,0]*SM(.5,1.5,P[q,2]-M.RISE(t[q])); ao=ao.copy(); ao[q]=ao[q]*(1-w)+w*(.93-.55*g_(ut[q]-1.5,3.6)*SM(200,120,P[q,2]))
            l[q]=light(N[q],(0,-.50,.80),.45)
    if g.name in('Cloak','Hood'):
        back=SM(-.2,.9,N[:,1]); lt=light(nz(N+cz*np.stack([n0,n1,n3],-1)),(0,.35,.85),.5); L=l*(1-back)+lt*back*.92; n0=n0*0; tb=cloth(P,N,ao,L,cv,n0,n1,n2,cave,vex)+.03
    if g.name=='Cloak':
        t,a,_,_=M.polar(P); z=P[:,2]; X=np.abs(P[:,0]); B=SM(262,95,z); dg=np.degrees(t); f=np.clip(M.drape(P,t)/3.2,-1.3,1.3); tb+=.12*f*(.35+.65*B)
        # broad cloth streaks, wider towards the hem, as on the sheet
        k=np.minimum(dg,180-dg); wob=2.2*noise(np.c_[z*.0,z*.0,z],38,1)
        pp=np.stack([X,z],-1); pan=SM(0,1.5,np.maximum((M.T1-t),(t-M.T2))*60); sy=np.stack([P[:,1],z],-1); hz_=SM(208,120,z)
        tb+=pan*(.115*wedge(pp,FW,14)*(.55+.45*hz_)-.06*wedge(pp,DW,10)*hz_); tb+=(1-pan)*1.35*sum(h*wedge(sy,q_,10) for q_,h in SW)*(X>30); tb-=.08*SM(35,48,k)*(dg>90)*SM(76,60,k)*(1-SM(M.T2-.05,M.T2-.12,t))
        tb+=.17*SM(312,346,z)*SM(-.1,.5,N[:,2])*SM(80,30,np.minimum(dg,180-dg))-.045*SM(210,120,z)*SM(80,30,z)+.05*SM(95,35,z)*(k<38)-.05*SM(35,42,k)*SM(230,90,z)
        w=np.abs(np.cos(t))**.6; r=np.hypot(X,z-284); fb=np.abs(P[:,1])>18
        tb+=fb*(.17*g_(r-37.2,1.5)*(.45+.55*SM(292,262,z))-.10*g_(r-41.5,3.0)*SM(290,250,z)); cr=wedge(pp,CRES,5); tb+=fb*(.17*cr-.05*SM(1,-6,poly2(pp,curve(M.SWAG))-8)*(z<245)*(1-cr))
        e=np.hypot((P[:,1]-8)/18.4,(z-308.5)/34.8); tb+=.12*g_((e-1.09)*22,1.6)*(X>45)*SM(330,290,z)
        hz=z-M.RISE(t); tb+=.10*g_(hz-3.0,1.4)-.05*g_(hz-8,4); ro=60+.55*(200-np.clip(z,30,200))
        for tc,sg in((M.T1,1),(M.T2,-1)): u=(t-tc)*ro*sg; ink=np.maximum(ink,.95*g_(u-1.5+.12*n2,1.5)*SM(176,120,z)*(C[:,0]>1)); tb+=.13*g_(u+5.0,1.7)*SM(190,110,z)-.10*g_(u-7,4)*SM(190,110,z)
        tb=.49+1.65*(tb-.57); col=ramp(tone(tb,8,.44),CLOTH); col=mix(col,col*A([[.95,.97,1.09]]),SM(M.T2,M.T2+.03,t)*SM(M.T2+.45,M.T2+.1,t)*.75); ink=np.maximum(ink,.55*SM(.45,1.2,-cv)*(C.min(1)>2)); ink=np.maximum(ink,.8*g_(hz-.2,.55)*(C[:,0]>.6))
        for j,p in cu:
            c_=C[:,j]; k=SM(1.0,.15,c_)
            if p.name=='cave': c1=A([[15,15,17.]])*(.55+.9*l*0+.8*np.clip(ao,0,1))[:,None]+A([[7,7,8.]])*(SM(120,30,z)*(.6+.4*np.sin(dg*.35)))[:,None]
            elif p.name=='bore': low=SM(280,246,z); q_=.06+.42*low*SM(.0,.8,N[:,2])+.14*low+.05*(ao-.4)+.02*n0; c1=ramp(tone(q_,7,.45),CLOTH)
            else: q_=.0+.50*SM(308,282,z)*SM(4,16,P[:,1])+.02*n1; c1=ramp(tone(q_,6,.45),CLOTH)
            col=mix(col,c1,k); ink=np.where(k>.5,ink*(1-k),ink)
            if p.name!='cave': col=mix(col,INK,.85*g_(c_-.95,.55)*(c_<3))
        ink=np.maximum(ink,.7*SM(.9,.2,x+.12*n2)); ic=INK
    elif g.name=='Hood':
        tb+=.09*(names=='seam')+.05*np.isin(names,('collar','lapel'))-.05*(names=='collar2'); tb+=.06*SM(420,434,P[:,2])*SM(.2,.9,N[:,2])
        y_=P[:,1]; hs=np.stack([y_,P[:,2]],-1); sd=(names=='hood')*SM(.35,.75,np.abs(N[:,0])); tb+=sd*(.13*wedge(hs,[(-14,426),(4,427),(9,405),(11,384),(2,392),(-6,408)],7)-.08*wedge(hs,[(-20,420),(-14,424),(-8,405),(0,388),(-8,384),(-17,400)],5)+.10*wedge(hs,[(-14,372),(4,392),(12,400),(8,388),(-4,374)],5)); hv=SM(.12,.5,cv)*(names=='hood'); tb+=.10*hv
        tb=.49+1.5*(tb-.55); col=ramp(tone(tb,8,.44),CLOTH); ink=np.maximum(ink,.80*lid*SM(-.05,.12,-cv+.02*n1)); ink=np.maximum(ink,.60*SM(.40,1.1,-cv)); ink=np.maximum(ink,.8*SM(1.0,.2,x+.12*n2)); k=SM(1.0,.2,C[:,0])*(names!='seam')
        col=mix(col,A([[12,12,14.]])*(.6+.6*np.clip(ao,0,1))[:,None],k); ink*=1-k; ic=INK
    elif g.name=='Feet':
        gap=d3-d; st=strokes(P,N,(.2,-.75,-.5),5,1); tf=.29+.38*l+.30*(ao-.60)+.17*vex-.16*cave+.14*SM(.3,5,gap)*SM(-.2,.6,N[:,2]-.3*N[:,1])+.035*n0+.045*st+.02*n1; cl=mats=='claw'; tf=np.where(cl,.14+.30*l+.34*g_(N[:,2]-.62,.22)*SM(.05,.4,s)-.10*SM(.6,1,s)+.02*n1,tf)
        wr=np.abs(np.sin(P[:,2]*.62+1.1*n0+.05*P[:,1]))<.07; tf-=.07*wr*np.isin(names,('shin','heel','ank'))*SM(20,30,P[:,2]); col=ramp(tone(tf,7,.40),CLOTH); ink=np.maximum(.85*lid,.70*g_(gap+.1*n2,.6)*SM(-.01,.11,-cv+.02*n1)); ink=np.maximum(ink,.6*SM(.42,1.1,-cv)); col=mix(col,INK,.5*SM(2.5,.0,P[:,2])); ic=INK
    elif g.name=='Spikes':
        e=N@nz(A([0,-.35,.9])); tb=.30+.40*l+.26*(ao-.6)+.14*g_(e-.55,.3)-.16*SM(.32,.12,s)+.05*SM(.4,.9,s)+.03*strokes(P,N,(1,.2,.4),5,2)+.03*n1; tb=np.where(g_(np.sin(s*30+1.5*n0)-1,.06)>.5,tb-.025,tb); col=ramp(tone(tb,7,.40),BONE)*A([[.94,.935,.92]]); ink=np.maximum(ink,.85*SM(1.1,.25,x+.12*n2)); ic=BINK
    else:
        X=np.abs(P[:,0]); Z=P[:,2]; to=mats=='tooth'; no=mats=='nose'; tb=.40+.38*l+.34*(ao-.62)+.15*vex-.13*cave+.018*n0+.018*strokes(P,N,(.12,.1,1),4,2)-.12*SM(-.05,-.6,N[:,2]); pt=SM(.6,1.4,n3+.3*n0); tb-=.022*pt; tb-=.16*SM(10,17.5,X)*SM(-.9,-.1,N[:,1])*(~to)
        if g.name=='Skull':
            rg=SM(.4,-.7,M.RIM(X,Z))*(~no)*(P[:,1]<M.fr(X,Z)+5); tb-=.20*rg; tb+=.09*g_(M.RIM(X,Z)-.7,.7)*SM(400,406,Z)*(~no)
            tb-=.24*SM(3.4,2.0,-M.OP(X,Z)+.25*n1)*(~no)*SM(388,398,Z)
            ck=SM(396,391,Z)*SM(4,9,X)*(~to)*(~no); tb-=.12*ck; tb=np.where(no,tb+.13*SM(.95,.70,X/np.interp(P[:,1],[-98,-62,-46],[.25,1.1,1.25]))*SM(.1,.6,N[:,2])-.09*SM(1.0,1.5,X/np.interp(P[:,1],[-98,-62,-46],[.25,1.1,1.25]))-.12*SM(.1,-.6,N[:,2])-.05*SM(-60,-42,P[:,1]),tb)
        else: tb-=.05*SM(372,380,Z)*(~to)-.05*SM(370,364,Z)
        col=ramp(tone(tb,8,.42),BONE)
        if to.any(): up=np.char.startswith(names[to],'tu'); gum=np.where(up,M.SIL(X[to],Z[to]),0); col[to]=ramp(tone(tb[to]+.03-.10*cave[to]-.14*SM(5,11,X[to]),6),TOOTH)
        fr_=SM(.0,.35,-N[:,1])*(~to)*(P[:,1]<M.fr(X,Z)+6); pp=np.stack([X,Z],-1)
        for pts,w,k_ in MARK:
            pl=curve(pts,5); e=np.minimum(np.linalg.norm(pp-pl[0],axis=1),np.linalg.norm(pp-pl[-1],axis=1)); f=poly2(pp,pl); ink=np.maximum(ink,k_*g_(f+.06*n2,w*(.35+.65*SM(0,3,e)))*fr_*(~no))
        cw=np.interp(Z,[377,383,389,391.5,392.4],[.3,.75,.85,.6,.25]); ink=np.maximum(ink,.96*SM(1.35,.75,np.abs(poly2(pp,curve(CHEEK,6)))/cw)*(~to)*(~no)*SM(.0,.3,-N[:,1]+.3))
        up=g.name=='Skull'; gm=gums(X,Z,M.UT if up else M.LT,up); fz=((Z<391)if up else(Z>371))&(X<13.5)&(~no)&(~to)&(P[:,1]<M.fr(X,np.minimum(Z,383.))+3); lid=np.where(fz,g_(gm-.05+.08*n2,.30)*(1 if up else .95),lid)
        ink=np.maximum(ink,.95*lid*np.where(no,.0,1)*np.where(to|(np.minimum(X,99)<13)&(Z<397.5),1,.30)); ink=np.maximum(ink,np.where(to,.35,.50)*SM(.55,1.3,-cv)*(~no)); ink=np.maximum(ink,.8*SM(.55,.1,x+.1*n2)*(~to))
        for j,p in cu: k=SM(.62,.30,C[:,j]); col=mix(col,A([[9,8,9.]]),k); ink*=1-k
        dk=mats=='dark'
        if dk.any(): col[dk]=A([[10,9,10.]]); ink[dk]=0
        ic=BINK
    k=np.clip(ink,0,1)[:,None]; return col*(1-k)+ic*k
if __name__=='__main__':
    c,gn=sys.argv[1:3]; g=[q for q in M.G if q.name==gn][0]; n=f'{c}_{gn}'; Z=np.load(W+n+'_probe.npz'); m=Z['m']; R=m.shape[0]; ao=np.load(W+f'ao_{n}.npy'); yy,xx=np.where(m)
    full=m if R==1024 else m.reshape(1024,2,1024,2).all((1,3)); ii=edt(~full,return_distances=False,return_indices=True); ao=ao[ii[0],ii[1]]; ao=gf(ao*full,1.)/np.maximum(gf(full*1.,1.),1e-3)*full+ao*(~full); ao=ao[ii[0],ii[1]]; a=mc(ao,[(yy+.5)*1024/R-.5,(xx+.5)*1024/R-.5],order=1,mode='nearest')
    F=[Z[k_] for k_ in('P','N','pid','d','d2','d3','C','curv','x','s')]; B=300000; col=np.concatenate([job(g,[f_[i:i+B] for f_ in F],a[i:i+B]) for i in range(0,len(a),B)]); assert np.isfinite(col).all()
    im=np.zeros((R,R,3)); im[m]=np.clip(col,0,255); ix=edt(~m,return_distances=False,return_indices=True); im=im[ix[0],ix[1]]; os.makedirs(TX,exist_ok=True); Image.fromarray(im[::-1].round().astype(np.uint8)).save(TX+f'{M.NAME}_{gn}_Color.png'); print(n,'painted',round(m.mean(),2),flush=True)
