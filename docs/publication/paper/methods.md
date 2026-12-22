# From sound to replayable hits

Implementation notes for the [window study](draft.md). Source paths
refer to the checkout at `ddaed4f2`, the revision used to verify
the final fixed-hit replay. [Recipe and earlier revisions](../unmixdb-window-test.md).
The article compares decisions after fitting. These steps determine
which fits are available.

## Building the candidate list

- [Profile](../../../crates/gunfinger-core/src/profile.rs),
  [transform](../../../crates/gunfinger-core/src/spectrogram.rs) and
  [peaks](../../../crates/gunfinger-core/src/peaks.rs). Mono 8 kHz,
  1024-sample Hann window, hop 128. Frame times count from the start
  of the analysis window. Look for local power maxima with a radius
  of 12 frames and 12 bins, starting at bin 5 and stopping before
  500 on the nominal grid. Refine the time and frequency by parabolic
  interpolation in log power. Quantise time in steps of 1/64 frame.
- [Pairs](../../../crates/gunfinger-core/src/hash.rs). In time order
  take the first two eligible following peaks. Round time and frequency
  differences, requiring 1–63 frames and −63 to +63 bins. Pack 8 bits
  for the quantised anchor bin, 7 for the frequency difference and
  6 for time, 21 bits in all. Above bin 50 the anchor scale uses
  relative steps of 2%.
- [Trial speeds](../../../crates/gunfinger-core/src/speed.rs). For
  0.92 through 1.08 at steps of 0.004, divide the hop by the ratio,
  and for turntable playback divide the transform size too. Round to
  whole samples, then rescale peak coordinates for the actual hop
  and transform size. At 0.97 the nearest trials are 0.968 and 0.972.
- [Lines](../../../crates/gunfinger-core/src/search/lines.rs) and
  [chains](../../../crates/gunfinger-core/src/search/chains.rs).
  Set aside the fullest 1% of posting lists. At a trial speed a hit
  predicts a reference offset. Keep up to three lines per file per
  window at a trial, each with at least three hits within two frames.
  Join lines within 0.006 in speed if their predictions at the later
  centre differ by at most 4 frames plus 0.004 times the distance
  between centres in frames. Allow up to two intervening windows
  if both lines have at least ten hits. Keep the highest hit sum ending
  at each line. A candidate needs at least two lines.
- [Search](../../../crates/gunfinger-core/src/search.rs) and
  [refinement](../../../crates/gunfinger-core/src/search/refine.rs).
  Suppress weaker overlapping candidates of the same file. Refine
  chains with at least ten hits. Use the mode supported by most hits,
  the last strongest line in that mode on a tie, and lines of that
  mode within 0.006 of its speed. Use the hit-weighted least-squares
  slope through their centres or the hit-weighted mean speed below
  three lines or 1,000 frames (16 s) between outer centres. Analyse
  the chain span with up to 10 s of extra audio at either end. After
  refinement, suppress weaker overlapping detections of the same file
  only at similar speeds (ADR 0021).

## Which threshold applies?

The [writer](../../../crates/gunfinger-eval/src/ladder_evidence.rs)
reconstructs the fit through the strongest line. It cannot reconstruct
a reference time clamped at zero. No public fit was clamped. The two
private clamps in 1042 were below 40 hits. The writer needs 40 entries
within ±25 frames for a timed vector. The kit manifest’s floor of 3
is a separate minimum on detection hits in opportunity rows
([timed_rows](../../../scripts/analysis/evidence_bundle.py)).
[Counting](../../../scripts/analysis/window_rules.py) uses ±24, and
requires three entries in an inclusive width-two band. Residual sorting
is stable. Equal counts keep the first maximum. A period of 625 frames
is 10 s. The half shift is 312.5 frames.

[Public scoring](../../../scripts/analysis/unmixdb_window_score.py)
uses native spans for the original and second searches. The other rules
use the extreme anchors of the selected entries. A pooled span includes
winners from both grids. [Fixed-hit replay](../../../scripts/analysis/fixed_hit_replay.py)
also checks the restricted candidate’s own span before merged credit.
[Later checks](../../../scripts/analysis/hit_sufficiency.py) require the
34 comparisons in the local-archive run, which now requires Python 3.11.
