"""hxpy low.py <folder> clip frame.. : height of the hips and the lowest points of each bone"""
import sys,os; sys.path[:0]=[sys.argv[1]+'/anim','.']; import moves; k=moves.k; o=k.out[sys.argv[2]]; i=k.r.i
for f in map(int,sys.argv[3:]): W,X=o['W'][f:f+1],o['X'][f:f+1]; V=k.r.skin(W,X,k.cloud)[0]; print(f,'hips',X[0,i[k.body]].round(1),' '.join('%s %.1f'%(n,z) for z,n in sorted((V[k.own==b][:,2].min(),n) for n,b in i.items() if (k.own==b).any())[:9]))
