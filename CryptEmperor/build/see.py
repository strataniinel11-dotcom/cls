"""quick looks: see.py out.png 'az,el,x,y,z,span;...' [names]"""
import sys,pickle,numpy as np; from kit import *
def allparts(b=('skull','jaw','ribs','armL','armR','leg')):
    M=pickle.load(open(W+'cloth.pkl','rb'))+pickle.load(open(W+'hard.pkl','rb')); 
    if os.path.exists(W+'fur.pkl'): M+=pickle.load(open(W+'fur.pkl','rb'))
    for n in b:
        p=pickle.load(open(W+f'b_{n}.pkl','rb')); M.append(p)
        if n=='leg': M.append(dict(p,name='legR',v=p['v']*[-1,1,1]+[9,0,0],n=p['n']*[-1,1,1],f=p['f'][:,::-1]))
    return M
if __name__=='__main__':
    M=allparts(); 
    if len(sys.argv)>3: M=[p for p in M if any(p['name'].startswith(x) for x in sys.argv[3].split(','))]
    if sys.argv[2]=='sheet': beside(M,sys.argv[1])
    else:
        R=[clay(M,*[float(x) for x in s.split(',')][:2],[float(x) for x in s.split(',')][2:5],float(s.split(',')[5]),760,ink=1.4)[0] for s in sys.argv[2].split(';')]; k=3 if len(R)>4 or len(R)==3 else 2; Image.fromarray(np.vstack([np.hstack(R[i:i+k]) for i in range(0,len(R),k)])).save(sys.argv[1])
