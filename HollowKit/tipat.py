"""hxpy tipat.py <folder> "clip tip f,f,f" ... : where a tip is in preview space (left, up, ahead)"""
import sys; sys.path[:0]=[sys.argv[1]+'/anim','.']; import moves; k=moves.k; r=k.r
for a in sys.argv[2:]:
    c,t,fs=a.split(); b,p=k.tips[t]; o=k.out[c]; v=r.at(o['W'],o['X'],b,p); print(c,t,' '.join('%s:(%.1f %.1f %.1f)'%(f,v[int(f)][0],v[int(f)][2],-v[int(f)][1]) for f in fs.split(',')))
