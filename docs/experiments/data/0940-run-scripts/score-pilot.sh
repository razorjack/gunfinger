#!/bin/sh
# Session 153: the pilot's score (seen recordings) and its product check run. Usage: score-pilot.sh.
W=/home/razorjack/.t3/worktrees/gunfinger/s153-relatives-by-place-03ba7bd7866a29fb
cd /home/razorjack/Projects/opensource/gunfinger || exit 1
F=work/s153/pilot; A=""
for a in present absent; do for c in 1 2; do n=s153-pilot-seed-1530-c$c-$a; A="$A --$a $F/panels/$n.json,$F/reports/library-nas-dnb-peaks/panel-$n.json,$F/lines/evidence-c$c-$a.jsonl"; done; done
nice -n 15 python3 $W/scripts/analysis/relatives_by_placement.py score work/s153/pilot-score.json $A
