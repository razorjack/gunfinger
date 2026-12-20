#!/bin/sh
# Session 153: one panel file (KIND pilot or panel, ARM present or absent), rendered then searched once by the ladder's default matcher with --ladder-evidence, in one NAS slot. Build s153-a. Usage: arm.sh KIND SEED CHUNK ARM JOBS.
. /home/razorjack/Projects/opensource/gunfinger/work/s153/run.sh
N="$HOME/.local/share/gunfinger/nas-dnb-peaks"
M=/home/razorjack/Projects/opensource/gunfinger
E=work/bin/s153-a/gunfinger-eval
R="--collection-root /mnt/atlas/Music/dnb"
I="--invariant-peaks-dir $M/work/invariant/peaks-262 invariant-nas --ladder-peaks-dir $N --collection-peaks-dir $M/work/invariant/peaks-nas"
LX="--ladder-index $M/work/indexes/library-nas-dnb-peaks.index"
K=$1; S=$2; C=$3; A=$4; J=$5
if [ "$K" = panel ]; then [ -e work/s153/REGISTERED ] || { echo "not registered"; exit 1; }; F=work/s153/w; P=work/s153/panels/s153-panel-seed-$S-c$C-$A.json; else F=work/s153/pilot; P=work/s153/pilot/panels/s153-pilot-seed-$S-c$C-$A.json; fi
mkdir -p $F/reports/library-nas-dnb-peaks $F/lines
[ -e $F/reports/library-nas-dnb-peaks/library-map.json ] || cp -p work/reports/library-nas-dnb-peaks/duplicate-clusters.json work/reports/library-nas-dnb-peaks/library-map.json $F/reports/library-nas-dnb-peaks/
run $K-render-c$C-$A $E --work $F --jobs $J $I panel --panel $P $R --render-only || exit 1
nas $K-ladder-c$C-$A $E --work $F --jobs $J --ladder-evidence $F/lines/evidence-c$C-$A.jsonl $I panel --panel $P $R $LX || exit 1
echo "$K c$C $A done $(date -Is)" | tee -a work/s153/logs/queue.log
