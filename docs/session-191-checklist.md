# Session 191 checks

Confirmed [base and scope](brief-191.md), clean checkout, primary
work/s191/ACTIVE, affinity 3–10,19–26. Use primary work/s191 (S)
for temporary files, logs, recovery and results with umask 077.
Batch wrapper 191 for all work, 191-review for each read-only review.
Eight physical cores total, 24 GiB RAM, 115 GiB additional storage
and 30 GiB headroom. Startup check passed at 240 GiB.

- Trace refinement and check paired replay, eligibility and source reuse.
- Test on generated fixtures. Review independently before registration.
- Commit the protocol and write the full SHA to S/REGISTERED before scoring.
- Verify controls and results. Obtain a fresh independent review.
- Check both verdict diffs, commit locally, leave ACTIVE and write
  S/WORK-DONE for integration.

## Registered commands

Use Python 3.11+, FFmpeg and Rust on PATH with cached dependencies.
Run from the root under the batch wrapper. S is fresh session scratch,
SOURCE is the read-only 184 output root. Keep temporary files under S.
Allow space for simultaneous jobs and 30 GiB free after the batch.
Run the public fixture suite separately from release work. The private
suite reads restricted material.

```sh
set -eu
mkdir -p "$S/tmp"
export TMPDIR="$S/tmp" CARGO_NET_OFFLINE=true CARGO_TARGET_DIR="$S/target"
python3 -IB scripts/analysis/space.py 50 "$S"
CARGO_TARGET_DIR="$S/target-fixture" scripts/check-public.sh
cargo build --frozen --release -p gunfinger --jobs 8
python3 -IB scripts/analysis/build_gain.py "$S/build" "$S/target/release/deps"
"$S/build/tests"
rustfmt --edition 2024 --check scripts/analysis/gain_{probe,replay}.rs
(cd scripts/analysis && GAIN_PROBE="$S/build/probe" python3 -B -m unittest -v \
  test_refinement_gain test_mixing_conditions test_reproduce_public \
  test_unmixdb_window test_public_rescues test_fixed_hit_replay)
python3 -IB scripts/analysis/space.py 50 "$S"
python3 -IB scripts/analysis/refinement_gain.py "$SOURCE" "$S/run" "$S/build/probe" --jobs 8
python3 -IB scripts/analysis/gain_score.py "$S/run"
```

[Protocol](research/2026-12-26-refinement-protocol.md). The fixture
exercises a real release search with a generated pair of identical files,
one omitted, and changes only the diagnostic map. The application
command above generates the new offsets and both arms deterministically.
The scorer also runs on a fresh directory containing just folds.json
and the three numbered directories with plan.json and traces.jsonl.
Never overwrite a completed run. The temporary audio paths in plans
are informational after each batch.

Use detached tmux job gf191-gain-a with a private socket under S.
Check S/job, S/REGISTERED, S/binaries.sha256, S/run.log and the final
EXIT line, S/resources.log and completed batches before resuming.

## Before registration

The first public check stopped because Cargo was missing from PATH.
After adding the installed Cargo bin directory, S/public2.log ended
EXIT=0. Both Clippy runs, 1,151 Rust tests, 14 page tests and 45 Python
tests passed. The first release build (S/build.log, S/build1) passed
rustfmt, two Rust fixtures and all 67 scoped Python tests (S/test1.log).
No final skips. S/mock.py also ran the full scorer on synthetic rows
with 40 draws, checking 936 paired recoveries. S/links.py checks the
new links and experiment note lengths. S/verify.py is an independent
recount of native credits, wrong names, maxima and paired intervals.

Independent Sol high review before registration found that counting
all peaks could include points outside any pair. Count distinct endpoints
of native in-play pairs per attempt. Keep the all-peak diagnostic.
Added within-draw context reuse, maxima before suppression and separate
refinement and gain timings. Rust 1.99.1, Python 3.15.3, FFmpeg 9.0.3,
Linux x86-64. The final scratch build in S/build passed all three Rust
tests including an unpaired gain and a lost endpoint. All 68 scoped
tests passed without skips (S/tests2.log), including within-draw reuse.
Repeated the synthetic matrix. No study scoring before registration.

## Registered run

S/REGISTERED contains `3ad52c2049cad879614df11e98abbeb5b26be1a1`.
S/launch ran S/job and S/batch with the registered commands. The
first run exited 0 (S/run.log), 21:06.27 on a shared machine,
419,244 KiB reported peak RSS (S/resources.log). No deviations.
The probe and scratch diff digests matched before and after the job.
The original 184 control, study and summaries stayed read-only.

S/run holds folds.json and the historical plan and traces, then
0, 1 and 2 with 624 generated queries each, plans and traces. Temporary
WAVs removed after each batch. The registered summary.json SHA-256 is
`8b3828be29554ba0ad1054b0926f81cdbdf56c4febca374a023a204f99070250`.
S/verify.log confirms the independent paired recount. S/detail.py
and S/detail.log give the descriptive check of gains and remaining
misses from the same saved detections. No new searches.

## Final verification

A fresh independent Sol high review confirmed the isolation of gain,
the paired interval, the ten additional credits on five targets and
the split between window and hit shortfalls. No blockers. Replaying
the scorer from the saved evidence reproduced summary.json byte for
byte. S/check_tables.py caught two rows where the draft used shared
matches as the ordinary total. Corrected both totals and verified
all six analysis tables and the result table. The decision, gains,
losses and intervals were unchanged.

S/tests-final.log records the repeat of all 68 scoped tests with no
skips. All three Rust fixtures, rustfmt, links, note lengths and both
empty verdict diffs passed again. Removed the Cargo build directories,
generated source copies, intermediate binaries and duplicate recount.
Retained the registered probe, its diff, plans, traces and checks.
