#!/bin/sh
# Session 153: the renders of the registered panel (seed 1532), before registration (rendering searches nothing). Usage: render.sh JOBS.
. /home/razorjack/Projects/opensource/gunfinger/work/s153/run.sh
N="$HOME/.local/share/gunfinger/nas-dnb-peaks"
M=/home/razorjack/Projects/opensource/gunfinger
E=work/bin/s153-a/gunfinger-eval
R="--collection-root /mnt/atlas/Music/dnb"
I="--invariant-peaks-dir $M/work/invariant/peaks-262 invariant-nas --ladder-peaks-dir $N --collection-peaks-dir $M/work/invariant/peaks-nas"
F=work/s153/w
mkdir -p $F/reports/library-nas-dnb-peaks $F/lines
[ -e $F/reports/library-nas-dnb-peaks/library-map.json ] || cp -p work/reports/library-nas-dnb-peaks/duplicate-clusters.json work/reports/library-nas-dnb-peaks/library-map.json $F/reports/library-nas-dnb-peaks/
for c in 1 2 3 4 5 6 7; do for a in present absent; do
  run panel-render-c$c-$a $E --work $F --jobs $1 $I panel --panel work/s153/panels/s153-panel-seed-1532-c$c-$a.json $R --render-only || exit 1
done; done
echo "render done $(date -Is)" | tee -a work/s153/logs/queue.log
