# Session 203 checks

- [x] Clean branch at the [brief](brief-203.md) base, latest note 1253.
  Keep ACTIVE in primary work/s203 (S) through integration. Startup
  space.py passed 90 GiB on S and checkout, 320 GiB available. Use
  umask 077, CPUs 0–31 checked, at most 16 workers together, 24 GiB
  RAM and 60 GiB additional storage with 30 GiB headroom. All scratch
  under S. Use the offline serial wrapper throughout.
- [x] Verify public fixtures, fabricated tests and release probe.
- [x] Independent review before registration, then record REGISTERED.
- [ ] Freeze inputs, reports and traces. Check controls before analysis.
- [ ] Verify paired outcomes, review, clean and replay.

## Preparation

S/prepare.log passed. Inspected all additions in the four-file diff
from 1250. Its source inputs match the assigned base. S/tests.log
failed on the fabricated short margin. A cue at 12 s ends at 27 s,
so ending the fit just before 28 s still leaves more than the required
2,560 samples. Move this fixture end to 27 s and repeat unchanged.

S/tests2.log passed 65 fabricated tests. S/design.log checked the pins
and 24 designs only. No observation or scoring before registration.

## Comparisons

[1260](experiments/1260-short-timing.md) uses 24 repeated families.
The two partial cues have 3 s unique first (before) or last (after)
and 12 s copied. Include cuts, fades and blends at 16,000 and 55,936
samples. Each rule, arm and phase gives 288 partial pairs plus 144
each unshared, unrelated and fully shared. A starts at 33 and 54 s
in the reference respectively. Relative to the query's 128-sample
grid these are 64 and 0 samples at the original phase. B is another
32 samples on, C like A. At +64 the A and C residues reverse. Both
onsets move 8 ms relative to both window grids. Only within a phase
does the delay preserve window geometry. Compare net source losses
(losses minus gains) by nominal alignment with A, crossing the two
phases within each side. Repeated joins and placements add no families.

Check all 5,760 historical reports against their manifests and 1150
summaries. Rebuild all WAVs with the 1150 substitutions and hashes,
verify every delayed sample and zero padding, then use numbered paths
and the 18-query batch runner from 1200. Check peak membership and
library revision against the actual inputs. Freeze inputs before search,
all 17,280 reports and traces before joining outcomes. Require exact
statistics and per-file segments under each rule at historical length.
Compare the same files and segments after adding padding. Record any
differences separately. Expand same_audio. Count each confident role
once per query. A is the source when indexed, B/C unplayed on partial
inputs even on omission. On fully shared inputs report all compatible
roles only. Count changes of the affected set (any B/C) separately from
individual file additions and drops. Retain the full set transition
matrix, including blanks, in each cell. Never add across rules or arms.

Use the [1250 definitions](session-202-checklist.md#comparisons) for
chains, margins, fit equivalence over 36 s, nearby hits and winners.
Check the span cap at the actual duration. Audit both suppressions,
chains below ten hits, empty fits, the 60-hit reporting floor and
agreement with reported segments. Compare only a single measured fit
per file at both ends. Record other cases separately. On a crossing,
check each grid passing on the successful end for hits below 240,
windows below three or both on the other end. Under shifted either
grid suffices. Separate changes of the local test, changes in the
reported names and changes after rounding the span start down.

Count a report change as restored only if both fits were reported,
playback matches, translated endpoint predictions agree within 1e-8
reference frames and both hops are 128. Require different phases,
an unchanged early start and a later span extended left in silence
to restore phase. Require 1,024 samples plus 12 hops of silence at
both ends of each fit. Require the early test result and all winning
hit identities with multiplicity per translated window on every
applicable grid in both controls. Retain separate counts for exact
fit and chain agreement. The control cannot create a missing fit,
repeat suppression or establish what a modified product would report.

## Reproduction

From the checkout root export M as the absolute primary checkout,
D as its work/day-2026-12-26 and S as its work/s203. Run each block
inside `"$D/run-serial" bash`. Use installed stable Rust with cached
dependencies, Python 3.11+, FFmpeg, FFprobe and Node 22.7+. S/timed
NAME command records NAME.log, EXIT and NAME.time from /usr/bin/time -v.
Timings are indicative.

```sh
set -eu
umask 077
export PATH="$HOME/.rustup/toolchains/stable-x86_64-unknown-linux-gnu/bin:$PATH"
export TMPDIR="$S/tmp" CARGO_TARGET_DIR="$S/target"
mkdir -p "$TMPDIR"
(cd scripts/analysis && python3 -ESB -m unittest -v test_short_timing test_period test_boundary_hits test_shared_length test_shared_signals)
```

Scorer only in the final tree. Retain the 1150 archive, numbered
reports, cli.log files, manifests, pins and diff. Use new output names.

```sh
sha256sum -c "$S/results.sha256"
pin=$(awk '/^Frozen evidence / {print $3}' "$S/search.log")
python3 -IB scripts/analysis/short_score.py "$S/run" "$pin" "$S/audit.json"
cmp "$S/result.json" "$S/audit.json"
```

A fresh search requires a separate assignment. Use the registration
checkout, marker and fresh output paths. Inspect the insertion-only
probe diff. Check exit lines before continuing.

```sh
python3 -IB scripts/analysis/space.py 90 "$S"
mkdir -p work "$S/fixtures"
ln -sT "$S/fixtures" work/tests
scripts/check-public.sh
unlink work/tests
python3 -IB scripts/analysis/space.py 90 "$S"
python3 -IB scripts/analysis/short_timing.py prepare
(cd "$S/src" && cargo build --frozen --release --no-default-features -p gunfinger)
sha256sum "$S/target/release/gunfinger" "$S/src/probe.diff" >"$S/pinned"
test "$(cat "$S/REGISTERED")" = "$(git rev-parse HEAD)"
python3 -IB scripts/analysis/space.py 90 "$S"
test ! -e "$S/search.log"
python3 -IB scripts/analysis/short_timing.py "$S/run" >"$S/search.log" 2>&1
pin=$(awk '/^Frozen evidence / {print $3}' "$S/search.log")
python3 -IB scripts/analysis/short_score.py "$S/run" "$pin" "$S/result.json"
```

## First review

Independent read-only Sol high review found three gaps. Separate local
shortfalls by the reporting stage at both ends, including crossings
that do not change a name. On identical cues use only compatible
file counts, blank counts and exact transitions. Rebuild all placement
digests independently in memory from the full historical PCM during
scoring. S/tests3.log passed all 66 tests, including swapped placement
digests, compatible roles and unreported crossings.

S/public.log ended EXIT=0 in 12:59.14, maximum RSS 1,777,944 KiB.
Both Clippy checks, formatting, 1,151 Rust tests, 14 page tests
and 45 Python tests passed without skips. Redirected work/tests
to S/fixtures and removed the link and empty work afterwards.
No private suite. Resource figures in S/*.time are per command.

S/build.log ended EXIT=0 in 12.09 s, maximum RSS 945,912 KiB.
S/pinned records the binary and probe diff digests. After the commit
write the full ID alone to S/REGISTERED. Launch S/job under the wrapper
in tmux session gf203short26 on S/sock. Require EXIT=0 in S/search.log
before S/timed score. Use at most 16 parallel groups, one job per CLI.
