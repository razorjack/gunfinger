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
