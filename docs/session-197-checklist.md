# Session 197 checks

Clean `s197-shared-length` at the [brief](brief-197.md) base. Latest
numbered experiment 1181. Primary work/s197 (S) has ACTIVE. Leave it
for integration. Run under primary work/day-2026-12-26/run-serial,
umask 077. Verified CPUs 0–31 (16 cores), 24 GiB RAM budget, 60 GiB
additional disk and 30 GiB headroom. space.py passed 90 GiB on both
S and the checkout with 320 GiB available. Keep temporary files,
builds and evidence under S.

- [x] Verify assignment, startup records and data limits.
- [x] Check the historical method, build offline and run public fixtures.
- [x] Test nested copies, blind searches and paired scoring on fixtures.
- [x] Obtain method review, correct findings, commit and write REGISTERED.
- [x] Search once, freeze, replay the 18 s controls, then compare lengths.
- [x] Audit the results, obtain a fresh review and verify after cleanup.

## Scorer-only audit

From the repository root, let W be the absolute primary work directory,
S its private s197 directory and D the day directory above. Run under
`"$D/run-serial" bash` with PATH including the installed stable Rust.
Use Python 3.11+. From the final session checkout, verify the saved
run at its original path. Give the scorer a fresh destination. It
regenerates WAV digests in memory and needs no peak store or WAV.

```sh
set -eu
umask 077
export TMPDIR="$S/tmp"
mkdir -p "$TMPDIR"
sha256sum -c "$S/results.sha256"
pin=$(awk '/^Frozen reports / {print $3}' "$S/search.log")
python3 -IB scripts/analysis/shared_length_score.py "$W/s192" "$S/run" \
  "$pin" "$S/audit.json"
cmp "$S/result.json" "$S/audit.json"
```

## Full reproduction

The search ran at `1560b79ddefa8c037a3dd05fc82d97723391c94f`.
Only for a separately authorised repeat, start a fresh linked checkout
at that registration commit. Keep S/REGISTERED and the original run
intact. Use cached locked dependencies, FFmpeg and FFprobe, Python
3.11+ and Node 22.7+. The commands below use fresh destinations.
Each of 192 groups searches 18 queries with both rules on two fresh
catalogues using one job per CLI, up to 16 groups together.

```sh
set -eu
umask 077
test "$(cat "$S/REGISTERED")" = "$(git rev-parse HEAD)"
test ! -e "$S/run-repeat" && test ! -e "$S/search-repeat.log" || exit 1
export TMPDIR="$S/tmp" CARGO_TARGET_DIR="$S/target"
mkdir -p "$TMPDIR"
python3 -IB scripts/analysis/space.py 90 "$S"
cargo build --frozen --release --no-default-features -p gunfinger
python3 -IB scripts/analysis/space.py 90 "$S"
# In a fresh checkout with no previous work/tests
mkdir -p work "$S/fixtures"
ln -s "$S/fixtures" work/tests
scripts/check-public.sh
unlink work/tests
(cd scripts/analysis && python3 -ESB -m unittest -v test_shared_length)
python3 -IB scripts/analysis/space.py 90 "$S"
python3 -IB scripts/analysis/shared_length.py "$W/s192" "$S/run-repeat" \
  "$S/target/release/gunfinger" >"$S/search-repeat.log" 2>&1
pin=$(awk '/^Frozen reports / {print $3}' "$S/search-repeat.log")
python3 -IB scripts/analysis/shared_length_score.py "$W/s192" "$S/run-repeat" \
  "$pin" "$S/result-repeat.json"
```

## Before registration

S/timed captures each command under /usr/bin/time -v in S/NAME.time
and ends S/NAME.log with EXIT. Release passed (release, Rust 1.99.1).
The first public fixture tests used their hard-coded checkout work/tests
path despite TMPDIR and CARGO_TARGET_DIR. They removed their files.
Redirected the empty directory to S/fixtures for the rest of the run.
Use the link from the start on replay.

The first independent Sol high review confirmed the geometry.
Added direct swap counts, a joint table of default and shifted changes
in affected queries, separate same-segment and file-level grid checks
and path restrictions derived from the Git common directory. S/tests.log
and S/test2.log passed 11 then 14 tests. No study search or score preceded registration.

Launch S/launch under run-serial after registration. Detached session
gf197length26 on S/sock runs S/job. Inspect S/job.log, search.log,
score.log and their exit lines, search.time, score.time and S/pinned.
Keep the original S/run. Never repeat an intact search.

S/public.log ended EXIT=0. Formatting, both Clippy runs, 1,151 Rust,
14 page and 45 Python tests passed without skips. Removed the fixture
link and empty checkout work directory. No private suite.

## Registered run and audit

S/REGISTERED contains `1560b79ddefa8c037a3dd05fc82d97723391c94f`.
S/job.log, S/search.log and S/score.log ended EXIT=0. One attempt.
All 192 groups completed. Search including generation took 9:07.93
wall, score including regeneration 14.63 s. The respective maximum
RSS readings were 60,232 and 63,216 KiB. These are command readings,
not sums over the parallel workers. Python's fork server leaves worker
CPU out of the parent measurements. Timings are indicative. S/run
occupied 3.5 GiB and S/target 3.2 GiB. Python 3.15.3 on Linux.

S/results.sha256 records SHA-256 for the input list, report list and
aggregate result in that order.

```text
78254493cc4a3c9cab16d1711ff2ad3cc8b62f83a730a2a8d5e086a9efecbb6a
0329c2a1fb54b5e43bf6a1c5f861e5a955bf4c666ffa3251f7ca70ca36244c25
577efb41a469e0e65dec6fb7b7d0ec18bae2bb1fc4a646f7602060fc3adf774f
```

All inputs, membership, reported levels, settings and historical
comparisons passed. S/pcm.py verified the 384 alternative references
on disk, offsets and restored samples. S/recount.py checked the
13,824 saved reports independently from play confidence and compared
14,756 aggregate fields. S/detail.py and S/mechanism.py checked the
breakdowns, nominal boundaries and both counts on each confident
relative segment. See pcm.log, recount.log, detail.log and mech.log.
The WAV audit needs the generated files. All other checks replay from
saved outputs. [1201](experiments/1201-shared-length-results.md).

## Final verification

The second independent Sol high review verified the aggregates,
paired transitions, placement and omission counts. Separated the
scorer-only audit from a full run at the registration commit. No
change to the registered code. During review a source listing showed
the excluded seed constants before filtering. Some names in tracked
historical notes also passed the initial local filter. No other seed
was used and no reserved data or private input was opened.

S/replay.log and S/after-cleanup.log ended EXIT=0. Both checks ran
the 14 tests, reproduced the score byte for byte, repeated the
independent recount and matched the two diagnostic summaries.
S/cleanup.log records removal of 4,800 verified WAVs, 384 scratch
peak stores and the scratch build. Keep S/run, the audit scripts,
digests and logs (165 MiB total at this check). S/pinned retains the
binary digest. Leave ACTIVE in place for integration.
S/docs.py checked report links, experiment lengths and aggregate
tables against S/result.json. Both protected files had empty working
and staged diffs.
