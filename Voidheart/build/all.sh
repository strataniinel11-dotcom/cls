#!/bin/bash
# full rebuild, independent steps side by side: sculpt, retopo, unwrap, shading, paint. Then build.py, check.py, render.py, compare.py
set -e; q(){ grep -v "^Info\|^$\|Deprec\|use_nodes" || true; }
(python3 body.py & python3 mask.py & python3 furmass.py & wait) | q; python3 parts.py
(python3 retopo.py body & python3 retopo.py mask & python3 retopo.py jaw & python3 shells.py & wait) 2>&1 | q | grep "quads\|shell\|left"
(python3 low.py torso arm & python3 low.py leg eyes cuff & python3 low.py mask jaw & python3 low.py mane & wait) 2>&1 | grep tris
(python3 ao.py torso arm leg jaw & python3 ao.py mask mane cuff eyes & wait) 2>&1 | grep "^ao"; python3 paint.py views
(python3 paint.py torso mask & python3 paint.py arm leg & python3 paint.py mane jaw eyes cuff & wait)
