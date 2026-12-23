#!/bin/bash
# full texture pass: shading bake, sheet views, paint. usage: all.sh [ao]
cd "$(dirname "$0")"; L=../.work/log.txt; : > $L
if [ "$1" = ao ]; then python3 ao.py coat skull ribs jaw armR 2>&1 | grep '^ao' >> $L & python3 ao.py robe collar mantle sash gold axe crown armL leg 2>&1 | grep '^ao' >> $L & wait; fi
python3 paint.py views >> $L 2>&1
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1
(python3 paint.py skull jaw & python3 paint.py ribs armL armR leg crown gold & python3 paint.py collar mantle axe & python3 paint.py coat robe sash & wait) >> $L 2>&1
echo done >> $L
