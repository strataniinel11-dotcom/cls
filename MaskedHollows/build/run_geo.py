"""python run_geo.py <creature> [group ...]   creature = sentinel beastmast jestermask brute"""
import sys,importlib; from lib import *
c=sys.argv[1]; M=importlib.import_module(c)
for g in M.G:
    if len(sys.argv)<3 or g.name in sys.argv[2:]: build(g,c+'_'+g.name)
