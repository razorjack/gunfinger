#!/bin/sh
# Session 151: the renders of the panel (seed 2511), before registration (rendering searches nothing). Usage: render.sh JOBS.
. /home/razorjack/Projects/opensource/gunfinger/work/s151/run.sh
N="$HOME/.local/share/gunfinger/nas-dnb-peaks"
M=/home/razorjack/Projects/opensource/gunfinger
E=work/bin/s151-a/gunfinger-eval
R="--collection-root /mnt/atlas/Music/dnb"
I="--invariant-peaks-dir $M/work/invariant/peaks-262 invariant-nas --ladder-peaks-dir $N --collection-peaks-dir $M/work/invariant/peaks-nas"
F=work/s151/w
mkdir -p $F/reports/library-nas-dnb-peaks $F/lines
[ -e $F/reports/library-nas-dnb-peaks/library-map.json ] || cp -p work/reports/library-nas-dnb-peaks/duplicate-clusters.json work/reports/library-nas-dnb-peaks/library-map.json $F/reports/library-nas-dnb-peaks/
for C in 1 2 3 4 5 6; do for k in control blend; do
  run render-c$C-$k $E --work $F --jobs $1 $I panel --panel work/s151/panels/s151-panel-seed-2511-c$C-$k.json $R --render-only || exit 1
done; done
echo "render done $(date -Is)" | tee -a work/s151/logs/queue.log
