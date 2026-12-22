"""python3 site.py <Creature folder> <Name> "<search text>" : page for this creature"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); s=open(H+'/web/index.html').read().replace('@@NAME@@',sys.argv[2]).replace('@@SEARCH@@',sys.argv[3]); open(sys.argv[1]+'/preview/index.html','w').write(s)
