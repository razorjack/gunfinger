# Session 192 checks

Base `05f649bd19917f1d45f42d50fd02cf2f668b7424`, clean
`s192-shared-fixtures`. Use primary `work/s192` as S, keep ACTIVE.
Run in the assigned wrapper (five cores, one during review). Check 75 GiB
plus 30 GiB headroom before builds and runs. Stay within 15 GiB RAM.

- [x] Check affinity, assignment, startup rules, local history and storage.
- [x] Read prior evidence. Design synthetic controls, tests and scoring.
- [x] First independent review, corrections and registration. Write REGISTERED.
- [ ] Run only calibration. Check controls, provenance and paired counts.
- [ ] Final independent review, repeat checks, update records and WORK-DONE.

No tuning or real data. Stop if the registered checks fail.

## Reproduction

Use an empty private parent S and root checkout. Python 3.11 or newer,
FFmpeg and FFprobe, stable Rust with the locked dependencies available
offline. Run in the session wrapper here. Set umask 077 and use S for
temporary and build files. Use new output directories. Search only after review, registration
commit and recording its full SHA in S/REGISTERED. For a later repeat,
use the corresponding registered checkout and marker.

```sh
set -eu
export CARGO_TARGET_DIR="$S/target" TMPDIR="$S/tmp"
mkdir -p "$TMPDIR"
python3 -B scripts/analysis/space.py 105 "$S"
cargo build --offline --locked --release --no-default-features -p gunfinger
python3 -B -m unittest discover -s scripts/analysis -p test_shared_signals.py
test "$(git rev-parse HEAD)" = "$(cat "$S/REGISTERED")"
python3 -B scripts/analysis/shared_search.py "$S/target/release/gunfinger" \
  "$S/run" --split calibration --jobs 5
python3 -B scripts/analysis/shared_score.py "$S/run" "$S/score" --split calibration
```

[1150](experiments/1150-shared-signals.md) specifies the complete draw.
The runner rejects existing destinations and uses an empty configuration,
one isolated peak store per seed and arm, one job per CLI and no saved index.
Keep run in place for replay. To recheck, give the scorer a fresh output
path and compare both JSON files byte for byte. It checks the saved
reports and designs against the two digest lists, without reading WAVs.
Keep both lists, versions, statistics, logs and reports after verification.
An interrupted run has no complete output list. Check the log and resolve
mechanical failures before restarting unchanged in a fresh directory.

For a separately authorised later experiment, freeze the candidate and
comparison first. Use these scripts at the registration revision with
each compatible binary on exactly the same design in separate directories.
Require matching input digest lists. The alternate split name is
`reserve`. Never generate it as a smoke test. The scorer expects report
schema 3, the same two confidence rules and the same first-grid evidence
across rules within each binary. A change to this contract needs a new plan.

## Local verification and recovery

The 105 GiB space check passed with 324 GiB available. The offline release
build used Rust 1.98.0. S/build.log and S/build.resources record it.
S/check ran `scripts/check-public.sh` in the 224-file source subset
listed in [session 186](session-186-checklist.md#building-the-test-tree)
without text substitutions. Detached session `gf192public26` on S/sock,
S/public.log ended with EXIT=0. Both Clippy runs, 1,151 Rust tests,
14 Node tests and 45 Python tests passed on Linux without skips.
S/tests.log records the separate synthetic checks on seed zero and
constructed reports. No private suite.

Run S/job in detached session `gf192cal26` on S/sock after registration.
Inspect S/run.log for the exit line, S/run.resources, S/score.resources
and S/registered.sha256 before recovery. S/audit.py is a local independent
recount directly from play levels in the 5,760 saved reports. Compare
against the segment checks in the scorer.

The first independent Sol high review found a missing seed in paired
comparisons when the second condition added a relative. Retained the
seed and added a regression. Count compatible files and queries on
identical cues. Save both grids and the fitted position for the strongest
partial errors, including additions. The commands now stop on failure.
S/tests2.log records all 18 passing tests. Four constructed checks in
S/control-tests covered the two stopping boundaries and a false positive.
