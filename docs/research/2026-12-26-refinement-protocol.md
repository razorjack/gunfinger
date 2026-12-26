# Constant gain at the fitted speed

[1140](../experiments/1140-refinement-gain.md) follows the
[short blend diagnosis](2026-12-26-blend-diagnosis.md#limits-and-a-candidate-experiment).
The −10 dB STFT power floor is absolute (ADR 0003). Multiplying all
samples by one constant can admit weaker maxima without improving the
ratio of target to interference. Rounding can affect interpolation and
ordering. More surviving peaks can also change the two chosen partners
([0207](../experiments/0207-lost-pairs-split.md),
[0208](../experiments/0208-query-fan-outs.md)). Keep discovery fixed
given the sensitivity to filtering in [1091](../experiments/1091-threshold-stability-results.md).
Keep the fitted speed fixed given the false maximum in 0286.

## Inputs and controls

Use the verified 184 development sources, 044, 222 and 281. Replay the
saved control and both 1081 scores with the 1110 checks, including
query and source digests, membership, labels, folds and native evidence.
Before applying gain, rerun one original long fade per target (15 s,
slot zero, phase in [5,10), context at baseline level). Match every
present and omitted detection on both grids in order by file, mode,
counts, confidence, speed and query times (float tolerance 1e-10).
Check saved first-fit recounts where measured and L and L+S credit.
All new queries also require an exact native replay before comparison.

Use [refinement_gain.py](../../scripts/analysis/refinement_gain.py).
Work in sorted target order from zero. Shuffle 117 equal strata of
[0,5) s with Python Random 19101 and the recipe's Fisher-Yates. Jitter
with 19102 and truncate to a 44.1 kHz sample. Prepend that much silence
and again 5 s more. Pad each to 35 s. Check that the music is identical.
Shuffle 39 repeats of (97, 100, 103) with 19103. Divide by 100 for the
turntable speed. Use the complete decode and rate conversion of 1080.

- Draw a 15 s target at the chosen speed leaving ≥0.5 s at both ends.
  Use 1910400 + index for one start in each of 128 equal strata of
  feasible sample indices, rounded down. Exclude positions within one
  native sample of any old start. Rank by least intersection with the
  union of old spans, then a random draw per eligible candidate.
  Convert the chosen resampled offset to native samples at the exact
  ratio. Measure reuse against the 2410 and 1080 designs including
  all lengths. 1090 used the 2410 origin and 1110 reused 1080.
- Exclude each target's earlier contexts from the 24 unindexed sources.
  Shuffle the remainder with 1910500 + index. Take the first two
  distinct eligible sources. For each draw 16 stratified starts of a
  continuous 25 s context as above at native speed, excluding old
  starts. Use the least reused passing draw. Require RMS ≥ .003 in
  each 5 s flank and each adjacent 3 s inside the play. Count the
  2410 lead and tail and the 35 s blocks in 1080 across all targets,
  rounding earlier boundaries to native samples. Report reuse of the
  full blocks, including the silent centre of the envelope. Separately
  measure the fraction of each new 25 s block covered by the union of
  the other 233 new blocks of context on their respective sources.
- The [1080 mixer](../../scripts/analysis/mixing_conditions.py) scales
  pooled 7 s inner edge RMS of context to whole-play target RMS.
  Keep a common scale per block limiting either source to 0.9 even
  with louder context. Use the cut, linear 7 s crossfades at each end
  and the same fades with context +6 dB. For the fourth arm replace
  all context with silence under the identical target ramps and
  gain. The two loudness conditions share this isolated control.
  Render float WAV. Keep level metadata and digests. No redraw after
  search, no missing rows or exclusions. Stop on a short or silent
  passage, exhausted draws, input mismatch or failed check.

## Refinement and credit

[Build](../../scripts/analysis/build_gain.py) reads core source blobs
at the exact base in [brief 191](../brief-191.md). Public APIs omit
the sample ranges and alignments of attempts without a surviving fit.
In fresh scratch only, append a re-export, an observed copy of the
private fit and the [replay](../../scripts/analysis/gain_replay.rs).
Verify the copy after reversing its signature and observation edits.
Check all source files and save the diff. Compile with optimisation
and locked dependencies. Original functions remain intact.

The [probe](../../scripts/analysis/gain_probe.rs) builds fresh in-memory
indexes of all 117 references and the five 2411 fold omissions. Use
both 41-rung ladders together, the fitted matcher, 1% first-pass
set-aside, original and 5 s shifted grids searched separately.
On each query, index and grid, call the native search. Independently
rerun discovery and use that one immutable list of chains for the pair.
Keep sub-ten-hit candidates unchanged. Replay every other fit with all
lists. Include attempts yielding no detection. Require the complete
ordered ordinary output after native suppression to equal the native
search, including track times, evidence and first-grid shifted counts.

Replace the decoded mono 8 kHz float slice for refinement with samples
multiplied by 10^(6/20) rounded to f32. No clipping, re-encoding,
resampling or re-centring. Require finite values and identical file,
sample bounds, pivot, speed and mode for each attempt in order.
Suppression can change with the evidence (ADR 0021). Search inputs
never include the generated map. The target determines the omitted
index and is used only after search for comparison.

[Score](../../scripts/analysis/gain_score.py) with the 0850 file and
positive overlap rule on either native grid (L+S), using each passing
detection's own span and ≥240 hits in ≥3 windows of that grid. Never
combine hits or retain an ordinary success by fallback. Also report
single grids, IoU ≥ .30 on merged events and shifted decisions using
the first search's native spans (ADR 0028). Do not use the latter as
the 1081 replay's shifted spans. Count other fitted query-file pairs,
all wrong query-file names, any omission name and the largest negative
hit count with three windows and without a window minimum after
suppression. Also report the maximum negative three-window count
among all fits before suppression. Only retained names can veto.
Time the ordinary and gained refinement loops separately, including
attempt logging and unchanged weak candidates, excluding discovery,
suppression and diagnostics. Time the single gain multiplication pass
per query separately. Sum worker elapsed times on the shared machine.
Order is always ordinary first, so these are indicative costs only.
Separately
check new names on each grid, L+S and shifted in every condition.

## Correspondence and inference

After both searches repeat peak extraction at each attempted target
fit, including rejected fits, on both versions of its actual crop.
Use every target attempt on both grids. Give each in-label reference
peak one opportunity per attempt. Convert query points back to time
by dividing by fitted speed and adding crop origin, then into native
reference frames using the generated speed and offset. Compare the
analysed bins directly. Follow 1110's greedy correspondence in
extraction order, closest unused neighbour within one frame and one
bin, first index on ties. Compare the same reference peak before and
after. The primary endpoint count includes only peaks belonging to
at least one native fan-out-two pair with both ends in the half-open
label. Count each such peak once per attempt even if it belongs to
many pairs. Keep all in-label peaks separately. Also count both ends
of a native in-play pair present, still
paired with fan-out two, then equal hash. Keep the four paired cells
at each step. Proximity can credit a chance match. These comparisons
cannot supply credit. Repeated attempts weight these counts, and
plays without attempts supply zero changes.

Use every long mixture in the primary comparison. Bootstrap 117 sorted
targets with replacement, keeping their rows together. Python Random
19106, 10,000 draws, trim 250 estimates per tail. Report net credit in
percentage points and net matched endpoints per play. Repeat descriptively
by level, control and speed. Omit each context in turn for mixed credit.
The intervals describe target sampling alone. Contexts and positions
recur. No multiple-testing or rare-event guarantee.

Reject any newly wrong query-file name or net loss of cut L+S credit.
Otherwise stop without a positive result unless total matched endpoints
increase in mixtures and the lower limit for mixed net L+S credit
exceeds zero. A nonpositive net change fails, a positive change with
interval including zero is unresolved. Finish the fixed matrix once.
No tuning, second candidate or union. Related versions and collection
scale require separately authorised independent tests and the full
staged regressions before considering adoption.
