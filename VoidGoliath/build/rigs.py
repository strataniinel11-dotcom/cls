"""Skeleton in sheet pixels: (name, parent, head, tail). Side bones are written for the creature's left and mirrored."""
import numpy as np, re, void as M
ZN=(205,150,92,34); ANG=(0,45,92,137,180); CH=('CloakFront','CloakFrontSide','CloakSide','CloakBackSide','CloakBack')
def rim(deg,z):
    t=np.radians(deg); a,f,b=[float(v) for v in M.CP(np.array(float(z)))]; c=float(M.YC(np.array(float(z)))); k=np.cos(t); d=f+c if k>0 else b-c; r=.96; return (round(a*np.sin(t)*r,2) if 0<deg<180 else 0.,round(c-d*k*r,2),z)
def chain(i): return [(f'{CH[i]}{k+1}','Hips' if k==0 else f'{CH[i]}{k}',rim(ANG[i],ZN[k]),rim(ANG[i],ZN[k+1])) for k in range(3)]
R=dict(centre=[('Hips','Root',(0,2,196),(0,2,216)),('Spine','Hips',(0,2,217),(0,2,243)),('Chest','Spine',(0,2,244),(0,2,344)),('Neck','Chest',(0,-2,346),(0,-6,368)),('Head','Neck',(0,-8,370),(0,-10,436)),('Jaw','Head',(0,-24,393),(0,-43,366))]+chain(0)+chain(4),
 side=[('Thigh','Hips',(38,0,206),(42,-5,118)),('Shin','Thigh',(42,-5,118),(46,7,28)),('Foot','Shin',(46,7,28),(60,-19,12)),('Toes','Foot',(60,-19,12),(70,-57,3))]+chain(1)+chain(2)+chain(3))
def lin(v,nodes):
    """hat weights of v between ascending nodes"""
    n=np.array(nodes,float); v=np.clip(v,n[0],n[-1]); i=np.clip(np.searchsorted(n,v,'right')-1,0,len(n)-2); f=(v-n[i])/(n[i+1]-n[i]); w=np.zeros((len(v),len(n))); k=np.arange(len(v)); w[k,i]=1-f; w[k,i+1]=f; return w
def cloak(V):
    t=np.degrees(M.polar(V)[0]); at=lin(t,ANG); zt=lin(V[:,2],(62,122,180,225,247)); o={'Chest':zt[:,4],'Spine':zt[:,3]}
    for i,c in enumerate(CH):
        for k in range(3): o[f'{c}{k+1}']=at[:,i]*zt[:,2-k]
    return o
def hood(V,part):
    z=lin(V[:,2],(348,361,377)); col=np.isin(part,('collar','collar2')); return {'Chest':np.where(col,1,z[:,0]),'Neck':np.where(col,0,z[:,1]),'Head':np.where(col,0,z[:,2])}
LIMB=[(r'claw',('Toes',)),(r'(toe|knuck|cuff)',('Foot','Toes')),(r'(heel|instep|sole|ank|tend)',('Shin','Foot')),(r'.*',('Thigh','Shin','Foot'))]
def allowed(part): return [b for p,b in LIMB if re.match(p,part)][0]
