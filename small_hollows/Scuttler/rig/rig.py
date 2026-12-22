"""Skeleton and skin for Scuttler. Run: hxpy small_hollows/Scuttler/rig/rig.py"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+"/../../../HollowKit"); from autorig import *
J={'Root':(None,(0,0,0),(0,0,.5)),'Body':('Root',(0,.1,1.55),(0,-1.2,1.6)),'Shell':('Body',(0,-1.2,2.15),(0,1.6,2.2)),'Head':('Body',(0,-1.45,1.7),(0,-2.3,1.6)),'LeftMandible':('Head',(.48,-1.98,1.32),(.28,-2.4,.6))}
for n,p in dict(Front=[(.5,-.55,1.14),(1.05,-.68,.98),(1.53,-1.08,1.62),(1.84,-1.54,.42),(1.76,-1.66,.03)],Mid=[(.52,.03,1.15),(1.12,.02,.98),(1.75,.06,1.84),(2.44,.24,.42),(2.41,.26,.03)],Rear=[(.5,.6,1.16),(1.0,.72,1.08),(1.52,1.14,2.02),(1.92,1.92,.42),(1.85,2.02,.03)]).items():
    pr='Body'
    for i,b in enumerate(('Coxa','Femur','Tibia','Foot')): J['Left'+n+b]=(pr,p[i],p[i+1]); pr='Left'+n+b
S='Scuttler_'; skin=[S+'Leg%s_%s'%(n,s) for n in('Front','Mid','Rear') for s in 'LR']
def lim(co,W,ix):
    """a leg only follows its own four bones: weights from the distance along the leg"""
    s='Left' if co[:,0].mean()>0 else 'Right'; m=co[:,1].mean(); n='Front' if m<-.5 else 'Rear' if m>.6 else 'Mid'; B=[s+n+b for b in('Coxa','Femur','Tibia','Foot')]; d=np.stack([seg(co,np.array(J2[b][1],float),np.array(J2[b][2],float)) for b in B],1); q=1/np.maximum(d,.03)**5; W[:]=0; W[:,[ix[b] for b in B]]=q/q.sum(1,keepdims=True); return W
J2=mirror(J)
build(H+'/../Scuttler.blend',H+'/..','Scuttler',J,skin,{S+'Body':'Body',S+'Shell':'Shell',S+'Skull':'Head',S+'Mandibles_L':'LeftMandible',S+'Mandibles_R':'RightMandible'},join={S+'Legs_'+s:[S+'Leg%s_%s'%(n,s) for n in('Front','Mid','Rear')] for s in 'LR'},limit=lim,smooth=2)
