#!/bin/sh
# Session 151, registered (0920): the product check. Draws its sample from chunks c1..cK's evidence (fresh_strangers.py select, seed 2512, 200 drawn), searches it with --window-rule shifted-240 (build s151-a), and compares the product's counts with the replay. K is work/s151/K (score.sh). Usage: check.sh JOBS.
. /home/razorjack/Projects/opensource/gunfinger/work/s151/run.sh
W=/home/razorjack/.t3/worktrees/gunfinger/s151-window-rules-fresh-50c481ce901c3ce6
N="$HOME/.local/share/gunfinger/nas-dnb-peaks"
M=/home/razorjack/Projects/opensource/gunfinger
E=work/bin/s151-a/gunfinger-eval
R="--collection-root /mnt/atlas/Music/dnb"
I="--invariant-peaks-dir $M/work/invariant/peaks-262 invariant-nas --ladder-peaks-dir $N --collection-peaks-dir $M/work/invariant/peaks-nas"
LX="--ladder-index $M/work/indexes/library-nas-dnb-peaks.index"
F=work/s151/w
G=work/s151/check
mkdir -p $G/panels $G/reports/library-nas-dnb-peaks
cp -p work/reports/library-nas-dnb-peaks/duplicate-clusters.json work/reports/library-nas-dnb-peaks/library-map.json $G/reports/library-nas-dnb-peaks/
K=$(cat work/s151/K) || exit 1
A=""
for c in $(seq 1 $K); do for k in control blend; do
  n=s151-panel-seed-2511-c$c-$k
  A="$A work/s151/panels/$n.json,$F/reports/library-nas-dnb-peaks/panel-$n.json,$F/lines/evidence-c$c-$k.jsonl"
done; done
nice -n 15 python3 $W/scripts/analysis/fresh_strangers.py select --seed 2512 --random 200 $G/panels $A || exit 1
B=""
for k in control blend; do
  n=s151-check-seed-2512-$k
  nas check-$k $E --work $G --jobs $1 --window-rule shifted-240 $I panel --panel $G/panels/$n.json $R $LX || exit 1
  B="$B $G/panels/$n.json,$G/reports/library-nas-dnb-peaks/variant-shifted-240/panel-$n.json"
done
nice -n 15 python3 $W/scripts/analysis/fresh_strangers.py product-check --selection $G/panels/selection.json work/s151/check.json $B --evidence $A > work/s151/check.txt 2>&1 || exit 1
echo "check done $(date -Is)" | tee -a work/s151/logs/queue.log
