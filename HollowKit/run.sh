#!/bin/bash
# run.sh <folder> "clip:f,f;.." "tip words".. : build the motion, lowest bones and tip positions, short errors only
F=$1; L=$2; shift 2; cd $(dirname $0); hxpy ../$F/anim/moves.py 2>&1 | grep -v "\^\^\|~~\|json" | cut -c1-118 | tail -24
( IFS=';'; for q in $L; do echo "$q"; IFS=' '; hxpy low.py ../$F ${q%%:*} $(echo ${q#*:} | tr ',' ' ') 2>&1 | tail -4 | cut -c1-150; done ) & hxpy tipat.py ../$F "$@" 2>&1 | tail -40 | cut -c1-260 & wait
