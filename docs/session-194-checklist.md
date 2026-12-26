# Session 194 checks

- Clean assigned branch at [base](brief-194.md), numbered note 1162.
  Primary work/s194 (S) protected by ACTIVE. Leave for integration.
  Use the day directory's run-serial for all work, umask 077,
  CPUs 0–31 (16 physical), 32 GiB RAM, 120 GiB additional storage
  plus 30 GiB headroom. Startup space checks passed at 150 GiB
  under S and 31 GiB in the checkout (same volume). TMPDIR under S.
- Review historical evidence, estimate resources, test generated
  examples and public fixtures only. Obtain independent read-only
  review before committing the protocol. Save SHA in S/REGISTERED.
- Verify reach against all 936 placements. Stop on discrepancy or
  fewer than 47. If justified, run one blind development batch.
- Verify paired results and obtain fresh independent review.
  Check both verdict diffs, commit locally, leave S/WORK-DONE.

## Registered commands

Run from the assigned root under run-serial, using cached dependencies,
S as above and W as the primary work directory. Check 55 GiB before
each stage. Estimated 6 GiB old query copies, 2 GiB new queries,
under 5 GiB reference audio using links within S, under 10 GiB builds
and traces. Budget 16 single-query workers, well under 32 GiB with
one in-memory index and one fitted-slice array per worker. The 3,336
searches with native replay need fewer searches than 1140. Allow
up to an hour per stage. Time each command with /usr/bin/time -v.
Use a private tmux socket under S and record log and EXIT before
recovery. Never overwrite completed runs.

```sh
export CARGO_TARGET_DIR="$S/target" CARGO_NET_OFFLINE=true TMPDIR="$S/tmp"
python3 -IB scripts/analysis/space.py 55 "$S"
cargo build --frozen --release -p gunfinger --jobs 16
CARGO_TARGET_DIR="$S/target-fixture" scripts/check-public.sh
python3 -IB scripts/analysis/build_spectral.py "$S/build" "$S/target/release/deps"
"$S/build/tests"
rustfmt --edition 2024 --check scripts/analysis/spectral_{fit,probe}.rs
(cd scripts/analysis && SPECTRAL_PROBE="$S/build/probe" python3 -B -m unittest -v test_spectral_study)
python3 -IB scripts/analysis/spectral_study.py reach "$W" "$S" "$S/build/probe"
python3 -IB scripts/analysis/spectral_score.py "$S/reach"
# Only after checking the result and recording the reach note.
python3 -IB scripts/analysis/spectral_study.py pilot "$W" "$S" "$S/build/probe"
python3 -IB scripts/analysis/spectral_score.py "$S/pilot"
```

## Before registration

The release build and public suite passed (S/build.log, S/public.log,
exit 0). Both Clippy runs, 1,151 Rust, 14 page and 45 Python tests,
no skips. Linux x86-64, Rust 1.99.1 and Python 3.15.3. The probe built
in S/build1, moved unchanged to S/build (compile1.log). Checked the
append-only diff. Three Rust and seven Python fixtures passed (test1.log).

Independent Sol high review prompted three changes. Reconstruct the
historical second-search union from both grids, require exposure of
a partial-copy omission and check uniqueness of the new native PCM.
Added a union fixture. S/launch runs S/stage under the wrapper on a
private socket S/tmux as gf194-reach-a and conditionally gf194-pilot-a.
Check S/pinned against the probe and diff, S/REGISTERED, stage.log
and stage.time (replace stage with reach or pilot). Keep ACTIVE.
After review rustfmt, all three Rust and all eight Python fixtures passed
without skips (S/rust-tests.log and S/test2.log, exit 0).

## Reach

S/REGISTERED contains `00c8d0e7a010fec81fe4790fa048463348163199`.
The first run gf194-reach-a exited 0 (reach.log), 85.24 s wall,
1,094.13 s user, 42.21 s system, reported peak RSS 107,864 KiB
(reach.time). Timings indicative. The probe and diff digests matched.
S/reach holds the manifests, blind traces, truth and result.json
(`6038ec0ed636c0ac04282492f36c0c4a81c79ec4463dcdd4bfa0dcc79bfd9704`).
S/recount.py reach independently replayed the stored 188 vectors
and reproduced every total (verify-reach.log, exit 0).
[1171](experiments/1171-spectral-reach.md) permits the one pilot.

## Pilot and scoring repair

gf194-pilot-a completed the blind batch, then stopped at the first
per-arm maximum ([1172](experiments/1172-spectral-counter.md)).
S/pilot.log ends EXIT=1. S/pilot.time records 247.41 s wall,
3,053.22 s user, 184.80 s system, reported peak RSS 160,348 KiB.
Preserved S/pilot, S/traces.sha256 and both logs. All nine study
fixtures passed including the new synthetic matrix (S/test3.log).
Check S/pinned and S/traces.sha256 before and after the last scoring
command above. No second batch.

## Results and checks

At `04eca655` scoring alone exited 0 (S/score.log, 1.10 s wall,
48,408 KiB reported peak RSS). Both digest checks passed.
S/pilot/result.json SHA-256
`97b142d3e37505d7cc2244763797286d4dad816166b0c0a3ad3fbb7d934d0d0e`.
S/recount.py pilot independently verified scores, cuts and 70
arm/rule summaries (verify-pilot.log). S/verify.py checked the actual
index links and digests, exposed copy count and same-query tie
(audit.log). S/summary.py and S/detail.py give the aggregate breakdown.
Both scoring commands reproduced the result files and pilot ledger
byte for byte under S/replay from saved evidence (replay-reach.log
and replay-pilot.log). [1173](experiments/1173-spectral-results.md)
ends the study. No fallback or further draw.

## Final verification

The fresh independent Sol high review confirmed the stop, the
partial-copy exposure and the scoring repair. Clarified that input
counts refer to files. Recording independence remains unverified.
Rustfmt and the three Rust and nine Python study tests passed again
(S/final-rust.log and S/final-python.log, exit 0). S/links.py checked
new links and note lengths. Both protected files have empty staged
and working diffs. Removed the Cargo build directories, temporary test
fixtures, instrumented source copy and intermediate library. Retained
the executable, patch, manifests, audio and traces for local audit.
No jobs or reviews remain. Keep ACTIVE for the integration audit.
