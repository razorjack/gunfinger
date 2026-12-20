#!/bin/sh
# Session 153, registered (0940): the panel (seed 1532), chunk by chunk, the present and absent arms of a chunk side by side in two NAS slots of JOBS jobs each. Starts no chunk at or after 08:50 or after work/s153/STOP exists. Usage: queue.sh JOBS.
cd /home/razorjack/Projects/opensource/gunfinger || exit 1
[ -e work/s153/REGISTERED ] || { echo "not registered"; exit 1; }
for c in 1 2 3 4 5 6 7; do
  [ -e work/s153/STOP ] && break
  [ "$(date +%H%M)" -ge 0850 ] && break
  sh work/s153/arm.sh panel 1532 $c present $1 &
  sh work/s153/arm.sh panel 1532 $c absent $1 &
  wait
done
echo "queue done $(date -Is)" | tee -a work/s153/logs/queue.log
