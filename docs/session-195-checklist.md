# Session 195 checks

- Clean assigned branch at the [brief](brief-195.md) base, latest note
  1173. Primary work/s195 (S) protected by ACTIVE. Primary
  work/day-2026-12-26/run-serial, umask 077, CPUs 0–31 (16 cores),
  32 GiB RAM. space.py passed 150 GiB for S (120 plus 30 headroom)
  and 31 for checkout.
- Verify what can be reconstructed from the two studies. Pin scratch
  instrumentation, native comparisons and scoring. Test public
  fixtures and isolated cases only.
- Obtain method review, commit registration and write REGISTERED.
  Run once, verify, review independently, record findings, sign off
  WORK-DONE and notify integration. Leave ACTIVE.

## Registered commands

Run from the root with the primary work directory W and S above.
Use the day directory's run-serial for all commands, including the
detached job. Python 3.11+, installed stable Rust and cached locked
dependencies, FFmpeg. Use fresh output paths. Allow 10 GiB builds,
2 GiB generated fixtures and 10 GiB traces with 30 GiB headroom.
One catalogue at a time, 16 workers. Keep measurements local.

```sh
set -eu
umask 077
export PATH="$HOME/.cargo/bin:$PATH" CARGO_TARGET_DIR="$S/target" TMPDIR="$S/tmp"
mkdir -p "$TMPDIR"
python3 -IB scripts/analysis/space.py 55 "$S"
CARGO_TARGET_DIR="$S/target-fixture" scripts/check-public.sh
cargo build --frozen --release -p gunfinger --jobs 16
python3 -IB scripts/analysis/build_passage_gain.py "$S/build195" "$S/target/release/deps"
rustfmt --edition 2024 --check scripts/analysis/passage_{fit,gain}.rs
(cd scripts/analysis && PASSAGE_PROBE="$S/build195/probe" python3 -B -m unittest -v test_passage_gain)
# Only after review and registration
test "$(cat "$S/REGISTERED")" = "$(git rev-parse HEAD)"
python3 -IB scripts/analysis/space.py 55 "$S"
python3 -IB scripts/analysis/passage_study.py "$W" "$S/run" "$S/build195/probe"
python3 -IB scripts/analysis/passage_score.py "$W" "$S/run" "$S/result.json"
```

[Protocol](research/2026-12-26-gain-passages.md). Launch S/job under
tmux gf195-paired-a on S/tmux. Inspect S/run.log and its EXIT line,
S/run.time, S/score.time and S/pinned before recovery. Never repeat
an intact search. To replay, run just the last command with a fresh
output file and compare bytes. Keep S/run/frozen.json, the 78 traces,
build diff, binary and logs after removing generated signals.

## Before registration

Public fixtures passed (S/public.log, EXIT=0). Both Clippy runs,
1,151 Rust tests, 14 page tests and 45 Python tests without skips.
Rust 1.99.1, Python 3.15.3. Release dependencies and a reference
1140 scratch build passed (release.log, probe.log, 1140-tests.log).
Prepared the scratch diff from the checkout root after a wrong working
directory in the preliminary digest calculation. Pinned it before
compilation. No historical search.

Independent Sol high review prompted three corrections. Reject links
before opening any calibration report, compare both deduplicated
overlap fields and attribute timed changes to a survivor contributing
to the scored event. Added three regression tests. S/build195.log and
S/test.log record the optimised build, rustfmt and 14 passing tests
including a blind search on generated noise, no skips. The first
unit-only runs omitted the release case until the probe was built.

## Registered run

S/REGISTERED contains `da7bd3f03b0762db980eb18e88427e00a4b1f559`.
S/launch ran S/job, gf195-paired-a, S/run.log EXIT=0. All 78
catalogues verified. S/run.time reports 17:50.90 wall, 15,038.61 s
user, 274.43 s system and peak RSS 102,892 KiB. S/score.time reports
2.16 s wall and 56,780 KiB. Indicative. The search froze the traces
before scoring. No repairs, exclusions or retries.

S/result.json SHA-256
`c3b212f5fea0dc2cfb8b473f8311e2cba9e60d332730e408948e49646d54a41f`.
S/recount.py checked the 78 digests and independently recomputed
1,184 counts across 54 groups. S/detail.py and S/diagnose.py verify
the breakdowns and that the pilot transitions all involved the same
query. A separate score replay matched byte for byte. See
[1181](experiments/1181-gain-passage-results.md).

## Final verification

A fresh independent Sol high review verified all 78 trace digests
and recomputed 3,432 aggregate counts. No blockers. Clarified that
the partial-copy comparisons were the 1150 cues and 1173 pilot.
S/final.log and S/after-cleanup.log ended EXIT=0. Rustfmt, three
original probe tests, 14 study tests, 1,184 recount checks, five
tables and byte replay passed again after removing the generated
WAVs, build caches and intermediate source copies. S/links.py
checked links and note lengths. Both verdict files have empty
working and staged diffs. Keep S/ACTIVE until integration.
