"""The spring for tails, jaws, feelers and tentacles. Small C routine, compiled on first use."""
import numpy as np, ctypes, os, subprocess
H=os.path.dirname(os.path.abspath(__file__)); so=H+'/.work/spring.so'; os.makedirs(H+'/.work',exist_ok=True)
if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(H+'/spring.c'): subprocess.run(['gcc','-O2','-shared','-fPIC',H+'/spring.c','-o',so,'-lm'],check=True)
L=ctypes.CDLL(so); p=ctypes.POINTER(ctypes.c_double); d=ctypes.c_double; L.run.argtypes=[p,p,p,d,d,d,d,p,ctypes.c_int,ctypes.c_int,p]
def run(tgt,hd,u,f,z,drag,sag,wind,rep):
    a=[np.ascontiguousarray(x,dtype=float) for x in(tgt,hd,u,wind)]; o=np.empty_like(a[0]); c=lambda x:x.ctypes.data_as(p); L.run(c(a[0]),c(a[1]),c(a[2]),f,z,drag,sag,c(a[3]),rep,len(tgt),c(o)); return o
