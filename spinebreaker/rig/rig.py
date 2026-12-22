"""Skeleton and skin for Spinebreaker. Run: hxpy spinebreaker/rig/rig.py"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../HollowKit'); from autorig import *
J={'Root':(None,(0,0,0),(0,0,.5)),'Hips':('Root',(0,.1,5.3),(0,.1,6.5)),'Spine':('Hips',(0,.1,6.6),(0,0,8.8)),'Chest':('Spine',(0,0,8.9),(0,-.6,12.6)),'Neck':('Chest',(0,-1.7,12.4),(0,-2.6,12.9)),'Head':('Neck',(0,-2.6,12.9),(0,-5.6,13.4)),'Jaw':('Head',(0,-3.1,12.5),(0,-5.8,11.4)),
 'LeftPad':('Chest',(3.6,-.2,12.3),(5.4,-.2,12.9)),'LeftUpperArm':('Chest',(4.0,-.25,11.7),(5.0,.05,8.1)),'LeftLowerArm':('LeftUpperArm',(5.05,.1,7.9),(5.45,-1.9,5.0)),'LeftHand':('LeftLowerArm',(5.45,-1.95,4.9),(5.9,-2.3,3.4)),
 'LeftThumb1':('LeftHand',(4.95,-3.2,4.85),(4.4,-3.65,4.05)),'LeftThumb2':('LeftThumb1',(4.38,-3.67,4.0),(3.75,-3.7,2.4)),'LeftIndex1':('LeftHand',(5.5,-3.05,3.3),(5.12,-3.0,2.2)),'LeftIndex2':('LeftIndex1',(5.1,-3.0,2.2),(4.3,-2.9,1.55)),
 'LeftMiddle1':('LeftHand',(6.05,-2.33,3.25),(5.62,-2.25,2.07)),'LeftMiddle2':('LeftMiddle1',(5.6,-2.25,2.05),(4.8,-2.2,1.35)),'LeftRing1':('LeftHand',(6.4,-1.53,3.25),(6.12,-1.5,2.14)),'LeftRing2':('LeftRing1',(6.1,-1.5,2.12),(5.35,-1.45,1.4)),
 'LeftUpperLeg':('Hips',(1.85,-.1,5.0),(2.2,-.6,3.1)),'LeftLowerLeg':('LeftUpperLeg',(2.2,-.65,3.05),(2.3,.1,1.25)),'LeftFoot':('LeftLowerLeg',(2.3,.15,1.2),(2.6,-.95,.5)),'LeftToes':('LeftFoot',(2.65,-1.0,.45),(2.9,-2.2,.35))}
def hand(c):
    s='Left' if c[0]>0 else 'Right'; x,y,z=abs(c[0]),c[1],c[2]; P=[('Thumb2',3.86,-3.7,2.78),('Thumb2',4.18,-3.69,3.61),('Thumb1',4.71,-3.46,4.46),('Hand',5.7,-3,4.08),('Index1',5.32,-3.08,2.64),('Index2',4.79,-2.95,1.82),('Hand',6.27,-2.35,4.04),('Middle1',5.82,-2.31,2.48),('Middle2',5.28,-2.2,1.63),('Hand',6.55,-1.54,3.97),('Ring1',6.27,-1.52,2.51),('Ring2',5.8,-1.47,1.71)]
    return s+min(P,key=lambda p:(p[1]-x)**2+(p[2]-y)**2+(p[3]-z)**2)[0]
def lim(co,W,ix):
    """arms never pull the ribs or legs, the head never pulls the shoulders"""
    x,y,z=co.T; arm=[i for n,i in ix.items() if any(k in n for k in('LowerArm','Hand','Thumb','Index','Middle','Ring'))]; W[np.ix_((abs(x)<3.7)&(z>4.5),arm)]=0; leg=[i for n,i in ix.items() if any(k in n for k in('Leg','Foot','Toes'))]; W[np.ix_((abs(x)>3.8)&(z>1.3),leg)]=0
    for s,k in(('Left',1),('Right',-1)): W[:,[i for n,i in ix.items() if n.startswith(s)]]*=(k*x>-.05)[:,None]
    W[:,ix['LeftPad']]=W[:,ix['RightPad']]=0; b=W.sum(1)<1e-6; W[b,ix['Chest']]=1; return W/W.sum(1,keepdims=True)
B='Boss_'; side=lambda c:'Left' if c[0]>0 else 'Right'; rigid={B+'Skull':'Head',B+'Jaw':'Jaw',B+'Crest':'Chest',B+'Studs':'Spine'}
for s in 'LR': rigid.update({B+'ArmGuard_'+s:lambda c:side(c)+'LowerArm',B+'HandBones_'+s:hand,B+'ShoulderPlate_'+s:lambda c:side(c)+'Pad',B+'SpineSpikes_'+s:'Chest',B+'ToeClaws_'+s:lambda c:side(c)+'Toes'})
build(H+'/../Boss.blend',H+'/..','Spinebreaker',J,[B+'Body'],rigid,join={**{'Spinebreaker_ArmBones_'+s:[B+'ArmGuard_'+s,B+'HandBones_'+s,B+'ShoulderPlate_'+s,B+'ToeClaws_'+s] for s in 'LR'},'Spinebreaker_BackBones':[B+'Crest',B+'Studs',B+'SpineSpikes_L',B+'SpineSpikes_R']},ren=lambda n:n.replace('Boss_','Spinebreaker_'),limit=lim)
