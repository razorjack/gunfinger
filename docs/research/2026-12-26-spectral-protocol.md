# Fixed-map contrast on short blends

[1170](../experiments/1170-spectral-protocol.md) tests the two-flank
proposal on development material. The earlier verifier counted peaks
(0054–0058), endpoint loss dominated displaced partners (0207–0208),
and free window placement could not rescue most fixed mixtures (1111).
Here the new observation is power at a predicted location. Leave the
ramp and query gain unchanged, including at refinement (contrast 1140).
Keep 1151's partial and identical cases distinct. As in 1162, check
actual membership and count every unplayed file beside a correct answer.

## Search and eligibility

[Build](../../scripts/analysis/build_spectral.py) only the pinned core
plus an appended copy of the fit with observations before and after
measurement. The [sidecar](../../scripts/analysis/spectral_fit.rs)
keeps the original chain ordinal through stable sorting and suppression.
Require every surviving detection to equal a separate ordinary search.
One native Fitted search per policy, both standard 41-rung ladders, mono,
ordinary fullest-list exclusion per catalogue, ChainSpeed, no trimming
or local speed changes. No evidence pooled. L requires 240 in three
10 s windows. B also accepts that test 5 s later on the same vector.
Use the native spans for both. The second search in 1081 enters only
as a historical cross-check. No shifted search or alternative span
in the pilot.

Replay the first longest run within two deviation frames in each
window, minimum three hits. Compare both grids, native extrema and
distinct times. Preserve repeated entries in hit counts. On the old
queries verify 184 render hashes and 188 identities, counts, speeds
and spans (absolute tolerance 1e-10), measured pivot and ordered hit
pairs inside ±24 frames (1e-8 for reconstruction through seconds),
integer sample bounds exactly. Recompute the second-search union
from both saved grids, then compare joint misses with B. Stop on any unmeasured contender at
40 or above. Require L/B/second-union 10/19/19, 916 joint misses,
385 reachable including 384 joint misses, 85 targets, 215/170 by
level, 341 centres within 0.75 s and one reference rejection.

[Probe](../../scripts/analysis/spectral_probe.rs) only surviving B
non-calls with a fitted native 60–4,096 entries, ≥30 distinct winning
times spanning ≥2 s and speed r in [0.92,1.08]. Centre c is the lower
median of those distinct times. Require query and original fitted
slice covering c ±7.1 s and projected interval I = [c−6.75,c+6.75)
inside decoded reference duration. Use the same records as the index.
No score on historical inputs.

Reject intersection with a same-file B event. Reject a different
file's retained B or ≥60 on either grid overlapping at least half the
shorter interval with I. For point spans use inclusion. Also veto both
proposed intervals of different files at that overlap. Use all pre-cap
competitors, even ones that fail a later test. Sort by descending native
hits then distinct times, ascending c, asset ID and chain ordinal.
Greedily retain disjoint same-file intervals, then at most two per
30 s tile of c from zero. Never refill. Keep reasons and blank queries.

## Projection

For each refined reference frame f and bin k use the original alignment
pivot (u,v) in frames. With q = u + (f−v)/r, slice start a in samples,
H = round(128/r), N = round(1024/r), project to frame start
round((128q−a)/H) and bin round(kNr/1024). Under key lock use N = 1024
and round(k). Round halves away from zero. Verify the corrected points
against the original rung. Use full fitted-slice powers from the core
and emitted integer peak centres, resolving a quantised half bin by
the larger adjacent power. This offline replay keeps the full array.
It does not test a streaming memory or latency budget.

Use half-open blocks relative to c at 0.016q. Flanks [−6.75,−5.25)
and [5.25,6.75), six unit blocks in [−3,3). Require ±11 frames and
±9 bins before ranking. Split refined reference bins at 125, 250, 375
with equality in the higher band. Within block and band take 12 per
flank or eight per core second by decreasing quantised magnitude,
then increasing refined frame, bin and ordinal. No offset adjustment.

Take maximum power in ±2 frames and ±1 bin. Require ≥0.1 and ≥10^0.3
times the largest maximum in four identical patches at ±9 frames or
±8 bins. Divide successes by the larger of selected count and 24
(flanks) or 16 (core). T uses the least of the two flank fractions
and third-largest core fraction. Compare rationally. Strict uses an
emitted peak in the central box instead. Hits uses max(H0,H5).
For T zero positives lacking strict support everywhere and separately
in the flanks alone, preserving denominators and T's cut.

## Development batch

[Generator](../../scripts/analysis/spectral_study.py) uses 184's 044,
222 and 281 excerpt digests. Check uniqueness on all 141 source files,
historical slowed digests and freshly decoded native mono PCM. Names identify files, not independent families.
Shuffle the 117 sorted targets with 71000, first 60 in three successive
groups of 20. Shuffle 20 copies each of 97, 100, 103 percent with
71003. Shuffle 60 strata of prefix silence over [0,5) with 71002 and
draw jitter in sequence. Use Python Random and the 1080 shuffle.

Use 44.1 kHz mono float WAV references for the chosen targets and
speed-change from sample zero with the 1080 resampler. Choose uniformly
among least reused feasible starts on the integer mapping grid
(100 query samples per speed numerator in native samples), seed
71001 + 1000i for zero-based block i. Leave 10 s either end in both
source and donor. Avoid previous starts. Count union overlap with
1062, 1080 and 1140 via the latter's history routine plus 191 plans.
Exclude previous beds for this target. With 71004 + 1000i take the
first passing shuffled bed and least reused passing start among 16
jittered strata as in 1140. Require RMS ≥.003 in both 5 s flanks and
adjacent 3 s. Record reuse. Keep repeated contexts in the same study.

Use 1080 pooled seven-second normalisation, fixed common headroom .9
(verify ≤.901), nonzero weighted edges, 15 s target, linear 7 s fades
against continuous unindexed music at nominal and +6 dB, 5 s flanks.
Repeat the same music byte for byte with prefix shifted by 5 s and
10 s total padding. Check substitution after resampling. Stop on failure.

The 57 remaining targets supply the absent catalogue. Replace slots
0–19 by this group's targets for primary. Independently replace 20–39
by synthetic versions of those donors with the corresponding central
8, 10, 12 or 15 s overwritten at identical native offsets. Use 64
native samples extra on either side for resampling and a 441-sample
external linear join. Require equality throughout the requested
resampled centre, and throughout the play only for 15 s. Each of the
ten catalogues has the same 57 slots. Save actual file hashes,
indexed paths, durations and excluded hash lists. Verify every
membership before search. Numeric query and library paths only in
the blind process. Save outputs separately before joining labels.

This is the bounded development screen only. Reuse 20 donors and
57 fillers across groups. No natural relatives, whole-file duplicate
arm, 1,000-file index, large catalogues, extra transforms, isolated
or forced maps, endpoint tracing, other search passes, independent
blocks, calibration or confirmation. No reserved or private material.

## Outcomes

[Score](../../scripts/analysis/spectral_score.py) one indexed truth
or none. Merge overlapping half-open events within file by connected
components. Match B first, then additions to unmatched truth. Choose
maximum IoU ≥0.30 with first in stable order on ties. Preserve all
original events. Count missed and clean credits, wrong files, unmatched
events, wrong alternative beside or replacing the target, timing errors,
unrelated files and blanks. Record exposure maxima and absence of
proposals separately. Any addition on a 15 s copy arm violates the
abstention requirement, even a correct origin. Keep exact-file credit
separate. No credit for the donor or another recording.

For each rule use the strict cut in 1170 across all 2,400 exposures,
classifying each proposal against locked B before applying scores.
Verify no extra errors in the combined output or loss of clean credit.
Compare T and both controls on identical proposals, including all
240 primary plays. Require the registered gain, strict comparison,
outer ablation and safety checks jointly. Require at least one
eligible wrong copy with the source omitted at 8, 10 or 12 s.
Otherwise stop as uninformative. Report
the hit comparator regardless of order. No selection, p-values or
independence claim. Even a pass cannot establish safety for actual
versions, absolute error rates, transfer or a production threshold.
