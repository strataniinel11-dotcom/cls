"""Small helpers every creature uses."""
import numpy as np
def ramp(f,a,b): u=np.clip((f-a)/max(1e-6,b-a),0,1); return u*u*(3-2*u)
def win(f,a,b,c,d): return ramp(f,a,b)*(1-ramp(f,c,d))
def osc(C,n,i,a): C[n][:,i]+=a
def shake(f,seed,sp=1.): return np.sin(f*1.9*sp+seed)*.6+np.sin(f*2.83*sp+seed*2.1)*.4
