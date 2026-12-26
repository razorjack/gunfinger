# Session 198 checks

Clean `s198-cue-placement` at the [brief](brief-198.md) base.
Latest numbered note 1201. Primary work/s198 (S) has ACTIVE. Keep
it for integration. All jobs use primary work/day-2026-12-26/run-serial
with umask 077. Verified CPUs 0–31 (16 cores). Limit 24 GiB RAM,
60 GiB additional storage plus 30 GiB headroom. space.py passed 90 GiB
for S and checkout, 320 GiB available. Keep scratch, target, fixtures
and tmp in S. S/timed writes NAME.log with EXIT and NAME.time from
/usr/bin/time -v. Timings are indicative.

- [x] Verify access, branch, startup records and historical method.
- [x] Build offline, check public fixtures and test edits and scoring.
- [x] Review, correct, commit protocol and write REGISTERED.
- [x] Search once, freeze, replay the 12 s historical evidence and score.
- [x] Audit, obtain fresh review and verify after cleanup.

Can the same cue lose a co-report on one side and the other cue gain
one on the opposite side? Check tail padding separately. Leave D1 and
D7 open.

## Reproduction

Use Python 3.11+, installed stable Rust with cached locked dependencies,
FFmpeg, FFprobe and Node 22.7+. From the checkout root set W to the
absolute primary work directory, S to W/s198 and D to W/day-2026-12-26.
Run the blocks inside `"$D/run-serial" bash` after exporting S.
The helpers derive W from the Git common directory. Keep both historical
archives and the original run in place. Use fresh output names.

```sh
set -eu
umask 077
export PATH="$HOME/.rustup/toolchains/stable-x86_64-unknown-linux-gnu/bin:$PATH"
export TMPDIR="$S/tmp" CARGO_TARGET_DIR="$S/target"
mkdir -p "$TMPDIR"
```

Scorer only, in the final checkout, without generated WAVs or stores.

```sh
sha256sum -c "$S/results.sha256"
pin=$(awk '/^Frozen reports / {print $3}' "$S/search.log")
python3 -IB scripts/analysis/cue_placement_score.py "$S/run" "$pin" "$S/audit.json"
cmp "$S/result.json" "$S/audit.json"
```

Full repeat only when separately authorised, in a fresh linked checkout
at the registered commit. Each catalogue uses one CLI job. At most
16 groups run together, each with 18 numbered queries, two rules and
two arms. Every group regenerates the same references for its side.
Replaying the original 32 s placements checks both unplayed copies and
all controls. Preserve the logs if any step fails.

```sh
test "$(cat "$S/REGISTERED")" = "$(git rev-parse HEAD)"
test ! -e "$S/run-repeat" && test ! -e "$S/search-repeat.log" || exit 1
python3 -IB scripts/analysis/space.py 90 "$S"
cargo build --frozen --release --no-default-features -p gunfinger
python3 -IB scripts/analysis/space.py 90 "$S"
mkdir -p work "$S/fixtures"
ln -s "$S/fixtures" work/tests
scripts/check-public.sh
unlink work/tests
(cd scripts/analysis && python3 -ESB -m unittest -v test_cue_placement test_shared_length)
python3 -IB scripts/analysis/space.py 90 "$S"
python3 -IB scripts/analysis/cue_placement.py "$S/run-repeat" >"$S/search-repeat.log" 2>&1
```

Continue in the final checkout for the corrected scorer (1211).

```sh
pin=$(awk '/^Frozen reports / {print $3}' "$S/search-repeat.log")
python3 -IB scripts/analysis/cue_placement_score.py "$S/run-repeat" "$pin" "$S/result-repeat.json"
```

## Before registration

Release build passed (S/build.log, Rust 1.99.1). Python 3.15.3 and
FFmpeg 9.0.3. The first test run expected a window shortfall alone
at 230 hits in two windows. Corrected the fixture expectation to both
shortfalls. S/tests.log records the failure, S/test2.log passed 23.
Independent Sol high review found that absolute query positions count
the intended translation and grouped plays share segment evidence.
Compare cue-relative positions separately from reported counts and
flag grouped names without assigning individual support. S/test3.log
passed all 25 tests. No study search or score before registration.

After registration run S/launch under run-serial from the checkout.
Detached session gf198cue26 on S/sock runs S/job. Inspect S/job.log,
search.log and score.log for EXIT, search.time and score.time for
resources. Keep S/pinned and S/results.sha256. Do not restart an
intact run.

S/public.log ended EXIT=0. Formatting, both Clippy runs, 1,151 Rust,
14 page and 45 Python tests passed without skips. Redirected work/tests
to S/fixtures before launch and removed the link and empty work
directory afterwards. No private suite.

## Registered search and correction

S/REGISTERED contains `b886dd1888cba06d37e352f66840b3af127d5ca9`.
S/search.log ended EXIT=0 after 336 groups. S/job.log and S/score.log
ended EXIT=1 in the summary after collection. S/regression.log
reproduced the missing field. S/test4.log passed 26 tests after
[1211](experiments/1211-original-grid-reader.md). Keep all logs.
For full reproduction run the search at registration, then run the
scorer from 1211 or the final checkout on those same reports.

```sh
pin=$(awk '/^Frozen reports / {print $3}' "$S/search.log")
python3 -IB scripts/analysis/cue_placement_score.py "$S/run" "$pin" "$S/result.json"
sha256sum "$S/run/inputs.json" "$S/run/frozen.json" "$S/result.json" >"$S/results.sha256"
```

## Results and independent checks

S/score2.log ended EXIT=0 using `71f6ba44` on the original reports.
Search took 17:06.83 with 63,500 KiB maximum RSS. The first score
took 14.40 s with 87,788 KiB and the corrected score 15.23 s with
104,792 KiB. These are command readings, not sums across workers.
S/run occupied 6.3 GiB and S/target 3.2 GiB. S/results.sha256 records
the input list, report list and result in that order.

```text
699b330b12037a645fa5961d3587c4bd38a8bc8664c8fe6eac4b435b6bc697ee
4243e527c4fe05d32c4afb638bdf9b9c2428a6f683236550186b0af2024ed395
5f26468f97674dc3b949fd5072055a3f60f218de3f3560514631d3a8f79338c1
```

S/pcm.py checked the 6,048 WAVs, references and unchanged samples.
S/recount.py compared confident play names on 24,192 reports against
60,192 aggregate fields. S/edge.py independently verified the grid
exceptions and reported spans. See pcm.log, recount.log, edge.log,
view.log and detail2.log. Only the PCM check needs the generated WAVs.

## Final verification

The second independent Sol high review verified the result digest
and made 505 aggregate comparisons. No findings. S/replay.log and
S/after-cleanup.log ended EXIT=0. Both ran the 26 tests, reproduced
the score byte for byte and repeated the independent recount, grid
and summary checks. S/cleanup.log records removal of 8,400 verified
WAVs, 672 scratch peak stores, 55 temporary fixture directories and
the build. Keep S/run, all reports, result.json, scripts, digests and
logs (109 MiB in S at this check). S/pinned records the binary digest.
The working and staged diffs for both protected files were empty.
