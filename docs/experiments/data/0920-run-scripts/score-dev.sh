#!/bin/sh
# Session 151, development (seen): the scorer on session 137's evidence of session 135's six control chunks; must give 0903/0906's counts.
cd /home/razorjack/Projects/opensource/gunfinger || exit 1
A=""
for c in 1 2 3 4 5 6; do A="$A work/s135/panels/s135-panel-seed-2351-c$c-control.json,work/s137/s135/reports/library-nas-dnb-peaks/panel-s135-panel-seed-2351-c$c-control.json,work/s137/s135/lines/evidence-c$c.jsonl"; done
nice -n 15 python3 /home/razorjack/.t3/worktrees/gunfinger/s151-window-rules-fresh-50c481ce901c3ce6/scripts/analysis/fresh_strangers.py score --unregistered work/s151/dev-s135-score.json $A
