#!/bin/bash
# ./geo.sh <creature> [groups]: sculpt every group of a creature side by side
P=${P:-python3}; cd "$(dirname "$0")"; c=$1; shift
gs=${*:-$($P -c "import $c;print(*[g.name for g in $c.G])")}
for g in $gs; do OMP_NUM_THREADS=1 $P run_geo.py $c $g > ../.work/$c.$g.log 2>&1 & done; wait
for g in $gs; do grep -hE "dense|Error" ../.work/$c.$g.log; done
