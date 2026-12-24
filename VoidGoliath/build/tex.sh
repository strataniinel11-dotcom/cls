#!/bin/bash
# ./tex.sh uv|ao|probe|paint [group ...], four at a time
P=${P:-hxpy}; cd "$(dirname "$0")"; k=$1; shift
for g in ${*:-Cloak Hood Skull Feet Jaw Spikes}; do case $k in uv) echo pack.py uv void_$g;; ao) echo pack.py ao void $g;; probe) echo probe.py void $g;; paint) echo paint.py void $g;; esac; done | xargs -P 4 -I{} sh -c "OMP_NUM_THREADS=1 $P {} 2>&1 | grep -E 'texture use|^ao |probed|painted|Error|overlap|line [0-9]'"
