#!/bin/sh
# Session 151: run NAME CMD... logs to work/s151/logs/NAME.log with /usr/bin/time -v and an exit line; nas NAME CMD... holds a NAS slot (the wait is not timed).
cd /home/razorjack/Projects/opensource/gunfinger || exit 1
L=work/s151/logs
mkdir -p $L
run() {
  name=$1; shift
  if [ -f $L/$name.log ] && [ "$(tail -1 $L/$name.log)" = "exit 0" ]; then return 0; fi
  echo "start $name $(date -Is)" | tee -a $L/queue.log
  nice -n 15 /usr/bin/time -v "$@" > $L/$name.log 2>&1
  code=$?
  echo "exit $code" >> $L/$name.log
  echo "end $name exit $code $(date -Is)" | tee -a $L/queue.log
  return $code
}
nas() {
  name=$1; shift
  if [ -f $L/$name.log ] && [ "$(tail -1 $L/$name.log)" = "exit 0" ]; then return 0; fi
  echo "start $name $(date -Is)" | tee -a $L/queue.log
  nice -n 15 work/night-2026-12-19/nas-slot.sh /usr/bin/time -v "$@" > $L/$name.log 2>&1
  code=$?
  echo "exit $code" >> $L/$name.log
  echo "end $name exit $code $(date -Is)" | tee -a $L/queue.log
  return $code
}
