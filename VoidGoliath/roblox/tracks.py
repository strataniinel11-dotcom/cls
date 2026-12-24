"""Writes src/Tracks.luau from preview/motion.json: where the face is on every 3rd frame, and where every point is that an effect needs once."""
import json,base64,os,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); M=json.load(open(H+'/../preview/motion.json'))
NM=dict(idle='Idle',rage='EnragedIdle',walk='Walk',run='Run',flinch='Flinch',stagger='Stagger',death='Death',arrive='GargantaArrival',roar='HollowHowl',stomp='TitanStomp',devour='Devour',devour_miss='Devour_Miss',cero='Cero',negacion='Negacion',drop='GargantaDrop')
T=lambda c,t:np.frombuffer(base64.b64decode(M['clips'][c]['tips'][t]),'<i2').reshape(-1,3)/100
O=['-- Made by tracks.py. Points are studs from the ground under the Goliath: to its left, up, ahead.','return {','\tclips = {']
for c,n in NM.items():
    C=M['clips'][c]; face=['eyeL','eyeR','mouth','maw','cero']; O.append(f'\t\t{n} = {{ frames = {C["n"]}, loop = {"true" if C["loop"] else "false"}, speed = {C["speed"]:g}, step = 3, '+', '.join(f'{t} = {{ '+', '.join(f'{v:.4g}' for v in T(c,t)[::3].ravel())+' }' for t in face)+' },')
O.append('\t},')
P=dict(Walk=[('walk','fL',0),('walk','fR',54)],Run=[('run','fL',0),('run','fR',35)],GargantaArrival=[('arrive','fL',96),('arrive','fR',132),('arrive','fL',170)],Stagger=[('stagger','fR',24)],GargantaDrop=[('drop','fL',53),('drop','fR',69),('drop','fL',86)],Cero=[('cero','fL',28),('cero','fR',28)])
O.append('\tfeet = {'); [O.append(f'\t\t{n} = {{ '+', '.join('Vector3.new(%.3g, 0, %.3g)'%(T(c,t)[f][0],T(c,t)[f][2]) for c,t,f in L)+' },') for n,L in P.items()]; O.append('\t},')
hem=['hemF','hemL','hemR','hemB','hemBL','hemBR','core']; O.append('\them = { '+', '.join('Vector3.new(%.3g, %.3g, %.3g)'%tuple(T('rage',t)[0]) for t in hem)+' },')
D=['core','hips','head','shL','shR','hemL','hemR','hemB','hemF','crown']; O.append('\tbody = { '+', '.join('Vector3.new(%.3g, %.3g, %.3g)'%tuple(T('death',t)[200]) for t in D)+' },'); O.append('}')
open(H+'/src/Tracks.luau','w').write('\n'.join(O)+'\n'); print(os.path.getsize(H+'/src/Tracks.luau'),[ (n,L) for n,L in list(P.items())[:0]]); print('\n'.join(x[:200] for x in O if 'Vector3' in x))
for c,t,f in(('flinch','mask',1),('stagger','mask',1),('death','mask',1),('roar','mouth',99),('cero','mouth',205),('devour','mouth',183)): print(c,t,f,T(c,t)[f])
