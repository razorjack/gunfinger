# Session 199 checks

Clean `s199-boundary-hits` at the [brief](brief-199.md) base. Latest
numbered note 1212. Primary work/s199 (S) has ACTIVE. Leave for
integration. Use primary work/day-2026-12-26/run-serial throughout.
Verified CPUs 0–31 (16 cores), umask 077. Limit 24 GiB RAM and 60 GiB
additional storage with 30 GiB headroom. space.py passed 90 GiB on
S and checkout (320 GiB available). Keep temporary files under S.

- [x] Verify startup and access.
- [x] Determine how to recover the exact hits and verify the reports.
- [x] Test, review and register before observation.
- [ ] Freeze evidence, score and check the boundary explanation.
- [ ] Obtain independent final review, retest, clean and sign off.

## Reproduction

From the checkout root, export M as the absolute primary checkout,
D as its work/day-2026-12-26 and S as its work/s199. Run each block
inside `"$D/run-serial" bash`. Use the installed stable toolchain,
cached locked dependencies, Python 3.11+, FFmpeg, FFprobe and Node
22.7+. The original used Rust 1.99.1, Python 3.15.3 and FFmpeg 9.0.3.
Use fresh outputs and preserve logs on failure. S/timed NAME command
saves stdout, stderr and EXIT in NAME.log and /usr/bin/time -v in
NAME.time. Timings are indicative.

```sh
set -eu
umask 077
export PATH="$HOME/.rustup/toolchains/stable-x86_64-unknown-linux-gnu/bin:$PATH"
export TMPDIR="$S/tmp" CARGO_TARGET_DIR="$S/target"
mkdir -p "$TMPDIR"
(cd scripts/analysis && python3 -ESB -m unittest -v test_boundary_hits test_cue_placement test_shared_length)
```

Scorer only, in the final checkout. Keep 1210 in place. Needs the
frozen evidence, including each cli.log, but no WAVs, stores or build.

```sh
sha256sum -c "$S/results.sha256"
pin=$(awk '/^Frozen evidence / {print $3}' "$S/search.log")
python3 -IB scripts/analysis/boundary_score.py "$S/run" "$pin" "$S/audit.json"
cmp "$S/result.json" "$S/audit.json"
```

Observation only with separate authorisation, at REGISTERED in a fresh
linked checkout with the same base and calibration archives. Use a
fresh S/src or first verify an existing copy against the generator.
The unused evaluation workspace member needs only its Cargo manifest
and an empty target. Inspect the additions in S/src/probe.diff.

```sh
test "$(cat "$S/REGISTERED")" = "$(git rev-parse HEAD)"
python3 -IB scripts/analysis/space.py 90 "$S"
mkdir -p work "$S/fixtures"
ln -s "$S/fixtures" work/tests
scripts/check-public.sh
unlink work/tests
python3 -IB scripts/analysis/space.py 90 "$S"
python3 -IB scripts/analysis/boundary_trace.py
(cd "$S/src" && cargo build --frozen --release --no-default-features -p gunfinger)
python3 -IB scripts/analysis/space.py 90 "$S"
test ! -e "$S/search-repeat.log"
python3 -IB scripts/analysis/boundary_run.py "$S/run-repeat" >"$S/search-repeat.log" 2>&1
pin=$(awk '/^Frozen evidence / {print $3}' "$S/search-repeat.log")
python3 -IB scripts/analysis/boundary_score.py "$S/run-repeat" "$pin" "$S/result-repeat.json"
```

## Before observation

S/prepare.log passed. Inspected the insertion-only diff in the three
scratch sources. S/tests.log records a fixture assertion counting
four groups of three instead of five. Corrected both expected totals.
S/tests2.log passed all 35 tests. No calibration search or score yet.

The first independent Sol high review requested per-window counts
before and after removing crossing hits, a common additional-grid
predicate for the three primary denominators and a check of registered
helpers. Added all three, separated the two confidence requirements
and distinguished the central frame from peak neighbourhoods. S/tests3.log
passed 36 tests. S/verify.py checked every scratch file but compared
diffs in path-component order instead of Git's full-string order
(S/verify.log, EXIT=1). S/verify2.py changed only the sort key and
verified all sources and the exact diff (S/verify2.log, EXIT=0).

S/public.log ended EXIT=0 after 12:56.34 (1,778,752 KiB maximum RSS).
Formatting, both Clippy runs, 1,151 Rust tests, 14 page tests and 45
Python tests passed without skips. Redirected work/tests to S/fixtures
before the public suite. Removed that link and empty work afterwards.
No private suite. Space checks passed before fixtures, scratch export
and release build.

S/build.log passed (12.28 s, 930,900 KiB maximum RSS). S/verify-build.log
confirmed the same insertion-only probe after the build. S/pinned
records the release binary and probe digests. After registration write
the full commit ID alone to S/REGISTERED. Run the observation once
as S/timed search with S/run, then score as S/timed score using the
pin in S/search.log. Check both exit lines before continuing.
