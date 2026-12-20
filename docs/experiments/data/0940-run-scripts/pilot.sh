#!/bin/sh
# Session 153, pilot (seen recordings, seed 1530, 30 recordings in 2 chunks): timing and a test of the scorer. Usage: pilot.sh JOBS.
cd /home/razorjack/Projects/opensource/gunfinger || exit 1
for c in 1 2; do
  sh work/s153/arm.sh pilot 1530 $c present $1 &
  sh work/s153/arm.sh pilot 1530 $c absent $1 &
  wait
done
echo "pilot done $(date -Is)" | tee -a work/s153/logs/queue.log
