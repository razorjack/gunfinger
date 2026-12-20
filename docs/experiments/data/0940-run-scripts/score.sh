#!/bin/sh
# Session 153, registered (0940): K decided once from the run log (relatives_by_placement.py cutoff: the last chunk with both arms of every chunk up to it searched by 08:50), then the replay check and the score of chunks c1..cK, once; the scorer checks K against the log again. Usage: score.sh.
W=/home/razorjack/.t3/worktrees/gunfinger/s153-relatives-by-place-03ba7bd7866a29fb
cd /home/razorjack/Projects/opensource/gunfinger || exit 1
F=work/s153/w
[ -e work/s153/score.json ] && { echo "scored already"; exit 1; }
[ -e work/s153/K ] || nice -n 15 python3 $W/scripts/analysis/relatives_by_placement.py cutoff work/s153/logs/queue.log work/s153/K || exit 1
K=$(cat work/s153/K)
A=""
for a in present absent; do
  c=1
  while [ $c -le $K ]; do
    n=s153-panel-seed-1532-c$c-$a
    A="$A --$a work/s153/panels/$n.json,$F/reports/library-nas-dnb-peaks/panel-$n.json,$F/lines/evidence-c$c-$a.jsonl"
    c=$((c + 1))
  done
done
nice -n 15 python3 $W/scripts/analysis/window_rules.py check $(for a in present absent; do for c in $(seq 1 $K); do printf '%s ' $F/lines/evidence-c$c-$a.jsonl; done; done) > work/s153/replay-check.txt 2>&1 || exit 1
nice -n 15 python3 $W/scripts/analysis/relatives_by_placement.py score work/s153/score.json $A --registered --log work/s153/logs/queue.log > work/s153/score.txt 2>&1 || exit 1
echo scored
