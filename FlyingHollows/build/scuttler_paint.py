from paint import *; import scuttler as M
SHELL=[(13,20,25),(26,38,45),(39,56,62),(51,73,78),(68,95,98),(92,121,121),(130,155,153)]; DEEP=[(12,17,22),(22,32,39),(33,48,55),(44,62,69),(57,78,84),(76,98,102),(104,126,128)]
CLAWS=[(14,18,22),(30,39,45),(46,58,64),(62,78,83),(86,102,105),(120,136,136)]; GLASS=[(71,72,78),(99,102,107),(125,129,134),(143,147,152),(158,162,166),(175,179,183)]
F=M.F; q=lambda *p:[F(*a) for a in p]; INK2=(12,15,19)
def jag(r,pts,n,w): return np.concatenate([crack(r+i,a,b,w,n)[:-1] for i,(a,b) in enumerate(zip(pts[:-1],pts[1:]))]+[A(pts[-1:],float)])
CR=[(jag(5,[(0,172),(.2,160),(-.1,146.4)],8,.035),.30),(crack(2,(-4.3,155.2),(-1.3,152.2),.10,5),.24),(crack(3,(1.2,152.0),(4.5,155.6),.10,5),.24),(crack(4,(.3,159.6),(2.8,161.4),.10,4),.18)]
LIP=[(0,146.4),(4.2,144.3),(7.4,144.2),(9.2,141.6),(9.4,138.0),(8.2,134)]
def shell(T,b=.42,pal=SHELL):
    t=tone(T,nrm(A([-.10,-.45,.88])),b,.34,.30,.14,.16,.14,.030); g=SM(.80,.93,T.N@nrm(A([-.34,-.52,.78])))*SM(.4,-.6,noise(T.P,5,2)); return t+.05*brush(T,A([0,0,1.])*np.ones((T.n,1)),1.8,7)*.5+.10*g
def paint(T,k,g):
    P,N=T.P,T.N; ax=np.abs(P[:,0]); p2=np.stack([ax,P[:,2]],-1)
    if k=='chitin':
        if g=='Abdomen':
            zz=P[:,2]-.0105*ax**2+.05*(P[:,1]-M.ay(P[:,2])); up=np.min([np.where(zz<b,b-zz,99) for b in M.BANDS],0); lo=np.min([np.where(zz>=b,zz-b,99) for b in M.BANDS],0)
            ph=np.arctan2(P[:,0],-(P[:,1]-M.ay(P[:,2]))); t=tone(T,nrm(A([-.34,-.80,.42])),.25,.36,.26,.12,.12,.10,.03)-.13*np.exp(-up/1.5)+.07*np.exp(-lo/3.)*(lo<20)
            for c0,w0,a0 in((0,.40,.12),(.66,.09,.09),(1.35,.10,.06),(2.7,.35,.08)): t=t+a0*SM(.07,-.05,np.abs(ph-c0-.05*noise(P,5,2))-w0)*SM(20,38,P[:,2])*SM(.4,1.8,up)
            c=ramp(cel(t,6,.2,.8),SHELL); return over(over(c,INK2,.92*np.exp(-(up/.55)**2)),INK2,.7*np.exp(-(lo/.35)**2))
        y=P[:,1]; e=6+3.2*np.cos((P[:,2]-104)*.21)+.35*ax; col=SM(1.2,.2,ell(P.astype('f')*A([1,1,1],'f'),(0,0,147.5),(20.6,9.5,18.2)))*SM(134,138,P[:,2])*SM(6,3,y); sad=SM(-.6,.6,y-e+3.4)*(1-col)*SM(101.5,103,P[:,2]); t=shell(T,.36)+.09*sad-.05*(1-sad); t=t-.12*SM(100,90,P[:,2])-.10*col
        t=t+.10*SM(1,-1,np.hypot((ax-16.5)/4,(P[:,2]-119)/9)*4-4+noise(P,3,2))*(N[:,1]<-.2); r=np.hypot(ax/24.5,(y-1.5)/18.5); under=SM(.85,1.05,r)*G(P[:,2]-136.5+.14*y,1.7); t=t-.16*under
        a=sad[:,None]; tt=cel(t,6,.2,.8); c=ramp(tt,DEEP)*(1-a)+ramp(tt,SHELL)*a; c=over(c,INK2,.88*creases(T,.10,.24)); c=over(c,INK2,.80*G(y-e+3.6,.42)*SM(101,103,P[:,2]))
        for ln,w in(([(7.5,101.5),(12.6,104.8),(16.5,110.5)],.34),([(0,99.4),(6,100.2),(10.5,102.5)],.32),([(17.5,103),(14,100),(12.4,96.5)],.34)): c=over(c,INK2,.75*stroke(p2,ln,w,(.4,1.))*(N[:,1]<0))
        return bore_ring(T,M.bore(P),c,dark=(15,16,20),deep=(42,42,49))
    if k in('limb','joint'):
        root=(T.tag*0); t=.31+.25*(N@nrm(A([-.25,-.62,.74])))+.24*(T.ao-.66)+.045*noise(P,4,1)+.10*G(((T.u-.60+.5)%1-.5),.10)*(k=='limb')-.10*SM(.80,1.,T.s)*(k=='limb')+.06*G(T.s-.9,.04)
        c=ramp(cel(t,6,.2,.8),SHELL if k=='limb' else DEEP)
        return over(over(c,INK2,.85*SM(.955,.985,T.s)),INK2,.75*SM(.035,.012,T.s)) if k=='limb' else c
    if k=='spur': return horn(T,SHELL,4.,.36)
    if k=='claw': return horn(T,CLAWS,7.,.40)
    if k=='sting': return horn(T,CLAWS,5.,.38)
    if k=='tooth': return ramp(.60+.2*(N@LA)+.3*(T.ao-.75)-.25*SM(.3,0,T.s),BONE)
    if k=='eye':
        l=N@nrm(A([np.sign(P[:,0]).mean()*0-.22,-.72,.66])); hx=np.sin(P[:,2]*4.6)*np.sin((P[:,1]*1.0+ax*.8)*4.6+np.round(P[:,2]*4.6/np.pi)*1.57); t=.20+.26*np.clip(l,0,1)**2+.30*SM(.78,1.0,l)+.016*hx-.22*SM(.8,.35,T.ao)*0
        rim=ell(P*A([1,1,1]),A(M.EYE[0]),A(M.EYE[1]),M.ER) if 0 else 0; return ramp(cel(t,7,.3,.6),[(20,19,19),(42,41,42),(66,65,67),(92,91,93),(118,117,118),(146,145,145),(170,169,167)])
    if k=='bone':
        c=bone(T,CR if g=='Skull' else [],b=.48)
        if g=='Skull':
            fr=(P[:,1]<-20); c=over(c,INK,.80*stroke(p2,LIP,.34,(.10,1.))*fr); e=ell(np.stack([ax,P[:,1],P[:,2]],-1).astype('f'),M.EYE[0],M.EYE[1],M.ER); c=over(c,INK,.95*SM(1.05,.45,e)); c=over(c,(120,102,84),.35*G(e-1.9,.9))
            c=over(c,INK,.85*G(np.hypot(ax-8.2,np.hypot(P[:,1]+33,P[:,2]-162))-2.4,.55)*0+.0); y2=np.stack([P[:,1],P[:,2]],-1)
            c=over(c,(104,86,70),.7*stroke(y2,[(-26,165.5),(-20,167.5),(-12,165),(-7,160)],.26,(.4,1.))*(ax>8)); c=over(c,(104,86,70),.55*stroke(y2,[(-27,137.5),(-20,141.5),(-13,142),(-8,147)],.26,(.4,1.))*(ax>8))
        else: c=over(c,(104,84,66),.6*stroke(p2,[(12.6,138.2),(15.8,133.4),(14.4,127.8),(10.6,124)],.26,(.5,1.)))
        return c
    if k in('glass','vein'):
        if k=='vein': return ramp(.36+.3*(N@LA)+.10*SM(.3,1,T.s),[(26,26,30),(44,44,49),(66,67,72),(92,94,99)])
        h=int(round(T.tag.mean())) if T.tag.std()<.01 else None; o=np.zeros((T.n,3))
        for i,(ol,vs,rt) in enumerate(((M.FW,M.VF,(545,392)),(M.HW,M.VH,(530,430)))):
            s=T.tag==i
            if not s.any(): continue
            p=p2[s]; Q=P[s]; r=A(F(*rt)); d=p-r; R=np.hypot(*d.T); ph=np.arctan2(d[:,1],d[:,0]); lead=cKDTree(lin4(np.c_[A(q(*vs[0])),np.zeros((len(vs[0]),1))])[:,:2]).query(p)[0]
            t=.50+.16*SM(10,75,R)-.20*np.exp(-R/14)-.12*np.exp(-lead/3.5)+.05*noise(Q,14,0)+.04*noise(np.stack([ph*50,R*.05,0*R],-1),2.,1); vein=np.max([stroke(p,q(*v),.30,(.02,1.),False) for v in vs[1:]],0); near=np.max([stroke(p,q(*v),1.6,(.02,1.),False) for v in vs[1:]],0); t=t-.09*near*(1-vein)
            c=ramp(cel(t,6,.3,.6),GLASS); c=over(c,(44,45,50),.88*vein); c=over(c,(40,40,45),.80*np.exp(-(lead/1.5)**2)*SM(108,85,R)); o[s]=over(c,(24,24,28),.90*SM(1.0,.45,T.s[s]))
        return o
