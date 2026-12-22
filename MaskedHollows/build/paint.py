"""Hand-paint style colour maps in the manner of the sheet. python paint.py <creature> <group>"""
import sys,importlib; from lib import *
TX=H+'/../textures/'
BONE=[(0,(32,23,16)),(.14,(72,58,44)),(.28,(110,94,74)),(.42,(146,128,103)),(.56,(175,157,129)),(.70,(200,184,155)),(.84,(221,208,180)),(1,(240,231,209))]
TOOTH=[(0,(52,42,32)),(.3,(140,124,102)),(.6,(200,188,164)),(.85,(232,224,204)),(1,(246,241,228))]
SKIN=dict(sentinel=[(0,(19,18,24)),(.2,(34,35,48)),(.42,(51,53,71)),(.62,(68,71,92)),(.82,(90,94,115)),(1,(120,124,142))],
 beastmast=[(0,(19,21,19)),(.2,(36,42,37)),(.42,(56,64,57)),(.62,(77,86,77)),(.82,(100,109,97)),(1,(128,136,121))],
 jestermask=[(0,(23,18,31)),(.2,(41,34,55)),(.42,(61,51,80)),(.62,(82,70,104)),(.82,(107,93,127)),(1,(140,125,154))],
 brute=[(0,(24,21,20)),(.2,(45,42,41)),(.42,(66,62,61)),(.62,(87,82,80)),(.82,(111,104,99)),(1,(140,132,124))])
INK=dict(sentinel=(27,23,27),beastmast=(26,24,20),jestermask=(28,21,30),brute=(28,23,22))
g_=lambda d,w:np.exp(-np.clip(np.abs(d)/w,0,9)**2)
tone=lambda t,n=7,s=.36:.38*cel(np.clip(t,0,1),n,s)+.62*np.clip(t,0,1)
def job(c,M,g,q,ao):
    P,N,pid,d,d2,d3,C,cv,x,s=q; P=P.astype(float); N=N.astype(float); mats=A([p.mat for p in g.parts])[pid]; flesh=mats=='flesh'; Q=P if g.warp is None else g.warp(P); J=M.INKK if hasattr(M,'INKK') else 1.
    n0,n1,n2,n3=noise(P,13,0),noise(P,5,1),noise(P,1.8,2),noise(P,8,3); NL=N*A([1,1,1.]); NL[:,1]=-np.sqrt(N[:,1]**2+.02); l=light(nz(NL+.05*np.stack([n0,n1,n3],-1)),(0,-.52,.80),.4)*SM(1.6,-.6,N[:,1])**.35; vex=SM(.10,.65,cv); cave=SM(.10,.75,-cv); near=SM(5.5,.3,x)*np.where((mats=='horn')&(g.name=='Head'),.3,1); st=strokes(P,N,(.12,.1,1),4,2); ink=np.zeros(len(P)); cu=[i for i,p in enumerate(g.parts) if p.op!='+']
    # bone
    tb=.22+.50*l+.46*(ao-.60)+.20*vex-.24*cave-.09*near*(x>.0)+.010*n0+.032*st-.10*SM(-.1,-.7,N[:,2])+.05*np.clip(n1,0,1)
    pt=SM(.5,1.3,n3+.3*n0); tb=tb-.02*pt; h=s>=0; tb=np.where(h,tb-.07*SM(.30,.0,s)+.07*SM(.45,.95,s)+.035*np.sin(s*46+2*n0)*SM(.8,.2,s)*(mats=='horn'),tb); cb=ramp(tone(tb,7),BONE)
    # skin: every muscle carries its own light, sinew streaks over it
    gap=d3-d; tf=.16+.46*l+.40*(ao-.62)+.25*SM(.3,5.5,gap)*SM(-.35,.5,N[:,2]+.35*(-N[:,1]))+.12*vex-.22*cave-.20*near+.045*n0+.055*st+.03*n1; cf=ramp(tone(tf,7,.42),SKIN[c])
    if c=='brute': cf=mix(cf,A([1.05,.99,.95])*cf,SM(.2,1.2,n3)*.6); vn=np.abs(noise(P+.5*np.stack([n2,n1,n2],-1),8,2)+.1); cf=mix(cf,ramp(tone(tf-.17,7),SKIN[c]),.75*g_(vn,.05)*SM(.2,.9,noise(P,17,1)))      # cracked hide
    col=np.where(flesh[:,None],cf,cb)
    to=mats=='tooth'
    if to.any(): col[to]=ramp(tone(tb[to]+.20-.12*cave[to]-.16*SM(.25,0,np.where(s[to]<0,1,s[to])),6),TOOTH)
    ri=mats=='rib'
    if ri.any(): col[ri]=mix(ramp(tone(tb[ri]+.02,6),BONE),A([[150,128,142]]),np.full(ri.sum(),.38))
    cl=mats=='claw'
    if cl.any(): col[cl]=ramp(tone(tb[cl]-.05,6),BONE)
    # painted markings
    for vw,_,pts,w in getattr(M,'MARKS',[]):
        if g.name!='Flesh': break
        pl=A([M.MF(u,v) for u,v in pts]); pp=np.stack([np.abs(Q[:,0]),Q[:,2]],-1); f=poly2(pp,pl); e=np.minimum(np.linalg.norm(pp-pl[0],axis=1),np.linalg.norm(pp-pl[-1],axis=1)); k=SM(.25,-.25,f-w*SM(-.3,3.5,e)-.12*n2)*SM(.05,.3,-N[:,1]); col=mix(col,ramp(tone(tb-.02,6),BONE)*A([.93,.88,.93]),k*.82)
    # ink
    lid=g_((d2-d)+.10*n2,.50)*(d2-d<4); ink=np.maximum(ink,.95*lid*np.where(ri,.45,1)); ink=np.maximum(ink,np.where(flesh,.80*g_(gap+.10*n2,.62)*SM(-.01,.11,-cv+.02*n1),.50*SM(.42,1.1,-cv)))
    if flesh.any():           # sinew: long thin lines running down the muscles
        sv=strokes(P,N,(.10,.12,1),9,1); ink=np.maximum(ink,.42*flesh*g_(sv-.18,.055)*SM(.05,.6,noise(P,12,2))*SM(.5,1.6,gap)*SM(9,14,np.abs(Q[:,0])))
    ink=np.maximum(ink,.95*SM(.95,.25,x+.12*n2)*np.where((mats=='horn')&(g.name=='Head'),.25,1))
    if (~flesh).any() and g.name in('Armor','Head','Fists'):
        big=np.isin(mats,['bone']); cr=np.abs(noise(P+1.5*np.stack([n2,n2,n2],-1)*.12,14,1)+.15); ms=SM(.95,1.35,noise(P,13,3)); ink=np.maximum(ink,.55*big*g_(cr,.014)*ms*SM(.55,.15,np.abs(cv)))      # hairline cracks
    if hasattr(M,'LINES') and g.name in M.LINES:
        for pts,w,k_ in M.LINES[g.name]: pl=A(pts); pp=np.stack([np.abs(Q[:,0]),Q[:,2]],-1); e=np.minimum(np.linalg.norm(pp-pl[0],axis=1),np.linalg.norm(pp-pl[-1],axis=1)); f=onsurf(lambda a,b:poly2(np.stack([a,b],-1),pl),pp[:,0],pp[:,1],N*np.stack([np.sign(Q[:,0]+1e-9),0*n0+1,0*n0+1],-1),0,2,.35); ink=np.maximum(ink,k_*g_(f+.08*n2,w*(.35+.65*SM(0,4,e)))*SM(.0,.25,-N[:,1]))
    ic=np.where((flesh)[:,None],A([INK[c]])*1.,A([[38,28,21.]])); k=np.clip(ink,0,1)[:,None]; col=col*(1-k)+ic*k
    # openings
    if g.name=='Head' and hasattr(M,'RIM') and hasattr(M,'EYE'):          # the soft hollow round each eye
        ax=np.abs(Q[:,0]); rg=SM(.3,-.6,M.RIM(ax,Q[:,2]))*SM(.35,.8,M.EYE(ax,Q[:,2]))*(~flesh)*SM(-.1,.3,-N[:,1])*(Q[:,1]<M.fr(ax,Q[:,2])+5); col=mix(col,ramp(tone(.30+.22*l+.05*n1,5),BONE),.85*rg)
    for j,i in enumerate(cu):
        p=g.parts[i]
        if p.mat=='dark': k=SM(.42,.10,C[:,j]); base=A([[31,25,22.]])*(.72+.55*l+.5*(ao-.3))[:,None] if g.name in('Head','Jaw') else A([[44,38,38.]])*(.55+.45*l+.6*ao)[:,None]; col=mix(col,base,k); col=mix(col,A([INK[c]])*1.,.8*g_(C[:,j]-.40,.30)*(C[:,j]<2))
        elif p.mat=='same': col=mix(col,A([INK[c]])*1.,.92*SM(.40,.06,C[:,j]))
    dk=mats=='dark'
    if dk.any(): col[dk]=A([[24,18,16.]])*(.8+.5*l[dk])[:,None]
    gl=mats=='glow'
    if gl.any(): e=np.clip(-N[gl][:,1],0,1); col[gl]=ramp(e,[(0,(90,14,12)),(.5,(170,34,26)),(.85,(226,72,52)),(1,(255,140,104))])
    if hasattr(M,'EXTRA'): col=M.EXTRA(g.name,col,Q,P,N,dict(mats=mats,ao=ao,l=l,n0=n0,n1=n1,n2=n2,x=x,cv=cv))
    return col
if __name__=='__main__':
    c,gn=sys.argv[1:3]; M=importlib.import_module(c); g=[q for q in M.G if q.name==gn][0]; n=f'{c}_{gn}'; Z=np.load(W+n+'_probe.npz'); m=Z['m']; R=m.shape[0]; ao=np.load(W+f'ao_{n}.npy'); k=1024*R//1024//1024 or 1; yy,xx=np.where(m)
    cov=np.zeros((1024,1024),bool); cov[(yy*1024//R),(xx*1024//R)]=True; hole_=np.zeros_like(cov); f=~m; import skimage.morphology as mo; full=m if R==1024 else m.reshape(1024,2,1024,2).all((1,3)); ii=edt(~full,return_distances=False,return_indices=True); ao=ao[ii[0],ii[1]]; ao=gf(ao*full,1.)/np.maximum(gf(full*1.,1.),1e-3)*full+ao*(~full); ao=ao[ii[0],ii[1]]; a=mc(ao,[(yy+.5)*1024/R-.5,(xx+.5)*1024/R-.5],order=1,mode='nearest')
    F=[Z[k_] for k_ in('P','N','pid','d','d2','d3','C','curv','x','s')]; B=300000; col=np.concatenate([job(c,M,g,[f_[i:i+B] for f_ in F],a[i:i+B]) for i in range(0,len(a),B)]); assert np.isfinite(col).all()
    im=np.zeros((R,R,3)); im[m]=np.clip(col,0,255); ix=edt(~m,return_distances=False,return_indices=True); im=im[ix[0],ix[1]]
    os.makedirs(TX,exist_ok=True); Image.fromarray(im[::-1].round().astype(np.uint8)).save(TX+f'{M.NAME}_{gn}_Color.png'); print(n,'painted',round(m.mean(),2),flush=True)
