#!/bin/sh
# Session 153, registered (0940): the product check. Chunk c1's present arm (KIND panel, seed 1532; or the pilot) searched again on the same renders with --window-rule shifted-240 (build s153-a), once its registered render exists, then compared with the replay of its evidence. Usage: check.sh KIND SEED JOBS.
. /home/razorjack/Projects/opensource/gunfinger/work/s153/run.sh
W=/home/razorjack/.t3/worktrees/gunfinger/s153-relatives-by-place-03ba7bd7866a29fb
N="$HOME/.local/share/gunfinger/nas-dnb-peaks"
M=/home/razorjack/Projects/opensource/gunfinger
E=work/bin/s153-a/gunfinger-eval
R="--collection-root /mnt/atlas/Music/dnb"
I="--invariant-peaks-dir $M/work/invariant/peaks-262 invariant-nas --ladder-peaks-dir $N --collection-peaks-dir $M/work/invariant/peaks-nas"
LX="--ladder-index $M/work/indexes/library-nas-dnb-peaks.index"
K=$1; S=$2; J=$3
if [ "$K" = panel ]; then F=work/s153/w; P=work/s153/panels; G=--registered; else F=work/s153/pilot; P=work/s153/pilot/panels; G=; fi
n=s153-$K-seed-$S-c1-present
until [ "$(tail -1 $L/$K-render-c1-present.log 2>/dev/null)" = "exit 0" ]; do sleep 20; done
nas $K-check-c1-present $E --work $F --jobs $J --window-rule shifted-240 $I panel --panel $P/$n.json $R $LX || exit 1
until [ "$(tail -1 $L/$K-ladder-c1-present.log 2>/dev/null)" = "exit 0" ]; do sleep 20; done
nice -n 15 python3 $W/scripts/analysis/relatives_by_placement.py product-check work/s153/$K-check.json --evidence $P/$n.json,$F/reports/library-nas-dnb-peaks/panel-$n.json,$F/lines/evidence-c1-present.jsonl --product $F/reports/library-nas-dnb-peaks/variant-shifted-240/panel-$n.json $G > work/s153/$K-check.txt 2>&1 || exit 1
echo "check $K done $(date -Is)" | tee -a $L/queue.log
