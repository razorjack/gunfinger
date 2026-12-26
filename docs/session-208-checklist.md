# Session 208 checks

- [x] Clean branch at the [assigned base](brief-208.md), latest note
  1294, primary work/s208 (S) protected by ACTIVE. Read filtered
  guides, relevant methods, handoffs and scoring code. Leave ACTIVE.
  Initial space.py checks passed at 150 GiB for S and 31 for checkout,
  319 GiB free. Additional disk limit 120 GiB with 30 GiB headroom.
  Use the day directory's run-208 for all commands and both reviews,
  umask 077, affinity 0-11 verified, 12 cores total, 32 GiB RAM.
- [x] Verify fixtures and freeze after independent method review.
- [x] Commit and write REGISTERED before scoring or reading cases.
- [x] Check membership and prior scores, collect blind paired evidence,
  check native parity and score the entire matrix. Stop on discrepancies.
- [x] Replay and check results, independent final review, retest,
  sign off in WORK-DONE and send for local integration.

## Registered comparison

[1300](experiments/1300-frame-support.md) follows the observation after
1294. On shifted with the source, a qualifying run had one frame on
seven of seven new errors at zero and six of nine at +64, on none of
511 and 518 correct calls. The two phases repeat the same cues.
Require separate music and retrospective accounting. Keep 1280 rejected.
Compare each setting to its own baseline. Apply the usefulness tests
and music predictions to each command separately. Predict at least one
baseline loss with the combination on 1080 under each command.
For 1173 predict no change to the plain catalogue and zero additions
on full copies with filtering alone.
A safety failure in either bars continuation. A null result without
an error opportunity cannot establish specificity. No confidence
intervals on this census.

Verify the input ledger and replay 1080 byte for byte including control,
folds, labels, all 5,616 plans and matched omissions. Use only the three
pinned development archives for the 117 references. Recheck 1173's
catalogue and query digests, regenerated schedule of target identities,
all traces and native scores. Reuse 1290's reviewed window summaries
only on partial cues. Check pins, prior summary, 1281–82 totals, exact
query-file additions on omission and every segment pass. The archive
checked identical reported evidence across selections for prior calls.
Other strata have no such export. No earlier search tree or old worker
pool needed.

The isolated [build](../scripts/frame_support/build.py) applies
`compatible.rs` immediately after stable distinct selection only in
the pair arm, exactly as in 1280. Each query fits in one block.
Use the fitted matcher, both playback ladders (82 rungs), 8 kHz mono,
one first pass per selection and original second suppression. As in
1173 retain each detection's unsorted raw coordinates and native first
winners. Replay native refinement on the same first-pass candidates
with and without shifted counts. Require exact ordered agreement after
suppression, including spans, levels and counts. Check historical
1080 first reports and all measured counts, grid event spans within
1 ms, and 1173 raw evidence, detections and credit. Include every file.
No gain, spectral change or use of labels in the probe.

For a fitted slice beginning at sample s, origin o = s / 8000 × 62.5.
For speed r and hop h = round(128/r), scale c = hr/128. Recover
p = round(64(t−o)r/c)/64 at query frame t. Require exact forward
equality o + pc/r = t, offset ≤31/64 from round(p), and the complete
STFT window inside the slice (1024 samples key locked, round(1024/r)
otherwise). Count distinct round(p) locally. The first longest run
within two residual frames wins, using the original interpolated times
on 625-frame grids offset by 0 and 312.5. Verify native first winners,
both grid counts, union and decisions before filtering. Keep each
posting entry. A failed minimum removes the run with all its hits.
Check both shortfalls and alternative grids and segments.

1080 uses L detection spans and L2r's winning spans per passing grid.
Merge touching or overlapping intervals per file. 1173 uses the
first-grid detection span under either rule and merges positive
overlaps. Freeze each group's extent and keep it if any contributing
segment and grid survives. Credit the single best matching event
(exact file, IoU ≥ .30, first tie). Also count any positive overlap.
Charge every unmatched event, including source timing errors. Clean
requires credit and no error. Compare wrong file sets and match wrong
events one to one by file and positive overlap as in 1180. Include
additions on already affected reports, co-reports, substitutions,
blanks, omissions, and all assertions on indistinguishable controls.
Count 1081 rescues shared with the historical second search and losses
of 1280 gains separately. In 1290 score expanded files once, A alone
clean, B/C unplayed, no credit on omission. The synthetic scorer gives
each reported file the same placeholder interval. Its `add_events`
duplicates `add_pairs`. This veto concerns query-file pairs only and
carries no timing information. Count distinct targets or families
alongside exposures. No new detector grouping, suppression,
span estimation or discovery after a confidence loss.

## Commands

From the checkout root under `"$D/run-208" bash`. M is the primary
checkout, D its work/day-2026-12-26 and S its work/s208. Use installed
stable Rust, cached locked dependencies, Python 3.11+, FFmpeg and Node.
S/env sets PATH, TMPDIR=S/tmp and CARGO_TARGET_DIR=S/target.
S/timed NAME command writes NAME.log with EXIT and NAME.time from
/usr/bin/time -v. Keep logs unique. Use one job at a time for replay.

Initial preparation, with S empty except for ACTIVE, logging helpers
and tmp. The public check redirects work/tests via a temporary symlink
to S/fixtures and removes the link on exit. The full suite reads
restricted inputs. S/tests runs rustfmt, test_frames from its directory,
test_boundary_hits, test_compatible, test_passage_gain, test_spectral_study
and test_mixing_conditions from scripts/analysis, and test_splice from
scripts/splice, each via python3 -ESB -m unittest -v.

```sh
set -euC
source "$S/env"
python3 -IB scripts/analysis/space.py 90 "$S"
"$S/timed" public "$S/public"
"$S/timed" pin python3 -IB scripts/frame_support/study.py pin
python3 -IB scripts/frame_support/build.py "$S/src"
(cd "$S/src" && cargo test --frozen --release --no-default-features -p gunfinger-core --lib compatible_tests -- --test-threads=1)
(cd "$S/src" && cargo build --frozen --release --no-default-features -p gunfinger)
sha256sum "$S/target/release/gunfinger" "$S/src/probe.diff" "$S/inputs.json" >"$S/pinned"
"$S/timed" tests "$S/tests"
```

Search only at the registered commit in a clean checkout. Use S/launch
with S/env to start gf208-frames-a on the private S/tmux socket,
wrapping S/timed job S/job with run-208 again. Check job.log, nested
stage logs, times and EXIT before resuming. S/job checks HEAD against
S/REGISTERED and the build pins. Allow 10 GiB builds, 5 GiB reference
and temporary copies, 15 GiB queries, 25 GiB traces, 5 GiB other and
30 GiB headroom. Search one catalogue at a time with 12 workers, each
search serial within a query. Use fresh outputs. No parallel review.

```sh
set -euC
source "$S/env"
sha256sum -c "$S/pinned"
python3 -IB scripts/analysis/space.py 90 "$S"
"$S/timed" previous python3 -IB scripts/frame_support/study.py previous
python3 -IB scripts/analysis/space.py 90 "$S"
"$S/timed" search python3 -IB scripts/frame_support/study.py search
sha256sum -c "$S/pinned"
pin=$(awk '/^Frozen /{print $2}' "$S/search.log")
"$S/timed" score python3 -IB scripts/frame_support/score.py "$pin" result.json
sha256sum "$S/run/frozen.json" "$S/result.json" >"$S/results.sha256"
```

The previous stage verifies all pinned inputs. Recheck them at the end
of search. Freeze all traces before joining outcomes. The scoring replay
needs the retained archives and metadata plus S/inputs.json and S/run.
It checks the trace manifest and pins for the scoring inputs.

```sh
source "$S/env"
sha256sum -c "$S/results.sha256"
pin=$(awk '/^Frozen /{print $2}' "$S/search.log")
"$S/timed" replay python3 -IB scripts/frame_support/score.py "$pin" replay.json
cmp "$S/result.json" "$S/replay.json"
```

## Preparation

The private inventory was hashed without inspecting outcomes. S/pin.log
records its digest. S/build produced S/src from the base. Six release
tests passed. The isolated probe matched the native counts on generated
noise in both modes. S/tests.log records nine new fixtures and 67
earlier tests passing. The two optional historical probe tests skipped
because the old intervention binaries are outside this run.

The wrapper restricted every command to CPUs 0-11. The public suite
used eight test threads. The three-job release build partly overlapped
it. A CLI fixture started its own pool of 12 inside that affinity,
so the configured pools briefly exceeded 12 workers. Paused the build
and resumed during the final CLI fixture with one worker. Run checks
and builds separately when repeating. These times measure no product
performance.

S/public.log ended EXIT=0. Both Clippy runs, 1,151 Rust tests, 14 page
tests and 45 Python tests passed with no skips.

## Method review

Independent read-only Sol high review prompted an explicit distinction
between passing grid count and file confidence. Count support from
another segment separately for a file and a frozen event group. Added
tests for both cases and for bounded trace writes. Check 60 GiB before
each catalogue and 35 before each trace, limit each to 1 GiB and all
traces to 25 GiB. Stated the full rerun limitation in 1300. S/tests2.log
passed all 12 new tests and 67 earlier tests with the same two skips.

## Archive preflight

Registered `c151d25d52c77ef2e09d4997800b34f8d3d6e6dd` in S/REGISTERED.
S/previous.log ended EXIT=0 after 131.56 s, 286,752 KiB peak RSS.
S/job.log and S/search.log ended EXIT=1 on the ZIP link check before
any search output. [1301](experiments/1301-frame-input.md) permits
same-name links for the three exact archives only. S/tests3.log passed
13 new and 67 earlier fixtures, same two skips. Resume with S/launch2,
gf208-frames-b, S/job2 comparing HEAD^ to REGISTERED, S/job2.log
and S/search2.log, same commands starting with the space and pin
checks before search. Obtain the pin for score and replay from
S/search2.log. Keep registration and both attempts.

## Score command

S/search2.log ended EXIT=0 after 39:26.53, 120,572 KiB maximum
reported RSS. S/job2.log and S/score.log ended EXIT=1 on import
([1302](experiments/1302-frame-command.md)). Use the following in
place of the isolated score and replay invocations above. No change
to the software or frozen traces. Skip the first two commands in
parentheses and the manifest creation on an audit-only replay.

```sh
set -euC
source "$S/env"
pin=$(awk '/^Frozen /{print $2}' "$S/search2.log")
(test "$pin" = "$(sha256sum "$S/run/frozen.json" | cut -d' ' -f1)")
(cd scripts/frame_support && "$S/timed" score2 python3 -ESB -m score "$pin" result.json)
sha256sum "$S/run/frozen.json" "$S/result.json" >"$S/results.sha256"
sha256sum -c "$S/results.sha256"
(cd scripts/frame_support && "$S/timed" replay python3 -ESB -m score "$pin" replay.json)
cmp "$S/result.json" "$S/replay.json"
```

## Results and verification

S/score2.log ended EXIT=0 after 47.62 s, 493,392 KiB peak RSS.
The manifest and result SHA-256 values in S/results.sha256 are
`5b0d4943d4a8ef3682ef6d17aaf99ba89f462ff11b4e0d5c7beb1ec3b2a9d33c`
and `a971afe156fb9d28c0069c62fad4594b024658695e990a9abad78cd671926c32`.
S/replay.log ended EXIT=0 and the result matched byte for byte.
See [music](experiments/1303-frame-music.md), [windows](experiments/1304-frame-windows.md),
[copies](experiments/1305-frame-copies.md), [synthetic](experiments/1306-frame-synthetic.md)
and [errors](experiments/1307-frame-errors.md).

The private audit counts files directly, using a right-end traversal
and integer frame from sample distance divided by fitted hop. The
absence of timing errors and extra events per file allows this check
of the event totals. S/audit.log verifies 1,440 counts in 32 strata
and the associated target counts. S/losses.log verifies the paired
losses, dropped and retained entries, grid and error identities.
S/detail.log gives the aggregate cells. Use fresh logs for repeats.

```sh
source "$S/env"
"$S/timed" audit python3 -IB "$S/audit.py" result.json
"$S/timed" losses python3 -IB "$S/losses.py"
python3 -IB "$S/detail.py" > "$S/detail.log"
```

## Final review

A fresh independent read-only Sol high review verified all 96 trace
digests, reproduced 296 score rows and four decisions and repeated
the 1,440 file checks. Clarified the synthetic event counter above.
The final targeted run (S/tests-final.log) passed 80 Python tests,
with the two historical probe skips. S/records.py checks all 30
result rows in the notes, eight note lengths and the new links.

Some historical examples survived the local output filter during
method reading. No restricted inputs were opened. Keep further
review output scoped to the new records and aggregates.

Removed the temporary references and fixtures, debug build and
release intermediates. Kept the pinned binary under S/target/release.
Both checksum lists passed. The score replay with log name
`post-cleanup` and output `post-cleanup.json` matched byte for byte.
S occupies 573 MiB. Keep ACTIVE for the integration audit.
