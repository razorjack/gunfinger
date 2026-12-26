# Session 210 checks

- [x] Clean branch and base in the [brief](brief-210.md), primary
  work/s210 (S) with ACTIVE, filtered startup and affinity 0-11.
  Prefix every command with primary work/day-2026-12-26/run-210.
  Use umask 077, 12 cores total, 32 GiB RAM and 120 GiB additional
  disk with 30 GiB headroom. At startup space.py passed 150 GiB
  at S and 31 at the checkout. Check before builds and runs.
- [x] Establish both starting comparisons before editing.
- [x] Check the patch and fixtures, review independently and register.
- [ ] Compare the registered candidate. Keep decision 5 open.
- [ ] Review the final results independently, verify the patch,
  check both verdict diffs, clean only our caches and sign off.

## Commands

From this checkout under the wrapper set M to the primary checkout
and export S=$M/work/s210. S/env sets TMPDIR to S/tmp, Cargo output
to S/target, offline mode and one Rust test thread. S/log holds timed
logs ending in exit status. Use separate roots at S/BUILD/SCALE.
Run serially for BUILD base, then candidate only after registration.

```sh
bash "$S/build" "$BUILD"
bash "$S/reg" "$BUILD" small sweep
flock "$M/work/regress.lock" python3 "$S/sweep.py" "$BUILD" small
# Inspect the passing sweep before scans.
bash "$S/reg" "$BUILD" small scans
flock "$M/work/regress.lock" python3 "$S/scans.py" "$BUILD"
bash "$S/reg" "$BUILD" nas sweep
flock "$M/work/regress.lock" python3 "$S/sweep.py" "$BUILD" nas
```

S/reg takes the same lock through staging and each run. S/stage.py
checks both store revisions as applicable, the committed panels and
labels, clusters and frozen provenance. It copies inputs and the named
baseline, including all six reports, to scratch. NAS uses a private
copy of the map and saved index. The sweep renders the same 80 draws
locally. Each scale needs its own pass. No automatic regress reruns.

The first Python comparison of panel starts to report starts found
a difference up to 2.84e-14 s. The harness reads the saved decimals
through serde_json. Before continuing we built S/round.rs with rustc
against the release build's serde_json and used that parser on the
panel too. Require exact agreement with those starts and unchanged
ordered queries against the frozen report. No tolerance or redraw.

## Method

The reversal in 1253 is between bins of one analysis frame. The
interpolated positions can differ by 62/64 of a frame out of order.
Sample input on both rungs scales frame positions by the rounded
analysis hop times speed divided by profile hop. Key-lock reuse filters
by whole analysis frames first. Stored peaks scale by speed alone.
The positive scale preserves a reversal. Neither frequency scaling,
the power-sum profile nor the spread variant ensures time order.

Visit the anchor indices in point order for each occupied window.
Find the next window as the minimum larger in-range bucket on that
pass. Revisit from the first skipped index. Every earlier point
belongs to a processed window or is outside the block. The next
window strictly increases, even across a gap. Each in-range anchor
therefore reaches target selection exactly once. Use its original
index and all the original points, including the margin. Keep the
exact floating-point expression. A pair with no postings still has
a bucket. Equal times, hashes and postings keep their multiplicity.

The extra state consists of scalar indices and window numbers.
No new allocation, reserved capacity, limit on peaks per frame or
second hit buffer. The trade is repeated window arithmetic, up to
one pass per occupied window plus an empty start at most. Ordinary
blocks cover 12 windows. The open final range stops at exhaustion.
There is no iteration through the trailing empty range. Existing
point, phase and hit buffers and returned lines still depend on the
input. Check timings descriptively only.

Bump the matching version because old reports can have different
lines at the same numeric settings. The hash design and peak profile
stay fixed. No change to postings, saved index or render recipe.

## Software checks before review

S/log/red ran the new empty-postings test alone on the parent. It
failed with four hits in window 1 instead of 0. S/log/green caught
an empty non-unit fixture, and diagnose failed to compile because a
temporary assertion referred to a local outside its scope. Removed
that diagnostic. Green2 caught another empty comparison in the
sample fixture. Use a matching reference per sample rung and a
stored-peak turntable rung with matching hashes. Test target reach
at 63 frames. Green3 passed all 20 line tests. Lint requested
`as_chunks` for repeated pairs. After that change lint2 and focused
passed. Use S/env and run

```sh
cargo clippy --locked --offline -p gunfinger-core --all-targets -- -D warnings
cargo test --offline --locked --release -p gunfinger-core --lib search:: -- --test-threads=1
```

All 62 search tests passed in release. The patch changes only
search/lines.rs and the matching version in search.rs.

## Method review and build

The independent Sol high review found no production blocker. Add
the case where the first deferred anchor is in window 2, the next
in 1 and window 0 is empty. Tracking just the index of the smallest
later window could lose the first anchor. The test checks both hashes
and indices in order. Clarified the strict exit in 1321. The reviewed
production diff did not change.

Run S/detach prepare under the wrapper in tmux session gf210-prepare
from this checkout with S exported inside the session. S/prepare checks
80 GiB and logs affinity. It runs the targeted release tests above,
S/build candidate and S/check full in sequence. Check S/log/prepare-job
and each nested exit line. After review S/log/release-tests passed
63 tests. The release builds use Rust 1.99.1 on Linux and
`cargo build --offline --locked --release --workspace`. S/base.sha
and S/candidate.sha pin both binaries under S/bin outside Cargo.
The toolchain and platform were the same at both ends.

S/check places a temporary work/tests link to S/tests and runs
`scripts/check.sh` with the standard local fixture inputs. Only in
this suite S/capped/sitecustomize.py caps Python executor pools at
12, including defaults and historical requests for 16. The Rust
test runner uses one test thread. No historical helper edits.
The earlier S/log/apply-before used S/apply-check to read the base
into a disposable index, apply the patch there and compare the
resulting binary diff byte for byte.

## Reproducing the comparison

S/build copies the two release executables before each run. To rebuild
the candidate from the assigned base apply S/candidate.patch in a
clean checkout first. Verify both digests. The S/reg candidate guard
also requires the registered HEAD and the patch unchanged relative
to the base. Use an isolated copy of the scratch scripts and fresh
output paths for any separately approved new searches. Do not mix
old scans with a new sweep.

To audit the saved evidence, run the following under the wrapper
from this checkout with S exported. S/agg locks and logs each step.
Use BUILD base or candidate and SCALE small or nas. Read the audit
output locally. Use scans only at a passing scale with fresh reports.

```sh
bash "$S/agg" "$BUILD" "$SCALE" detail -audit
bash "$S/agg" "$BUILD" "$SCALE" sweep -audit
bash "$S/agg" "$BUILD" small scans -audit
```

S/detail.py checks all 720 renders and receipts against the parent
small run, counts source clusters and compares complete detection
multisets as well as additions and losses by query, file, credit
and confidence. S/sweep.py checks ordered reports, assigned starts,
speed errors, every wrong answer and the sweep bar. The direct JSON
comparison keeps the full numerical precision. S/scans.py records
all field differences except wall time, printed separately. Keep
the original audit logs and query-level differences private.

## Full suite

S/log/full ended exit 0 in 32:05.85 with 1,775,668 KiB maximum RSS.
Formatting and all three Clippy checks passed, including the search
profile and the other target. All 1,160 Rust tests and 14 page tests
passed. Python ran 797, including five skips for optional external
fixtures (BLEND_PROBE, PASSAGE_PROBE, GAIN_PROBE, SPECTRAL_PROBE
and STABILITY_HELPER). No executor requested a reduction in this
suite. The temporary link is gone. S/log/prepare-job ended exit 0.
