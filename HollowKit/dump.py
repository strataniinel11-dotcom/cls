"""hxpy dump.py model.blend out.npz [collection]"""
import sys,rig; rig.dump(sys.argv[1],sys.argv[2],*(sys.argv[3:4]))
