#!/bin/bash
# push.sh "message" paths... : commit and push
M="$1"; shift; cd $(dirname $0)/..; git add "$@" && git commit -qm "$M

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01XwMBnTmNJ86NVYpyM6LpSj"; for i in 1 2 3 4; do git push -q -u origin claude/friendly-ride-3xmydp && break; sleep $((2**i)); done; git status --short | head -5; git log --oneline | head -1
