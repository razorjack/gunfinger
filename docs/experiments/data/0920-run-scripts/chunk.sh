#!/bin/sh
# Session 151, registered (0920): one chunk of the panel (seed 2511), control then blend, rendered and searched once by the ladder's default matcher with --ladder-evidence, one NAS slot. Build s151-a. Usage: chunk.sh N JOBS.
. /home/razorjack/Projects/opensource/gunfinger/work/s151/run.sh
[ -e work/s151/REGISTERED ] || { echo "not registered"; exit 1; }
N="$HOME/.local/share/gunfinger/nas-dnb-peaks"
M=/home/razorjack/Projects/opensource/gunfinger
E=work/bin/s151-a/gunfinger-eval
R="--collection-root /mnt/atlas/Music/dnb"
I="--invariant-peaks-dir $M/work/invariant/peaks-262 invariant-nas --ladder-peaks-dir $N --collection-peaks-dir $M/work/invariant/peaks-nas"
LX="--ladder-index $M/work/indexes/library-nas-dnb-peaks.index"
C=$1; J=$2
F=work/s151/w
mkdir -p $F/reports/library-nas-dnb-peaks $F/lines
[ -e $F/reports/library-nas-dnb-peaks/library-map.json ] || cp -p work/reports/library-nas-dnb-peaks/duplicate-clusters.json work/reports/library-nas-dnb-peaks/library-map.json $F/reports/library-nas-dnb-peaks/
[ -e work/s151/STOP ] && exit 0
for k in control blend; do
  P=work/s151/panels/s151-panel-seed-2511-c$C-$k.json
  run render-c$C-$k $E --work $F --jobs $J $I panel --panel $P $R --render-only || exit 1
  nas ladder-c$C-$k $E --work $F --jobs $J --ladder-evidence $F/lines/evidence-c$C-$k.jsonl $I panel --panel $P $R $LX || exit 1
done
echo "chunk c$C done $(date -Is)" | tee -a work/s151/logs/queue.log
