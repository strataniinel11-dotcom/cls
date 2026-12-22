"""Skeleton and skin for Flutterswarm. Run: hxpy small_hollows/Flutterswarm/rig/rig.py"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+"/../../../HollowKit"); from autorig import *
J={'Root':(None,(0,0,0),(0,0,.5)),'Hips':('Root',(0,.05,1.7),(0,0,2.1)),'Spine':('Hips',(0,0,2.15),(0,-.1,2.7)),'Chest':('Spine',(0,-.1,2.75),(0,-.35,3.5)),'Neck':('Chest',(0,-.4,3.55),(0,-.8,3.8)),'Head':('Neck',(0,-.85,3.8),(0,-2.4,3.4)),'Jaw':('Head',(0,-.85,3.3),(0,-2.1,2.85)),'LeftEar':('Head',(.55,-.92,3.95),(1.1,-.9,5.1)),
 'LeftUpperArm':('Chest',(.72,.02,3.2),(.82,.5,2.65)),'LeftLowerArm':('LeftUpperArm',(.82,.52,2.62),(.76,1.1,2.1)),'LeftHand':('LeftLowerArm',(.76,1.12,2.08),(.75,1.4,1.75)),
 'LeftUpperLeg':('Hips',(.55,0,1.65),(.95,-.35,1.05)),'LeftLowerLeg':('LeftUpperLeg',(.95,-.33,1.02),(.64,.25,.72)),'LeftFoot':('LeftLowerLeg',(.64,.25,.68),(.72,.05,.2)),'LeftToes':('LeftFoot',(.75,-.1,.17),(.9,-.7,.1)),
 'Tail1':('Hips',(0,.4,1.7),(0,1.1,1.3)),'Tail2':('Tail1',(0,1.1,1.28),(0,1.8,.87)),
 'LeftWingUpper':('Chest',(.5,.2,3.3),(1.2,.3,3.75)),'LeftWingLower':('LeftWingUpper',(1.2,.3,3.75),(1.55,.32,4.55)),'LeftWingFinger1A':('LeftWingLower',(1.58,.32,4.6),(2.55,.62,4.1)),'LeftWingFinger1B':('LeftWingFinger1A',(2.55,.62,4.1),(2.84,1.0,2.35)),'LeftWingFinger2A':('LeftWingLower',(1.58,.34,4.45),(1.95,.5,3.5)),'LeftWingFinger2B':('LeftWingFinger2A',(1.95,.5,3.5),(2.12,.7,2.5)),'LeftWingFinger3A':('LeftWingLower',(1.55,.34,4.35),(1.5,.4,3.4)),'LeftWingFinger3B':('LeftWingFinger3A',(1.5,.4,3.4),(1.5,.48,2.5))}
J2=mirror(J); B='Flutterswarm_'
def lim(co,W,ix):
    x,y,z=co.T; g=lambda *k:[i for n,i in ix.items() if any(q in n for q in k)]
    if len(co)==1302:                                                        # a wing: only its own bones, by distance
        s='Left' if x.mean()>0 else 'Right'; N=[n for n in ix if n.startswith(s+'Wing')]; d=np.stack([seg(co,np.array(J2[n][1],float),np.array(J2[n][2],float)) for n in N],1); q=1/np.maximum(d,.04)**3.2; q[d>3*d.min(1,keepdims=True)+.12]=0; W[:]=0; W[:,[ix[n] for n in N]]=q/q.sum(1,keepdims=True); return W
    W[:,g('Wing','Ear','Jaw')]=0
    for s,k in(('Left',1),('Right',-1)): W[:,g(s)]*=(k*x>.0)[:,None]
    W[np.ix_(z>1.95,g('Leg','Foot','Toes'))]=0; W[np.ix_((z<1.6)&(y<.7),g('Arm','Hand'))]=0; W[np.ix_((abs(x)<.62)&(y<.45),g('Arm','Hand'))]=0; W[np.ix_((abs(x)>.6)&(y>.45)&(z>1.6),[i for n,i in ix.items() if not('Arm' in n or 'Hand' in n)])]=0; W[np.ix_((y<.3)|(abs(x)>.45),g('Tail'))]=0; W[np.ix_(z<.95,g('Hips','Spine','Chest'))]*=(y[z<.95]>.4)[:,None]
    b=W.sum(1)<1e-6; W[b,ix['Hips']]=1; return W/W.sum(1,keepdims=True)
build(H+'/../Flutterswarm.blend',H+'/..','Flutterswarm',J,[B+'Body',B+'Wing_L',B+'Wing_R'],{B+'Skull':'Head',B+'Jaw':'Jaw',B+'Ear_L':'LeftEar',B+'Ear_R':'RightEar',B+'Claws_L':'='+B+'Body',B+'Claws_R':'='+B+'Body'},limit=lim)
