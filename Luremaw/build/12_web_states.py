"""Phase timings and hitboxes for the web preview, taken from the spec."""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import spec_data as D; from anim_data import S as K
COL={'Startup':'s','Link':'s','Reel':'s','Inhale':'s','Active':'a','Bite':'a','Landing':'a','Roar':'a','Loop':'l','Leap':'l','Pin':'l','Bait':'l','Recovery':'r','Dissolve':'r'}
o=[]
for s in D.ST:
    f=lambda ph:[[n,COL[n],a,l] for n,a,l in ph if n in COL]
    o.append(dict(id=s['k'],name=s['name'].split(': ')[-1],atk=s['group']==D.ATK,ph=f(s['phases']),miss=f(s['miss']) if s.get('miss') else None,keys=[[k['f'],k['label']] for k in K[s['k']]]))
json.dump(o,open(os.path.dirname(os.path.abspath(__file__))+'/../preview/states.json','w'),separators=(',',':'))
