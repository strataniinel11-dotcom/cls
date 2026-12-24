#!/bin/bash
# finish.sh <Creature folder> <master .blend> <Name> "<search text>" : files, spec, page, zip
cd $(dirname $0); [ -f .work/env ] && . .work/env; printf '.work/\n*.blend1\n__pycache__/\n' > ../$1/.gitignore
rm -rf ../$1/animations; (hxpy export.py ../$1 ../$1/$2 $3 2>&1 | grep "read back\|files\|Error\|rror:") & (hxpy spec.py ../$1 $3 2>&1 | tail -2) & python3 site.py ../$1 $3 "$4"; wait; [ -f ../$1/anim/effects.py ] && hxpy ../$1/anim/effects.py 2>&1 | grep "^effect\|rror"
Z=${SCR:-/tmp}/$3_animations.zip; rm -f $Z; cd ../$1; rm -rf Roblox; [ -d roblox ] && { mkdir Roblox; cp roblox/*.fbx roblox/*.rbxm Roblox; }; zip -qr $Z animations ANIMATION_SPEC.md ${3}_animated.blend $(ls -d ${3}.fbx ${3}_rigged.fbx ${3}_roots.fbx effects Roblox 2>/dev/null); ls -la $Z | awk '{print $5,$9}'; rm -rf Roblox
