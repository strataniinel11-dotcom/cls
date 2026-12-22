"""Skeleton and skin for StalkerGrunt. Run: hxpy small_hollows/StalkerGrunt/rig/rig.py"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+"/../../../HollowKit"); from autorig import *
J={'Root':(None,(0,0,0),(0,0,.5)),'Hips':('Root',(0,1.95,2.2),(0,1.0,2.35)),'Spine':('Hips',(0,1.0,2.4),(0,-.1,2.6)),'Chest':('Spine',(0,-.1,2.55),(0,-1.3,2.7)),'Neck':('Chest',(0,-1.3,2.75),(0,-1.8,2.85)),'Head':('Neck',(0,-1.8,2.85),(0,-3.4,2.7)),'Jaw':('Head',(0,-1.7,2.55),(0,-3.0,1.6)),
 'LeftFrontUpperLeg':('Chest',(.95,-.7,2.45),(1.02,-.62,1.4)),'LeftFrontLowerLeg':('LeftFrontUpperLeg',(1.02,-.62,1.38),(1.02,-.8,.45)),'LeftFrontPaw':('LeftFrontLowerLeg',(1.02,-.8,.42),(1.04,-1.2,.2)),'LeftFrontToes':('LeftFrontPaw',(1.04,-1.22,.2),(1.06,-1.6,.15)),
 'LeftHindThigh':('Hips',(.7,1.9,2.15),(.84,1.5,1.3)),'LeftHindShin':('LeftHindThigh',(.84,1.48,1.28),(.86,2.3,1.0)),'LeftHindHock':('LeftHindShin',(.87,2.34,.98),(.88,2.12,.35)),'LeftHindPaw':('LeftHindHock',(.88,2.1,.3),(.9,1.6,.15)),
 'Tail1':('Hips',(0,2.45,2.3),(0,3.05,2.12)),'Tail2':('Tail1',(0,3.05,2.1),(0,3.7,2.15)),'Tail3':('Tail2',(0,3.7,2.15),(0,4.25,2.6))}
def lim(co,W,ix):
    """legs never pull the belly or each other, the tail never pulls the hips"""
    x,y,z=co.T; g=lambda *k:[i for n,i in ix.items() if any(q in n for q in k)]
    for s,k in(('Left',1),('Right',-1)): W[:,g(s)]*=(k*x>.02)[:,None]
    W[np.ix_(y<2.35,g('Tail'))]=0; W[np.ix_(y>.3,g('Front'))]=0; W[np.ix_(y<.9,g('Hind'))]=0; W[np.ix_(z<.75,g('Hips','Spine','Chest','Neck','Head','Jaw'))]=0; W[np.ix_(z>.55,g('Toes','Paw'))]=0; W[:,ix['Jaw']]=0; W[np.ix_(y>-1.5,g('Head'))]=0
    b=W.sum(1)<1e-6; W[b,ix['Spine']]=1; return W/W.sum(1,keepdims=True)
B='StalkerGrunt_'
build(H+'/../StalkerGrunt.blend',H+'/..','StalkerGrunt',J,[B+'Body'],{B+'Skull':'Head',B+'Jaw':'Jaw',B+'Eye_L':'Head',B+'Eye_R':'Head',B+'Spikes':'='+B+'Body',B+'Claws_L':'='+B+'Body',B+'Claws_R':'='+B+'Body'},limit=lim)
