#!/bin/bash
# sculpt every group of every creature, four at a time
P=${P:-python3}; cd "$(dirname "$0")"; mkdir -p ../.work; [ $# = 0 ] && set -- "sentinel Flesh" "brute Armor" "beastmast Armor" "jestermask Head" "sentinel Armor" "beastmast Flesh" "brute Flesh" "jestermask Flesh" "beastmast Head" "beastmast Jaw" "brute Fists" "brute Head" "brute Jaw" "sentinel Head" "sentinel Hands" "sentinel Jaw" "jestermask Armor" "jestermask Hands"
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c 'set -- {}; OMP_NUM_THREADS=1 '$P' run_geo.py $1 $2 > ../.work/$1.$2.log 2>&1; grep -hE "dense|Error" ../.work/$1.$2.log'
