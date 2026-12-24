import look,sys,numpy as np
from PIL import Image
M=look.load(sys.argv[2].split(','))
for n in sys.argv[3].split('+'): look.sheet(M,sys.argv[1]+'_'+n+'.png',(n,),1500)
