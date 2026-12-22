#!/bin/bash
# finish the given pieces from sculpt to paint: ./full.sh "creature.Group ..."  then probes and paint for everything
P=${P:-python3}; cd "$(dirname "$0")"; W=../.work; G=$*
if [ -n "$G" ]; then
  [ -z "$KEEP" ] && { a=(); for q in $G; do a+=("${q%.*} ${q#*.}"); done; ./allgeo.sh "${a[@]}"; }      # KEEP=1: geometry stays, only unwrap and paint again
  ./tex.sh uv $G
  for q in $G; do echo "${q%.*}"; done | sort -u | xargs -P 4 -I{} $P pack.py ao {} 2>&1 | grep -E "^ao|Error"
fi
echo STAGE_PROBE; ./tex.sh probe ${PROBE-}; ./tex.sh paint; echo STAGE_BUILD; printf "sentinel\nbeastmast\njestermask\nbrute\n" | xargs -P 2 -I{} sh -c "$P assemble.py {} 2>&1 | grep -E 'total|fbx MB|Error|line [0-9]'"; echo FULLDONE
