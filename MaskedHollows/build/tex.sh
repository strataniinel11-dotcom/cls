#!/bin/bash
# ./tex.sh uv|ao|probe|paint [creature.group ...]   (all when none given), four at a time
P=${P:-python3}; cd "$(dirname "$0")"; k=$1; shift
L=${*:-"sentinel.Flesh sentinel.Armor sentinel.Hands sentinel.Head sentinel.Jaw beastmast.Flesh beastmast.Armor beastmast.Head beastmast.Jaw jestermask.Flesh jestermask.Armor jestermask.Hands jestermask.Head brute.Flesh brute.Armor brute.Fists brute.Head brute.Jaw"}
for q in $L; do c=${q%.*}; g=${q#*.}; case $k in uv) echo pack.py uv ${c}_$g;; ao) echo pack.py ao $c $g;; probe) echo probe.py $c $g;; paint) echo paint.py $c $g;; esac; done | xargs -P 4 -I{} sh -c "OMP_NUM_THREADS=1 $P {} 2>&1 | grep -E 'texture use|^ao |probed|painted|Error|overlap'"
