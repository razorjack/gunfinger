#!/bin/sh
cd /home/razorjack/Projects/opensource/gunfinger || exit 1
for c in 1 3 5; do sh work/s151/chunk.sh $c 9 || exit 1; done
echo "queue-a done $(date -Is)" | tee -a work/s151/logs/queue.log
