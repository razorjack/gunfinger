#!/bin/sh
# Session 151, registered (0920): K decided once from the run log (fresh_strangers.py cutoff: the last chunk with every chunk up to it searched, both files, by 08:15), then the score of chunks c1..cK, once. Usage: score.sh.
W=/home/razorjack/.t3/worktrees/gunfinger/s151-window-rules-fresh-50c481ce901c3ce6
cd /home/razorjack/Projects/opensource/gunfinger || exit 1
F=work/s151/w
[ -e work/s151/score.json ] && { echo "scored already"; exit 1; }
[ -e work/s151/K ] || nice -n 15 python3 $W/scripts/analysis/fresh_strangers.py cutoff work/s151/logs/queue.log work/s151/K || exit 1
K=$(cat work/s151/K)
A=""
c=1
while [ $c -le $K ]; do
  for k in control blend; do
    n=s151-panel-seed-2511-c$c-$k
    A="$A work/s151/panels/$n.json,$F/reports/library-nas-dnb-peaks/panel-$n.json,$F/lines/evidence-c$c-$k.jsonl"
  done
  c=$((c + 1))
done
nice -n 15 python3 $W/scripts/analysis/fresh_strangers.py score work/s151/score.json $A > work/s151/score.txt 2>&1 || exit 1
nice -n 15 python3 $W/scripts/analysis/window_rules.py check $(for c in $(seq 1 $K); do for k in control blend; do printf '%s ' $F/lines/evidence-c$c-$k.jsonl; done; done) > work/s151/replay-check.txt 2>&1 || exit 1
echo scored
