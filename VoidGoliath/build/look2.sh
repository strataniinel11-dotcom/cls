#!/bin/bash
# sheet views beside the model
P=${P:-hxpy}; cd "$(dirname "$0")"; W=../.work
j(){ $P shot.py void $W/$1.png $2 $3 "${@:4}" 2>&1 | grep -E "Error|line [0-9]"; }
j s1 520 800 sheet=0,1 & j s2 520 800 sheet=2,3 & j s3 800 700 sheet=4,5 & wait
