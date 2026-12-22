# whole pipeline. usage: bash run_all.sh   (P = python with bpy, numpy, scipy, scikit-image, pillow)
P=${P:-python3}; cd "$(dirname "$0")"; mkdir -p ../.work; A="bell core skull tent"
for n in $A; do $P geo.py $n > ../.work/log_$n 2>&1 & done; wait; grep -hE 'tris|folded|Error|inside' ../.work/log_*
for n in $A; do $P pack.py uv $n 2>&1 | grep -E 'texture|Error' & done; wait
for n in $A; do ( $P pack.py ao $n > ../.work/log_$n 2>&1; $P paint.py $n 2>&1 | tail -3 ) & done; wait
$P assemble.py 2>&1 | grep -E 'total|fbx|Error'
