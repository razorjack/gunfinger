# How often does the same short play cross 240 hits?

## Registered protocol

[1090](../experiments/1090-threshold-stability.md) fixes the comparisons.
Use Python 3.11 or later, the locked release CLI and core, and FFmpeg
9.0.3 with libmp3lame. No download. Start at the registration commit,
with an empty build destination, three local ZIPs (044, 222, 281) in
`ARCHIVES`, the verified 176 plays file in `PLAN` and absolute writable
scratch directory `S`. Run from the repository root.

```sh
export CARGO_TARGET_DIR="$S/target" TMPDIR="$S"
python3 -B scripts/analysis/space.py 50 "$S"
cargo build --frozen --release -p gunfinger -p gunfinger-eval
deps=$S/target/release/deps
rustc --edition 2024 -D warnings -O -L dependency="$deps" \
  --extern gunfinger_core="$(echo "$deps"/libgunfinger_core-*.rlib)" \
  --extern serde_json="$(echo "$deps"/libserde_json-*.rlib)" \
  scripts/analysis/stability_search.rs -o "$S/search"
python3 -IB scripts/analysis/stability.py --archives "$ARCHIVES" \
  --plan "$PLAN" --cli "$S/target/release/gunfinger" --helper "$S/search" \
  --jobs 6 --out "$S/run"
```

[Generation](../../scripts/analysis/stability.py) checks the ZIP and plan
digests from 176, all 141 MP3 digests and each target's slowed decode.
Start at the original 2410 draw in the slowed stream. Hard cut, downsample
to mono 8 kHz, place 20 s after 6 s of silence or 17 s after 2 s and
append 1 s silence. The shorter play fits two original windows and can
reach three on the later grid. The longer play reaches three original
windows. These geometries deliberately favour different rules.

For each shape, mix the same uniform white noise with the target at
nominal SNR 24 through −6 dB in steps of 2 plus clean. Scale the uniform
draw on [−1, 1] by √3 times signal RMS times 10^(−SNR/20). Use a common
gain of 0.8 divided by the sum of peak magnitude and maximum noise amplitude.
Python Random string seed `18501-rNNN-SHAPE`, zero-based sorted target
and `long` or `short`. Append `-repeat` for the redraw. Seed 18504
draws controls uniformly over grades, all long then all short in target
order. A control may also be selected. Keep both denominators separate.

[Search](../../scripts/analysis/stability_search.rs) uses both ladders
(82 rungs), the current fitted matcher and ADR 0028. Keep all detections.
Check each confident decision against counts. Default needs ≥240 hits
in ≥3 first-grid windows, shifted accepts that or the same on the later
grid alone. Repeat selected and control queries at base, checking the
screen exactly and independently running default on both present and
omitted baselines. Stop on disagreement. Pair by query ID and verify
the sample digest before every search.

The [scorer](../../scripts/analysis/stability_score.py) takes the largest
original target count among fitted grids with ≥3 windows allowed by the
rule, zero if none. Screen by that maximum, breaking equal distances in
favour of cleaner audio. No other exclusions. Score any confident name
anywhere, as in 0831, since only one recording plays. Count each file
once per query, group exact added copies with the source, otherwise use
the 0850 singleton convention. A replacement loses and gains recordings.
A miss with a fit and ≥240 hits on any allowed grid lacks windows there.
Other misses have fewer hits or no fit. Compare the original file's
highest first-grid fit (first returned on ties), conditional on both
surviving. Report count, window and speed changes (>0.0001 percentage
points), including possible changes of leading fit.

The base adds 12 unused sources to 117 targets (first half after shuffle
with seed 18503). Add the rest or remove the first half. These are other
catalogue entries, with no assurance of musical independence. Separately
add two exact copies of 39 targets sampled without replacement (18502).
Repeat each composition with the base's excluded hash list held fixed.
Also move the base's 1% cut to 0.5% and 2%. Count postings whose first-pass
eligibility changes relative to the base mask on each resulting library.
All postings remain available for refinement. At base alone prepend
40 zeros (5 ms), or encode and decode mono MP3 at 8 kHz and 32 kbit/s
(check length), or redraw noise. Each change starts from the same screen
input. Repeat all arms omitting the target's 2411 fold, including copies,
using that reduced base's mask. Every confident omitted name is wrong.

Within each stratum the unit is one query per target. Resample paired
target rows 5,000 times with replacement (18509, sorted targets, order
statistics 125 and 4,875). Report percentile intervals for shifted minus
default flip rates and net correct gains in percentage points. Constant
differences give point intervals with no information on unseen events.
Do not pool repeated targets across strata. Compare redraw changes on
either side of 240 and unselected controls to describe selection effects.
A redraw repeats clean audio exactly. No extrapolation to other libraries.

Compare each recomputed filter directly with the corresponding fixed
filter on identical membership as well as against base. Report eligibility
on both grids under each rule, distinguishing counts in 210–239 and
240–270 from window-limited misses. Interpret contrasts within each
geometry only. Adequacy refers to the selecting rule.

After the render checkpoint, an interrupted matrix can use the same
command with `--resume`. Verify plan, binaries, library, store, selection,
screen and digest list against the checkpoint. Recheck query bytes,
membership, counts and row order when loading each completed batch.
Only validated batches replace partial files. Use the same frozen revision.

**Recovery limitation found in final review.** Use `--resume` only with
the untouched batches left in place by the same run. A saved batch does
not identify its filter. The checks can accept a batch copied from the
fixed-filter comparison in place of the recomputed one. The run below
completed without resuming.

## Results

[1091](../experiments/1091-threshold-stability-results.md) found a gain
on one target per duration after adding 12 files. These were different
targets. Neither gain occurred with the original excluded lists held
fixed. Delaying the audio by 5 ms changed many more answers.

### Selection and coverage

Both samples cleared the registered minimum. Of 3,978 screen queries,
the 20 s selection included 69 targets and the 17 s selection 58.
They share 46 targets, leaving 81 distinct targets in the two samples.
The random controls each cover all 117 targets. Three controls at 20 s
and two at 17 s coincide with the selected query. This leaves 356
distinct queries per condition. Repeated searches, copies and durations
do not increase the number of independent targets.

The band columns count targets by maximum eligible hits. The final
four columns partition each row by outcome across all counts. A
window miss has enough hits on at least one grid but too few windows
on that grid. It may also have three windows with fewer hits on the
other grid. A hit miss has a fit but fewer than 240 hits on every
allowed grid.

| Sample | Rule | 210–239 | 240–270 | Pass | Window miss | Hit miss | No fit |
|---|---|---:|---:|---:|---:|---:|---:|
| Selected 20 s | Either | 39 | 30 | 30 | 0 | 39 | 0 |
| Selected 17 s | Default | 0 | 0 | 0 | 34 | 24 | 0 |
| Selected 17 s | Shifted | 26 | 32 | 32 | 2 | 24 | 0 |
| Random 20 s | Either | 3 | 3 | 19 | 1 | 73 | 24 |
| Random 17 s | Default | 0 | 0 | 0 | 13 | 67 | 37 |
| Random 17 s | Shifted | 0 | 4 | 13 | 0 | 67 | 37 |

Within ten hits of 240 there were 34 of 69 and 27 of 58 selected
targets, against 2 of 117 in each random sample. The 17 s play ran
from 2 to 19 s. The first grid therefore offered only two windows
of music. Its zero flips reflect zero confident answers on this
placement. The later grid could count three. Both rules gave the
same recording answers on the 20 s queries throughout.

### Changes in confident recordings

Each cell gives gains / losses relative to base. Intervals in brackets
are paired 95% bootstrap intervals for the net change in correct
answers, in percentage points. At 20 s the numbers apply to both
rules. At 17 s they apply to shifted. Default gained and lost zero
throughout at 17 s. Each control column gives gains / losses out of
117 at that duration.

| Change | Selected 20 s, 69 | Random 20 s | Selected 17 s, 58 | Random 17 s |
|---|---:|---:|---:|---:|
| Add 12 | 1 / 0 [0, 4.35] | 0 / 0 | 1 / 0 [0, 5.17] | 0 / 0 |
| Remove 12 | 0 / 2 [−7.25, 0] | 0 / 0 | 1 / 0 [0, 5.17] | 0 / 0 |
| Add 78 copies | 1 / 2 [−7.25, 2.90] | 0 / 0 | 3 / 1 [−3.45, 10.34] | 0 / 0 |
| Set aside 0.5% | 1 / 1 [−4.35, 4.35] | 0 / 0 | 0 / 1 [−5.17, 0] | 0 / 0 |
| Set aside 2% | 1 / 3 [−8.70, 2.90] | 0 / 1 | 1 / 1 [−5.17, 5.17] | 0 / 0 |
| Delay 5 ms | 11 / 9 [−10.14, 15.94] | 1 / 0 | 9 / 14 [−24.14, 6.90] | 1 / 1 |
| MP3 | 7 / 21 [−34.78, −5.80] | 1 / 4 | 3 / 20 [−43.10, −15.52] | 0 / 3 |
| Redraw | 14 / 10 [−8.70, 18.84] | 1 / 2 | 7 / 14 [−27.59, 3.45] | 0 / 1 |

Adding files increased correct answers by 1.45 points at 20 s and
1.72 points for shifted at 17 s. For the primary comparison the
difference in flip rates (shifted minus default) was 0 [0, 0] and
+1.72 [0, 5.17] points respectively. Both random comparisons gave
0 [0, 0]. The 20 s paired differences were zero for all changes.
At 17 s the corresponding selected differences were +1.72 [0, 5.17]
for removal, +6.90 [1.72, 13.79] for copies, +1.72 [0, 5.17] and
+3.45 [0, 8.62] for the smaller and larger cuts, +39.66 [27.59, 51.72]
for delay, +39.66 [27.59, 53.45] for MP3 and +36.21 [24.14, 48.28]
for redraw. These are descriptive intervals within a selected sample.
One event can determine a contrast. The design cannot rank the rules'
stability at equal opportunity.

Neither rule gave any wrong file, wrong recording or replacement
in 356 queries per condition across all 12 conditions, separately
with targets indexed and omitted. The five omitted folds supplied
68, 74, 68, 72 and 74 queries. The screen also named no wrong file.
These are repeated exposures to a small catalogue without designed
shared passages. They cannot establish a rare-error rate.

### What moved in the first pass

At base, 1,263 lists with 29,963 of 336,704 postings were set aside.
At 0.5%, 10,284 postings returned to the first pass. At 2%, 14,152
more were excluded. For each changed library we compared the postings
available with its own 1% filter to those available with the base
exclusions. Adding 12 files changed the status of 3,769 postings,
removing 12 changed 3,656 and adding 78 copies changed 31,003.

With the excluded lists fixed, the original target detections were
identical to base on all 356 queries in each composition. The direct
paired comparisons of recomputed versus fixed filters therefore gave
exactly the recording changes in the first three rows, including zero
changes in the controls. With targets omitted, both filters gave zero
wrong names across all three comparisons. This isolates the first-pass
filter for these changes. The original target's second-pass postings
remain available throughout.

Padding changed the confident file set without changing the recording
set on another 5 of 69 and 11 of 58 selected queries, plus 5 of 117
in each control. With exclusions fixed, those counts were 6, 11, 5 and
5. A padded target returned all three files whenever it passed.

### Fitted evidence and selection effects

With targets present, every selected query retained a fit for the
original file under every change. The three counts per duration show
how often the leading fit changed in speed, in first-grid hits and in
first-grid hits by at least 5%, respectively. Its first-grid window
count never changed here.

| Change | 20 s, 69 | 17 s, 58 |
|---|---:|---:|
| Add 12 | 21 / 4 / 1 | 12 / 3 / 0 |
| Remove 12 | 28 / 7 / 0 | 13 / 3 / 0 |
| Add 78 copies | 44 / 21 / 7 | 26 / 13 / 7 |
| Set aside 0.5% | 43 / 16 / 5 | 18 / 5 / 3 |
| Set aside 2% | 51 / 20 / 6 | 25 / 12 / 3 |
| Delay 5 ms | 61 / 69 / 44 | 38 / 58 / 39 |
| MP3 | 59 / 68 / 52 | 36 / 57 / 43 |
| Redraw | 59 / 65 / 39 | 37 / 49 / 36 |

On every selected flip an eligible grid existed on both sides.
At 17 s one gain with copies and one with delay started as a window
miss on the first grid with too few hits on the later grid. In every
other selected flip the missed query lacked hits on all allowed grids.

A fresh noise draw at the same grade changed 24 of 69 and 21 of 58
answers, against 3 and 1 of 117 controls. For the 39 selected 20 s
plays below 240 the median eligible count rose by 4 hits. For the
30 at or above 240 it fell by 7. This is consistent with regression
toward the mean after selection. Both 17 s medians were zero (26
below, 32 at or above). Four selected 20 s and nine selected 17 s
queries were clean and could not change on redraw.

As a supplementary check, excluding the clean queries leaves median
changes of +5 hits below 240 (37 targets) and −8.5 at or above 240
(28 targets) at 20 s. At 17 s the corresponding changes were −0.5
(22 targets) and −10 (27 targets). Noise redraws measure repeatability
under this generator. They cannot correct the selection bias or predict
rates on ordinary mixes.

The −3% speed, hard cuts, short silences, noise grades and narrowband
codec are deliberate stress conditions. The library is small and the
recordings have been used before. Leave defaults and validation unchanged.
