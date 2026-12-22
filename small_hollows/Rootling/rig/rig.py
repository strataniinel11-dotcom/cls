"""Skeleton and skin for Rootling. Run: hxpy small_hollows/Rootling/rig/rig.py"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+"/../../../HollowKit"); from autorig import *
J={'Root':(None,(0,0,0),(0,0,.5)),'Hips':('Root',(0,0,1.8),(0,0,2.15)),'Spine':('Hips',(0,0,2.2),(0,.05,2.95)),'Chest':('Spine',(0,.05,3.0),(0,-.2,4.2)),'Neck':('Chest',(0,-.4,4.2),(0,-.75,4.3)),'Head':('Neck',(0,-.8,4.25),(0,-1.75,4.2)),'Jaw':('Head',(0,-.9,3.75),(0,-1.7,3.0)),
 'LeftUpperArm':('Chest',(1.0,0,3.75),(1.8,0,2.65)),'LeftLowerArm':('LeftUpperArm',(1.82,0,2.6),(1.93,-.15,1.5)),'LeftHand':('LeftLowerArm',(1.94,-.17,1.45),(2.0,-.4,.95)),'LeftThumb':('LeftHand',(1.66,-.4,1.42),(1.44,-.52,.9)),'LeftIndex':('LeftHand',(1.85,-.6,1.0),(1.56,-.72,.62)),'LeftMiddle':('LeftHand',(2.05,-.5,.95),(1.8,-.58,.48)),'LeftRing':('LeftHand',(2.2,-.28,.95),(2.02,-.36,.5)),
 'LeftUpperLeg':('Hips',(.7,0,1.75),(1.08,-.3,1.15)),'LeftLowerLeg':('LeftUpperLeg',(1.08,-.28,1.12),(.9,.18,.7)),'LeftFoot':('LeftLowerLeg',(.9,.18,.65),(.95,-.1,.2)),'LeftToes':('LeftFoot',(.98,-.3,.17),(1.05,-1.0,.12))}
def lim(co,W,ix):
    x,y,z=co.T; X=abs(x); g=lambda *k:[i for n,i in ix.items() if any(q in n for q in k)]; arm=g('Arm','Hand','Thumb','Index','Middle','Ring'); body=g('Hips','Spine','Chest','Neck','Head','Jaw')
    for s,k in(('Left',1),('Right',-1)): W[:,g(s)]*=(k*x>.0)[:,None]
    W[:,ix['Jaw']]=0; W[np.ix_((X<1.3)&(z<2.9),arm)]=0; W[np.ix_(X<.78,arm)]=0; W[np.ix_(z<.42,arm)]=0; W[np.ix_(((X>1.36)&(z>.42))|(z>2.05),g('Leg','Foot','Toes'))]=0; W[np.ix_((X>1.3)&(z<2.95),body)]=0; W[np.ix_(z<1.0,body)]=0
    b=W.sum(1)<1e-6; W[b,ix['Hips']]=1; return W/W.sum(1,keepdims=True)
B='Rootling_'; BD='='+B+'Body'
build(H+'/../Rootling.blend',H+'/..','Rootling',J,[B+'Body'],{B+'Skull':'Head',B+'Jaw':'Jaw',B+'BackSpikes':BD,B+'Claws_L':BD,B+'Claws_R':BD,B+'SideSpikes_L':BD,B+'SideSpikes_R':BD},limit=lim)
