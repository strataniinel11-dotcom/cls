#!/bin/bash
# rev.sh <Creature> <out> <view> <cols> "spec" [flags] [w h] : one contact sheet
D=$(dirname $0); [ -f $D/.work/env ] && . $D/.work/env; W=${SCR:-/tmp}/rev_$2; rm -rf $W; mkdir -p $W; timeout 115 node $D/shot.mjs $D/../$1/preview $W "$5" ${7:-480} ${8:-300} $3 "$6" | grep -v ERR_FAILED; python3 $D/sheet.py ${SCR:-/tmp}/$2.jpg $4 $(ls -tr $W/*.jpg)
