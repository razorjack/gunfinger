# Diagnosing the short blends in 1081

[1110](../experiments/1110-blend-diagnosis.md) uses the [1080 design](../experiments/1080-mixing-conditions.md)
unchanged. Generated development plays on seen recordings. The starting
question and the 916 misses were chosen after 1081. This registration
freezes the new measurements only.

## Signals

Use the saved 184 control, study and summaries. Check the original
source digests and their hard links, 34 control checks and both control
scores. Recompute the 1081 cells including both scores, memberships,
truth, query hashes, paired silence shifts, first reports, clamps,
native replays and omissions. Require the registered result digest.
Retain all 5,616 plays and all negative controls. Check the heavy
stratum for 10 L, 19 L+S, 19 L2r and 916 neither before proceeding.

Recreate the 1080 schedule (18401–18404, 1840500 + target index)
including reference origin, context eligibility and offsets. Decode
the complete source via 44.1 kHz, change the sample rate by the speed
numerator over 100, resample to 44.1 kHz, start at reference sample
times 100 divided exactly by that numerator. Recreate both gains, ramps
and placements and require identical metadata and WAV digests. Decode
all queries and native references with the release core at 8 kHz mono.
Use fresh indexes built from these references. The 24 contexts are
never indexed. Neither pitch nor onset is estimated for the oracle.

Match gain, duration and padding throughout. Keep these conditions.

- Flat isolated target, zero elsewhere.
- Same with the exact 1080 ramps into silence. Reuse the flat control
  for cuts and share the 7 s control across levels after checking bytes.
- Original mixture. Count the seconds of strictly greater target RMS in
  non-overlapping 250 ms blocks within the play, computed on the separate
  contributions at 44.1 kHz. Also report full-level duration and spread
  of aligned anchors. None measures hearing.
- On both heavy 15 s arms only, restore just the mixture outside the
  ramped target. This keeps both original flanks, with a discontinuity
  at each boundary. The contrast with the mixture removes only competing
  samples inside the label. This ideal separation uses unavailable stems.
  Repeat with the 250 ms immediately outside each edge tapered linearly
  to zero (gain j / 11025 for j = 0…11024 samples away from the adjacent
  outer sample). Require both positive contrasts to survive this
  sensitivity check before attributing the result to interference.

The same samples 5 s later can change STFT phase and fit. The recount
changes only window membership. Report the two halves separately and pair changes in L, L+S and L2r
from earlier (phase ≥5) to later onset over the heavy mixtures.
Label opportunity means positive time in three 10 s bins on one grid,
computed for both grids on the half-open label. External anchors can
still contribute to a search. A span of at most 10 s cannot support
three bins anywhere.

## Representation and alignment

Measure the full query on the exact turntable rung. Query frame q maps
to reference time r0 + speed × (q / 62.5 − onset) in seconds. Use STFT
frame origins as in the matcher. Peaks refined to 1/64 frame and bin
can move under resampling. In reference order, assign each in-play
reference peak the nearest unused query peak within one reference frame
and one bin (squared distance, first on ties). For native pairs with
both ends in the play count both endpoints recovered, still paired
with fan-out two, then equal hash. This geometric proxy can credit
accidental neighbours. It is separate from counting actual postings.

Supply the target, exact speed, intercept and label. Keep query pair
anchors in the half-open label, including pairs that reach outside.
Collect all exact-hash postings of that file within 24 reference frames
of the known map, retaining multiplicity. Also count within one frame,
and count the ±24 entries left by the actual first-pass filter.
Use the frozen window replay on the ±24 entries, first longest band
of width two frames per window with at least three hits. Pass at
240 in at least three bins on either grid, never pooling grids. Count
the largest raw total for another file at that map as an upper bound
for wrong names under that restricted test. Other offsets remain open.
This bypasses retrieval, fitting, candidate cropping and suppression.
It also changes STFT origin relative to some fits. This is a witness
under a prescribed analysis, not an upper bound across other analyses.
Raw totals below 240 rule out every placement on that vector.

On heavy 15 s mixtures compare the maximum raw and counted totals
on either nearest rung to truth, using the same true map for deviations.
Do not pool tied rungs. Confirm identity at speed 1. Compare the exact
map and, separately, each saved measured fit of either search over
all placements. Restrict fitted anchors to the inclusive label as in
1031. Evaluate one midpoint between successive window crossings.
Count a new placement only if no such vector passes on either fixed
grid and at least one passes somewhere.
The export floor of 40 cannot hide a success at 240 absent a clamp.
A placement witness uses the label and an outcome-selected shift.

## Search

Run both grids on all 936 heavy mixtures, and the isolated flat,
isolated ramped and both outside-only controls. Use the same 117 files,
41 turntable and 41 key-locked rungs, fitted matcher, 1% posting
set-aside. Reproduce every returned detection on both grids (file,
mode, counts, speed and times within 1e-10) and the first-fit recount.
Count L+S by positive overlap with either native passing span. Separately
count first-search decisions on either grid numerically (check against
1081 L2r credit for every heavy mixture). The union includes either.
For new probes this numerical recount does not test shifted spans.
Use L+S alone for all search contrasts, including the primary comparison
and combinations of recoveries. Keep the 1081 joint-miss selection.
The numerical union is descriptive only.
Never pool candidates. Count every other file named numerically, and
any file in the corresponding fold omission. Report the largest count
in three windows on either native grid or the first-fit recount.

On the mixtures also repeat both grids adding just the known turntable
speed in order if absent, or separately removing the first-pass
set-aside. Repeat both interventions with the fold omitted. The second
pass always has every list. The insertion supplies speed alone and
can change which chains survive. At unity require identical searches.
Original mixture omissions come from 1081.

Trace first passes separately, keeping fitted matcher links with
refinement off. For each mixture report presence on either grid of
target lines, two compatible windows on one grid, a retained chain,
one reaching 10 hits for refinement, one such chain containing two
compatible lines, a retained fitted result, a compatible result and
a saved vector. A compatible line has an in-label centre, unclamped
start and reference time within four frames of truth at centre. A
compatible result overlaps the label and starts within 24 reference
frames of the map. Report absolute speed error on the strongest such
fit. These are diagnostic proxies. Record incompatible or missing
evidence without attributing it to a particular internal rejection.
A chain lost before the first suppression output cannot be distinguished
from a chain never formed. A failed refinement and removal in second
suppression can likewise be indistinguishable.

Partition jointly missed rows by first missing observation (line, chain,
refinement attempted, retained fit, compatible fit). Otherwise cross
whether any compatible fit reaches 240 and whether any reaches three
windows, including the first-fit recount. If both, distinguish separate
witnesses from numerical success without credit. Track numerical
success on all target detections separately. Report overlapping
flags and combinations of recoveries too. An observed shortfall does
not establish which intervention would repair it.

## Interpretation

For each contrast resample sorted targets with replacement, preserving
all rows of each target. Sum paired indicators before dividing by the
draw's row count. Use 10,000 Python Random draws (18801), discard the
outer 250 at each end. Include every target represented in the group.
On the joint misses compare the change from mixture to outside-only
against (a) the change from mixture to true-map witness and (b) flat
minus ramped in isolation. Apply 1110 to these two differences in
percentage points. Also show paired differences for each intervention,
distinct targets, gains, losses and the range after omitting each
context. Intervals describe sensitivity to the target sample only.
Selection on failure removes losses by construction. Report the
unconditional heavy stratum alongside it. Contexts recur, duration
changes speed within target, and the library offers few hard negatives.
No multiplicity correction, independent validation or safety claim.
