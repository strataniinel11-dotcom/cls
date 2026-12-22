from paint import *; import drifter as M
BELLY=[(22,19,31),(43,40,55),(63,60,78),(83,78,99),(101,95,117),(120,113,135),(146,140,160)]; MAUVE=[(22,19,30),(41,37,51),(59,54,72),(76,69,91),(91,83,107),(107,98,123),(130,120,145)]
BACK=[(18,18,31),(34,34,52),(49,48,71),(64,63,89),(80,79,107),(99,98,128),(132,131,160)]; INK3=(17,14,22); DARK=(46,37,35)
g=lambda *p:[((c[0]/5+2)*4,(c[1]/5-5)*4) for c in p]; F=lambda *p:[M.F(*a) for a in g(*p)]
SIDE=F((546,268),(551,330),(566,400),(600,465),(648,545),(686,625),(706,712)); CRE=[(F((540,350),(490,362),(436,382)),.40),(F((548,395),(512,418),(482,444)),.36),(F((566,498),(536,532),(512,564)),.42),(F((530,315),(470,322),(420,336)),.30),(F((400,400),(360,420),(300,428)),.26),(F((640,640),(632,680),(612,712)),.40),(F((672,660),(664,700),(660,720)),.36)]
CR=[(crack(3,(-17.5,253),(-20.0,246.2),.10,7),.30),(crack(4,(-19.2,249.6),(-17.4,248.2),.10,4),.2),(crack(5,(20.8,252.6),(16.8,246),.12,7),.30),(crack(6,(18.4,248.6),(20.6,247.6),.10,4),.2),(crack(8,(.2,245.5),(-.2,234.5),.035,8),.24),(crack(9,(-33.5,241),(-36.8,236.8),.1,5),.24),(crack(10,(34,241.2),(36.0,237.2),.1,5),.22),(crack(11,(5.0,246.5),(4.2,242),.05,4),.16)]
TI=cKDTree(np.random.RandomState(5).rand(900,3)*[300,70,150]+[-150,-30,115])
def paint(T,k,gp):
    P,N=T.P,T.N; ax=np.abs(P[:,0]); p2=np.stack([ax,P[:,2]],-1); z=P[:,2]
    if k in('slick',):
        L=M.lead(P[:,0],z); L=np.where(z<150,60,L); front=SM(.15,-.25,N[:,1]); fw=SM(1.,-1.,P[:,1]-M.bow(P[:,0],z)-3.2*SM(3,16,L)*SM(0,8,-M.D2(P[:,0],z))); wk=SM(48,60,ax); front=front*(1-wk)+fw*wk; wing=SM(38,54,ax)*SM(140,150,z); lw=5.0+3.4*SM(110,45,ax)-2.0*SM(110,150,ax); band=SM(lw+.4,lw-.4,L); bandl=G(L-lw,.50)*SM(34,46,ax)*SM(152,140,ax)
        t=tone(T,nrm(A([-.16,-.45,.88])),.42,.24,.34,.12,.16,.16,.030)
        out=nrm(np.stack([P[:,0],0*z,z-250],-1)); t=t+.035*brush(T,out,2.0,12)*(1-band)
        t=t+front*wing*(1-band)*(.13*SM(12,40,L)-.13*SM(lw+9,lw,L)-.07*SM(66,48,ax)); t=t+.13*band*G(L-lw*.52,1.3)*SM(-.5,.3,N[:,2])*SM(36,50,ax)
        # light and dark planes of the belly
        pl=SM(.8,-.8,np.abs(ax-(24-.10*(200-z)))-4.6+.8*noise(P,5,2))*SM(168,176,z)*SM(205,196,z)*front; t=t+.05*pl; w=np.interp(z,[2,45,105,140,170],[1,2,4,9,13]); ctr=SM(1.0,.75,np.abs(P[:,0]+w*.28)/np.maximum(w,.5))*front*SM(170,150,z); t=t+.09*ctr-.05*(1-ctr)*SM(172,150,z)*(ax<20)
        t=t-.30*np.exp(-(np.hypot(ax/15,(z-219)/8.5))**2.6)*front*(ax<30)
        t=t-.10*front*wing-.09*band*SM(36,50,ax)-.03-.05*front*wing; t=np.where(N[:,1]>.1,t+.05,t); tt=cel(t,6,.24,.76); m=(front*wing*(1-band)*.85)[:,None]; bk=np.clip(1-front+band*SM(36,50,ax)+SM(238,246,z),0,1)[:,None]; c=ramp(tt,BELLY)*(1-m)+ramp(tt,MAUVE)*m; c=c*(1-bk)+ramp(tt,BACK)*bk
        f=front*(N[:,1]<.2)
        for sx,sz,a,b in((91.7,201.5,5.2,2.3),):
            e=np.hypot((ax-sx)*.98+(z-sz)*.2,((z-sz)-(ax-sx)*.2)*a/b)/a; c=over(c,(52,45,60),.55*SM(1.15,.75,e)*f)
        c=over(c,INK3,.85*bandl*f); c=over(c,INK3,.80*creases(T,.11,.26)*(1-SM(50,60,ax)*SM(16,12,L))*(1-front*SM(3.2,1.8,np.min([M.poly_d(ax,z,ln) for ln in M.GC],0))))
        for ln in M.GC: c=over(c,INK3,.90*stroke(p2,ln,.46,(.45,.6))*f); c=over(c,(132,125,148),.40*stroke(p2+[0,1.9],ln,.55,(.5,1.))*f)
        c=over(c,INK3,.85*stroke(p2,SIDE,.62,(.25,1.))*f)
        for ln,w in CRE: c=over(c,INK3,.62*stroke(p2,ln,w,(.5,1.))*f)
        d,i=TI.query(P,workers=4); r=.24+.42*((i*7919)%100/100)**2; up=np.clip((1-front)+band,0,1); c=over(c,(178,184,222),.80*SM(r+.12,r-.1,d)*up*((i%5)<3)*SM(130,150,z))
        for px,pz,pr in((34,232,3.2),(52,222,1.9),(24,246,2.0),(70,213,1.6)): e=np.hypot(ax-px,z-pz)/pr; b=(N[:,1]>0); c=over(c,(32,31,50),.70*SM(1.0,.6,e)*b); c=over(c,(140,142,176),.45*G(e-1.18,.12)*b*SM(-.3,.6,(pz-z)/pr))
        s=M.eyeS(np.stack([ax,P[:,1],z],-1)); c=over(c,DARK,SM(3.2,1.6,s)*(P[:,1]<-6)*(z>228)); c=over(c,INK3,.9*SM(1.4,.2,M.D2(P[:,0],z)*0+9)*0)
        return bore_ring(T,M.bore(P),c,dark=(18,15,24),deep=(45,41,56),w=1.25)
    if k=='tent':
        t=.40+.24*(N@nrm(A([-.5,-.5,.6])))+.10*G(((T.u-.62+.5)%1-.5),.08)*SM(1,.8,T.s)+.03*noise(P,4,1)+.16*(T.ao-.8)-.12*SM(.12,0,T.s)-.10*SM(.7,1,T.s); return ramp(cel(t,6,.24,.76),BELLY)
    if k=='fin': t=.40+.22*(N@LS)+.05*brush(T,A([0,.8,-.6])*np.ones((T.n,1)),1.4,6)+.2*(T.ao-.75)-.12*SM(.75,1,T.s); return ramp(cel(t,6,.24,.76),BACK)
    if k=='fang':
        big=T.tag==0; t=.60+.24*(N@LA)+.30*(T.ao-.72)-.22*SM(.16,.0,T.s)+.03*brush(T,A([0,0,1.])*np.ones((T.n,1)),1.2,7)-.06*SM(.75,1,T.s); return over(ramp(cel(t,6,.3,.7),BONE),INK,.75*SM(.05,.015,T.s))
    if k=='bone':
        c=bone(T,CR,b=.50); s=M.eyeS(np.stack([ax,P[:,1],z],-1)); m=-M.M2(P[:,0],z); c=over(c,INK,.92*SM(.30,-.25,s)); c=over(c,(150,128,98),.55*G(s-1.5,1.0)); c=over(c,(150,128,100),.40*SM(3.2,.2,m)*SM(1,-6,z-238-.3*ax+8)); c=over(c,(60,48,40),.65*SM(.55,-.2,m))
        c=over(c,(110,90,70),.6*stroke(p2,[(33,232.8),(36,234.2),(35.4,236.2)],.26,(.4,1.))); return over(c,INK,.35*G(np.hypot((ax-18.6)/1.05,(z-229)*1.0)-5.0,.36)*SM(227,230,z)*(P[:,1]<-26))
