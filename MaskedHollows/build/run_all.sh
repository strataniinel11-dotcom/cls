#!/bin/bash
# whole pipeline, sculpt to FBX. usage: P=<python with bpy, numpy, scipy, scikit-image, pillow> ./run_all.sh
cd "$(dirname "$0")"; mkdir -p ../.work ../textures
exec ./full.sh sentinel.Flesh sentinel.Armor sentinel.Hands sentinel.Head sentinel.Jaw beastmast.Flesh beastmast.Armor beastmast.Head beastmast.Jaw jestermask.Flesh jestermask.Armor jestermask.Hands jestermask.Head brute.Flesh brute.Armor brute.Fists brute.Head brute.Jaw
