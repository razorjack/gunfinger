#!/bin/sh
# Session 151, pilot (seen: session 135's pilot, seed 2350, 50 recordings): timing of the ladder's default search with --ladder-evidence, and a test of the scorer. Usage: pilot.sh JOBS.
. /home/razorjack/Projects/opensource/gunfinger/work/s151/run.sh
J=$1
N="$HOME/.local/share/gunfinger/nas-dnb-peaks"
M=/home/razorjack/Projects/opensource/gunfinger
E=work/bin/s151-a/gunfinger-eval
R="--collection-root /mnt/atlas/Music/dnb"
I="--invariant-peaks-dir $M/work/invariant/peaks-262 invariant-nas --ladder-peaks-dir $N --collection-peaks-dir $M/work/invariant/peaks-nas"
LX="--ladder-index $M/work/indexes/library-nas-dnb-peaks.index"
F=work/s151/pilot
mkdir -p $F/reports/library-nas-dnb-peaks $F/lines
cp -p work/reports/library-nas-dnb-peaks/duplicate-clusters.json work/reports/library-nas-dnb-peaks/library-map.json $F/reports/library-nas-dnb-peaks/
for c in control blend; do
  P=work/s135/panels/s135-pilot-seed-2350-c1-$c.json
  run pilot-render-$c $E --work $F --jobs $J $I panel --panel $P $R --render-only || exit 1
  nas pilot-ladder-$c $E --work $F --jobs $J --ladder-evidence $F/lines/evidence-$c.jsonl $I panel --panel $P $R $LX || exit 1
done
echo "pilot done $(date -Is)" | tee -a work/s151/logs/queue.log
