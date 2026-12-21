# Which version can the audio identify?

A transition can distinguish two known arrangements even when every sound
occurs in both. It cannot establish that the DJ used either file. Keep the
current tracklist. For decision 7, favour explaining shared passages in
the detailed report. Do not promote, suppress or select a confident file
from the order test below. Even a warning needs evidence of sharing.

## What the real example establishes

[0981](../experiments/0981-figure-4-one-mix.md) documents a search of one development
mix against 265 files. [0990](../experiments/0990-version-order.md) reads
only the exported detections for this comparison. The README identifies
the passage as the original Clockwork with an unplayed remix. That
interpretation comes from the example. We selected the only possible
detection by level and found enclosing detections by time alone.

| Export file | Second-pass hits in windows 122, 123, 124 | Total | Windows |
|---|---|---:|---:|
| 7 | 169, 208, 205 | 3,083 | 26 |
| 8 | 169, 208, 205 | 3,083 | 26 |
| 9 (possible) | 40, 51, 3 | 94 | 3 |

Each enclosing detection has 2,501 hits in 23 other windows. Count this
as one example of one relation, with two files supporting the same play.
The three windows cover parts of an 18 s match. They are neither three
independent trials nor 30 s of continuous evidence. The 94 hits already
fall below 240. There is no confident error to prevent here.

How many of those 2,501 hits come from material absent throughout file 9?
The export has no reference-to-reference alignment or identities of
individual matching landmarks for these windows. Zero of the 23 windows
can be certified distinctive from these counts. There is no paired search
without the original. Dropping rows would ignore changes to posting lists
and retrieval. Overlap alone would also implicate genuine blends. In
0981's window 189 both playing records have 27 second-pass hits apiece.

## Why look at order?

The [verification study](2026-10-16-version-verification.md) distinguishes
support, contradiction and unobservable audio. The following experiments
are historical results, with no new scoring of the underlying material.

- Containment removed five of six cases it met (0091), but needs another
  detection. A library neighbour warning (0123) marked true plays too
  and usually missed errors when only the wrong relative was indexed.
- Density separated clean renders much better than real plays (0116).
  Changing rip alone removed about two thirds of the gap (0118).
  Hash rarity changes with damage and recording too (0294). Neither
  tells us which section differs between two particular references.
- The first band verifier rejected 43 of 87 wrong rendered plays, all
  from one family, and five of 108 true development plays (0124–0125).
  Even a cut to aligned drums could look like contradictory bands (0126).
  Refining timing helped misplaced lines (0127), but flexible alignment
  could skip the very divergence being tested (0133). Version 2 rejected
  45 of 87 and nine of 108, the latter across only four tracks (0134).
  The five wrong examples on the second panel were one direction in one
  family (0129, 0132). Repeats left four without a line in 0135.
- In 0941 the indexed source could lose with 775 hits in two windows to
  a relative with 244 in three. With sources removed the default named
  relatives on six of 4,200 renders from five of 1,400 recordings.
  Selection by name and repeated durations limit interpretation. These
  are not verified version labels. The shifted rule added one such play.
  The later two-window replay (0960–0962) reused development material.
  D1 and ADR 0028 leave the default and validation decision separate.

## A controlled test of positive evidence

[Registration and commands](../experiments/0990-version-order.md) and
[program](../../scripts/analysis/version_order.py). We designed two
families, four indexed symbolic sources in total. Each family has one
additional edit and two artificial decks for adversarial controls.
These are constructed from the same material. There are no independent
music samples. Every letter is a perfectly recognised audio block.
All blocks have equal duration. The observer sees the union of audible
blocks at each instant, without deck labels. No noise, tempo estimation,
hash collisions, gain estimation or source separation is modelled.

The baseline accepts any consecutive pair on one alignment. The block
test requires a globally distinctive block within a matched run. Order
requires a run absent at **every** offset in the other reference. Try
every repeat location and keep one answer per candidate. For example,
in abacad against acabad, both ba and ac occur in both, but bac occurs
only in the first. Joining the two pairs from different offsets would
erase that distinction. A masked block breaks the run.

| Family and condition | Indexed true opportunities | Baseline true / wrong | Block true / wrong | Order true / wrong |
|---|---:|---:|---:|---:|
| Reorder, present | 24 | 24 / 24 | 0 / 0 | 10 / 0 |
| Reorder, absent | 0 | 0 / 24 | 0 / 24 | 0 / 24 |
| Reorder, masked | 24 | 6 / 6 | 0 / 0 | 0 / 0 |
| Reorder, both play | 32 | 32 / 0 | 0 / 0 | 16 / 0 |
| Reorder, unseen edit | 0 | 0 / 2 | 0 / 0 | 0 / 1 |
| Reorder, two unseen decks | 0 | 0 / 2 | 0 / 0 | 0 / 1 |
| Different ending, present | 24 | 24 / 18 | 12 / 0 | 12 / 0 |
| Different ending, absent | 0 | 0 / 18 | 0 / 18 | 0 / 18 |
| Different ending, masked | 24 | 6 / 2 | 4 / 0 | 4 / 0 |
| Different ending, both play | 32 | 32 / 0 | 16 / 0 | 16 / 0 |
| Different ending, unseen edit | 0 | 0 / 2 | 0 / 0 | 0 / 0 |
| Different ending, two unseen decks | 0 | 0 / 2 | 0 / 0 | 0 / 0 |

Each clean cue appears again with the source removed and with block two
erased. Each dual play combines two three-block cues, giving 32 source
opportunities in 16 placements. The counts measure placements only.

At equal zero wrong names on clean present cues, order adds ten true
names over block in the reorder family and none in the other. The clean
precision follows by construction. Any wrong run also occurs in the
played reference, and any unique block makes its run unique. Against
baseline, order avoids 24 and 18 wrong names at the cost of 14 and 12
true names respectively. Baseline has no adjustable threshold for a
matched comparison here. Masking leaves 24 and 20 true opportunities
unnamed by order. With both sources playing, order misses 16 in each
family at the same zero errors as baseline. Adding tokens cannot suppress
a match here and can even complete a run across decks.

**Sufficiency fails.** Removing the played source makes uniqueness
vacuous. All baseline errors remain. Even with both references indexed,
an unseen edit copying abac or two decks axax and ybyc can supply the
same distinctive run. Block avoids those two errors at the price of
never recognising the clean rearrangement. Stop at this counterexample.
These results cannot estimate a tradeoff on real mixes.

## What to report and what to test next

- **Warning.** If library audio independently shows that distinct
  recordings share the matched interval, describe that interval and
  the files it matches. Scope any distinction to the compared files.
  Preserve ADR 0019's treatment of contained possible plays. Keep every
  matching copy. Treat independent rips as positive controls, never as
  extra votes. A repeated break can link unrelated tracks locally.
  Never infer a duplicate or a common title from that link. ADR 0022
  credits remain separate from audio clusters.
- **Abstention.** Leave exact version unresolved for a shared cue, a
  missing comparator, a cut, an uncertain repeat path or an inaudible
  distinguishing band. A lone match supplies no evidence that a
  relative exists. Do not invent a warning or assume only one deck plays.
- **Rejection.** A positive incompatible transition could exclude a
  particular continuous alignment if the same deck is independently
  isolated and timing is known. Missing support under EQ or a blend
  cannot establish that. Nothing here warrants rejecting a play.

For D7 the next decision is whether to pursue a passage explanation at
all under ADR 0017. If further measurement is wanted, the smallest useful
falsification is one independently documented rearrangement pair with
a repeated section, one separate rip per side and a third borrowing edit.
Obtain isolated deck truth and the actual mix. Capture each side alone
through a shared cue and a distinguishing transition, the transition
with its distinguishing band cut, both sides together, and the third
edit alone. Include an unrelated track using the same break. Map shared
intervals across all offsets from reference audio alone before looking
at the mix. Freeze timing tolerance on separate calibration material.
Compare the same cues with both sides indexed and with the played side
and all its copies removed. Preserve every plausible continuous path.
Compare block and order at zero wrong names, count missed sources and
false warnings separately. One false attribution defeats sufficiency.
One family cannot justify adoption even on a pass. Require independent
families for generalisation, explicit access, registration and the full
sweep before any set search. D5's seven errors still stop scans.
