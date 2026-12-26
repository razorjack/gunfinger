# Session 210 checks

- [x] Clean branch and base in the [brief](brief-210.md), primary
  work/s210 (S) with ACTIVE, filtered startup and affinity 0-11.
  Prefix every command with primary work/day-2026-12-26/run-210.
  Use umask 077, 12 cores total, 32 GiB RAM and 120 GiB additional
  disk with 30 GiB headroom. At startup space.py passed 150 GiB
  at S and 31 at the checkout. Check before builds and runs.
- [x] Establish both starting comparisons before editing.
- [x] Check the patch and fixtures, review independently and register.
- [x] Compare the registered candidate. Keep decision 5 open.
- [x] Review the final results independently, verify the patch,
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

## Candidate audits

S/registered.sha pins the tested patch, both binary checksum lists,
build scripts and pre-scoring comparisons. S/REGISTERED contains
`ca9ee9314fcb02a06c2e180e3849922d0459432d`. The guards passed before
each candidate run. Both sweep commands, the small scans, calibration
and final audits exited 0. The NAS results failed the sweep bar.
Small strict regression exited 1 for changed evidence. The first descriptive inspection of a lost scan
detection requested a missing optional field. With the harness default
of false it confirmed the loss was an unfitted six-hit detection.

After scoring, S/evidence.py matches unchanged rows first, then
remaining detections by file and confidence within query or scan.
No match had multiple remaining choices. S/log/verify stopped at a
stronger diagnostic than the registered check. The seven NAS errors
retain their identities but the fitted speed of one changes. For
the next audit check that change explicitly and compare all other
fields too. No rerun or change of the acceptance criteria.

S/log/verify2 reconstructed each scan exactly from the removed
detection, speed changes and wall time. It verified the sole changed
wrong estimate and ordered confident files. S/log/ledger checked
all changed sweeps against both comparisons, reconstructed each
ordered detection list and confirmed additions, losses and changed
evidence. From the checkout with S exported under the wrapper run

```sh
flock "$M/work/regress.lock" python3 "$S/evidence.py" small
flock "$M/work/regress.lock" python3 "$S/evidence.py" nas
flock "$M/work/regress.lock" python3 "$S/verify.py"
flock "$M/work/regress.lock" python3 "$S/ledger.py"
```

Use S/agg first for inputs to these descriptive checks. Audit scripts
recreate derived differences in S. Never print raw reports. The
NAS sweep [failed](experiments/1323-anchor-nas.md). No later NAS
stage ran. [1324](experiments/1324-anchor-speeds.md) gives mean and
maximum errors and resources. The comparison remains incomplete.

## Final review and verification

The independent final Sol high review checked the patch and the
filtered aggregates. It found no production blocker. Clarified which
audits completed. The review extract lacked absolute sweep totals.
S/log/recount independently summed every query on both scales and
both frozen copies and confirmed the totals in 1322 and 1323.
S/log/release-final passed all 63 release search tests again.

S/log/replay exited 0 on the retained reports. The first checksum
listing used one separator space, which sha256sum could not parse.
Comparing entries directly showed the same 128 paths and six changed
derived scan difference lists. S/scans.py visits dictionary keys
through a set. Python can list independent field changes in a different
order. For replay, compare those six lists by field path and retain
the exact values and all array indices. Check all reports and other
JSON files byte for byte. No new searches.

S/log/replay2 exited 0. Across the two replays S/compare-pins.py
confirmed all 38 field changes in those six lists, including their
values. All other 122 JSON files matched the original checksums.
For another local audit with S exported under the wrapper use

```sh
sha256sum --status -c "$S/registered.sha"
sha256sum --status -c "$S/base.sha"
sha256sum --status -c "$S/candidate.sha"
bash "$S/apply-check"
flock "$M/work/regress.lock" python3 "$S/recount.py"
flock "$M/work/regress.lock" python3 "$S/compare-pins.py" check
```

S/log/apply-reviewed verified the exact registered diff in the
disposable base index. Its final stat compares that index with HEAD,
so later documentation appears as deletions in the stat alone. Compared the checkout diff with the patch
byte for byte, reversed only that patch and checked forward application
again. No production or test edits remain. Removed the session Cargo
cache, temporary test directories and checkout link. Retained the
private input copies used by the replay, including the saved indexes.
Keep ACTIVE for integration. One historical reading filter and the
final review filter let identifying text through in local tool output.
No such examples are in the evidence or patch.

S/records.py initially assumed only handoff anchors. After checking
headings in each linked file it verified the new links, experiment
lengths, dated status and single handoff and index entry. The local
audit commands above passed after cleanup.
