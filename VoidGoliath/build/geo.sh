#!/bin/bash
# sculpt all pieces (or the named ones), four at a time
P=${P:-hxpy}; cd "$(dirname "$0")"; mkdir -p ../.work; printf '%s\n' ${*:-Cloak Hood Skull Jaw Spikes Feet} | xargs -P 4 -I{} sh -c "OMP_NUM_THREADS=1 $P run_geo.py void {} > ../.work/{}.log 2>&1; grep -hE 'dense|Error|folded|line' ../.work/{}.log"
