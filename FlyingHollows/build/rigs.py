"""Skeletons. Points are sheet pixels, x > 0 is the creature's left. A bone: name, parent, head, tail, radius at both ends, spread.
Weights of all skin are one function of position, so meshes that share a border bend together there."""
from kit import *; import importlib
def B(name,parent,a,b,ra,rb=None): return dict(name=name,parent=parent,a=A(a,float)[:3],b=A(b,float)[:3],ra=float(ra),rb=float(ra if rb is None else rb))
def wingbones(w,parent,elbow):
    e=w['arm'][elbow]; s=w['arm'][0]; o=[B('WingUpper.L',parent,s,e,s[3]*.8,e[3]),B('WingLower.L','WingUpper.L',e,w['wrist'],e[3],w['wr'])]
    for i,k in enumerate(('f1','f2','f3')): q=w[k]; o+=[B(f'WingFinger{i+1}A.L','WingLower.L',q[0],q[1],q[0][3],q[1][3]),B(f'WingFinger{i+1}B.L',f'WingFinger{i+1}A.L',q[1],q[2],q[1][3],q[2][3])]
    return o
def seeker():
    M=importlib.import_module('seeker'); b=[B('Torso','Root',(0,0,106),(0,0,150),17,22),B('Head','Torso',(0,-8,166),(0,-24,176),12,17),B('Jaw','Head',(0,-12.5,160),(0,-48,145),3)]
    b+=wingbones(M.W1,'Torso',3)+[B('Thigh.L','Torso',(18,-1,106),(18.6,-3.5,91),8,5),B('Shin.L','Thigh.L',(18.6,-3.5,91),(17.6,0,77),4.5,3),B('Foot.L','Shin.L',(17.6,0,76),(22,-8,62),3,5),B('Tail1','Torso',(0,11,102),(0,14,62),5,14),B('Tail2','Tail1',(0,14,62),(0,17,4),14,8)]
    return dict(bones=b,fix=dict(Skull='Head',Jaw='Jaw'),only=dict(Tail=('Tail1','Tail2'),Wing='~Tail',Body='~Tail'),root=(0,0,128))
def scuttler():
    M=importlib.import_module('scuttler'); P=M.P3; b=[B('Thorax','Root',(0,2,98),(0,2,136),16,22),B('Head','Thorax',(0,-4,150),(0,-24,150),14),B('Mandible.L','Head',(10.4,-36.5,139.4),(10,-44.8,124),2),B('Abdomen1','Thorax',(0,5,88),(0,6,68),14,20),B('Abdomen2','Abdomen1',(0,7,62),(0,8,48),20,17),B('Abdomen3','Abdomen2',(0,9,42),(0,14,20),14,2)]
    b+=[B('Antenna1.L','Head',P(613,303,-33.5),P(575,211,-40),1.6),B('Antenna2.L','Antenna1.L',P(575,211,-40),P(484,160,-41),1.3),B('WingFore.L','Thorax',P(555,398,7.5),P(90,90,16),2),B('WingHind.L','Thorax',P(555,428,10.5),P(120,500,20),2)]
    for n,j in(('LegFront',[P(541,490,-8),P(428,573,-24),P(383,707,-31),P(360,800,-37)]),('LegMid',[P(560,562,-11),P(485,628,-28),P(506,754,-33),P(525,810,-37)]),('LegHind',[P(590,641,-9),P(487,791,-17),P(520,960,-21.5),P(516,1090,-26)])):
        for i,s in enumerate(('A','B','C')): b.append(B(f'{n}{s}.L','Thorax' if i==0 else f'{n}{"AB"[i-1]}.L',j[i],j[i+1],3))
    return dict(bones=b,fix=dict(Skull='Head',Mandibles='Mandible',Body='Thorax'),only=dict(Abdomen=('Abdomen1','Abdomen2','Abdomen3')),root=(0,0,118),rigid=('Limbs','Wing'))
def drifter():
    M=importlib.import_module('drifter'); y=lambda x,z:float(M.bowf(x,z)); b=[B('Torso','Root',(0,2,170),(0,-1,212),22,34),B('Head','Torso',(0,-6,228),(0,-16,240),24)]
    w=[(36,y(36,218),218),(74,y(74,212),212),(112,y(112,204),204),(144,y(144,190),190)]; b+=[B(f'Wing{i+1}.L','Torso' if i==0 else f'Wing{i}.L',w[i],w[i+1],6,3) for i in range(3)]
    zz=[150,122,96,72,48,26,3]; t=[(float(M.TB(z)),float(M.TY(z)),z) for z in zz]; r=[float(M.tailr(z)) for z in zz]; b+=[B(f'Tail{i+1}','Torso' if i==0 else f'Tail{i}',t[i],t[i+1],r[i],r[i+1]) for i in range(6)]; T=M.tentacles()
    for k,n in enumerate('ABC'):
        p=T[k]['P0'].reshape(-1,10,3).mean(1) if len(T[k]['P0'])%10==0 else None; v=T[k]; c=A([v['P0'][np.abs(v['s']-s)<.03].mean(0) for s in(0.0,.27,.52,.76,.985)]); b+=[B(f'Tentacle{n}{i+1}','Torso' if i==0 else f'Tentacle{n}{i}',c[i],c[i+1],3) for i in range(4)]
    return dict(bones=b,fix=dict(Mask='Head'),only=dict(Body='~Tentacle',Wing='~Tentacle'),root=(0,0,195),tent=True)
def garg():
    M=importlib.import_module('garg'); T=lambda y:(float(M.TX(y)),y,float(M.TZc(y))); b=[B('Hips','Root',(0,3,66),(0,3,84),15,19),B('Chest','Hips',(0,2,96),(0,3,132),22,30),B('Head','Chest',(0,-4,146),(0,-24,150),13),B('Jaw','Head',(0,-13,138),(0,-37,111),3)]
    b+=wingbones(M.W1,'Chest',3)+[B('UpperArm.L','Chest',(40,1,130),(60,0,95),12,8),B('ForeArm.L','UpperArm.L',(60.5,0,93),(62.5,-13,67),8,6),B('Hand.L','ForeArm.L',(62.5,-13.5,65),(61.8,-16,54),6,8)]
    b+=[B(f'{n.capitalize()}.L','Hand.L',j[0],c[-1],j[0][3],1.5) for n,j,c in M.FING]+[B('Thigh.L','Hips',(17,1,78),(28,-9,47),12,7),B('Shin.L','Thigh.L',(28,-9,46),(21.6,8,29),7,5),B('Foot.L','Shin.L',(21.4,8,28),(24.5,-5,14.5),5,7),B('Toes.L','Foot.L',(25,-10,13),(26,-22,7),7,4)]
    y=[14,32,50,68,87]; b+=[B(f'Tail{i+1}','Hips' if i==0 else f'Tail{i}',T(y[i]),T(y[i+1]),float(M.TR(y[i])),float(M.TR(y[i+1]))) for i in range(4)]
    return dict(bones=b,fix=dict(Skull='Head',Jaw='Jaw'),only={},root=(0,0,95))
def expand(R):
    """add Root and the mirrored .R bones"""
    o=[dict(name='Root',parent=None,a=A(R['root'],float),b=A(R['root'],float)+[0,0,5],ra=1.,rb=1.)]
    for b in R['bones']: o.append(b)
    for b in R['bones']:
        if b['name'].endswith('.L'): o.append(dict(b,name=b['name'][:-1]+'R',parent=b['parent'].replace('.L','.R'),a=b['a']*[-1,1,1],b=b['b']*[-1,1,1]))
    return o
def capsule(P,a,b,ra,rb):
    ba=b-a; h=np.clip(((P-a)@ba)/max(ba@ba,1e-9),0,1); return np.linalg.norm(P-a-h[:,None]*ba,axis=1)-(ra+(rb-ra)*h)
def field(P,bones,use,t0=2.6,t1=.30):
    """soft nearest bone; the blend widens with distance so wing skin stretches evenly between fingers"""
    d=np.stack([capsule(P,b['a'],b['b'],b['ra'],b['rb']) if u else np.full(len(P),1e3) for b,u in zip(bones,use)],1); d=np.maximum(d,-3); m=d.min(1,keepdims=True); w=np.exp(-(d-m)/(t0+t1*np.maximum(m,0))); w[w<.02]=0; return w/w.sum(1,keepdims=True)
def pieces(q):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    a=np.concatenate([np.asarray(f) for f in q['f']]); b=np.concatenate([np.roll(f,-1) for f in q['f']]); n=len(q['v']); return cc(coo_matrix((np.ones(len(a)),(a,b)),shape=(n,n)),directed=False)[1]
def weights(nm,g,q,R,bones):
    """q: one mesh of the low file (already mirrored where needed). returns verts x bones"""
    N=[b['name'] for b in bones]; V=q['v']; n=len(V); W_=np.zeros((n,len(N))); side=lambda x:np.where(x>=0,'L','R')
    if g in R['fix']:
        f=R['fix'][g]
        if f in N: W_[:,N.index(f)]=1
        else:
            for s in 'LR': W_[(V[:,0]>=0)==(s=='L'),N.index(f'{f}.{s}')]=1
        return W_
    o=R['only'].get(g); use=[b['name']!='Root' and b['name'].split('.')[0] not in('Jaw','Mandible') for b in bones]
    if isinstance(o,tuple): use=[x in o for x in N]
    elif isinstance(o,str): use=[u and not x.startswith(o[1:]) for u,x in zip(use,N)]
    sd=lambda s:[u and not x.endswith('.R' if s=='L' else '.L') for u,x in zip(use,N)]                      # left skin never listens to right bones
    if R.get('tent') and g=='Tentacles':
        for i in range(n):
            t=int(round(q['tag'][i]))
            if t>3: W_[i,N.index('Torso')]=1; continue
            x=np.clip(q['s'][i]*4-.5,0,3); k=int(min(x,2)); fr=float(SM(.2,.8,x-k)); c=f'Tentacle{"ABC"[t-1]}'; base=1-SM(0,.08,q['s'][i]); W_[i,N.index('Torso')]+=base; W_[i,N.index(f'{c}{k+1}')]+=(1-base)*(1-fr); W_[i,N.index(f'{c}{k+2}')]+=(1-base)*fr
        return W_
    for s in 'LR':
        k=(V[:,0]>=0)==(s=='L')
        if k.any(): W_[k]=field(V[k],bones,sd(s))
    if g in R.get('rigid',()):                                                            # jointed shells: a whole piece follows one bone
        pc=pieces(q)
        for c in np.unique(pc): i=np.nonzero(pc==c)[0]; m=V[i].mean(0,keepdims=True); w=field(m,bones,sd('L' if m[0,0]>=0 else 'R'))[0]; W_[i]=(w==w.max()).astype(float)
    return W_
SOFT=('hide','skin','slick','chitin')
def vkind(q):
    k=np.empty(len(q['v']),object)
    for f,x in zip(q['f'],q['kind']): k[f]=x
    return k.astype(str)
def solve(nm,parts,R,bones,it=26):
    """parts: [(mesh name, group, q)]. Skin weights are spread over one welded surface, then horns, claws and teeth copy the skin they grow from"""
    from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix,diags
    w=[weights(nm,g,q,R,bones) for _,g,q in parts]; free=[not(g in R['fix'] or g in R.get('rigid',()) or (R.get('tent') and g=='Tentacles')) for _,g,_ in parts]; k=[vkind(q) for _,_,q in parts]; off=np.cumsum([0]+[len(q['v']) for _,_,q in parts]); V=np.concatenate([q['v'] for _,_,q in parts]); WW=np.concatenate(w); soft=np.concatenate([np.isin(a,SOFT)&f for a,f in zip(k,free)])
    _,inv=np.unique(np.round(V,2),axis=0,return_inverse=True); inv=inv.ravel(); n=inv.max()+1; I=[];J=[]
    for (_,_,q),o,f in zip(parts,off,free):
        if not f: continue
        for a in q['f']: a=np.asarray(a)+o; I+=list(a); J+=list(np.roll(a,-1))
    I=np.array(I);J=np.array(J); ok=soft[I]&soft[J]; I,J=I[ok],J[ok]; l=np.linalg.norm(V[I]-V[J],axis=1); u=1/np.maximum(l,.3); a,b=inv[I],inv[J]; G=coo_matrix((np.r_[u,u],(np.r_[a,b],np.r_[b,a])),shape=(n,n)).tocsr(); dg=np.asarray(G.sum(1)).ravel(); G=diags(1/np.maximum(dg,1e-9))@G
    cnt=np.bincount(inv[soft],minlength=n); X=np.zeros((n,WW.shape[1])); np.add.at(X,inv[soft],WW[soft]); X/=np.maximum(cnt,1)[:,None]; m=(dg>0)[:,None]
    for _ in range(it): X=np.where(m,.4*X+.6*(G@X),X)
    WW[soft]=X[inv[soft]]; T=cKDTree(V[soft]); WS=WW[soft]
    for (_,g,q),o,f,kk in zip(parts,off,free,k):
        if not f: continue
        key=pieces(q); hard=~np.isin(kk,SOFT)
        for c in np.unique(key[hard]):
            i=np.nonzero((key==c)&hard)[0]; base=i[q['s'][i]<=q['s'][i].min()+.05]; WW[o+i]=WS[T.query(q['v'][base])[1]].mean(0)
    return {p[0]:quant(WW[a:b]) for p,a,b in zip(parts,off[:-1],off[1:])}
def quant(W_):
    """at most four bones a vertex, steps of a hundredth, exact sum"""
    W_=W_.copy(); k=np.argsort(-W_,1)[:,4:]; np.put_along_axis(W_,k,0,1); W_/=W_.sum(1,keepdims=True); q=np.floor(W_*100+1e-9); r=(100-q.sum(1)).astype(int); q[np.arange(len(q)),W_.argmax(1)]+=r; return q/100
