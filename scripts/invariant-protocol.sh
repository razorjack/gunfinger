#!/bin/sh
# The invariant engine's 262-track protocol for one profile (brief 93), in
# one scratch work directory, resumable: a step whose log ends in "exit 0"
# and that was run with the same command is not run again, and a step run
# with another command stops the queue (brief 112). The table is written
# only when every report it reads is whole and was made under the profile
# and the derived rule (`invariant_protocol.py --check-complete`).
#
#   scripts/invariant-protocol.sh PROFILE WORK BUILD [JOBS]
#
# PROFILE is `v1` (version 1, the default, no option), `v0` (version 0)
# or variant names joined by `+` (`--invariant-variant`);
# WORK a scratch directory under work/ (never the regress directory);
# BUILD a directory holding `gunfinger-eval`; JOBS the threads each run
# uses (default: every thread).
#
# 1. The calibration set under the registered rule (version 1's or version
#    0's; for a design without a rule of its own version 0's, 40,35, given
#    by name), in WORK/cal (a report directory of its own, so that
#    `calibrate` reads nothing else):
#    Stakka's leave-outs 3 and 11 (seed 2026), the Stakka scan, sweep seed
#    2026; then `calibrate --engine invariant`.
# 2. The rule derived from it by experiment 0304's procedure, without
#    judgment: confident at twice the strongest false candidate (whatever
#    its windows), rounded up to a multiple of 5, in 3 windows; when that
#    reaches the weakest identifying detection, the geometric mean of the
#    two, rounded, and the collision noted. The possible tier is 5 hits
#    below (version 0's width; 0304 set it by a judgment of documented
#    relations, which this script does not make). Written to WORK/rule.txt.
# 3. Every panel under that rule (`--invariant-rule`) in WORK, the
#    calibration set's runs first.
#    Sweep seeds 2027-2029, the half-bin speeds, key lock, `robust`,
#    generated mixes of seed 2026 and their seconds, the scans of
#    razorjack-2003-03-29 and nocny-trans-vertical-2002-08-23, and the
#    shared panels' development halves (each run indexes the played file
#    and leaves it out).
# 4. The table: scripts/analysis/invariant_protocol.py WORK.
#
# Needs the invariant store of the library (work/invariant/peaks-262), the
# other library's invariant records (work/s91/invariant-other) and the
# ladder's store of it (work/s85/stores/other).
set -u
if [ $# -lt 3 ]; then
  echo "usage: $0 PROFILE WORK BUILD [JOBS]" >&2
  exit 2
fi
PROFILE=$1
W=$2
B=$3
JOBS=${4:-}
cd "$(dirname "$0")/.." || exit 1
E="$B/gunfinger-eval"
[ -x "$E" ] || { echo "no $E" >&2; exit 2; }
# A scratch directory strictly below work/, never the regress directory.
python3 -B scripts/analysis/space.py 10 "$W" || exit 1
mkdir -p "$W" || exit 1
REAL=$(realpath "$W")
ROOT=$(realpath work)
case "$REAL" in
  "$ROOT"/reports|"$ROOT"/reports/*) echo "refusing the regress directory" >&2; exit 2 ;;
  "$ROOT"/?*) ;;
  *) echo "WORK must lie below work/" >&2; exit 2 ;;
esac
L="$W/logs"
mkdir -p "$L" || exit 1
BUILD=$(sha256sum "$E" | cut -d' ' -f1)

# The scratch directory: the clusters, the render caches (copied, never
# shared, so that two protocols at once never write one file), the other
# library's map and clusters.
# A resumed run must be the same profile with the same build.
identity() {
  file=$1
  value=$2
  if [ -f "$W/$file" ] && [ "$(cat "$W/$file")" != "$value" ]; then
    echo "$W was started with another $file ($(cat "$W/$file")); use another directory" >&2
    exit 2
  fi
  printf '%s\n' "$value" > "$W/$file"
}

setup() {
  identity profile.txt "$PROFILE"
  identity build.txt "$BUILD"
  if [ -e "$W/setup.done" ]; then
    [ -f "$W/setup.done" ] && return 0
    echo "$W/setup.done is not a file" >&2
    exit 1
  fi
  # Render caches that do not exist yet are made by the runs themselves.
  # A cache is copied beside its place and renamed into it, so that a
  # failed copy never looks finished to a resumed run.
  copy() {
    [ -e "$1" ] || return 0
    to="$2/$(basename "$1")"
    if [ -e "$to" ]; then
      [ -d "$to" ] && return 0
      echo "setup failed: $to is not a directory" >&2
      exit 1
    fi
    rm -rf "$to.partial" || exit 1
    cp -r -p --reflink=auto "$1" "$to.partial" && mv "$to.partial" "$to" \
      || { echo "setup failed: $1" >&2; exit 1; }
  }
  for dir in "$W" "$W/cal"; do
    mkdir -p "$dir/reports" "$dir/sweep" || exit 1
    cp -p work/reports/duplicate-clusters.json "$dir/reports/" || exit 1
    copy work/sweep/seed-2026 "$dir/sweep"
  done
  mkdir -p "$W/reports/library-other" "$W/robust" "$W/mixes" "$W/shared" || exit 1
  for seed in 2027 2028 2029; do
    copy "work/sweep/seed-$seed" "$W/sweep"
  done
  copy work/robust/seed-2026 "$W/robust"
  copy work/mixes/seed-2026 "$W/mixes"
  for dir in work/shared/shared-material-*seed-2026-development-*; do
    copy "$dir" "$W/shared"
  done
  cp -p work/reports/library-nas-dnb-peaks/duplicate-clusters.json \
    work/reports/library-nas-dnb-peaks/library-map.json "$W/reports/library-other/" || exit 1
  touch "$W/setup.done" || exit 1
}

# step NAME ARGS...: one run with its log, /usr/bin/time -v and an exit line;
# the command is kept beside the log, and a resumed step is skipped only
# when it finished with the same command.
step() {
  name=$1
  shift
  if [ -f "$L/$name.log" ] && [ "$(tail -n 1 "$L/$name.log")" = "exit 0" ]; then
    if [ -f "$L/$name.cmd" ] && [ "$(cat "$L/$name.cmd")" = "$*" ]; then
      echo "done already: $name"
      return 0
    fi
    echo "$name finished with another command (see $L/$name.cmd); use another directory" >&2
    exit 2
  fi
  printf '%s\n' "$*" > "$L/$name.cmd" || exit 1
  echo "start $name $(date -Is)" | tee -a "$L/queue.log"
  /usr/bin/time -v "$@" > "$L/$name.log" 2>&1
  code=$?
  echo "exit $code" >> "$L/$name.log"
  echo "end $name exit $code $(date -Is)" | tee -a "$L/queue.log"
  return $code
}

setup || exit 1
F="--engine invariant"
[ "$PROFILE" != v1 ] && F="$F --invariant-variant $PROFILE"
[ -n "$JOBS" ] && F="$F --jobs $JOBS"
G="--work $W $F"
S=stakka-skynet-knowledge

# calibration TAG WORK-DIRECTORY [RULE OPTIONS]
calibration() {
  tag=$1
  C="--work $2 $F"
  shift 2
  step "$tag-leave-out-3" "$E" $C "$@" scan $S --leave-out 3 --seed 2026 || exit 1
  step "$tag-leave-out-11" "$E" $C "$@" scan $S --leave-out 11 --seed 2026 || exit 1
  step "$tag-scan" "$E" $C "$@" scan $S || exit 1
  step "$tag-sweep-2026" "$E" $C "$@" sweep --seed 2026 || exit 1
}

# A design without a rule of its own (any but version 1's and version 0's,
# however it is spelled) ran its calibration under version 0's 40,35; since
# session 112 the harness refuses to level it without a rule, so the rule is
# given by name exactly when the build refuses, and an older build runs as it
# did. The probe names a set that does not exist; `calibrate` writes no file,
# so it either stops at the refusal or prints a margin and changes nothing.
CAL_RULE=""
if "$E" --work "$W/cal" $F calibrate --set no-such-set 2>&1 | grep -q 'has no rule of its own'; then
  CAL_RULE="--invariant-rule 40,35"
fi
calibration cal "$W/cal" $CAL_RULE
# A build from before session 96 runs version 0 where `v1` passes no option.
python3 -B scripts/analysis/invariant_protocol.py --check-profile "$W/cal" "$PROFILE" || exit 1
step cal-margin "$E" --work "$W/cal" $F $CAL_RULE calibrate --set $S || exit 1
RULE=$(python3 -B scripts/analysis/invariant_protocol.py --derive-rule "$L/cal-margin.log") || exit 1
identity rule.txt "$RULE"
echo "rule $RULE" | tee -a "$L/queue.log"
R="--invariant-rule $RULE"
calibration ruled "$W" $R

for seed in 2027 2028 2029; do
  step "sweep-$seed" "$E" $G $R sweep --seed $seed || exit 1
done
step sweep-half-bin "$E" $G $R sweep --seed 2026 --speeds half-bin || exit 1
step sweep-key-lock "$E" $G $R sweep --seed 2026 --speeds key-lock || exit 1
step robust "$E" $G $R robust --seed 2026 || exit 1
step mixes "$E" $G $R mixes --seed 2026 --count 16 || exit 1
MIXES=$(python3 -B scripts/analysis/invariant_protocol.py --reports "$W" "$PROFILE")/mixes-seed-2026.json
step seconds "$E" $G $R seconds "$MIXES" || exit 1
for set in razorjack-2003-03-29 nocny-trans-vertical-2002-08-23; do
  step "scan-$set" "$E" $G $R scan $set || exit 1
done
O="--other-peaks-dir work/s85/stores/other --invariant-other-peaks-dir work/s91/invariant-other"
step shared-1 "$E" $G $R $O shared docs/panels/shared-material-seed-2026-development.json || exit 1
step shared-2 "$E" $G $R $O shared docs/panels/shared-material-2-seed-2026-development.json || exit 1
python3 -B scripts/analysis/invariant_protocol.py --check-complete "$W" "$PROFILE" "$RULE" || exit 1
python3 -B scripts/analysis/invariant_protocol.py "$W" > "$W/table.md" || exit 1
echo "protocol done $(date -Is)" | tee -a "$L/queue.log"
