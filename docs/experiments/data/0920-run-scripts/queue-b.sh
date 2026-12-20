#!/bin/sh
cd /home/razorjack/Projects/opensource/gunfinger || exit 1
for c in 2 4 6; do sh work/s151/chunk.sh $c 9 || exit 1; done
echo "queue-b done $(date -Is)" | tee -a work/s151/logs/queue.log
