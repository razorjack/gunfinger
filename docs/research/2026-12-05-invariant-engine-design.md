# The invariant engine: the papers, their open points, version 0

Session 89, 2026-12-05, written before any engine code (ADR 0026).
Sources: Six & Leman 2014 and Six 2021 (`work/papers/`), read in full;
Brown & Puckette 1992 for the transform, as generally known. No source
code of a fingerprinting implementation was read, nor `work/panako/`.

## 1. What the papers specify

**Six & Leman 2014.**

- *Transform* (§2, §2.3, §3): a constant-Q transform after Brown &
  Puckette, with the same number of bins in every octave. §3 gives one
  number: a bin spans 33 cents (36 bins per octave).
- *Peak picking* (§2.1): the local maxima of each analysis frame are
  found; each is put at the centre of a tile of ΔT × ΔF and kept if it is
  the maximum of the tile, so a tile holds one point. ΔT and ΔF are
  "chosen so that there are between 24 and 60 event points every second".
  *Refinement*: an event point's energy is mixed with that of its
  surrounding bins, the same is done for the surrounding bins, and the
  point moves if a new maximum is found: "effectively" a 3 × 3 rectangular
  blur at the point and its neighbours.
- *Triplets* (§2.1, §2.2): each event point is combined with two nearby
  event points; a point may be part of several fingerprints. Between 8
  and 20 fingerprints are kept per second; those whose event points have
  the least cumulative energy are discarded.
- *Hash* (§2.2-2.5): `f1 - f2; f2 - f3; f̃1; f̃3; (t2 - t1)/(t3 - t1)`,
  packed into 32 bits. The ratio lies in ]0, 1] and is "scaled and
  rounded". `f̃` is the index of the band a frequency falls in when the
  spectrum is cut into eight bands; the bands limit the pitch shift a
  hash survives.
- *Stored with a hash* (§2.5): `t1` (32 bits), `f1` and `t3 - t1`
  together (32 bits), the identifier (32 bits): 128 bits per fingerprint.
- *Matching* (§2.6): (1-2) the query's fingerprints and hashes; (3) every
  exact match; (4) matches counted per identifier; (5) identifiers below a
  threshold dropped ("three or four suffices"); (6) the rest checked for
  alignment: `f1' - f1` constant, and the offset
  `t_o = t1 - t1' × (t3 - t1)/(t3' - t1')` constant; (7) identifiers
  ordered by aligned fingerprints. The time factor is
  `(t3 - t1)/(t3' - t1')`, the pitch factor follows from `f1' - f1`.
- *Results* (§3): recall dips where a pitch shift is an odd multiple of
  half a bin, and falls past 8% of time-scale change; extraction runs at
  25 times real time on one core.

**Six 2021.**

- *Transform* (§2): a constant-Q non-stationary Gabor transform
  (Holighaus et al. 2012) from a C++ library, "more efficient", with "a
  finer frequency resolution at equal computational cost".
- *Near-exact hashing* (§2): a peak has `f`, `t` and a magnitude `m`;
  off-by-one errors in time and frequency are expected. The hash, most
  significant first: `|f3 - f2|/4; |f2 - f1|/4; f̃1; |t3 - t2| > |t2 - t1|;
  m3 > m2; m3 > m1; m1 > m2; f3 > f1; f3 > f2; f1 > f2;
  (t2 - t1)/(t3 - t1)`. With the ratio last, "the last couple of bits can
  be ignored" in a range query over ordered hashes.
- *Acceptance* (§2, figure 1): the difference in time between reference
  and query is constant or changes linearly along a true match; "a linear
  regression from the first matches to the last" with "some small margin"
  accepts matches.
- *Storage and evaluation* (§2, §3): hashes in key order in a B-tree,
  which "facilitates storing more fingerprints per second"; the text
  describes the software at one commit, so every parameter it does not
  state is the software's.

## 2. What the papers leave open

Transform: (O1) the sample rate; (O2) the frequency range; (O3) the bins
per octave of 2021; (O4) the window, and how bandwidth relates to bin
spacing (Q); (O5) the time step, and how bands of different natural rates
reach one time grid; (O6) how magnitudes are scaled across bins.

Peaks: (O7) ΔT and ΔF (only the density is given), and whether ties
count; (O8) a floor for silence; (O9) the refinement's details (energy or
magnitude, how far a point may move, whether 2021 keeps it); (O10) which
magnitude the hash's comparisons use.

Triplets: (O11) "nearby": the extent in time and frequency, how many
combinations a point gets, the order of the three points, a minimum
span; (O12) how the quota per second is applied (which second, linear or
logarithmic energy, the count in 2021).

Hash: (O13) every bit width (2014: 32 bits in all; 2021: none); (O14)
the number of bands in 2021 and their edges; (O15) the ratio's scaling;
(O16) ties (`t2 = t3`, equal magnitudes or frequencies); (O17) whether
`/4` rounds or truncates; (O18) how many low bits a query ignores, and
whether as a mask or as a window around the value.

Stored: (O19) what 2021 stores besides the identifier.

Matching: (O20) 2014's tolerances for "constant", and that `t_o` uses
each hit's own span ratio, whose rounding error grows with `t1'`; (O21)
which matches are "the first" and "the last", how outliers among them are
kept out of the regression, the margin, the minimum count or duration,
and whether 2021 still checks frequency; (O22) a query longer than a
fragment, with several tracks; (O23) a recording that matches at several
offsets; (O24) the acceptance at a given library size; (O25) that a
speed change ties the pitch factor to the time factor, which neither
paper uses; (O26) several files of one recording.

The software's documented configuration is a permitted source (ADR 0026,
decision 3) that this session did not open; session 90 reads it for its
benchmark. Its values for these points can become a variant, or version
0's values if they reach this session before the code is written.

## 3. Version 0

Version 0 is the 2021 description, with 2014 wherever 2021 is silent.

| Point | Version 0 | Reason |
|---|---|---|
| O1 | 8,000 Hz, FFmpeg's mono downmix | the audio the ladder decodes, so the engines differ in the fingerprint alone |
| O2 | 110-3,520 Hz, five octaves | chosen when Q was 103.4, whose atoms last over a second below 110 Hz (0.47 s at 110 Hz with version 0's Q); above lies the resampler's transition band |
| O3 | 72 bins per octave (16.7 cents), 360 bins | "finer" than 2014's 36; the hash's `/4` then gives classes of 67 cents |
| O4 | Hann atoms of length `Q fs / f`. Q is a parameter of the profile; version 0 has Brown's `1/(2^(1/n) - 1)` for `n` = 36, 51.4: 0.47 s at 110 Hz, 15 ms at the top, 3 dB width 2.9 bins. Step 4a chose it by a rule registered in the brief over 103.4 (`n` = 72; twice as long, half as wide), which kept 36.4% of hashes over the turntable speeds against 43.3% (experiment 0299) and left the tree | the papers are silent, and at 103.4 the atoms below about 800 Hz are longer than the ladder's 128 ms window; computed by Brown & Puckette's method (below) |
| O5 | a step of 64 samples (8 ms, 125 per second), every bin on that grid | half of the shortest atom (15 ms); it was chosen as a quarter of the shortest atom at Q 103.4 |
| O6 | a full-scale sinusoid reads 0 dB at every bin; levels kept to 0.5 dB | the usual constant-Q normalisation |
| O7 | a tile of ±12 bins (±200 cents) by ±ΔT steps, strict maxima; ΔT fixed once, from the library's density alone, at about 50 event points per second: ±11 steps (12 library files, 48.5 per second; ±9 for the candidate with Q 103.4) | inside 2014's range, in its upper half since 2021 stores more |
| O8 | -60 dB re full scale | the ladder's floor is about -58 dB on this scale |
| O9 | once, on energy: the 3 × 3 mean at the point and its 8 neighbours, the point moves to the largest; integer step and bin | 2014 as written; 2021 does not withdraw it |
| O10 | the level at the final position; equal is "not greater" | the stored value, so hashes follow from the record |
| O11 | anchor: every event point. Box: 1-128 steps later (1.02 s), within ±63 bins. Partners: the two loudest points of the box (the number is a parameter; with more, every pair of them), as `e2`, `e3` in order of time; `t3 - t1` at least 16 steps | see "Partners" below |
| O12 | 20 per whole second of anchor time, by the sum of the three energies (linear), the same for reference and query | 2014's upper end; its rule as written |
| O13-O17 | the 25-bit layout of section 5; eight bands of 45 bins; ratio as `round(63 r)`; `/4` truncates | 2014's band count; the widths follow from the box |
| O18 | a window of ±2 of the ratio's 64 levels, never past the field | "a couple of bits", symmetric so that a value near a block's edge still meets its neighbour |
| O19 | `t1`, `f1`, `t3 - t1` and the asset, as 2014 | each is used (section 5) |
| O20-O23 | per 10 s window of query time, per asset: at least 3 hits, then alignment on a line; lines chained across windows | below |
| O24 | provisional, registered in the brief before the sweep | the rule comes later (`docs/calibration.md`) |
| O25 | not used; a line is labelled key-locked when its pitch shift is nearer zero than its slope's | the papers treat the factors apart |
| O26 | the harness's clusters, as for the ladder | ADR 0004 |

**The transform.** `realfft` gives real-to-complex transforms only, so
the non-stationary Gabor transform's per-band inverse transforms are out
of reach without a new crate. Both transforms sample the same thing, the
magnitude of the signal against constant-Q atoms; they differ in cost.
Version 0 takes, at every step, one real FFT centred on the step (zeros
beyond either end of the audio; 4,096 samples, the next power of two
above the longest atom) and multiplies it with a sparse spectral kernel
per bin.

**Partners.** At 50 event points per second the nearest two partners lie
about 60 ms away, 7 steps: one step of error then moves the ratio by a
tenth, far past the window of O18. A minimum gap before the first partner
makes spans longer, but a change of speed moves points across a fixed gap
and changes which partner is "first". The papers' own rule for what
survives is energy, so version 0 applies it per anchor: the two loudest
points in a box of one second. Their spans are long (`t3 - t1` is 85
steps on average), and a change of speed alters the choice only when one
of the two crosses the box's far edge. This is our reading of "nearby", and the
first candidate for a variant.

**Matching.**

1. The query's event points and fingerprints, by the reference's rules.
2. Each hash is looked up near-exactly (O18); every posting found is a
   hit: asset, `t1`, `f1`, `t3 - t1`, beside the query's own three.
3. Per window of 10 s of query time and per asset, fewer than 3 hits are
   dropped (2014, steps 4-5).
4. Alignment (2014 step 6 with 2021's margin). For each of the ladder's
   41 speeds as slope `s`: the hits whose own span agrees
   (`|(t3 - t1) - s (t3' - t1')|` at most 2 steps) and whose offsets
   `t1 - s t1'` lie within 4 steps (32 ms, the ladder's line span) form a
   cluster; of it, the hits whose `f1' - f1` is within 1 bin of the
   cluster's most frequent value count. The slope with the most hits
   gives the line (ties: the tighter offsets); up to 3 lines per asset
   and window, on disjoint hits. Trying 41 slopes is the robust form of
   2021's regression: a hit off the line cannot pull it.
5. Lines of successive windows are chained by the ladder's `chains`; the
   chain's fit through its lines is the regression "from the first
   matches to the last", and its link tolerance (4 frames + 0.4%) the
   margin. Overlapping detections of one asset: the stronger stays.
6. Evidence is windows and hits (`Pass::Invariant`).

## 4. Candidate variants, beyond the papers

Session 93 measured items 3, 4, 5, 6 and 7, session 94 item 8, session
101 item 1 for the first time and item 6 again (marked; experiments 0340 and 0441-0442 screen
them without a search under speed and damage, and the protocol
experiments after them run the ones that passed).

1. Event points refined below one bin and one step (the ladder's
   parabolic refinement), with differences quantised after subtraction.
   *Measured (`refined`, session 101, 0442-0443, §11): +28% true hits
   at half-bin speeds, 5,100 confident right answers under its own rule
   of 85 but 141 of 419 queries naming a related version; failed its
   registration on that, left the tree (`21e4a7a`).*
2. The turntable's constraint: pitch and tempo move together, so a true
   hit's `f1' - f1` must equal `72 log2(s)`; key lock is a time factor
   with no shift. As a filter on hits, and as a second label.
3. A denser query than reference (no quota on the query side; Sonnleitner
   & Widmer 2016, §IV-B): a lookup costs little here. *Measured
   (`query-dense`, 0340): 2.5 times the query hashes, 11-31% more true
   hits per second; passed the screening.*
4. The magnitude bits left out or looked up both ways (EQ moves them).
   *Measured (0340): left out (`magnitude-none`, +7% to +47% true hits
   per second, most under broadcast; 2.3 times the postings a lookup
   reads) and reduced to `m1 > m2`, the steadiest (`magnitude-only-12`,
   +17% on average); both passed the screening.*
5. `f̃1` looked up in the neighbouring band near an edge, or left out:
   8% of speed moves `f1` by 8 bins, across an edge for 18% of anchors.
   *Measured with item 7 (`neighbours-band`, 0340: within 9 bins of an
   edge; +15% at whole-bin speeds, +33% at half-bin ones; passed).*
6. Other partners: nearest beyond a gap, three partners per anchor,
   another box; other densities; a quota per band. *Measured (0340):
   three partners (`partners-3`), a quota per octave (`quota-octave`)
   and partners ranked against their octave's level (`rank-octave`) all
   failed the screening, the last two by 15-40% fewer true hits on clean
   audio; removed from the tree. Session 101 (0441) chose partners by
   place at quota 40: the two nearest beyond 32 steps, the loudest and
   the nearest, the two loudest of the 8 nearest, the loudest of each
   half of the box; all failed the screening (the first three lost
   8-26% of true hits on clean audio, the halves came close to the
   loudest on clean audio but gained 2% under damage, against +10%), and
   left the tree (`c37114c`; the code is in `e2f80cb`).*
7. Near-exact frequency: the classes next to `|f| / 4` looked up too.
   *Measured (`neighbours-intervals`, 0340: the next class of an interval
   at a class's edge; +22% at half-bin speeds for 1.5 times the postings
   read; passed). Event points refined below a bin with the differences
   quantised after subtraction (item 1) were not reached.*
8. A second pass at the fitted speed, with the ladder's pair hashes or a
   peak verifier, once the invariant search has named asset and speed.
   *Measured (session 94, 0360-0365): the confirmation pass counts the
   reference's event points confirmed at each line's alignment (±2 steps,
   ±1 bin) less the median of four decoys moved ±5.0 and ±6.2 s. It
   separates right answers from recordings without a known relation by about 15 times
   at 262 tracks (hits: 1.5-4), but a remix, VIP or the same producer's
   track confirms its shared passages' points too, and its NAS-scale
   sweep margin was 2.68 against a bar of 3 (hits 1.09, ladder 7.0);
   without the 3-window condition it makes 12 of the 14 brief mix plays
   and 71 of 80 needle skips confident with no wrong answer. Failed its
   registration; the code left the tree (it is in `83645db`).*
   *Measured with the ladder's pair hashes (session 107, 0500-0505,
   §17): the ladder's exact pairs counted at each detection's alignment
   and fitted speed; a joint rule on them met its registration at both
   sizes, kept opt-in (`--ladder-count`).*
9. The transform: Q, bins per octave, 16 kHz, the band, the step; a
   cheaper computation (the non-stationary Gabor transform's).
10. A leaner posting: without `t3 - t1`, or without `f1`.
11. The authors' configured values where the papers are silent.

## 5. Architecture in the core

**Selection.** `engine.rs` holds `enum Engine { Ladder(Profile),
Invariant(FrontEnd) }`, each engine with its front end, and no trait.
`indexing` asks it for the identifier its records carry, the sample rate
and the extraction when it fills a store; the harness's global
`--engine` builds the index and runs the search of the engine chosen.
The product CLI stays as it is, and with `Ladder` every path is the one
of today.

**Modules.** `invariant/profile.rs` (the parameters and their
identifier), `transform.rs` (kernels, one frame at a time), `events.rs`
(tile maxima, the refinement), `hash.rs` (partners, the quota, packing),
`index.rs` (buckets and postings), `lines.rs` (hits to lines), and
`invariant.rs` (a query's fingerprints; the search).

**Profile and store.** A store of its own, in the ladder's record format
(`GUNFPEAK`, version 2), so skip notes, tags and `library.txt` work
unchanged; today's is `work/invariant/peaks-262/`. A record's peak is an
event point: the step in `frame`, the bin in `bin`, the level plus
100 dB in `magnitude`. The identifier names every parameter of O1-O9
(`events-v0 rate=8000 step=64 cq=72/oct ...`), so no ladder record is
current for it, nor the reverse. Event points are the source of truth
(ADR 0003): partners, quota and hash are derived (`triplets-v0 ...`).

**Hash**, 25 bits of a `u32`, most significant first (2021's order):

| Bits | Field |
|---|---|
| 24-20 | `floor(abs(f3 - f2) / 4)`, 0-31 (both partners within 63 bins of `f1`) |
| 19-16 | `floor(abs(f2 - f1) / 4)`, 0-15 |
| 15-13 | `f̃1 = floor(f1 / 45)`, 0-7 |
| 12 | `t3 - t2 > t2 - t1` |
| 11-9 | `m3 > m2`, `m3 > m1`, `m1 > m2` |
| 8-6 | `f3 > f1`, `f3 > f2`, `f1 > f2` |
| 5-0 | `round(63 (t2 - t1)/(t3 - t1))` |

Bit 12 is a function of bits 5-0: the earlier gap is the shorter
exactly when the ratio's level is at most 31, so the 25 bits hold at
most 24 bits of information (session 111, 0531, section 21).

**Index.** Bits 24-6 name one of 524,288 buckets through an offsets
table (`u32`, 2.1 MB at any size). The ratio sits in the posting, a
bucket's postings are ordered by it, and a near-exact lookup is the run
of a bucket whose ratio lies within ±2 of the query's: one binary search.

**Posting**, 8 bytes, a `u64` compared as a number:

| Bits | Field | What it is for |
|---|---|---|
| 55-50 | ratio (6) | the near-exact window; first, so that a bucket is in ratio order |
| 49-34 | asset (16) | 65,536 assets, as the ladder (ADR 0010) |
| 33-17 | `t1` (17) | the hit's reference time: 131,072 steps are 17:28, the ladder's limit |
| 16-8 | `f1` (9) | the pitch shift `f1' - f1`: the frequency check and the playback label |
| 7-0 | `t3 - t1` (8) | the hit's own time factor, checked against the line's slope |

Eight bits are unused. At 20 fingerprints per second that is 160 bytes
per second of audio beside the table (the ladder: 377; 2014: 16 bytes a
fingerprint). Variant 10 tests the last two fields.

**Shared with the ladder engine:** `decode`; `library`, `indexing`'s
handling of files, lengths and skip notes; `store`'s format and its
atomic writes; `parallel`; `search::lines::Line` and `search::chains`
(a line's times are in the ladder's frames of 16 ms, two steps, so the
chains' tolerances apply as they are); `Detection`, `Evidence`, the
overlap suppression; `plays`, `gaps`; the list of the ladder's speeds,
as slopes; in the harness, manifests, panels, clusters, renders, the
sweep's and the scans' scoring and reports.

**Not shared:** `spectrogram`, `peaks` and `profile` (linear bins, a
fixed window); `hash` (pairs with absolute frequency); `index` and
`index::saved` (the posting, the offsets by pair hash); `speed`'s
analysis per rung; the grouping of a window's hits in `lines` (built on
the ladder's posting); `search::refine`; the thresholds in `confidence`;
`residual`, `repeats`; the harness's diagnostics on pair hashes.

**The option weighed.** Sorting each hit into a rung by its own estimate
of speed fails on the estimate's precision: a span of 85 steps read to
the step gives the time factor to 1.2%, three rungs. The hits of one
asset in one window are few, though, so step 4 tries every rung on them
instead: one analysis of the query, the ladder's rungs as slopes, the
ladder's lines and chains after that.

## 6. The known risk, measured first

Experiment 0001: at speed 0.92, pair hashes from peaks picked on the
query's own STFT grid and then transformed met their reference for 39%
of hashes, against 79% when the analysis itself was rescaled. On an STFT
a change of speed `s` changes three things in the music's terms: the
window (`s` times longer, `1/s` as wide), the picker's neighbourhood in
frequency, and its neighbourhood in time. A constant-Q analysis is
covariant instead: `X'(t, f) = X(s t, f/s)`, since every atom shortens
with its frequency, and a tile's extent in log frequency does not depend
on `s`. Of the three, version 0 keeps one, the tile's ΔT (8% more or
less music at ±8%), and adds integer coordinates, where 0001's peaks
were refined. We expect a share of event points found again well above
what 0001's transformed peaks imply (about 63% per peak, the square root
of 39%), falling gently with distance from speed 1, and no cliff. Under
key lock nothing is covariant (frequencies stay, envelopes shorten), so
we expect less there.

The first measurement (step 4a, experiment 0299) shows it directly, on
30 s lossless excerpts of 24 recordings, cut off the step grid, at the
sweep's nine speeds and six speeds that shift the spectrum by an odd
number of half bins on a turntable, and at the sweep's nine under key
lock (the brief holds the registration):

- the share of reference event points found again within 1 bin and 2
  steps of where the true speed puts them;
- the share of query hashes that meet a reference posting near-exactly
  at the true alignment, and the count of such hits per second;
- per octave, the shares of event points, triplets and meeting hashes;
- for triplets whose three points were all found again, how far the
  ratio moved and which hash fields differ, each counted apart.

A share of event points below 50% at any turntable speed, or 15 points
below speed 1's, is a failure of the front end to be diagnosed before
step 4b.

## 7. Today's measurements, and what counts as working

4a as above (0299). 4b: the 262-track library's store and index: time,
event points and postings per second, bytes per posting, bucket
occupancy, the shares per octave (0300). 4c: sweep seed 2026 in a
scratch work directory, under a provisional acceptance registered before
the run, beside the ladder's figures; the three development mixes if
time allows (0301, 0302). 4d: analysis and search time per query (0303).

Version 0 works when it is correct end to end, which is not a product
bar: a file searched against itself returns its own fingerprints; the
synthetic changes of speed, pitch and both leave the hash unchanged; at
speed 0 the sweep's indexed queries name the right file at a speed
within 0.5 points; and recall falls with speed no faster than 4a's hits
per second explain. For scale, the authors' software at its defaults
answered 59% of these sweeps' queries (experiment 0150).

## 8. Version 1 (session 96)

Version 1 is version 0 with one change, on the query side: a query
hashes every triplet it forms, where version 0 keeps the quota of 20
per second of anchor time for the query as for the reference (§4, item
3; `hash::Design::VERSION_1`, `invariant::Profile::VERSION_1`). The
reference keeps its quota, so the event points, the postings and the
index are version 0's, and the stores `work/invariant/peaks-262/` and
`work/invariant/peaks-nas/` serve both.

Why: experiment 0340 screened it without a search (16% more true hits
per second of query, a lookup reading 44 postings against 56 at 262
tracks); under the whole 262-track protocol with the rule its own
calibration set derived (0343), it answered 5,000 queries with exact
truth against version 0's 4,950, with no confident wrong answer and 147
related versions named against 149; by the criterion registered in
brief 93 it was the recommendation (0344). A query of version 1 reads
about twice the postings per second of version 0's.

Its rule (`confidence::INVARIANT_RULE`; `docs/calibration.md`): confident
at 50 hits on one chain in 3 windows, possible from 45, derived by
0304's procedure from version 1's calibration set (strongest false
candidate 25 hits, weakest identifying 58). Version 0's rule (40, possible
35; 0304) is `INVARIANT_RULE_VERSION_0`.

Which is which in the harness: without `--invariant-variant` every
invariant search runs version 1 under its rule, `invariant-nas`
included (plain `event-survival`, a measure of the front end since
experiment 0299, still counts version 0's hashes); `--invariant-variant v0` runs version 0 under version 0's rule,
its reports under `variant-v0/`; the names of brief 93 change version 0's
design, so `query-dense` alone names version 1's design and
`neighbours-band` version 0 with the neighbouring lookups (under version
0's rule unless `--invariant-rule` is given). Reports of version 1 carry
the design text that `query-dense`'s carried (`... query-quota=none`).
Before session 96, `reports/engine-invariant/` held version 0's reports;
since then it holds version 1's. Since then, too, an invariant `mixes`
report records the profile and rule it was made under, and `seconds
--engine invariant` scores only a report made under its own options.

## 9. The reference's quota (session 98)

The quota of O12 was 20 per second for reference and query alike, from
the top of 2014's range, and version 1 dropped it on the query side
only. Session 98 made it a value of the hash's design (`Design::quota`,
`--invariant-variant query-dense+quota-N`; the design text carries it as
`quota=N/s`). An invariant index is built in memory from the event
points, so the stores serve any value; the index records the quota it
was built under and the search refuses a profile with another. How a
second's quota is applied stays as O12 (the anchor's whole second,
linear energy, the earlier of equals); a larger quota only adds
triplets, and about 50 form per second, so 60 drops triplets only in
crowded seconds.

Why it was varied: at NAS scale aligned chance hits are of the same
order for both engines, while a right answer of version 1 gathered a
tenth of the ladder's aligned hits (0392). What was measured (0410-0413):
true hits per second of query grow nearly with the reference's postings
(quota 40: 1.98 times the postings, 1.8 times the clean true hits); the
weakest right answer at NAS scale grows 2.15-3.59 times at quota 40 and
the top of class (iii) less, so the smallest margin over class (iii)
goes from 1.00 to 2.10 (0412); at 262 tracks the derived rule
doubles (100 hits), every right answer is kept or gained, and fewer
related versions are named (87 of 419 against 147; 0411). The cost is
twice the index (39.24 postings per second, 314 bytes per second of
audio, under the ladder's 377) and twice the postings a query reads.
Quota 60 adds less for more (48.67 postings per second). Quota 40, under
a NAS rule of 128 hits derived from the seen seeds, met its registration
on fresh seeds 2035 and 2036 (0413) and is recommended as the next
version, opt-in until the user decides (decisions queue item 12); its
rules are in `docs/calibration.md`. The papers' range (8-20 per second)
is not where this engine works best at the NAS collection's size, a
finding of its own.

## 10. Speeds past the ladder (session 100)

Version 0's search took the ladder's 41 speeds, 0.92 to 1.08, as slopes
(§3, "Matching", step 4), so it could find nothing outside them, though
its lookup reads the same postings whatever the speed. The papers state
no search range: Six & Leman (2014) evaluate -16% to +16% and report a
severe drop past 8% of time-scale change, which they put down to the
hash's time parameters (§3-4); Six (2021) fits a regression and shows
queries modified by 84% to 116% (figure 2). The 0.8-1.2 factor range of
the authors' software is its documented configuration (session 99).

**What bounds the hashes** (experiment 0430, no search). A share of
0.18 or more of the native true hits survives from 0.80 to 1.30, for turntable
and key lock, version 1 and quota 40 alike. On a turntable the band
field `f̃1` sets the reach (a shift of `72 log2 s` bins against bands of
45 bins changes it for half the triplets at 0.80 and 1.25), then the
partner box (the two loudest points within 128 steps of the query span
`128 s` steps of the reference). Under key lock `f̃1` stays; event
points found again and the box set it. The ratio's near-exact window is
not a bound (at most 4% of triplets leave it).

**The option** (`invariant::SpeedRange::Wider(SpeedGrid)`, harness
`--invariant-speeds SLOWEST..FASTEST`; off by default). The ladder's grid,
0.4 percentage points apart, extended over the range; its speeds within 0.92-1.08 are the
ladder's bit for bit. A hit already carries its own time factor, the
triplet's span in the reference over its span in the query (2014,
§2.6, step 6), read to a step at each end, so good to 1-2% at the usual
spans: too coarse to fit a line (§5, "The option weighed"), fine for
choosing slopes. Per asset and window, the group is tried only at the
grid's slopes that 3 hits or more admit (their spans agree within the
2 steps `alignment_among` already requires). A slope fewer admit
cannot hold a line of 3 hits, and the kept slopes keep the grid's
order, so the lines are exactly those of trying every slope of the
grid; the acceptance rule, the tolerances and the chains are
unchanged. With the option off every slope of the ladder is tried as
before.

**Outcome** (experiments 0431-0435). Over 0.80-1.30 version 1 met its
registration: the same confident answers inside the old range, the
strongest detection without a known relation unchanged, most fresh
queries past 8% answered, 1.21 times the search at 262 tracks and 1.44
at NAS scale (the ladder: 3.81 times on 302 rungs). Quota 40 failed at
NAS scale (one related detection, 1.90 times the search). The option
stays opt-in (decisions queue item 13).

## 11. Partners and finer places (session 101)

The papers leave open which "nearby" points an anchor takes (O11) and
how far a point's place is refined (O9: 2014's 3 x 3 move gives a whole
step and bin). Session 101 measured both at quota 40 (§9), at a fixed
density.

**Partners.** No choice by place beat the loudest two points of the box,
version 0's reading of the papers' energy rule (0441; the halves of the
box came close on clean audio). On clean audio, the more of the choice
is by place, the more it loses; the two nearest lose most under the
blend and clipping. By inference, a choice by place changes whenever an
earlier point of the box is lost or added, while the loudest points
survive damage best. O11 is answered for this front end: per-anchor
energy, as version 0 has it.

**Finer places** (`refined`, `profile::Refinement::Parabola`). After the
3 x 3 move, each axis's offset is the vertex of the parabola through the
logarithms of the 3 x 3 sums at the point and its two neighbours (the
ladder's `vertex_offset`), 0 where that parabola is not concave, within
±31/64, stored to 1/64. The whole step and bin are version 0's, and so
are the partners, the quota, the number of postings, their whole
coordinates and the alignment; the hash's interval, band, gap,
frequency-order and ratio fields are computed from refined places,
quantised after the subtraction (so a posting's bucket and ratio may
change). It needs a store of its own (the identifier gains
` refine=parabola`); the index records the refinement and the search
checks it. Screened (0442), pooled by group: 28% more true hits at the
half-bin speeds, 5.4% at the whole-bin ones, 5.5-11.6% under each
damage, key lock -1.0%, the same number of postings, lookups reading
0.89 times as many. Under the 262-track protocol (0443) its calibration
margin was the widest of any profile (weakest identifying 255 hits,
strongest false 42); the strongest false candidate's fall from 48 to 42
lowered 0304's rule to 85 (the base's: 100). It gave 5,100 confident
right answers (base 5,018) with no wrong answer, but 141 of 419 queries
named a related version (base 87; bar 92), and it failed its
registration (0444). The code left the tree; it is in `21e4a7a`, with
the refined store `work/invariant/peaks-262-refined` kept. At the base's
rule its saved detections give 5,044 right with 92 related (an analysis
after the data were read); that the rule's derivation failed rather than
the change is an inference. O9 is partly answered: refined places raise
the true hits, and a profile with them needs its rule registered with
it.

## 12. One statement of the rule (session 102)

The papers state no acceptance rule in a form that carries across
libraries: Six & Leman (2014, §2.6) drop identifiers below a count of
matches ("three or four suffices") and order the rest by aligned
fingerprints, and Six (2021, §2) accepts matches along a regression line
"with some small margin"; neither gives a threshold for a confident
answer. Here the rule has been
a count of hits on one chain in 3 windows, derived by experiment 0304's
procedure (twice the strongest false detection, the geometric mean on a
collision) for each profile and library size: 50 and 67 hits for
version 1, 100 and 128 for quota 40. Session 102 asked whether a
statistic the search already knows lets one threshold serve all four.

**Candidates** (brief 102). Raw hits with one threshold; hits times 20
over the reference's quota; hits over the strongest detection of
another cluster in the same query, with a floor and with a second floor
in scaled hits. Hits as a share of the query's triplets, hits against
0392's chance expectation and a count required in each window need
fields no report holds (triplets and hits per window, postings read per
query), and were left for a later session.

**Outcome** (experiments 0450-0453). The quota's ratio brings the
profiles' rules close: in scaled hits the derived rules are 50 and 50 at 262 tracks,
67 and 64 at NAS scale. One threshold, 58 scaled, set by the hardest
configuration (version 1 at NAS scale), met its registration on fresh
sweeps at both sizes and fresh mixes, and costs 61-78 seen answers at
262 tracks, mostly damaged ones. It does not carry over to UnmixDB,
where a denser reference adds fewer hits (1.52 times against 1.74 on
drum and bass), so quota 40 still finds fewer plays than version 1. The
ratio to the runner-up compares a track in a mix with its neighbour
across the transition and fails there. Every pooled derivation collided
on a detection of no known relation with hits in 2 windows (77 hits;
41 in 3 windows, 31 scaled under quota 40): 0304's procedure doubles the strongest false
detection whatever its windows, so the window condition, which
separates the classes, never enters the threshold. A count required in
each of 3 windows is the candidate this leaves open; it needs hits per
window beside the reports. A58 is recorded in `docs/calibration.md` as
a candidate statement; no default changed.

## 13. The band field's lookup (session 103)

2014 (§2.3) puts the first point's band `f̃1` in the hash and says that
the bands limit the pitch shift a hash survives; neither paper says how
a lookup should treat a shift that crosses a band's edge. With 8 bands
of 45 bins, a turntable at 0.80 moves a bin by 23.2 bins and at 1.30 by
27.3, less than a band, so a matching triplet's band is the query's or
a neighbour (0430: it differs for half the triplets at 0.80 and 1.25).

**What was measured** (0460-0462, the code in `971b29e`). Two lookups
of the query, no change to a posting: the neighbouring band read as far
as the range of speeds moves an anchor (`band-reach-L-U`, 28 bins below
and 24 above for 0.80..1.30), and every band read (`band-any`). Without
a search, both recover every true hit the band field cost within
0.80-1.30 (1.50 times the base's beyond 8%; 0.80 keeps 0.33 of the
native hits, 1.30 0.50); under key lock they add 0.3%. The reach
reads 1.77 times the postings per lookup, every band 5.5 times. On
fresh sweeps with the rule fixed at 50 hits, the reach answers 476 of
480 turntable queries past 8% at 262 tracks (base 459) and 478 at NAS
scale (463), and over 0.75-1.35 234 of 240 (152). But each candidate
loses one key-locked query and one query inside 0.92-1.08 at 262
tracks (`band-reach-28-24` at NAS scale the same key-locked one and two inside; `band-any`'s NAS runs past the turntable sweep were cut), the right
detection falling from 3 windows to 2; at NAS scale the strongest
detection without a known relation stays at 54 hits over the three
registered runs but rises from 37 to 42 on the turntable run; and the
search takes 1.9 times as long (every band: 7.4). Both failed their
registration and left the tree.

**What it answers.** The band field, not the hash's time ratio or the
transform, is what stops the turntable's reach at about 0.80 and 1.30;
with it read across its edges the partner box is the next bound
(0.70 keeps 0.25 of the native hits, 1.40 0.49). The cost is the
specificity the band adds: more postings read per lookup, more chance
hits past 8% on recordings without a known relation, and, by inference, hits
that change a window's line, so that the right answer's chain spans 2
windows and the 3-window condition drops it. A design that wants this reach would weigh it against the rule
(windows, a minimum span) rather than add it to version 1 as is.

## 14. Finer places under a fixed rule (session 104)

Session 101 left O9 partly answered (§11): refined places raise the true
hits, but the profile failed its registration because 0304's procedure,
applied to its own calibration set, lowered its rule from 100 to 85.
Session 102 found that a rule fixed before the run takes the derivation
out of a variant's verdict (§12). Session 104 restored `refined`
(`f994921`, opt-in, `refined+query-dense+quota-40`) and registered it
against the base under the base's rules fixed in advance (0470).

**At 262 tracks** (0471, 0472), on fresh panels: 43 more `robust`
queries (echo, broadcast, speech inserts and clipping gain most), 2 more
mix plays and 1 more sweep query, 15 of the base's answers lost, no
wrong answer and no confident detection with no known relation; on the
shared panels' development halves the detections are those of session
101's run, and under the fixed rule 92 queries name a related version
(the bar). The gain in damaged answers recurred on fresh panels at the
fixed rule of 100, the only rule the fresh runs used.

**At NAS scale** the question the refinement was chosen for (0392:
the margin is set by the true hits a right answer gathers) is open. The
refined store of the collection is a store of its own (the identifier
gains ` refine=parabola`), and `invariant-nas` reads it only under a
refined profile: a collection store holding event points of another
front end is refused (`invariant::scale::check_front_end`), so neither
kind of store is read as the other. The store was being built over the
NAS link when session 104 ended; the bars (N1: the smallest margin over
class iii on the seen seeds at least 2.31, against the base's 2.10)
are in 0470 for session 106.

## 15. The rule window by window (session 105)

Neither paper weighs the windows of a match: 2014 (§2.6) counts aligned
matches per identifier and 2021 (§2) fits a line to them. Here a
detection's chain takes one line per 10 s window of query time, counted
from the query's start, and the rule so far read only the chain's total
and its number of windows. `--chain-windows` (session 105) writes each
detection's hits per window beside the reports; detections do not
change, and reports are equal apart from timings.

**Candidates** (brief 105, in hits x 20 / quota). The third-strongest
window at least w (W3); at least 3 windows of at least 5 scaled hits and
their sum at least T (T3); the second-strongest window at least w over a
span of at least 15 s (W2, the form for brief plays); T3 or W2 (U). Each
setting derived by 0304's idea on its own statistic, pooled over version
1 and quota 40 at 262 tracks and at NAS scale.

**Stage one** (0481). Every derivation collided on version 1 at NAS
scale. T3 alone kept every configuration free of wrong answers and of
confident detections with no known relation, at 38 scaled hits instead
of A58's 58; it gains damaged `robust` queries over A58 (+137 and +158)
and loses a few mix plays whose third window is thin. The detection of
no known relation at the top at NAS scale, 77 hits, has two windows of
41 and 36 over 19 s: as strong as brief right answers, so W2 at 17
does not separate them at this size, and W2 and U let 12 and 3 such
detections through. On the 262-track panels alone W2 would make brief
plays and needle skips confident with no wrong answer.

**Fresh data** (0482-0484). T3-38 was registered with four bars and
run once on sweeps, mixes and `robust` no session had seen. At 262
tracks it made no detection of no known relation confident, lost no
sweep answer and gained 115 and 134 damaged `robust` answers over A58.
It failed two bars. At NAS scale version 1 made one class (iii)
detection confident at exactly 38 scaled hits (windows of 10, 19 and 9;
the recording at the top of W2's class (iii) at stage one). The
collision set 38 as the geometric mean of the strongest class (iii)
statistic, 33, and the weakest identifying one, 43, and this margin of
5 scaled hits was not enough on one fresh seed. Quota 40 lost 22 `robust` answers against A58,
the limit 20, on queries without 3 windows of 5 scaled hits that sum to
38. On UnmixDB's open half (seen) it finds more whole plays than A58 and each own rule with
no wrong entry, and it keeps none of session 103's lost answers, all of
2 windows. A58 stays. A later variant would be "A58 or T3" with the T3
setting fixed above every class (iii) detection seen so far, which
cannot lose an answer A58 gives, registered on fresh seeds at both
sizes. No rule tested here made brief plays confident at NAS scale
without letting detections of no known relation through.

## 16. Finer places at NAS scale (session 106)

Session 106 ran the four NAS-scale bars that session 104 registered for
`refined+query-dense+quota-40` (§14; 0470) on the refined store of the
collection (40,666 records, 3.8 GB; checked in 0490).

**The margin on the seen seeds** (N1, 0490). The candidate's smallest
margin of the weakest right answer over the strongest detection with
no known relation is 1.68 (seed 2031), against the base's 2.10 and the
bar of 2.31. On seed 2031 the weakest right answer falls from 221 to
210 hits and Bad Company - Bullet Time (Maldini VIP) [CUT] on a rip of
The Nine rises from 105 hits in 2 windows to 125 in 3. On three other
seeds the margin widens 1.26-1.58 times, and on seed 2026 it narrows.
The fresh seeds and the counts are in 0491 and 0492, the outcome in
0493.

**What it answers** (O9, §11). Refined places add true hits to most
right answers at NAS scale: the strongest right detection rises on
1,955 of 2,700 seen and 1,563 of 2,160 fresh indexed queries, and the
weakest right answer on four seen seeds of five (0492). On seed 2031
two measurements went the other way together: the seed's weakest right
answer fell (221 to 210 hits) and the detection that sets the margin,
Bullet Time (Maldini VIP) on The Nine, by the same artists and with no
known relation to it, rose from 105 hits in 2 windows to 125 in 3.
Whether the two share material is session 98's open listening
question. The NAS margin on the seen seeds is set by such pairs, not by
chance (0391, 0392). `refined` left the tree again
(the reverse of `f994921`; its code is in that commit and in
`21e4a7a`); the guard that refuses a collection store of another front
end stays, since the refined stores stay on disk until the user decides.

## 17. The ladder's pair hashes at the invariant engine's alignments (session 107)

Candidate 8 in its other form (§4): once the invariant engine has named
a recording, a speed and an alignment, count the ladder's own evidence
there. The papers say nothing of a second engine; this is our design.

**What was built** (`invariant::ladder_count`, harness only, opt-in
`--ladder-count`; 0500). For each detection of 10 hits or more, the
query is analysed by the ladder's front end at the fitted speed and
playback (`Rung::points_in`, so the query is the side resampled and
any speed of 0.80-1.30 works), its pairs placed where the line through
the detection's first and last aligned hits expects their reference
anchors, and matched one to one against the pairs of the recording's
ladder record, read from the ladder's store (no index): the same hash,
anchors within one frame, each window's offset searched within ±12
frames, as the verifier places its windows. The same is counted at
four decoys, the reference moved ±5.0 and ±6.2 s.

**What it measured.** At the invariant engine's alignments, right
answers hold a median of 777-1,030 exact pairs over a 30-second
query on the fresh sweeps, detections of no known relation a median of 0 and at most 86
at NAS scale; a single decoy window of another recording holds at most
15 (0501, 0503). The count
does not separate related recordings better than the ladder's own
search: The Nine's Evol Intent VIP holds 83-361 pairs over the seen
and fresh runs, as much as the ladder's hits on the same queries, and other uploads of the played
recording cannot be told from it by their share of the query's pairs.
Under key lock past 8% the ladder's analysis keeps fewer pairs, and
in mixes whose speed wanders the line through a chain's ends can miss
a window's matches.

**The joint rule** (0502, registered before the fresh runs). Confident
when the ladder alone is, or when an invariant detection of 10 hits
holds 576 exact pairs or more, with 3 windows of 20 or more; 576 is
twice the strongest count of another recording on the seen data. On
fresh seeds it met every bar (0503): past 8% 475, 475 and 476 of 480
turntable queries (the invariant engine's own rule 452, 454 and 460),
inside the range what the ladder answers, a related recording
confident only where the ladder alone is, and the count at 0.2 s per
NAS query against 7.5-7.9 s of search. On UnmixDB it adds only 11
whole plays to the ladder's (0504): those plays hold about half of
a drum and bass query's pairs, so an absolute L is a limit.

**What it answers.** At NAS scale the invariant engine reaches past
8% of speed, but its weakest right answers sit close to its strongest
other detections (§8-§10); the ladder separates the two widely but has
no rung past 8%. Counting the ladder's evidence at the invariant engine's
alignment combines the two: the invariant engine proposes recording,
speed and alignment, and the ladder's own pairs decide. The VIP shows
the limit of the combination: where shared material gives the ladder
evidence, the pair inherits the ladder's verdict. A product use would
need both engines' stores and the invariant search on every query
(0505 lists the rest); a count relative to the query's own pairs is
the next design question for short or sparse plays.

## 18. A second clause beside A58 (session 108)

The papers set no threshold on the windows of a match (section 15), so
the window rule is ours alone. Session 108 kept A58 and added T3 as a
second clause: a detection is confident when A58 holds, or when at
least 3 windows hold at least 5 scaled hits each and those windows sum to at
least 44. The union cannot lose an answer A58 gives, which removes the
cost bar T3-38 failed. The setting was fixed before any fresh render,
from seen data only and without counting answers: the strongest
detection of no known relation seen so far had a T3 statistic of 38,
the last fresh sweeps had raised that maximum from 33 to 38, and the
same relative jump gives 44 (0485). On fresh sweeps at both sizes,
`robust` and mixes it made no detection of no known relation
confident and gained 83 and 112 damaged `robust` answers over A58; the
sweeps and the mixes kept exactly A58's answers (0486). On UnmixDB's
open half (seen) it gained 94 and 127 whole plays with no wrong entry
(0487). It is the candidate statement of the rule; the engine's
evidence would need the counted windows before it could be an opt-in
rule. On the fresh mixes it added no brief play (on UnmixDB, seen, 55
and 79), and 2-window answers remain outside every rule tested.

## 19. New recordings at the collection's scale (session 109)

Every NAS-scale registration before session 109 drew its queries from
the corpus's recordings, so a fresh seed tested new excerpts and speeds
of recordings the rules were developed on: 125 of 131 clusters in
session 108's fresh sweeps had served before (0510). Session 109 drew a
panel of 540 recordings of the collection that no panel or manifest
names and no verdict names (three relatives-arm clusters named only by
a verdict excepted, as D5 allows), searched each at NAS scale under clean audio, clipping,
a 1 kHz high-pass and a blend, at -5% and +4%, in three arms: the
recording indexed, its whole cluster left out, and its cluster left out
with its related recordings kept (0511). The union's gain over A58
transferred (30 damaged answers in 27 of 80 clusters, none lost), and
it made no detection on absent recordings that A58 did not. But R50,
A58 and the union each named another file confidently for 3 of 400
absent recordings, and the ladder, which had no bar, for 2 of them:
rips, a bootleg and a version with the played title and no qualifying
verdict, two of them measured shared passages (0512, 0513). These
unresolved detections passed all three tested rules by far: the
strongest detections of another file reach 289-306 hits in 3 windows.
The same panel shows the engine's weak point inside the ladder's
range: under a 1 kHz high-pass, version 1 answers 38, 35 and 44 of
160 queries under R50, A58 and the union, the ladder all 160 (0512);
the filter removes the octaves from 110 to 880 Hz that hold 41% of
version 0's triplets (0300, 0307).

Two secondary runs on the same panel (0514) leave this unchanged.
Under quota 40, A58 and the rule of 128 lose more damaged answers than
under version 1, so the union's gain is larger (70 answers in 51
clusters), and its absent-arm errors are two of the same pairs. A
search over 0.80..1.30 changes no confident detection at -5% and +4%.

## 20. The two engines' agreement on file and timing (session 110)

An outside review proposed a third route to confident beside session
107's joint rule (§17): a version 1 detection of 50 hits in 3 windows
and a ladder detection of 60 hits on the same file, whose file
positions (`track_start + speed x (t - start)`) agree within 0.100 s
at both ends of at least 10 shared seconds. The papers say nothing of
two engines; the idea is that two different estimators, one on
triplets of constant-Q event points and one on pairs of STFT peaks,
would rarely agree on the wrong place by chance.

**What was measured** (0520-0523; the rule registered before any
control). On UnmixDB's open half, where no related version is
indexed, the clause adds 459 whole plays to J (0520). On controls
chosen to break it, it accepts related versions that J does not: The
Nine's Evol Intent VIP on all nine speeds of NAS sweep 2031, and 297
acceptances of related files on the shared panels' development halves
(against the ladder alone there), with the played file left out on 53
more queries (0521). Where the ladder holds
a related version at 60 hits or more, both engines align it as closely
as the played recording; none of the position and speed differences
measured separates the two (0522).

**What it answers.** Agreement tests whether an alignment is real, and
both engines already establish that. Chance agreement is not the
failure to guard against at NAS scale; shared audio is (§8-§10, §17),
and on shared audio the two engines measure the same thing. A defence
against related versions needs evidence that differs between them, such
as the parts of the named file that the query lacks or the parts of
the query that the named file lacks, which no count of shared hashes in
either engine gives. The diagnostic beside it (0522) prices a narrower
use: most of what version 1 adds lies where the ladder already holds a
detection of 60 hits or more below confidence, a quarter of UnmixDB's
audio (coverage; a restricted search's runtime and recall are not
measured).

## 21. A cheaper search with the same answers (session 111)

The papers say nothing of how a search should be organised; what they
fix (the hits, the alignment on a line, the thresholds) is what any
reorganisation must leave unchanged. Session 111 profiled the search at
the NAS collection's size by stage (opt-in probes, the cargo feature
`search-profile`, compiled out otherwise; 0530) and cut it three times,
each change checked to give the base's reports and the chain lines of
its detections on every seen panel, and every line of the old fit,
intermediate ones included, on test groups built for ties (0532).

- **Where the time went.** Two thirds to three quarters in the line
  fit, about half of that in collecting and sorting each slope's
  offsets and half in scoring clusters; 11-18% in sorting a window's
  hits; lookups and chains under 1%. Two thirds of the hits (ladder's
  range; 47% over 0.80..1.30) agree with no slope searched, and 99% of
  the clusters scored hold fewer than 3 hits.
- **A, a span table.** Per pair of spans, the first and last slope the
  span predicate admits, built from the same floating-point expression;
  no hit is made of a posting no slope admits. The slopes a pair admits
  form one run because the scaled span rises with the slope.
- **B, clusters that cannot win.** A cluster of fewer raw hits than a
  line needs, than the best alignment of the slopes before or than the
  best cluster so far is not scored; a cluster of equal size still is,
  since it may win on its spread.
- **C, each slope's hits listed once.** The table's runs give each
  slope its admitted hits in order, so an alignment no longer tests
  every hit at every slope.
- **The cost** (0534; two A B B A blocks, the machine shared). Version
  1 over 0.80..1.30 on one thread at NAS scale: a 30 s query's search
  0.99 s against the base's 3.00 s (median of run medians); over the
  default range 0.60 s against 2.06 s, its 95th percentile 0.42 times
  the base's; quota 40, 1.33 s against 4.67 s; peak memory unchanged.
  The fit's share stays at 60-65%: what remains is the work of trying
  each slope on the few hits it admits.
- **The bit budget** (0531). The time-order bit (bit 12) equals
  "the ratio's level is at most 31" for every triplet the engine forms
  (tested over every span), so a hash carries at most 24 bits, not 25.
  At a near lookup the bit stops the ratio's window between levels 31
  and 32: a query at 30-33 reads three or four levels, not five.
- **The pitch band** (0533, a census on seen sweeps, no change). The
  band of 3 bins with the most hits holds more than the band around
  the most frequent shift in 5.36% of the lines found at 262 tracks and
  4.75% at NAS scale, nearly always one hit more; it would move no
  detection across the rule at 262 tracks and one at NAS scale (48 to
  50 hits, a copy of the query's own recording).
- **Not tried, though they keep every answer:** a radix sort of a
  window's hits by asset (a second buffer of a window's hits: 20-30 MB
  per thread on average after A, which leaves 2.3-3.8 M hits of 28
  bytes per query over 3-4 windows, and more for the largest windows;
  if it halved the sort's 15-18% share after C, it would save about a
  twelfth of the search); each hit's run of slopes stored in the hit
  (part of the slope lists' eighth).
- **Changes that would cut more but alter results** (none tried; each
  needs a registration and the protocol's runs): a 6-byte posting
  without the ratio and the anchor's band, read from a directory of
  full keys (index bytes, not search time; the bin would be read
  relative to the band, and neighbour lookups would need the band
  restored); a hash without the time-order bit and a ratio window
  carried across the middle levels (0531: the bit only splits each
  bucket by the ratio's half, and a lookup at levels 30-33 meets fewer
  postings than its window); a second pass or a first filter by count
  before the fit (0392: chance alone gives about 61 hits per asset and
  window, so a count filter cannot work at this size); a pitch band
  chosen by support rather than around the most frequent shift (the
  census of 0533 counts how often it would matter).

## 22. The union in the harness (session 112)

Sessions 109, 110 and 111 take sections 19, 20 and 21. Session 112
built section 18's union into the harness as an opt-in rule,
`--invariant-rule a58-or-t3-44`. The engine's evidence now carries,
for every invariant detection, the number of its chain's windows that
hold at least 5 scaled hits and those windows' hits (`Counted`, computed
from the lines the search returns with the detection, at the profile's
quota). The rule decides both clauses in whole numbers: a window counts
when 4h >= q, A58 holds when 20H >= 58q in 3 windows or more, T3-44 when
20S >= 44q over 3 counted windows or more, and the possible tier is 45
scaled hits. Reports record `counted` beside `hits` and `windows` only
under the union; with it off, step 1's code wrote reports equal to the
base build's apart from timings (B1). Replaying
session 108's fresh runs gave the same detections (the chain files are
equal as sets of lines), the levels the reports record (per sweep
detection, per mix play, per `robust` query) equal the union decided on
the chains by `window_rule.py`, and the totals are 0486's (0540).

Two lessons concern reproducibility rather than the rule. First, an
invariant report now records how it was made: profile, rule, quota,
range of speeds, how its queries were played, and its panel (a file
with its digest, or a set by name; `variant::Made`); `seconds` and `rescore` level a saved report
again only under the profile and rule it records, and under the union
only when every detection holds its counted windows. Second, a design
other than versions 0 and 1 has no rule of its own, so a command that
levels its detections refuses to run without `--invariant-rule`
(quota 40 used to borrow version 0's 40,35 silently). The scoring
scripts that sessions 96-108 kept in scratch directories are in
`scripts/analysis/` with joins that fail on a missing or duplicate row,
and they reproduce every total they were used for (0541).

The outside review's count of the union's cost on related versions
reproduces from session 105's saved chains: on the shared development
panels with the played file left out, the union names a related
version on 159 and 124 of 419 queries (version 1, quota 40), against
147 and 87 under the own rules and 120 and 65 under A58, and all of the
increase over A58 is T3-44's (0542). The papers give no guidance here
(section 15): the union trades specificity on shared audio for
recovery of damaged queries, and it stays opt-in.

## 23. A second search limited to the ladder's unsure stretches (session 113)

The papers describe one engine searching a whole query. Behind the
ladder, the invariant engine is wanted only where the ladder does not
answer, so its search can be limited to those stretches of a mix,
chosen from the ladder's own report: S1, where the ladder holds a
detection of 60 hits or more below confidence, and S2, everything its
confident detections leave; each padded by 10 s, merged, and searched
on the mix's own 10 s windows with the whole mix's event points, so
that each searched window's lines are the full search's (0550; the
harness's `--stretches`, with `--search-work` counting what a search
reads).

**What was measured** (0551-0555). Inside the ladder's speeds, S1
keeps nearly everything version 1 adds: on UnmixDB's open half 479 of
the 492 gains within 0.92-1.08 (485 of 539 in all, for a quarter of
the postings; its losses are plays the ladder did not detect or
detected weakly or away from version 1's span); on fresh drum and bass
mixes the one gain there, for 4.6%. Past the ladder's speed edge
(plays at 8-10%) the ladder's evidence drops under 60 hits or
vanishes, and S1 keeps 49 of 140. S2 kept every gain on every set,
because no gain's span lay mostly under confident ladder plays; it
reads 64-86% of the postings on those sets, more where the ladder
misses more.
On the three development mixes at NAS scale the ladder is confident
over nearly all of each mix: S2 searched 4.2% of the audio and read
3.4% of the postings (25 s of search against the full search's 532 s),
and the full search found no play the ladder misses, only four more
files of a play it already names, which a schedule that skips
confident stretches does not list (it reached only their first 19 s;
0554).

**What it means for a second stage.** The invariant engine's gain over
the ladder is not spread over the mix: it lies where the ladder is not
confident, so a second stage that searches only there loses nothing
measured (S2) and costs in proportion to what the ladder leaves. How
much that saves depends on the material: on a drum and bass set the
ladder covers most of the mix and S2 is small; on mixes the ladder
handles poorly (other genres, damage, speeds past 8%) it is most of
the mix. S1 is cheaper still but depends on the ladder having half-seen
the play, which holds inside its speeds and fails past them. Neither
schedule changed what was wrong: every file the scheduled searches
accepted, the full search accepted too, so a scheduled stage inherits
the full search's exposure to related versions (§17, §20), which these
sets, with few related versions indexed, hardly test.
The harness analyses the whole mix in every arm; a product stage would
analyse only the stretches, which these runs estimate in proportion to
the audio and do not measure.

## 24. Where each engine wins on new recordings, against a ladder of the same range (session 114)

Every case the record gave for the invariant engine (a pitch ride,
loud noise, blends, key lock beyond 8%) rested on the corpus's
recordings, and the speeds beyond 8% had been compared with the
default ladder, which more rungs also extend (the outside review of
2026-12-15). Session 114 registered the record's own prediction for
each family of conditions (0560) and searched 100 recordings of the
collection that no panel had used as a query, at NAS scale, with
version 1 on the default range and on 0.80..1.30, the default ladder
and the ladder with 55 extra rungs past either end (0.70..1.30, 302
rungs), all on the same renders (0561).

Inside the ladder's range the invariant engine's advantages held on
new recordings under a pitch that moves by 2% within the excerpt (198
of 200 against the ladder's 58), pink noise at 0 dB (44 against 0) and
an equal-level beatmatched blend (90 against 65; 32 of each level's
200 renders had an unmatched partner). 0307 explained the first by the
alignment trying each window's hits at every slope, and the others by
triplets of constant-Q event points keeping more evidence; this panel
does not test the explanations. The ladder extended by 55 rungs
answered exactly the queries the default ladder answered under these
conditions (the secondary run), as expected for plays inside the
default range. 0512 had already shown a blend advantage at -6 dB on
new recordings with a plain blend; here, beatmatched, the engines are
level. The needle skip, which 0307 traced to a chain split
into two spans that each miss a third window, still costs every answer
(0 against 72). Beyond 8% the extended ladder answers as many plays
as version 1 on 0.80..1.30 (776 against 775 of 800, turntable and key
lock together), as 0432 found at 262 tracks, so on this panel the
wider range alone does not
distinguish the engines; what distinguishes them there is cost: 36.3 s
of analysis and search per query for 302 rungs against 14.0 s for
version 1's wider search, on a shared machine, with version 1's own
index built from its store (its runs peaked at 7.4-7.6 GiB of process
memory, the ladder's at 4.8-4.9; 0562). Those invariant times are of
the search before session 111's cuts, which give the same detections
in about a third of the time (section 21).

The record so supports a second stage behind the ladder for named
conditions (pitch rides, loud noise, equal-level blends), not a
replacement and not a substitute for rungs; such a stage is untested.
It would carry the engine's confident detections of unresolved files:
20 inside the range against the ladder's 4 (4 shared), in 3 clusters,
among them a minimix of the played track's EP.

Added 2026-12-17 after sessions 127 and 130 (section 43): these
advantages were measured on 30 s excerpts. Session 127 repeated them
for R, quota 40, on 30 s excerpts of 120 other recordings; played 60 s
from the same renders, the ladder answers every ride and is level
under clipping and the blends (the equal-level blend 81 against 76,
an interval spanning zero), and only noise at 0 dB met the registered
lead (44 against 9 of 120; 0691, 0693). On that evidence the named
conditions for a second stage reduce to heavy noise.

## 25. Finer places on new recordings, under the union (session 115)

The listening of 2026-12-15 made the pair that failed `refined` at NAS
scale (§16) a documented relation, so the variant was registered again,
on new recordings (0570, 0571). Session 115 restored its code on the
tree of sessions 107-114, reproduced session 106's seen NAS sweep
exactly and left the base's search unchanged, then searched 500
recordings of the collection that no panel had used (200 present, 300
with the whole cluster left out), 20 queries each, with the base
`query-dense+quota-40` and the candidate on the same renders, both under
the union "A58 or T3-44" at quota 40 (0572).

Finer places do what §14 and §16 said, on new recordings and in answers,
not only in hits: under six of the eight damaged conditions the
candidate answers more queries played at a half-bin speed (+91 net of
1,800 at -3.31%; the needle skip and pitch ride do not move), and
almost nothing changes at a nearly whole-bin speed (+5 at +3%). 0442 gave the likely mechanism, not tested here: refined differences
stay in their class when a half-bin shift moves a whole-bin difference
across a rounding edge. No clean answer was
lost, no related version was added, and the shared panels' related
versions fell under the union (117 against 124).

The variant failed on one bar, by design strict: the candidate made 8
confident unresolved query-file pairs that the base did not, though the
base made 10 the candidate did not, and every one of the 8 is a file
pair the base also reports on other queries of the same recording (an
Archive VIP, a halftime edit of Dead Limit, an extended mix of Energy).
On these recordings the candidate traded unresolved pairs rather than
adding relations; the panel does not show what caused each change. Under the registration
the code left the tree again (`fae87cb`); its commits are `3c66ca3`
(on today's tree) and `f994921`. At quota 20 the same comparison
against version 1 gave +83 damaged answers with the same pattern
(0573). The bar was one-sided, counting the pairs a change adds and not
those it drops, so two systems with one error rate could each fail it
against the other (0574). Session 121's pooled-3 corrects another error
of the same front end (the time grid's phase, worst in the top octave); the two together,
under a two-sided count of unresolved file pairs, are the next
registration.

## 26. Evidence across a break in a play, and the phase of the windows (session 116)

The papers chain matches along one line per alignment and say nothing
about a play that jumps: a needle skip, a cue jump, a loop or an edit
moves the reference offset once inside a play. The invariant engine
inherits the ladder's chains (`search/chains.rs`), which link lines
predicting the same reference time and drop chains of one line, and the
union counts windows per chain; a 30 s excerpt skipped at 15 s splits
into two chains of two windows each, and none passes (0307, 0561).
Session 116 left the chains and the rule alone and measured two
additions offline, from the lines written before chaining
(`--break-lines`, above a floor of 5 scaled hits) and from a second search of the same fingerprints on
windows moved 5 s (`--second-grid`); `scripts/analysis/breaks.py`
applies them.

The pooled rule looks, for a file no confident detection covers there,
for two segments of linked lines in consecutive windows, two windows or
more each, the second starting in the first's last window or the next
and after it in query time, with one jump of reference time between
them. Both mappings are kept and no speed is fitted through the jump.
Its settings came from a pilot of seen recordings (0580): the adviser's
gap (5 s), slope tolerance (0.004) and sides (20 scaled hits each,
lines of 5 or more), a jump of 0.5 to 30 reference seconds (from 4 to
60 s the chance null did not change, and the cue jumps need more than
4 s), 79 scaled hits over three distinct windows (twice the strongest
pair of a file not named on the intact play of the same recording), a
shared window counted once, and reference time replayed by a jump back
discounted. One-line sides would answer skips near either end of the
excerpt but let chance files through, and were not taken.

On 423 new recordings at NAS scale (0582, 0583) the pooled rule held
every registered bar at quota 40 and version 1: 95 of 100 midpoint
needle skips at quota 40 (U 0, the ladder 25), 94 of 100 cue jumps of
64 beats, 77 of 100 loops and +45.5 points on skips back at 12 and
18 s, with no answer lost and no file named that U does not name on the
same recording's control. The pairs it adds of other files are all on
the relatives arm, of files the base names on the intact play. It adds
nothing on skips forward near either end, where one side lies in a
single window (U answers 38 and 7 of 100 there, the ladder all).

The moved grid answers those instead (99 of 100 at 9 and at 21 s) and
most short jumps, because one side long enough to fill three windows
of the moved grid passes the union alone; it costs a second search.
It failed its error bar on the pilot (3 files at quota 40, 2 at
version 1) and on new recordings (one file per configuration): on an intact play, the moved grid gives a relative
of the played track a third window. On brief plays alone it recovers
12-15% of misses (0580). It is not a candidate.

The ladder misses many of the same skips; its saved detections show
two two-window detections of one file of the played cluster reaching
240 hits on 55 of its 75 missed midpoint skips, an upper bound for the
same pooling there (0583). Nothing in the ladder changed.

Added 2026-12-16 after session 124 (section 34): the ladder with the
same pooling over its own lines answers 145 of 150 seen midpoint skips,
and on cuts placed at random it leads the invariant engine with pooling
(364 of 400 against 245; 0662-0663).
## 27. Which triplets the reference keeps, under equalisers and filters (session 117)

A 1 kHz high-pass leaves the engine about 17% of its clean true hits
(0441), and on new recordings version 1 under the union answered 44 of
160 high-pass queries against the ladder's 160 (0512). Two choices of
version 0's reading (O11, O12) were suspected: the quota ranks triplets
by summed energy, so the low octaves fill it, and an anchor's two
loudest partners may lie below the band a filter leaves. Session 117
followed every reference triplet before the quota to the step that
loses it, at the base `query-dense+quota-40` and the true alignment
(0590), and screened two changes of the selection against the base
(0591), on 0441's 24 recordings with a bass kill and a low-pass at
2 kHz added.

The decomposition puts the high-pass loss before the quota. Of about 50
candidates per second of query, 25.3 lose their anchor (19.3 of them in
the three octaves below 880 Hz, where the filter cuts most), 5.8 a
partner, 11.8 the choice of partners and 3.0 a field of the hash; the
quota of 40 then keeps 3.27 of the 3.78 that survive. An index of every
candidate would give 1.16 times the base's true hits under the
high-pass (1.20 on clean audio), so no re-ranking of the same
candidates can add more than 16%; the step from quota 20 to 40 already
took most of it (version 1 has 2.20 times). The octaves from 880 Hz
hold 89% of what the high-pass keeps, and the top octave loses a third
of its anchors on clean audio as well. A bass kill loses few more
anchors than clean audio (8.74 against 7.04 per second) and changes
many more choices of partners in the low octaves; it keeps 47% of the
clean true hits, the low-pass 69%, and nearly every middle window under
either reaches a third of A58's 116 hits at quota 40 (a diagnostic at
the true alignment, not a search's detection). Under the high-pass no
window is empty: windows hold a median of 24-27 true hits, and the
three windows of 15 of 48 renders sum to 116 or more; the loss is a low
count, not missing windows.

The two changes, each fixed before the run. An upper zone for partners
(an anchor at 880 Hz or above takes its two loudest partners from the
zone; a lower anchor still reaches into it) added 7.6% under the
high-pass and lost 0.9-3.0% elsewhere; a reserve of 8 of the 40 slots
for the most energetic triplets wholly at 880 Hz or above added 1.1%,
and replaced a triplet in 6.4% of the seconds observed. Both together
equal the zone: under the zone the reserve made no replacement. All
three failed the registered 15% and left the tree; their code is in
commit `42ee611`. The postings per second were equal to two decimals;
the zone read 4.7% more postings per lookup.

Directions for the filters, untested: re-ranking the base's candidates
has at most 16% headroom under the high-pass, so a larger gain would
need more matching candidates above the filter, from steadier event
points in the top octave (session 115's refined points are one test)
or a band above 3.5 kHz, which needs a new store of event points. For
the bass kill, a choice of low partners that survives a shelf.
## 28. The invariant engine first, the ladder on the rungs it names (session 118)

The ladder analyses and searches a query on 82 rungs; at NAS scale,
by a linear model, 99.7% of its search's CPU grows with the number of
rungs (0600), so a
first engine that says which rungs matter in each window could cut it in
proportion, while the ladder's own rule decides every answer. Session
118 ran the invariant engine first (version 1's dense query at quota 40
under the union, over the ladder's range) and gave the ladder, per 10 s
window, the nearest rung to each confident detection's speed and 3
either side on both ladders, in the restricted windows (counted ones inside a run of
counted windows) within three windows of that detection's counted
windows (a spread fitted on the seen development mixes, 0601); every
other window, and the edges of every counted run, took every rung; a
file the invariant engine proposed that the restricted search did not
confirm had its restricted windows searched again on every rung (brief
118, D2-D5).

The ladder kept its answers: every confident play on the development
mixes at NAS scale (118), at 262 tracks (37) and on 64 new generated
mixes (651), at least 99.77% of the confident seconds and nothing added
(0603, 0604). Most seconds lost are play starts where the invariant
engine names the incoming record later than the ladder, or holds a play
the ladder splits at several speeds at one speed outside the margin;
the rest are a segment's end and both ends of a Dead Fall play at 262
tracks. With every rung chosen the fresh mixes' report was the full
ladder's byte for byte (a scan's, apart from wall time).

The schedule kept 37.9% of the window-rungs on the first search, the
restricted ladder cost 41.4% of the full search, and the invariant
search added 30% (its analysis at most 5%): 75.8% in all by the
registered charge, failing the
registered 75% and the session's 50% (0603, 0605). With version 1
(quota 20) as the first pass the cascade cost 61%. At 262 tracks the process CPU differed little (shared CPUs;
the cause was not measured). Cold, with the invariant index built from its store as the
harness does, the cascade cost about twice the ladder alone, and both
indexes must sit in memory. The schedule left the tree (`bb5ae19` holds
it). A cheaper first pass, or one that names fewer rungs per window
(the margin of 3 rungs gives up to 14 rungs per detection), would be a new
registration on data these runs did not use.

## 29. The changes that passed, composed and measured beside the ladder (session 119)

Of the night's changes, two had passed their own registered bars:
pooling across one break (session 116: two segments of lines on either
side of a skip, a cue jump or a loop, counted together when each side
and their total reach their settings, 79 and 20 scaled hits) and quota
40's own rule, A40 or T3-36 (session 122). Refined event points (115),
the triplet selection (117), the cascade on named rungs (118) and the
second record (120) had not, and stayed out (0610). Pooling entered the
harness, opt-in, as `--pool-breaks`; on 183,134 decisions it decided as
`breaks.py` does, after a fix that makes its sums follow Python's
compensated summation at a rounding's distance from the threshold
(0612). `--invariant-rule a40-or-t3-36` names the rule.

The composition C (quota 40, A40 or T3-36, pooling) was registered
against quota 40 under the union and run once on 485 new recordings at
NAS scale (0611, 0613). Every gain held: 483 answers gained across the
150 clusters and none lost, 146, 142 and 133 of 150 midpoint skips,
cue jumps and loops (pooling), and 69 damaged answers from the rule.
C answered 1,580 of 2,100 present-arm queries against the ladder's
1,394, but the three midpoint breaks carry that total (+215): without
them C trails by 29, and the same 2 s skip at 15 s and at 9 s gives
each engine 205 of 300. The conditions and their weights are the
panel's, so the total says nothing about ordinary mixes. C failed one
bar as registered: pooling named Concord Dawn - Morning Light's ChaseR
Bootleg on the loop, a pair with no measured record of shared audio,
which the base already names on the same recording's blend at -6 dB.
Read per query-file detection, as the scorer was frozen, the pair is
new and K4 fails; read as recording-file pairs, as the registration's
words also allow, it is not. The rule alone added no pair without a
record. On whole mixes C found what the union finds and one play more,
and no wrong entry; the ladder still found five short plays it missed
(0614).

Accepting C's confident answers first and leaving the rest to the
ladder would keep the ladder's leads (high-pass, broadcast, the skip at
9 s) and add C's: 1,813 of 2,100 on the panel, 6 blends lost where C
names only the partner, at a charge of 31.5-38.7% of the ladder on the
development mixes and 53-56% on harder material (0615). The first pass
alone costs 31% of the ladder, so this does not meet decisions queue
item 15's criterion. The next research base is quota 40 under A40 or
T3-36 without pooling, both kept opt-in; whether pooling joins it, for
its 414 break answers against 15 more relatives' pairs, is the user's
choice (0616). On the absent and relatives arms
the ladder names a group (d) file on 9 and 69 queries against C's 6
and 102, all with a record of shared audio (0617, 0618): C's extra
answers come with about half as many related files again as the
ladder names on the relatives arm.

Added 2026-12-16 after session 124 (section 34): with the same pooling
for both engines and cuts placed at random, the ladder leads (364 of
400 breaks against 245; 0662-0663), so C's lead over the ladder on the
midpoint breaks is the pooling's.

Added 2026-12-17 after sessions 127 and 130 (section 43): the 69
damaged answers (0613) and the projected 1,813 of 2,100 (0615) above
are counts of 30 s excerpts. On plays of 60 s R's lead met the
registered bar only under heavy noise, the ladder answering every ride
itself (0691), and on pieces of real mixes the two differ by one piece
in 161 at 60 s (0721), so these counts do not show what a first pass
of C would add to whole plays; on UnmixDB's short plays inside
generated mixes R does find more than the ladder (0705).

## 30. The second record under a blend (session 120)

Under a blend the invariant engine keeps a sixth of a record's true
hits (0340, 0411, 0441), and the quieter record is where both engines
miss most. An anchor's partners are the two loudest event points of its
box, so under a blend they are often the louder record's. Once the
first record is found with its place and speed, its own event points
are in the store: mapped into the query and taken out, they free those
partner slots, and the triplets formed again from what remains can be
searched by themselves. Neither the store nor the audio changes, which
is how this differs from the ladder's `--second-records` (a second
record of a file in the index, 0288-0289) and from `identify --under`
(the first record's audio taken out of the query, ADR 0025, 0283-0284).

At the true places, on the screening's seen blends, taking the louder
record's points out raised the quieter record's true hits by 18% at
0 dB, 35% at -6 dB and 51% at -10 dB, at a cost of 2-8% of its own
found points; it cannot bring back a maximum the louder record hides,
and only 37%, 21% and 14% of the quieter record's points survive as
maxima at those levels (0620). As built, the second pass maps a
confident detection's stored points through each window's own line of
its chain (turntable lines shift the bins, key-locked lines do not),
marks the query points within 2 steps and 1 bin, forms the triplets
again without them, searches only the windows whose triplets changed,
and levels its detections by themselves under the same rule; its own
file is left out, and other uploads of it count as the first record
again.

On 427 new recordings at NAS scale (0621, 0622) it failed its gain on
the registered primary, the base (quota 40 under the union): both
records of an equal-level blend were found in 4 more of 200 queries
(bar 8), and in 6 more of 600 over 0, -6 and -10 dB (bar 10). Version 1
under the union, the secondary, passed every bar (14 and 23, in 14
pairs). Neither changed a first-pass answer or added a wrong or related
detection in any arm, including after a wrong or related first record.
Version 1's first pass also finds more of each blend than the base's
(the louder record in 39 and 36 of 100 equal-level blends against 28
and 28), which an inference from 0441 explains: under a blend the
base's true hits are 1.42 times version 1's while its rule asks for
twice as many.
The bound overstated the gain because it took every quieter record at
the louder record's true place: the second pass runs only where the
first pass is confident of a played record, which at 0 dB is the
louder record in 28 of 100 blends and either record in 54 and 61, and
where it runs the quieter record usually has too few hits to begin
with. On the three development mixes (seen), under the base, it identified no
track the first pass missed, moved one play's start or end per mix by
1.5-17.6 s (and two more by under a second), and added 11-18 s of two
records at once per mix. Its one entry that the slot scoring counts as
wrong continues the first pass's play of the same recording, where the
tracklist's note puts the outgoing record (0623). The code left
the tree (it is in `3cb5bbe`); the panel's partner of its own arm stays
in the harness.


## 31. Steadier event points in the upper octaves (session 121)

Version 0 analyses every bin once per 8 ms step (O5), and its top
octave's atoms last 15-29 ms (O4). Session 117 found that a third of
the top octave's event points are not found again even on clean audio
(0590), and the octaves from 880 Hz hold most of what a 1 kHz high-pass
leaves. Session 121 asked why before choosing a cure (0631). At speed
1.00 with the excerpt on the reference's grid of steps the top octave
keeps 98% of its points; half a step (4 ms) off the grid it loses 31%,
more than over the whole range of speeds. The lost points are beaten in
their tile by another peak, mostly by under 1 dB, while their own level
barely changes; 65% of the top octave's points lead the next peak of
their tile by under 1 dB. So the grid's phase reorders near-equal
peaks: the sampling, not the speed, makes the upper points unsteady,
and transients, tonal parts and noise are all affected.

Four front ends were screened as a parameter of the profile
(`Profile::upper`, `--invariant-front-end`), at version 0's density
(0632): atoms from 880 Hz up as long as 880 Hz's (Q rising to four times
at the top), the same from 1,760 Hz, each step's energy the largest of
three analyses 21 samples apart (`pooled-3`), and a mean of three steps
from 880 Hz. The longer atoms steadied the sampling but gained nothing
under the high-pass (an inference: their narrower upper bands no longer
move with a change of speed, so the transform is not covariant there)
and failed. Pooling, which samples each step near its top wherever the
grid falls, kept the transform's covariance and gave the largest gains:
+45.5% true hits under the high-pass, +26.6% under the bass kill and
+12-18% on clean groups, with the same postings; on 24 other recordings
+48.8% and +24.8% (0633). It costs three analyses per step, about 2.5
times version 0's front end, and a store of its own.

Under the 262-track protocol (0635) `pooled-3` answered 53 more
`robust` queries under the union (+29 under the high-pass),
losing 12 single answers (13 under rule 100,95; P4 allows 15), but named a related
version on 103 shared-panel queries with the played file left out,
against 87 for the base and a bar of 92: more queries of shared
material crossed the rule. On new recordings in a
fifth of the NAS collection (0636) it answered 64 more damaged queries
(+42 under the high-pass) with no change on clean plays, but strangers'
weak detections grew more frequent and stronger (the strongest from 55
to 87 hits, the right answers' median by 8%), and one unresolved
relative became confident. On these panels the steadier upper points
raised wrong and related alignments' hits beside the true ones; that
they raise every alignment's hits alike, so that a fixed rule's margin
cannot grow, is an inference from these counts.
`pooled-3` and `smoothed-216` left the tree (their code is in commit
`9cc08eb`; `event-survival --lost-points`, `--avoid`, `invariant-store
--first` and `invariant-nas --collection-files` stay, opt-in). Session 123's merge keeps the two front ends in the tree, opt-in, because the NAS store of refined places on pooled-3 (`work/invariant/peaks-nas-pooled-3-refined`, 0655) is built and read with that code; pooled-3 remains a failed registration. What
remains open: a rule that weighs the extra hits (a pooled front end
with a rule fixed higher, registered on data of its own), and session
123's refined places on the pooled analysis (0650, 0653), whose NAS
store the orchestrating thread started; this panel's full-size repeat
can read it.

## 32. The acceptance rule derived again after the listening (session 122)

The union "A58 or T3-44" took two of its numbers from one pair: T3's
setting of 44 from a strongest stranger of 38 (0485) and the rejection
of two-window rules from windows of 41 and 36 (0481), both Bullet Time
(Maldini VIP) [CUT] found by a query of The Nine. The listening of
2026-12-15 found that the two share audio (`different`), as do Karma
Sutra and Hazey Bass. Session 122 labelled every saved NAS-scale
detection again with the present verdicts, same titles and clusters
(sessions 109, 114 and 120's panels, 15,164 queries of 967 recordings,
and session 108's classed sets), counting as a stranger only a
detection of no known relation with no record of shared audio: no
pair of session 86's at any coverage, and under 60 ladder hits on the
same file and query (0640).

Without that pair the strangers fall apart by quota. Version 1's
strongest reaches 42 scaled hits in T3 (Ricky Force ft. Mecca - Risen
found Blame - Sith, windows 18, 11 and 13, on a control query of
session 109's present arm), which 0485 never read: the union's T3-44
lies 5% above it. Quota 40's strongest reaches 28 (Ed Rush & Optical
- Funktion found its Marky & Bungle remix, a NAS sweep) and 24 on the
panels (the same Risen and Sith pair, 48 hits against version 1's
42). A stranger's hits grow far less than twice when the quota
doubles (1.14 times on that pair), while true hits grow 1.5-1.7
times (0452), so dividing by the quota roughly halves quota 40's
strangers and throws away most of its gain. Two
windows remain unsafe for version 1 (a blend of Nurve - Colour Red
found ArQer - Graveyard with 33 and 30) and reach 17 for quota 40.

0485's procedure applied again (S = ceil(M x g), g the jump of the
pooled maximum when data were last added, here 42 / 33 for version
1, used for both quotas) gives version 1 A54 alone, which would lose
4.7% of the union's answers, and quota 40 A40 or T3-36: 80 hits in 3 windows, or at
least 3 windows of at least 10 hits summing to 72 (0641). On the seen
panels quota 40 under it names no stranger and gains 110 damaged
answers over the union (74 clusters); every added group (d) detection
is a recorded relative on a relatives arm, with 2 absent queries of a
documented relative (group (c)). At 262 tracks it answers 64 more
`robust` queries, and on session 105's shared panels, built to hold
relatives, it names a related version on 181 of 419 queries against
the union's 124 (the ladder 105). In this form the threshold already rises more slowly than
the quota (1.4 times for A, 1.6 times for T3 in raw hits), so no
other form was needed. Version 1 keeps the union, whose margin the
record no longer supports; raising it would lose answers.

Registered before any query was searched (0642) and run once on 777
recordings (150 present, 600 absent with the cluster removed, 27
relatives; 772 never queried before), quota 40 under A40 or T3-36 met every
bar against the union on the same renders (0643): 61 more right
damaged queries in 50 clusters (high-pass +26, clipping +14, noise +8,
blends +7 and +6), none lost, no new unresolved confident detection
outside the relatives arm, and 10 more queries naming a relative, all
recorded relatives of the left-out recording. With its own rule quota
40 passes version 1 on the same renders (676 against 659 of 1,050),
where under the union it trailed by 44. Version 1's strangers whose
titles name no relation again reached 41 against its T3-44; an
unrecorded pair of two mixes of one track (Ilk - The Heather) reached
113, confident under the union already. The outcome (0644): quota 40 takes A40
or T3-36; version 1 keeps the union as the comparator, with a margin
the record no longer supports; the new detections are recorded
relatives, which session 119's criterion has to rule on.


## 33. Refined places with pooled steps, and one store for both readings (session 123)

Experiments 0650-0655, brief 123. Session 115's refined places (the
parabola through the logarithms of the 3 x 3 sums, offsets within 31/64
of a step and a bin) and session 121's pooled steps (each step's energy
the largest of three analyses 21 samples apart, `pooled-3`) act on
different errors: refinement on places between bins and steps, which a
half-bin speed moves; pooling on the grid's phase, which reorders the
near-equal maxima of the top octave.

The refinement on pooled energies needs no knowledge of which analysis
won. The level, the 3 x 3 move and both parabolas read the pooled array,
and the plain parabola places a synthetic burst within 0.013-0.014 step
RMS, as on one analysis; the winning analysis alone could only say a
third of a step either way (0650).

In true hits per second the two compose almost exactly multiplicatively
(0651; 48 recordings): +43.6% at the half-bin speeds against a product of
+45.2%, +59.5% under the high-pass against +61.2%, +19.2% clean
whole-bin; the pair's gain is 0.88-1.09 of the product's gain in every group. The registered bar
that the pair keep 98% of the better single in every other group failed
on the 2 kHz low-pass alone, where pooled-3 loses 2.3% by itself and the
pair is the product to within 0.02 points.

The store's format: a refined point is the whole point moved by less
than half a step and a bin, at the same level and in the same order, and
the engine reads every stored place as its rounded step and bin. A
profile with whole places therefore makes the same postings and
fingerprints from its refined twin's store (`--invariant-refined-records`,
0650, 0653). One store of refined pooled places serves pooled-3 and the
pair, and the choice between them need not be made before the store is
built.

At 262 tracks (0652, a protocol cut to the time) the pair answers 24
more `robust` queries than pooled-3 under the union (1,904 of 2,600;
+34, -10), most at speed 0.95, whose shift falls a third of a bin off
the grid, and one more mix play, with no confident wrong answer and no
unresolved file pair added or dropped. The half-bin sweeps leave no
room at this size: every arm answers all of their indexed queries.

The analysis' cost is pooled-3's, about 2.5-3.0 times the base's. With
identical event points one FFT per step saves 4-10%; a 512-sample
frame for the bins from 880 Hz would make pooled-3 about as cheap as the
base but changes 0.5% of points, so it is a front end of its own (0654).

Compared at an equal count of related versions named on the shared
panels' development halves (0656, seen data), pooled-3's overall gain
at the base's operating point is a lower threshold: to name no more
than the base's 87 under rule 100 it needs rule 117, and then answers 12
fewer `robust` queries and 18 fewer present queries in session 121's NAS
panel. Under the high-pass it keeps more (+14 and +21 at that point),
and on the `robust` curve at every equal count. Above the base's count
pooled-3 is ahead, below it behind. A registration of either front end
therefore fixes its own, higher rule from seen data first (0655,
corrected).

## 34. The same pooling for the ladder, breaks placed at random (session 124)

Session 116's pooling (section 26) lifted the invariant engine from 0 to
146 of 150 midpoint needle skips where the ladder answered 55 (0613),
but the ladder had no pooling and the cut sat at 15 s. Session 124 gave
the ladder the same rule over its own first-pass lines (`--ladder-lines`
writes them from `search::trace_with`, with the detections unchanged:
600 of 600 seen queries equal an untraced run), with amounts in its own
hits on the scale of its 240 in 3 windows: lines of 20 hits, sides of
80, a total of 240. The total is the scale's floor because no pair of a
file new to its recording passed the other conditions on 485 seen
recordings (0660); on the same seen skips the ladder's pooling answers
145 of 150.

Registered and run once on 224 new recordings, with a needle skip and a
cue jump at places drawn per excerpt in 4-26 s at -3% and +3% (0661,
0662), the ladder's pooling met every bar: +57 of 400 breaks (307 to
364, 36 clusters), nothing lost, no new file on any arm. The invariant
engine gained +83 from the same pooling (162 to 245) and trailed the
ladder with pooling by 119 queries; even at the middle window, where
pooling works for both, the ladder answers 70 of 74 and the invariant
engine 64. Away from the middle the ladder alone answers every cut at
4-9 and 21-26 s; the invariant engine misses 28 of those 184 (0663).
The gain across breaks belongs to the pooling, which is a way to accept
evidence that both engines have, and the invariant engine's midpoint
lead in 0613 is not an advantage of its hashes. Pooling stays opt-in in
both engines; adopting it for the ladder is the user's decision.

## 35. The ladder's pooling on real material (session 125)

Session 124 showed that the gain across one break belongs to the
pooling, and that the ladder takes it (section 34). Session 125 asked
how often real mixing gives pooling something to do. Only seen material
may be searched: the three development mixes and the shared panels'
development halves. New mixes have no role yet.

`--ladder-lines` now also traces the ladder's scan of a whole mix and
its shared queries, so pooling is read over a whole play's evidence
instead of 30 s cut out of it. Every passing pair is listed and grouped
into occurrences (`breaks.pairs_of`, `matched_pooling.occurrences`);
on session 124's panel this names the same files as before.

On 2.8 hours of the development mixes at NAS scale (0671), 64
occurrences qualify under 0661's rule, all of them overlapping a play the
ladder already names: the two sides map to repeated bars of the record
playing. None lies outside a confident span of its file, so pooling adds
nothing, and with every played recording left out no file forms a pair
at all. On the shared panels (0673) the error bar failed: pooling named
other remixes of one record (Fire) 13 times, with 242-272 hits against
the total of 240, each a file the ladder alone names on another query of
the same scenario. Session 124 had found no stranger near the total;
related versions on shared material reach it.

Generated mixes measure the other factor (0672): one needle skip or cue
jump never cost the ladder a play of 2 minutes or more (0 of 386 breaks),
because one side alone still holds three windows of evidence; it costs
plays of 20-45 s often. Pooling can therefore only add short plays, and
the development mixes hold none under 105 s. The expected gain is the
unknown rate of breaks times at most 0.8% per break in mixes of long
plays (0674). The product code is not worth writing on this evidence;
a later test would first derive the total again above those related
pairs;
the harness keeps the trace and the scorer, and 0674 holds a protocol
for the user's released sets.

## 36. Refined pooled places against the research base at the collection's size (session 126)

Section 33's pair, refined places on pooled-3, was measured at the
collection's size on its own store (`peaks-nas-pooled-3-refined`, 40,666
records, ten of them extracted again byte for byte) against the research
base R, quota 40 under A40 or T3-36 on version 0's points. Each front end
first took a rule of its own on seen data: both of R's thresholds raised
together in whole hits until the front end named no more related
versions on the shared panels' development halves than R's 181 of 419,
with each of the nine families left out in turn (0680). The pair names
175 at R's own rule, so it keeps it; pooled-3 alone names 179 but needs
one hit more when Phantom Force or Star Trails is left out. The
comparison depends on the threshold: at 100 hits in 3 windows alone R,
the pair and pooled-3 name 87, 102 and 103 related versions (0656), at
80 hits 163, 159 and 160, under the union 181, 175 and 179.

Registered on 200 present, 300 absent and 23 relatives clusters never
used (0681, 5,753 queries per system, every query searched by all three
systems on the same renders and indexes), the pair met every bar (0682):
1,854 present answers against R's 1,704 (+160 -10; 110 clusters up, 6
down), +75 of 200 under the high-pass, +74 under the other damage
(broadcast, clipping, blends, noise, bass kill) and +1 under key lock
at -5%, clean excerpts level, no new recording-file pair on the absent
arm, and on the relatives arm one unresolved pair added
(two files of catalogue RBDB 001) and one dropped. Pooled-3 alone also
met every bar with +72; the pair answers 78 more under the two frozen
rules on the same store. Wall time and peak memory were similar to R's
on a shared machine; the price is the analysis of audio, about three
times version 0's in a synthetic probe (0654), and a store of its own
(0683). All queries were 30 s excerpts. The pair is the next research front end; whether the
research base moves to its points is the user's decision.

## 37. Does the lead survive a longer play? (session 127)

Every condition on which the invariant engine led the ladder had been
measured on 30 s excerpts (0613, 0618), while on fresh generated mixes it
found no play the ladder missed (0614). Session 127 played the same 120
new recordings at 30, 60 and 90 s under each condition, every shorter
play cut from the middle of one 90 s render, so that a longer play holds
the shorter one's audio and both engines search the same files (0690).
The research base R (quota 40 under A40 or T3-36) and the ladder's
default matcher were compared in pairs.

At 30 s the panel repeats the known picture: R answers 120 of 120 held
rides against 36, and leads on clipping, both blends and noise. At 60 s
the ladder answers every ride and both engines are level on clipping
and the blend at -6 dB; on the equal-level blend the ladder is ahead
(81 against 76). The lead survives on one of the four registered
conditions, noise at 0 dB (44 against 9 of 120), so by the registered
answer it is a product of 30 s excerpts everywhere else (0691). Neither
engine loses a recording from 30 to 60 s; the ladder gains most on the
rides (84 and 86), R on high-pass and broadcast, where it stays behind.
On generated mixes whose every play rides once (0692) both engines find
all 190 indexed plays and the ladder covers more seconds; on short
scenarios the ladder finds 13 plays R misses and R 1.

On this panel R answers more 30 s plays than the ladder under a ride,
clipping and blends, and at a minute the ladder answers as many or more
on each of them; only heavy noise keeps R ahead at 60 and 90 s (+29 and
+40 points). The plays are centred on one place in each recording, so
the panel compares lengths; it does not measure how soon either engine
answers from the start of a play, nor which part of either engine
causes the difference. Read from the start of the 60 s plays (0694), R
passes its rule in fewer windows under clipping and the equal-level
blend, and the ladder reaches as many answers within six windows; under
noise R's lead begins between +6 and +3 dB of signal over noise and
holds to 0 dB, where the ladder answers almost nothing.

## 38. Where short plays, broadcast sound and blends are first lost (session 128)

Session 128 followed each disagreement between R (quota 40 under A40 or
T3-36, no pooling) and the ladder on session 119's seen panel to the
first place where the losing engine's evidence stops, on the recipe's
mapping of each source (0700, 0701). On broadcast, clipping and both
blends, both engines lose the same way: the true mapping's hits are
linked across 3 windows and fall short of the rule's total (R: 51 of
82 losses, median about 60 raw hits against 80; the ladder: all 103,
median 102-184 against 240; 101 of them with lines in 3 windows). No
loss in either direction is a failure to link lines. The rest of R's
losses hold little evidence on the mapping (24 missing, 7 with 2
windows), most of them blend sources, probably masked by the other.

Broadcast's cost is one stage: the fast compressor (20:1, 0.5 ms
attack). Alone it takes R from 150 to 119 answers and the ladder to
138; the chain without it costs R 4 and the ladder 1 (0702). The
candidates are lost at the anchor before any hash (19.1 anchors per
second against 7.0 clean), and an index of every candidate adds 13% of
true hits, so a re-ranking cannot recover it, and lowering the rule is
not safe: R's linked broadcast losses hold at most 71 raw hits (35.5
scaled), below the strongest detection of no known relation seen (38
scaled, 0485). The loss most likely belongs to the front end's event
points.

Short plays are lost to windows (0701, 0703, 0704). The five plays of
26-30 s that the ladder alone found in 0614 hold 126-219 raw hits in the
two windows, and R links no line in a third, where their edges are
faded (the fades' part is inferred). With hard cuts the grid's phase alone costs R 85 of 480 queries
at 20 s and the ladder 46, and neither engine anything from 30 s on. A
second grid of windows moved 5 s (`--second-grid`, configuration only)
removes nearly all of R's phase loss at 20 s and, on fresh generated
mixes of seed 2283, turns R's deficit of 8 short plays against the
ladder into a lead of 2, with no wrong entry: the one candidate this
session names, for a later registration with both engines given it.

On UnmixDB's open half (seen; 0705) R finds 2,795 of 3,542 audible
whole plays against the ladder's 2,368, gains 482 and loses 55, with no
wrong entry from either; its lead is in distortion and bass, and the two
are close under UnmixDB's 3:1 compressor.

## 39. A second grid of windows for both engines (session 129)

Session 128 found that short plays are lost to the 10 s windows and
named a second grid as R's candidate, measured against a ladder without
one (0704). Session 129 gave both engines the same second grid: each
query searched again with its windows 5 s earlier, each engine under its
own unchanged rule, a play found when either grid finds it. The ladder
needs no change of the core: its windows are anchored at the query's
start, so the harness searches the query a second time after 5 s of
silence and moves the spans back (`--ladder-second-grid`, and
`--scan-lead` for whole mixes). A lead of a whole window puts the
windows back in place; it changed one confident answer of 144 (a
detection at exactly 240 hits), plausibly because the resampled lead
moves the frame phase on the rungs off 1 (0710).

On new recordings at NAS scale, with plays of 15, 20 and 25 s between
two passages of a recording the index leaves out, cut or faded in over
3 s, both engines' second grids passed the registration (0711, 0712):
the ladder gains 141 of 900 brief plays and R 136, neither loses one,
no confident group (d) detection appears on the absent arm, and each
adds one unresolved pair with measured shared material on seen
recordings (the surroundings' own mix named during the lead; another
upload of the played track; that each is a copy is an inference). On
two grids the absent
arm's strongest detections rise by 7-23% and stay under each rule's
window count. Given the same grid, the ladder finds 63 brief plays R
misses and R 2 the ladder misses: R+2 leads the ladder without a grid
by 80 brief plays, the direction of 0704, but with the same grid on
both the ladder leads by 61. R's deficit is in faded edges and 15 s plays, probably
because its edge window counts only with a linked line, which a fade
starves (0703's inference, not traced here). So
short plays remain a weakness of the invariant engine once both
engines have the second grid.

On the three development mixes (seen; 0713) every system already
identifies all 40 referenced lines, so the second grid adds no line and
no wrong entry for either engine; it lengthens R's credited spans by
6-15 s per mix, and it costs a second search. For the product's open
question of short plays (decisions queue item 1) the second grid is a
third answer beside B(15) and A(20): it keeps the 240 hits in 3
windows, accepts the 20 s cut plays B(15) accepts and seven more
faded ones (149 against 142), and 15 s plays far more often (178 of
300 against 7; B(15) here is 240 hits over a 15 s query span), and needs a second
search, the union of both grids' detections and plays merged across
grids. The fair shared-material test, where B(15) failed on passages
placed on a window border, has not been run on it.

## 40. Seconds of a real mix each engine needs (session 130)

Every condition on which the invariant engine led was measured on
synthetic damage, and session 127 found the lead there at 30 s and gone
at 60 s except under heavy noise. Session 130 asked the same of real
mixing: the three development mixes (seen) were cut into pieces of 10
to 90 s at 331 common starts, and each piece was searched as a query of
its own at NAS scale by R (quota 40 under A40 or T3-36), the ladder and
version 1, on identical samples (`invariant-nas pieces`, 0720).

On one-track pieces of 30 s R answers 185 of 196 and the ladder 163,
+11.2 points [+5.0, +18.1] over 37 tracks; at 45 s the difference is
inconclusive, at 60 s R answers 161 and the ladder 160 of 161 and at 90
s both 130 of 130 (0721). Neither engine confidently names a group (d)
file or a non-adjacent track of the mix on 24.8 h of pieces; R names 3
documented relatives and 9 adjacent tracks, the ladder none (0722). On
the 25 pieces only R answers, the lead belongs to the rule: the ladder
already counts the right file in 3 windows at 91-239 hits against its
240, and at 15 and 20 s the ladder ranks the right file highest more
often than R. At the tested 10, 15 and 20 s neither engine is
confident; both rules count 3 windows of 10 s. R's search costs a third
of the ladder's per hour of audio (234 against 732 summed elapsed
seconds per piece, version 1 155) at about twice the memory (0723).
93% of UnmixDB's audible plays last 22-28 s, so it cannot test the
length statement (0723). On excerpts of these three seen mixes of one
style, the invariant engine is the better choice for pieces of about
30 s at the confident level and the cheaper search where both answer;
it is not shown to be better for a few seconds, for short whole plays or
for whole mixes (0724).

Added 2026-12-17 after session 132 (sections 42 and 43): the 30 s
lead above is at each engine's own rule. With the ladder at R's count
of related versions on the shared panels (131 hits in 3 windows) the
pieces give -1.5 points [-6.0, +2.5], inconclusive; with R raised to
the ladder's count R keeps +8.7, and +3.1 against the ladder at 220
(0741).

## 41. The pair, frozen, on every test of the night (session 131)

Session 126's pair (refined places on pooled-3 under R's rule) was run
once, frozen, on the material that sessions 127, 128 and 130 had
searched with R and the ladder: session 127's longer plays, session
130's pieces of the three development mixes, the development mixes
whole at the collection's size, four generated mix seeds and UnmixDB's
open half (0730, registered before any run). The comparisons are
paired, on the same renders or pieces, with R's and the ladder's counts
recomputed and found equal to the other sessions' scores.

At 60 s the pair leads the ladder on one of six conditions, heavy noise,
as R does (0731): the front end does not change the 60 s picture. It
meets the registered criterion for closing R's high-pass deficit (118
against the ladder's 120, R 101) and
leaves the broadcast deficit (108 against 119). On real pieces of 30 s
it is about 10 points more sensitive than the ladder, as R is, and level
with R (0732); on whole mixes all three find every real track, and on
generated mixes the pair finds a few more short plays than R and fewer
than the ladder (0733); on UnmixDB it adds 40 plays to R's lead (0734).
The pair's confident detections of other files are one unresolved pair
(a VIP of the played title at 90 s, as R) and two documented relations
of a track playing in the real mixes; it also names adjacent tracks of
a mix on 6 pieces (R 9).

The front end therefore improves R at what R is good for, short damaged
audio and heavy noise, most under the high-pass, and changes nothing
past a minute of play or over whole mixes, where the ladder answers as
often or more. Its price is the analysis: about twice R's CPU in the
generated-mix and UnmixDB runs (job counts differ). 0735 holds the one table and the
judgment.

## 42. Both engines at an equal cost in related versions named (session 132)

The two engines had always been compared at their own confident rules,
which do not cost the same: on the shared panels' development halves,
with the played file left out, R names a related version on 181 of 419
queries and the ladder at 240 hits on 105. Session 132 matched the cost
from saved reports (0740): the ladder at 131 hits in 3 windows names
181, and R with both thresholds raised by 21 hits (A101 or T3-93) names
105; P2 needs 25.

At the ladder's 131 (point i, R at its own rule), R's lead on 30 s excerpts goes: session 127's
panel from +10.9 points to -2.2 [-5.8, +1.5] (the registered primary,
inconclusive), session 130's real-mix pieces from +11.2 to -1.5; at 60
and 90 s, on session 119's panel and on `robust` the ladder leads. With
R raised to the ladder's 105, R keeps +5.1 and +8.7 at 30 s, but the
ladder's 240 lies on a flat stretch of its own curve (220 names the same
105 and narrows those leads to +2.9 and +3.1). On 30 s material the
curves are level at the common sampled cost of 115, the ladder ahead at
181 and R below 105. What survives at both matched points is the pitch
ride and heavy noise; at point (i) broadcast, the high-pass, clipping
and the equal-level blend go to the ladder, at point (ii) broadcast and
the high-pass (0741).

The second cost points the other way. On 8,540 absent queries at NAS
scale the ladder at 131 names 6 unresolved group (d) recording-file
pairs against R's 3. Read post hoc by file names, one of them is an
unrelated recording at 138-155 hits, so the lowered rule falls below
it (0.85 times), while R's rule stands just above its own strongest
unrelated recording (1.07 times, the T3 clause) (0742). So the
invariant engine's aggregate 30 s lead outside rides and noise was
mostly a lower threshold, and on one pair each its lower threshold
looks safer on strangers than the ladder's would be; that is not yet a
general result. Notes dated 2026-12-17 were added to 0613, 0618 and
0721. Not yet in this section's evidence: whole plays, UnmixDB at equal
cost, and a ladder rule with a per-window floor (0743).

*Notes for experiments on unmerged branches (session 132, 2026-12-17;
the merging session may append them there; session 133 appended both on 2026-12-17).* 0682: P2 near the ladder's
cost (k +25, 102 related versions against the ladder's 105) answers 1,875 `robust` queries at
262 tracks against the ladder's 1,937 (-2.4 points [-4.5, -0.3]); its
comparison with R at R's rule stands. 0705:
R's UnmixDB lead (2,795 against 2,368 audible plays; median 25.0 s
without fades) was not measured at equal cost; whether its lead in
distortion and bass survives one is untested.

## 43. Where the invariant engine stands (session 133)

Written on 2026-12-17 from the experiments merged that morning
(sessions 125-132 and 134), for a reader who knows none of them. Every number
names its experiment, which holds the conditions and the limits.

**What it is.** A second matching engine (ADR 0026), built from two
papers (Six & Leman 2014, Six 2021): triplets of event points from a
constant-Q analysis, hashed from quantities that an ideal turntable
change of speed leaves unchanged, with alignment lines chained across
10 s windows. It
runs in the evaluation harness, opt-in, beside the product's engine,
the ladder, which searches 82 speed rungs with pair hashes (section 28).
Since 2026-12-17 its research base is R: quota 40 (40 reference
triplets per second) under the rule A40 or T3-36, that is 80 hits in at
least 3 windows, or at least 3 windows of at least 10 hits each summing
to 72 (0641;
decisions queue, "Decided"). Unless a sentence says otherwise, the
comparisons are R against the ladder's default matcher on the same
renders, each under its own confident rule, and a "30 s excerpt" is
30 s cut from one recording, not a play in a mix.

**Length of play.** Every condition on which the engine led was first
measured on 30 s excerpts. Session 127 played 120 new recordings at 30,
60 and 90 s, each shorter play cut from the middle of one render (0690).
At 30 s R leads under a 2% pitch ride (120 against 36 of 120), 12 dB
clipping (83 against 78), the equal-level blend (47 against 35), the
blend at -6 dB (108 against 97) and pink noise at 0 dB (18 against 0),
as 0613 found on other recordings. At 60 s the ladder answers every
ride, clipping and the -6 dB blend are level, and the equal-level
blend gives the ladder 81 against 76 (an interval spanning zero); only
noise meets the registered lead, 44 against 9 (+29.2 points [+20.8,
+37.5]; 0691). At 90 s R's noise lead
grows (75 against 27, +40.0) and the ladder leads the equal-level
blend (102 against 93, -7.5 [-14.2, -0.8]; 0693). The ladder leads
under the 1 kHz high-pass and broadcast at every length (at 60 s 120
against 101 and 119 against 104). On generated mixes whose every play
rides once, both engines find all 190 indexed plays (0692). The ride,
clipping and blend leads are leads on 30 s excerpts.

**Noise.** The one lead that lasts. On 60 s plays of the same 120
recordings it begins between +6 and +3 dB of signal over noise: at +6
dB 114 against 108, at +3 dB 101 against 62, at 0 dB 52 against 8, at
-3 dB 12 against 0 (0694, descriptive, recordings seen since 0691). How
often real mixes hold plays this noisy is not measured (decisions queue
item 19).

**30 s, the rule and its cost.** The three development mixes (seen),
cut into pieces of 10-90 s and searched one at a time at NAS scale: on
one-track pieces of 30 s R answers 185 of 196 and the ladder 163
(+11.2 points [+5.0, +18.1], registered as "R the more sensitive"); at
45 s +2.3 [-1.5, +7.1], inconclusive; at 60 s 161 against 160 of 161;
at 90 s 130 each; neither engine answers the tested pieces of 10, 15
and 20 s, because both rules count 3 windows of 10 s and a piece that
short rarely fills a third (0721). On every one of the 25 pieces
only R answers, the ladder already holds the right file in 3 windows
with 91-239 hits against its 240 (0722). The two rules do not cost the
same: on the shared panels R names a related version on 181 of 419
queries, the ladder on 105 (0641, 0542). Compared at an equal count
(0740, 0741), with the ladder lowered to 131 hits in 3 windows R's 30
s lead becomes -2.2 points [-5.8, +1.5] on session 127's panel and
-1.5 [-6.0, +2.5] on the pieces; with R raised by 21 hits it keeps
+5.1 and +8.7, which narrow to +2.9 and +3.1 against the ladder at 220
hits, a rule that names the same 105. What survives both matched points
is condition-specific: the pitch ride (+55 to +72 points at 30 s) and
heavy noise (0741). The lowered ladder pays elsewhere: on 8,540 absent
queries it names 6 unresolved recording-file pairs against R's 3. On a
post hoc reading of file names, the strongest apparently unrelated
ladder candidate holds 155 hits, above 131 and below 240, while R's T3
threshold of 72 stands about 7% above its own such candidate, 67
counted hits (0742). So at R's cost the aggregate 30 s lead is gone
(the registered comparison is inconclusive), at the ladder's cost it
shrinks to a few points, and outside rides and noise it is mostly the
rule's lower threshold; on one candidate each, R's lower threshold
looks safer on strangers than the ladder's would. Neither is a general
result: on 3,000 more recordings a file unrelated by name reaches 216
ladder hits and level 79 for R, above its rule of 72 (0771, 0772;
section 45).

**Short plays and windows.** In generated mixes of the 262-track
library the ladder finds short plays the invariant engine misses: 5
and 0 against C, R with pooling (0614), 13 and 1 against R (0692). They are lost to windows, not hits: the five of 0614 hold
126-219 raw hits in two windows and no line in a third, at faded edges
(0701), and with hard cuts the grid's phase alone costs R 85 of 480
queries at 20 s against the ladder's 46 (0703). A second grid of
windows moved 5 s turned R's deficit of 8 short plays into a lead of 2
against a ladder without one (0704). On a new panel with both engines
given the grid, it gains 141 of 900 brief plays for the ladder and 136
for R with nothing lost, no confident unresolved file on the absent
arm and one unresolved pair with measured shared material per engine
on the seen relatives arm; with two grids each, the ladder finds 63
brief plays R misses and R 2, most of them with faded edges (0712).
0704's mixes were not searched with both engines on two grids, but on
this panel R's advantage came with the grid, and short plays with faded
edges remain R's weakness. The grid costs little in related versions:
the ladder's names one on 109 of the 419 shared queries against 105,
R's on 197 against 181. Matched under that cost, the ladder lowered to
187 hits finds 637 of the 900 brief plays and the ladder with the grid
777 (+15.6 points [+13.3, +17.8], registered), because 263 of the 264
plays the first grid misses lack a third window, not hits (0761); the
grid keeps the ladder's stranger margin on 0712's absent arm, while R's
grid does not separate from R lowered on strangers (0762). UnmixDB's open half (seen) points the other
way: on its plays, 93% of which last 22-28 s without their labelled
fades, R finds 2,795 of 3,542 and the ladder 2,368, gaining 482 and
losing 55, mostly under distortion and bass, even 852 against 806 with
no effect, and neither makes a wrong entry (0705, 0723). That lead was
not measured at an equal cost (0743), and nothing measured explains why
UnmixDB's short plays favour R and the 262-track mixes the ladder.

**Breaks.** Pooling two segments across one needle skip or cue jump
first lifted the invariant engine (0582, 0613), but the gain belongs to
the pooling: the ladder with the same pooling answers 364 of 400 cuts
placed at random, the invariant engine with it 245 (0662, 0663). On the
real mixes we may search, the ladder's pooling has nothing to add, and
on the shared panels it names other remixes of one record (0671, 0673).

**Broadcast.** The fast compressor of the broadcast chain (20:1, 0.5
ms attack) costs most of the answers: alone it takes R from 150 to 119
and the ladder to 138 (the whole chain: 93 and 129). On 24 other
recordings the largest measured loss of candidates is at their anchors,
before any hash, and a rule low enough to recover half of R's 31 linked
whole-chain misses would sit below the strongest unrelated detection
seen (0702). It is most likely a weakness of the event points.

**Cost.** On the NAS-scale pieces R's analysis and search cost 234 s
per hour of audio against the ladder's 732 (a third; summed elapsed
seconds per piece on a shared machine, indicative), at 11.3 against 5.3
GB of peak memory, with its index built from its store in about 2.5
minutes where the ladder loads a saved one in seconds (0723). Session
118 measured search CPU on the whole development scans: 215 s for quota
40, then under the union, against 701 (0600). On the three whole scans
of tonight, which include each engine's index preparation, R used 2,273
CPU seconds and the ladder 1,604 (0735). Run first to choose the
ladder's rungs, quota 40 saved too little: the registered charge was
75.8% of the ladder's at NAS scale, version 1's 61% (0603, 0605).

**The new front end.** Refined places on pooled-3 analyses (the pair,
sections 31, 33 and 36) keep R's rule, since they name no more related
versions on the seen shared panels (175 of 419 against 181; 0680). On
200 new recordings at NAS scale they answered 1,854 of 2,200 present
30 s excerpts against R's 1,704, +75 under the high-pass (82 to 157 of
200) and +74 under other damage, with no new recording-file pair on
the absent arm; on the relatives arm, inconclusive with 23 clusters,
one unresolved pair was added and one dropped (0682), and on seen
recordings the same rule added two (0680). Its analysis costs about
three times version 0's in a single-thread synthetic probe (0654,
0683). Frozen and run on the night's other tests (0730-0735), the pair
leads the ladder at 60 s on one of six registered conditions, heavy
noise (49 against 9),
meets the registered criterion for closing R's high-pass deficit (118
against 120; R 101) but not broadcast's (108 against 119), is level
with R on the real pieces (182 against 185 of 196) and finds 127 of
176 short generated plays against R's 122 and the ladder's 141. It
improves R at what R does well and does not change what the engine is
good for (0735).

**What it is not.** It is not a better engine for plays of a minute or
more, apart from heavy noise (0691, 0693, 0721, 0731); not for short
plays with faded edges, once both engines have the same windows (0712);
not the source of the gain across breaks (0663); not robust to fast
compression (0702, 0731); not a cheap first pass for the ladder (0605);
not a recogniser of a few seconds, since neither engine's rule answers
the tested standalone pieces of 10-20 s (0721, 0724). It names more related versions than the
ladder at their own rules (181 against 105 of 419 shared queries; 0641,
0542), a file labelled as the played title's VIP, unresolved, on three
90 s plays (0693), and on
real pieces a documented relative and adjacent tracks where the ladder
named none (0722). On the absent arms of sessions 109, 119, 124 and
127 each engine at its own rule names 3 unresolved recording-file
pairs, and by a post hoc reading of file names none of them is an
unrelated recording (0742).

**Sentences of the record that read too strongly now.** Section 24 and
the roadmap's session 114 line, which read the 30 s advantages under a
ride, noise and blends as the case for a second stage behind the
ladder: session 127 repeated them for R on 30 s excerpts of other
recordings, and at 60 s only noise met the registered lead (0691).
Section 29's 69 damaged answers (0613) and the projected 1,813 of
2,100 for C first and the ladder after (0615), and the status entries
of sessions 116 and 119 (2026-12-16): counts of 30 s excerpts. Section 40 and 0724, which call R the better choice for
pieces of about 30 s: with the ladder at R's cost in related versions
the difference is inconclusive, and with R at the ladder's cost it
shrinks to +8.7 points, +3.1 against the ladder at 220 (0741). 0704's
lead of R+2 over the ladder, which on a new panel reverses once both
have the grid (0712; section 39 says so).
Dated notes point here from each (0613, 0618 and 0721 carry session
132's).

**What remains open.** (1) How often real mixes hold plays under noise
within about 3 dB of the music, the only condition where R adds plays
of a minute; only the user's recordings can answer it (decisions queue
item 19). (2) Whether the ladder could take a second, lower level of
confidence near 30 s at a safe cost on strangers; it would serve 30 s
excerpts, not short plays (0763; decisions queue item 20); session 135
finds no safe level at 131, 155 or 200 hits (section 45). (3) The product's
answer to short plays: B(15), A(20) or the second grid, and the fair
shared-material test the second grid has not had: session 134 favours
the grid over B(15), A(20) and a lower threshold and proposes the last
registered step before a default could change (0763; decisions queue
item 1). (4) Whether UnmixDB's lead survives an equal cost, and why its
short plays favour R. (5) Event points that survive fast compression,
untried. (6) Pairs for the user's ear: Andy Skopes - Jah Jah Man
against its VIP (0693, 0731), the RBDB 001 pair (0682) and the pairs
0742 lists.

## 44. What the second grid costs, against a lower threshold (session 134)

Session 129 gave both engines a second grid of 10 s windows, moved 5 s
by a lead of silence, and measured it on new recordings at each
engine's own rule (section 39). Session 132 showed that a comparison at
own rules can mislead when the rules do not cost the same in related
versions named (section 42). Session 134 measured the grid's cost on the
shared panels' development halves (419 queries, played file left out,
both engines searched again at 262 tracks; first grids identical to the
saved runs) and compared it with a lower threshold matched under the
same cost (0760, registered before any answer count).

The cost is small. The ladder's second grid names a related version on
109 queries instead of 105, R's on 197 instead of 181. The plain ladder
lowered as far as the grid's cost allows is 187 hits in 3 windows (107
related versions; at 186 it names 111). On 0712's 900
brief plays of new recordings it finds 637, the grid at 240 finds 777:
+15.6 points [+13.3, +17.8], which favours the grid by the registered
reading. A lower threshold buys 1 of these plays and no more: the
ladder's count stays at 636-637 from 60 to 280 hits while its cost runs from 237 to 76
related versions, because 263 of the 264 plays it misses lack a third
window on the first grid; hits do not decide them. R behaves alike (580 brief plays
at its rule and at k -23). B(15) used beside 240 adds 53 plays, all of
20 and 25 s (0761).

On strangers the grid keeps the ladder's margin: no confident file on
0712's absent arm for any system, the strongest unresolved detection
there 114 hits in 3 windows (first grid; the second grid's 69), so the
margin is 126 hits at 240 and 73 at 187; at 187 the ladder names 3 more unresolved relatives on 0712's seen relatives
arm and 15 more on session 132's arms (0762). On seen pieces of the
development mixes the grid answers 120 of 209 pieces of 20 s, where
the first grid's 3 windows answer none (B(15) 115); the lower threshold answers 20 more of 196 pieces
of 30 s. For the invariant engine nothing in section 39 changes: its
second grid costs 16 related queries and keeps its 136 plays raised
under R's cost (k +5), though on strangers it does not separate from R
lowered (18 unresolved relatives pairs against 17). For the product, the evidence points to the second grid
for short plays (decisions queue item 1) and leaves item 20 at no
change; the protocol of the last registered step is in 0763.

## 45. The strongest stranger on 3,000 new absent recordings (session 135)

What was known of the strongest file unrelated to a query rested on
little: the ladder's 240 hits was set at about twice the strongest false
candidate at 262 tracks, and at NAS scale every absent arm together held
860 removed recordings, on which one apparently unrelated pair reached
155 hits for the ladder and 67 counted hits for R (0742, read post hoc).
Session 135 drew 3,000 recordings never exposed, left each out of the
index with its whole cluster, and searched one intact 30 s excerpt of
each at native speed, and 996 of them also as an equal-level blend, with
the ladder and R, each with and without its second grid, on identical
renders (0770). Group (d) was split before the run by a fixed name rule
into (d1), sharing an artist or a title with the played recording, and
(d2), neither.

The (d2) tail is flat from 100 hits up: on control 7 recordings at the
ladder's 100, 5 from 120 to 155, 4 at 200 and 1 at 240 (with the second
grid 8, 6, 5, 4 and 2); R has 4 at its level 48 and 3 at its rule of 72
(0771). No group (c) detection appeared, and the blend raised no (d2)
detection to the ladder's 100 or R's 48. The registered criterion for a
lower ladder level (no (d2) recording at H and the strongest at most
0.8 H, under both grids) fails at 131, 155 and 200, and R's rule does not
keep its margin.

Read by name (0772, an agent's reading), the strongest (d2) detections
of both engines are plausibly the same material under another name (a
misspelled VIP, an artist's preview compilation), so no apparently
unrelated file reaches 240. The strongest apparently unrelated one is
Cyba Space - I Bless The Day (Ray Keith Remix), named on an excerpt of
Undercover Business - Opera at 216 hits and 230 with the second grid,
an excerpt that names 13 files from 100 hits up (plausibly a common
break or sample). For R it is Sumone - Edge Of The Solar System on
Chatter B - In To Sound at level 79, above R's rule.

So 240 stands about 1.04-1.11 times above the strongest apparently
unrelated file of this panel, not twice; the tail on 3,000 recordings is
about 1.5 times higher than 0742's on 860. A second ladder level near
131-160 would name a (d2) file on about 1 in 500 to 600 intact excerpts,
by the reading an apparently unrelated one on 1 (2 with the second grid)
in 3,000 (queue item 20). The second grid lifts one recording into the
ladder's levels at 100, 120, 131 and 240, none at 155 or 200, and three
into R's 48, none into R's 72 (queue item 1). R's rule
stands at 0.91 times its strongest apparently unrelated file here. All
of it is 30 s excerpts of the collection's style under two conditions;
the damage that raised wrong files before, longer plays and listening
remain (0773).

## 46. Risk curves calibrated on development recordings and read on others (session 138)

Session 132 matched the engines at one point of related versions named,
on 419 shared queries, and read the answers on seen panels (section 42).
Session 138 drew the curves instead, from the saved reports of every
NAS-scale panel where both engines searched the same renders (0800:
sessions 109, 119, 124, 127, 129 and 135; 22,330 queries of 4,720
recordings). Every wrong name was put in a class by program (a verified
relation, a measured family, a name link, neither), and two risks were
counted per hour of query audio: related versions (the first three) and
other false names (the last). The recordings were split by a hash of
their family; each engine's rule for each of four budgets was chosen on
the development half and read on the other, with the calibration
repeated in every resample of families (0801).

At the most lenient budget both met, 4 related and 0.5 other wrong names
per hour, the ladder at 75 hits in 3 windows and R at level 17 (k -55)
read the test side within the registered tolerances: at 30 s the ladder
answers 82.95% of 2,200 excerpts and R 73.41% (-9.5 [-12.7, -5.8], the
ladder leads); at 60 s 95.85 against 95.64 (no difference). The user's
reading (other false names only) gives the same picture. At the strict
budgets R must rise far above its own rule and the ladder leads by 10-19
points at both lengths (0802).

By condition at that budget (0803), R's lead under pitch rides survives
(+35 to +39 points at 30 s), heavy noise stays inconclusive (R leads
under it at the stricter budgets B1-B3), clipping
turns to the ladder and the blends become inconclusive; the ladder's
leads under broadcast and the high-pass shrink but hold, and the break
conditions of session 119 (skips, cues, a loop) do not move with any
threshold much (four of session 119, two of session 124). They carry
most of the 30 s gap: without them the point difference is under two
points at the own rules and at the primary budget (post hoc, no
interval). Below its own rule R names relatives at a rate that
saturates near 36% of relatives queries (the ladder's reaches 72%),
while its other false names rise.

So on this material the comparison at equal risk does not favour R at
30 or 60 s over the pooled recipes, only under rides and, at strict
budgets, heavy noise; the earlier 30 s lead (0690, 0741) rested
on session 127's panel, whose recipes (rides, noise, clipping, blends)
favour R. The reading is retrospective; a
prospective one needs new recordings and real mixes. The strongest wrong
names of both engines are sampled into a blind pack of 58 questions for
the ear (0804), which decides whether the classes by name and measured
passage are what they suggest.
