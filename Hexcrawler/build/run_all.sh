# whole pipeline. usage: bash run_all.sh   (P = python with bpy, numpy, scipy, scikit-image, pillow)
P=${P:-python3}; cd "$(dirname "$0")"; mkdir -p ../.work
for o in body skull shell legs; do $P geo.py $o > ../.work/log_$o 2>&1 & done; wait; grep -hE '^(body|skull|shell|leg).*tris|Error|inside|clean' ../.work/log_*
for n in body skull shell legF; do $P pack.py uv $n 2>&1 | grep texture & done; wait
for n in body skull shell legF; do ( $P pack.py ao $n > ../.work/log_$n 2>&1; $P paint.py $n 2>&1 | tail -3 ) & done; wait
$P assemble.py 2>&1 | grep -E 'total|fbx|Error'
