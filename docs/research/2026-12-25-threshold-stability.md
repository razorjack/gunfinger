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
