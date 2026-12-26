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
- [ ] Search once, freeze, replay the 18 s controls, then compare lengths.
- [ ] Audit, obtain fresh review, verify, commit, write WORK-DONE and notify integration.

## Replay

From the repository root, let W be the absolute primary work directory,
S its private s197 directory and D the day directory above. Run under
`"$D/run-serial" bash` with PATH including the installed stable Rust.
Use cached locked dependencies, FFmpeg and FFprobe, Python 3.11+ and
Node 22.7+. The inputs below are only the archived calibration outputs.
Use new destinations. Never overwrite an attempt.

```sh
set -eu
umask 077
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
# Only after review and registration
test "$(cat "$S/REGISTERED")" = "$(git rev-parse HEAD)"
python3 -IB scripts/analysis/space.py 90 "$S"
python3 -IB scripts/analysis/shared_length.py "$W/s192" "$S/run" \
  "$S/target/release/gunfinger" >"$S/search.log" 2>&1
pin=$(awk '/^Frozen reports / {print $3}' "$S/search.log")
python3 -IB scripts/analysis/shared_length_score.py "$W/s192" "$S/run" \
  "$pin" "$S/result.json"
```

For audit repeat just the last two commands into a fresh output and
compare bytes. Keep the report tree at its original path. The scorer
regenerates all WAV digests in memory. Each of 192 groups searches
18 queries with both rules on two fresh catalogues using one job per
CLI, up to 16 groups together. Keep the two log digests, frozen lists,
CLI logs, statistics and reports. The scorer needs no peak store or WAV.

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
and S/test2.log passed 11 then 14 tests. No study search or score.

Launch S/launch under run-serial after registration. Detached session
gf197length26 on S/sock runs S/job. Inspect S/job.log, search.log,
score.log and their exit lines, search.time, score.time and S/pinned.
Keep the original S/run. Never repeat an intact search.

S/public.log ended EXIT=0. Formatting, both Clippy runs, 1,151 Rust,
14 page and 45 Python tests passed without skips. Removed the fixture
link and empty checkout work directory. No private suite.
