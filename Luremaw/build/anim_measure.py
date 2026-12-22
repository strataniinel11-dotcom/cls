"""Contact points of every key pose, in studs from the root (forward, to its left, height)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np, rig as r; from anim_data import S
def pts(M):
    o={}; f=lambda p:(round(-p[1],1),round(p[0],1),round(p[2],1))
    for k,s in(('L',1),('R',-1)): n='Left' if s>0 else 'Right'; o[k+'claw']=f(r.at(M,n+'Fingers',(114*s,-22,43))); o[k+'palm']=f(r.at(M,n+'Hand',(122*s,-20,102)))
    o['jaw']=f(r.at(M,'Head',(0,-108,228))); o['lure']=f(r.at(M,'Lure5',(0,-161,274))); return o
if __name__=='__main__':
    for n,K in S.items():
        for k in K:
            p,M=r.solve(k)
            if k.get('air'): M=r.world(dict(p,up=p['up']+k['air']))
            G=r.geo(); mn={a:round(r.skin(*G[a],M)[:,2].min()*r.S,1) for a in('foot.L','foot.R','hand.L','hand.R','torso','mask','lure')}; h=round(max(r.skin(*G[a],M)[:,2].max() for a in('torso','mask','hand.L','lure'))*r.S,1)
            print(n,k['f'],'drop %.1f top %.1f'%(p.get('up',0),h),pts(M),'low',mn)
