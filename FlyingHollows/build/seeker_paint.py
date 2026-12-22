from paint import *; import seeker as M, wing
HIDE=[(16,17,21),(38,41,49),(58,62,71),(76,81,91),(92,98,108),(110,117,127),(134,141,150)]; FOOT=[(18,17,19),(40,39,41),(62,61,64),(84,83,84),(108,106,107),(140,138,138)]; SKIN=[(22,24,30),(46,50,58),(66,71,80),(82,88,97),(96,104,112),(110,118,126),(126,134,141)]
F=M.F; q=lambda *p:[F(*a) for a in p]
CR=[(crack(1,(.3,194),(-.2,189),.05,5),.30),(crack(2,(8.2,187.5),(11.2,183.6),.08,5),.24),(crack(4,(-9.4,187),(-11.4,184.2),.08,5),.24),(crack(5,(-5.5,184.5),(-2.2,181.2),.06,5),.20),(crack(3,(4.6,184.8),(2.6,181.6),.06,5),.18),(crack(6,(2.0,150),(2.5,145.5),.05,5),.18)]
PLATE=A([(-19,186.5),(-24.6,184),(-26,181.4),(-24.4,179.6),(-21.6,178),(-20.8,174.5),(-21.8,171.4),(-19.5,167.8),(-15.5,166.6)])
WL=[(q(a,b,c),w) for a,b,c,w in(((430,240),(350,205),(300,190),.55),((420,232),(330,170),(262,150),.45),((400,262),(320,300),(262,318),.5),((420,285),(360,320),(330,352),.42),((470,300),(480,400),(505,470),.5),((440,330),(425,400),(418,455),.45),((250,160),(215,168),(190,172),.35),((520,430),(560,480),(585,520),.45))]
def cere(P): return np.abs(P[:,0])*.92+(P[:,2]-173)                                                                # the horny sheath of the beak starts in a peak between the eyes
def paint(T,k,g):
    P,N=T.P,T.N; ax=np.abs(P[:,0]); p2=np.stack([ax,P[:,2]],-1)
    if k=='hide':
        am=1-.65*SM(26,38,ax)*SM(140,150,P[:,2]); T.c1=T.c1*am; T.c2=T.c2*am; T.c3=T.c3*am; t=tone(T,LS,.43); fl=np.stack([np.sign(P[:,0]+1e-6)*(.25+0*ax),0*ax,-np.ones(T.n)],-1); arm=SM(24,34,ax)*SM(140,150,P[:,2]); t=t+.030*brush(T,fl,1.7,10)
        # light planes either side of the hole and on the drumsticks, as drawn
        pl=SM(.6,-.6,np.abs(ax-15.5-.10*(P[:,2]-140))-4.2+.8*noise(P,4,2))*SM(124,134,P[:,2])*SM(163,152,P[:,2])*(N[:,1]<-.2); t=t+.12*pl; th=SM(1,-1,np.hypot((ax-20.5)/4.2,(P[:,2]-104)/9.5)*4-4+.7*noise(P,3,1))*(N[:,1]<0); t=t+.07*th
        t=t-.13*SM(28,44,ax)*SM(130,140,P[:,2])-.10*SM(.2,.9,N[:,1])-.05*SM(104,92,P[:,2])*(ax<14); c=ramp(cel(t,6,.20,.80),HIDE)
        ft=SM(88,82,P[:,2]+.8*noise(P,3,1))*(ax>8); f=tone(T,LA,.50,.26,.30,.16,.16,.05); sc=np.abs(np.sin(P[:,2]*2.3+1.1*noise(P,2.6,1)))**.5; f=f-.12*(1-sc)*(N[:,1]<.2)-.05*SM(.4,1.4,noise(P,1.5,3)); a=ft[:,None]; c=c*(1-a)+ramp(cel(f,6,.3,.7),FOOT)*a
        c=over(c,INK,.85*creases(T,.13,.28)); wb=cKDTree(np.concatenate([dense3(M.W1[x]) for x in('f1','f2','f3')])).query(P,workers=4)[0]
        rr=M.bore(P)
        for ln,w in((q((640,500),(655,560),(690,632)),.5),(q((672,470),(688,520),(684,548)),.42),(q((612,440),(585,452),(552,470)),.45),(q((618,470),(606,500),(618,540)),.45),(q((650,650),(664,690),(690,722)),.55)): c=over(c,INK,.72*stroke(p2,ln,w,(.45,1.))*(N[:,1]<.1))
        for i in range(15):                                                                                          # sparse feather nicks
            r=np.random.RandomState(40+i); a0=A([r.uniform(2,23),r.uniform(98,160)]); c=over(c,(34,36,43),.55*stroke(p2,[a0,a0+[r.uniform(.4,1.4),-2.4],a0+[r.uniform(.2,1.2),-r.uniform(4,6.5)]],.24,(.5,1.)))
        return bore_ring(T,rr,c)
    if k=='tuft': t=.50+.2*(N@LS)+.2*(T.ao-.7)-.25*SM(.25,0,T.s)+.06*np.sin(T.u*25); return over(ramp(cel(t,5),HIDE),INK,.6*SM(.86,1,T.s))
    if k=='skin':
        if g=='Tail':
            z=np.minimum(P[:,2],101.9); t=.52+.13*SM(100,20,z)+.16*(T.ao-.8)+.05*noise(P,11,0); fan=noise(np.stack([P[:,0]/np.maximum(108-z,6)*60,z*.05,0*z],-1),2.,2); t=t+.06*fan-.10*G(ax-13.6*((102-z)/76)**.9,1.9)-.12*G(P[:,0],2.6)-.10*G(ax-26*((102-z)/66)**.95,1.6); c=ramp(cel(t,6,.3,.7),SKIN)
            for ln in(((4,86),(8,60),(9.5,40)),((3,70),(5,40),(4.6,20)),((12,70),(18.5,52),(21,42))): c=over(c,INK,.55*stroke(p2,ln,.42,(.5,1.)))
            return over(c,INK,.92*SM(.36,.14,T.s))
        return skin2(T,M.W1,SKIN,F(462,232),WL)
    if k=='rib': t=.36+.20*(N@LA)+.2*(T.ao-.75)+.04*noise(P,3,1); return ramp(cel(t,5,.3,.7),HIDE)
    if k=='claw': return horn(T)
    if k=='maw': return maw(T)
    if k=='tooth': return ramp(.74+.2*(N@LA)+.3*(T.ao-.75)-.25*SM(.3,0,T.s),BONE)
    if k=='bone':
        c=bone(T,CR if g=='Skull' else [])
        if g=='Skull':
            e=ell(np.stack([ax,P[:,1],P[:,2]],-1).astype('f'),M.SOCK[0],M.SOCK[1],M.SR); hole=SM(.75,-.35,e); dp=SM(-5.5,.2,e-0*e); c=over(c,SOCKET,hole); 
            back=T.N@nrm(A([0,-.4,.9])); c=over(c,(66,54,47),.45*hole*SM(.2,.8,back)); c=over(c,(140,117,88),.50*G(e-1.7,1.1)); c=over(c,INK,.9*G(e-.65,.34))
            n=ell(np.stack([ax,P[:,1],P[:,2]],-1).astype('f'),*M.NOS); c=over(c,SOCKET,SM(.4,-.1,n)); c=over(c,(130,112,95),.45*G(n-1.2,.7))
            d=cere(P); fr=(P[:,1]<-38); c=c*(1-(.07*SM(0,-3,d)*fr)[:,None]*A([.7,1,1.6])); c=over(c,(70,56,47),.80*G(d+.5*noise(P,3,1),.42)*fr*SM(14.5,12,ax)*SM(157,159,P[:,2]))
            c=c*(1-(SM(.35,.8,np.abs(N[:,0]))*fr*SM(1,-2,d))[:,None]*A([.13,.16,.21])); tip=SM(156,141,P[:,2])*(P[:,1]<-48); c=c*(1-.30*tip[:,None]*A([.8,1,1.15]))
            y2=np.stack([P[:,1],P[:,2]],-1); pc=curve(PLATE,.2); e=pc[np.clip(np.searchsorted(-pc[:,1],-P[:,2]),0,len(pc)-1),0]; ins=SM(-.6,.6,P[:,1]-e)*SM(165.5,167.5,P[:,2])*SM(187.5,185,P[:,2])*(ax>6)*(P[:,1]<2)      # temple plate
            c=c*(1-ins[:,None]*A([.10,.14,.22])); c=over(c,(70,56,46),.85*stroke(y2,PLATE,.36,(.12,1.))*(ax>6))
            c=over(c,(104,86,70),.7*stroke(y2,[(-40.5,176),(-39,171.5),(-40.5,167),(-38.5,163),(-35.5,161)],.26,(.4,1.))*(ax>5))
            c=over(c,(120,102,84),.6*stroke(y2,[(-33,184),(-28,186.6),(-23,187.4)],.22,(.5,1.))*(ax>5))
        else: c=over(c,(96,80,68),.5*stroke(np.stack([P[:,1],P[:,2]],-1),[(-44,144),(-34,148),(-24,152.5)],.45))
        return c
