# Session 188 checks

- Confirmed [base and limits](brief-188.md), clean checkout, primary
  `work/s188/ACTIVE` and CPU affinity 5–13,21–29. Leave ACTIVE in place.
  All scratch and logs under primary work/s188 (S), umask 077.
  Batch wrapper 188 throughout, 188-review for each independent review.
  Up to nine physical cores, 25 GiB RAM, 115 GiB disk plus 30 GiB free.
  Startup space check passed at 145 GiB.
- Trace 1080 and the ladder, specify paired controls and check feasibility.
  Test synthetic cases. Review before registration. Record the committed
  revision in S/REGISTERED before scoring. Stop on disagreement.
- Check stage counts, paired uncertainty, scope and interpretation.
  Review the results independently and verify both verdict diffs.
  Leave S/WORK-DONE for integration.

## Registered commands

Use Python 3.11+, Rust, FFmpeg and cached dependencies. Run from the
assigned checkout under the batch wrapper. S is fresh primary session
scratch. SOURCE is the read-only 184 output root. Put TMPDIR under S.
Allow 70 GiB free before each batch including headroom. The temporary
float controls are removed after the batch. Keep plans, checksums,
search traces, hit vectors and summaries local.

```sh
export CARGO_TARGET_DIR="$S/target" CARGO_NET_OFFLINE=true
python3 -B scripts/analysis/space.py 40 "$S" cargo build --frozen --release -p gunfinger --jobs 8
deps=$S/target/release/deps
rustc --edition 2024 -D warnings -O -L dependency="$deps" \
  --extern gunfinger_core="$(echo "$deps"/libgunfinger_core-*.rlib)" \
  --extern serde="$(echo "$deps"/libserde-*.rlib)" \
  --extern serde_json="$(echo "$deps"/libserde_json-*.rlib)" \
  scripts/analysis/blend_probe.rs -o "$S/probe"
# Repeat the rustc command with --test and -o "$S/probe-test".
"$S/probe-test"
rustfmt --edition 2024 --check scripts/analysis/blend_probe.rs
(cd scripts/analysis && BLEND_PROBE="$S/probe" python3 -B -m unittest -v \
  test_blend_diagnosis test_mixing_conditions test_reproduce_public \
  test_unmixdb_window test_public_rescues test_fixed_hit_replay)
python3 -B scripts/analysis/space.py 70 "$S"
python3 -IB scripts/analysis/blend_diagnosis.py "$SOURCE" "$S/run" "$S/probe" --jobs 8
python3 -IB scripts/analysis/blend_tables.py "$S/run"
```

[Protocol](research/2026-12-26-blend-protocol.md). Skip the full suite
because it reads restricted inputs. Run detached in tmux gf188-blend-a
on a dedicated socket in S. Read S/job, S/run.log, S/resources.log
and the EXIT line before resuming. Verify S/REGISTERED and the build
digest. Never overwrite an earlier run.

The first independent Sol high review identified an ordering error
in peak lookup, also found in our own check. Sort indices by refined
time and preserve extraction order for pairing. Use native overlap
credit throughout the search contrasts, restrict the final shortfalls
to compatible fits, count only additional placement witnesses and check
a second boundary treatment. Made the build limit explicit. The first
build used the wrapper limit of nine. Rechecked at eight jobs.
S/compile, S/tests and S/tests2.log cover the release helper, the
reversed-time Rust fixture and 68 Python tests including both off-grid
speeds, deliberately wrong maps, flank tapers and incompatible fits.
No skips. Linux only.

## Run and verification

S/REGISTERED contains `d0956597449d4def23c83d971b81f8d571d888c6`.
The detached job ran once, exit 0 in 42:57 on a shared host.
S/binaries.sha256 matched before and after the job. Linux x86-64,
Rust 1.99.1 and Python 3.15.3. Peak reported RSS 416,148 KiB.
The first temporary batch used about 13 GiB. S/run occupies 234 MiB
after removing temporary audio. No change to scoring or registration.

All three batches passed, 3,900 traces per batch. These cover 5,616
mixtures, 4,212 isolated probes and 1,872 boundary controls.
S/run/tables.json SHA-256
`2b5da79210a8505a865d9918871da2a5b883b5665888d2cf00abd0fb63bd1773`.
S/verify.py independently counted true-map bands and recomputed
the paired endpoints from S/run. See S/verify2.log, S/detail.log
and S/margins.log for checks and overlapping counts. The additional
cross-tabulations describe the registered measures. No new searches.

The fresh independent Sol high review confirmed the primary counts,
intervals and agreement across flank treatments. S/review-notes.py
verified the requested context ranges, fit modes and placement overlaps
on the saved traces (S/review-notes.log). S/check-record.py checked
all six analysis tables. S/links.py checked links and experiment note
lengths. The Rust fixture and all 68 Python tests passed again.
Both verdict diffs were empty.
