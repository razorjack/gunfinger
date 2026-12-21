# Checking versions on development audio

## Reproduction of 1000

Use a fresh absolute scratch directory S. B holds release gunfinger
and gunfinger-eval at 7f69ed23 (0971). L and N point to the small
library and the second library. Copy only the two shared-material
seed-2026-development plans under S/panels with their original names
and the merged 286-cluster duplicate-clusters.json under S. From root,
under the session wrapper, with Rust 1.98.0, Python 3.15.3 and FFmpeg 9.0.3.

```sh
D=scripts/analysis
rustc --edition 2024 -O "$D/version_support.rs" -o "$S/support"
python3 -B "$D/real_versions.py" prepare "$S" "$B" "$L" "$N"
for phase in pilot main; do
  python3 -B "$D/real_versions.py" "$phase" "$S" "$B" &&
  python3 -B "$D/version_tradeoff.py" "$S" "$phase" || exit 1
done
```

Take each played file and just the plan copies in its current cluster,
plus the common blend partner. Keep the source first when collapsing
byte-identical decoded 4 kHz mono streams within each cluster. Index
anonymous copies once in scratch. For each distinct exclusion move
the excluded scratch files aside and build in memory from the remaining
library. Save membership and check index size, query order and detections.
Use external-mixes with empty play lists, both ladders and saved index
off. This reports every confident detection as unmatched. Only the
offline scorer knows which decks play. Use the same render on every arm.

Render mono float WAV at 48 kHz. Cue is the whole frozen passage at
native speed. Extended adds 35 s. Speed plays that duration at +3%.
EQ adds a 4 s fade-in and shelves at 180 Hz (-12 dB) and 3 kHz (-6 dB).
Cross adds the panel partner from 60 s at -3%, fading in over 24 s
from 42 s before the end while deck one fades over the final 24 s.
Dual overlays the paired recordings for 60 s at +3% and -3% from
their respective passage starts. The counterpart plays on deck two,
so naming it is correct. Eight reporting directions use shared or
weak-control pairs. Both sums use equal weights. Except on cue,
move the start earlier if needed to fit at +3% with 1 s spare.
A panel passage can include differences. Added time can still be shared.

For each confident line sample 250 ms each second starting at the first
hit, within the fit. Compare the 4 kHz mono first differences with the
reference interpolated linearly at fitted speed. Take the largest absolute
cosine over lags up to 100 ms either way, zero at missing boundaries.
Use the fifth highest score on one line. The decision sees only that
line and those two signals. Keep a recording if any copy passes.
Also count files. Missing indexed recordings remain unresolved.

For equal cost keep the original confident names at or above the lowest
integer hit threshold from 240 allowing at most the waveform rule's number of related
names (strongest line). Show the boundary tie if necessary. This uses
outcomes for comparison only. In the separate oracle search each whole
reference against the full index. Union every returned alignment with
at least 60 hits to any copy of the other recording, in query file time.
For the played source compare with the direction's relative, for a
wrong relative compare with all linked decks even if removed. Count a name
with five passing patches on one line outside all these spans including
the lag range. Require a map for each comparison.
This can miss short or filtered offsets. A span can bridge silent gaps.

Use the plan order starting at zero across both development halves.
Directions 8–9 and 20–21 are weak controls (0110, 0129). Directions
10–11 and 14–15 share audio without an established version relationship.
The remaining direct pairs are the panels' version comparisons, distinct
by frozen judgments (0110, session 25). Original, remix, revision, edit,
bootleg and VIP describe the supplied credits, without independent release
verification. Use no transitive version links, tag comparison or title
inference. No direct same-title credit links the selected clusters.
Include all directions in retention. Count a weak control's other
direct version errors if any. Report the weak directions separately.
Decoded differences alone cannot establish independent transfers.
Break exact-copy ties by anonymous file number after preferring the source.

## Why measure waveform agreement?

Order can distinguish two arrangements and still attribute a splice to
the wrong one (0990). The possible remix in 0981 was already below
confidence. On the first panel, spectral similarity often distinguished
a shared passage from another transfer (0112), but the densities that
separated renders in 0116 and 0118 discarded many real plays. The
library warning in 0123 flagged 15/108 correct plays and usually needed
a third version after removal. Near pairs (0151) also helped the wrong
relative. Rarity (0294) depended on damage and on which family played.

The October verifier fitted EQ and looked for missing bands (0124–0127).
It rejected 43/87 wrong rendered names, all in one family, and 5/108
correct real plays. Cuts could look contradictory. Better timing could
skip the differences, and the revised rule lost 9/108 for 45/87
(0133–0134). Only one direction supplied the second panel's five errors
(0129, 0132, 0135). The later placement tests (0905, 0941, 0962)
also concentrated errors in few recordings. The six default absent
errors in 4,200 trials in 0941 used relations inferred from names.

We tried the waveform test suggested in the [October study](2026-10-16-version-verification.md) (§D).
First differences reduce the influence of a sustained bass note.
A shared drum loop can still give strong agreement. The lag search
allows small timing errors without moving a patch to another passage.
An independent transfer or a blend can reduce that agreement even when
the version is right. Low agreement leaves the name unresolved.

## Results on reporting families

[1001](../experiments/1001-version-results.md) fails both retention
requirements. Clean playback from the indexed file hides much of the cost.
With everything present the test kept all 21 correct cue names and all
24 correct extended names. In the copy arm it lost five of ten
and five of eleven, respectively. Across all arms it lost 64/189
first-deck names and 73/90 second-deck names. Both decks were named on
38 searches before and five after, including seven and zero in dual
play. The same crossfade partner accounts for many opportunities.
Restricting dual play to the 16 version directions with all files
indexed, the ladder named 21/32 plays and both decks in five searches.
Waveform agreement kept two plays and never named both decks.

The tables give **searches / indexed plays / correct names / correct
names lost / direct version errors prevented**. Each of the 211 direct
errors disappeared. B and G each have four source recordings, the other
six families two each. B contributes 165 of the 211. These are repeated
measurements on selected recordings. Leaving out one family tests
sensitivity to its inclusion, without estimating population uncertainty.

| Family | Present | Absent | Copy |
|---|---|---|---|
| B | 36/48/43/14/60 | 36/12/10/9/60 | 18/24/22/13/45 |
| C | 12/16/12/4/0 | 12/4/3/3/0 | 6/8/6/6/0 |
| D | 12/16/14/4/0 | 12/4/2/2/0 | 6/8/6/1/0 |
| E | 12/16/16/6/7 | 12/4/4/2/10 | 6/8/7/1/3 |
| F | 12/16/14/3/0 | 12/4/3/2/0 | none |
| G | 36/48/42/18/2 | 36/12/9/9/12 | 18/24/20/20/8 |
| H | 12/16/13/1/0 | 12/4/2/1/0 | 6/8/7/4/0 |
| I | 12/16/14/6/1 | 12/4/3/2/3 | 6/8/7/6/0 |

| Render | Present | Absent | Copy |
|---|---|---|---|
| cue | 24/24/21/0/14 | 24/0/0/0/15 | 11/11/10/5/10 |
| extended | 24/24/24/0/14 | 24/0/0/0/18 | 11/11/11/5/12 |
| speed | 24/24/24/1/14 | 24/0/0/0/18 | 11/11/11/7/12 |
| eq | 24/24/24/6/15 | 24/0/0/0/18 | 11/11/11/7/11 |
| cross | 24/48/45/23/13 | 24/24/21/16/16 | 11/22/21/17/11 |
| dual | 24/48/30/26/0 | 24/24/15/14/0 | 11/22/11/10/0 |

The 60 weak-control searches lost 28/44 correct names out of 56 indexed
plays. Neither control edge produced a wrong name. Eight direct errors
came from a different version linked to one of these sources.
At file level the rule withheld 180/352 correct query–file matches and
255/255 direct wrong matches. Counts of correct names use any passing
copy. Abstention on a recording is different from returning a blank
tracklist. Of 328 indexed plays, 49 already lacked a correct name, 137
more lost it. Of 354 searches, 59 already had no confident answer and
149 more became blank. If we keep the ladder and warn instead, all 277
withheld wrong names get warnings along with 137 false warnings. Neither
policy supplies an alternative name.

### What equal cost measures

At zero direct errors the least restrictive stronger hit floors retain
139 correct names on present (602), 13 on absent (602) and 53 on copy
(596). Waveform agreement retains 112, 6 and 24. A single floor of 602
also retains 205 in total against 142 for waveform agreement. This is an outcome-based comparison, never a
threshold recommendation.

**Sensitivity after scoring.** The 85 baseline errors outside the direct pairs include
25 on D's shared pair and 60 between versions linked through B's common
source. The latter are outside the registered edges. For each, look for
a direct `different` line between the two files in the frozen verdicts.
One such pair accounts for 20 errors. Of these, 19 survive (ten present,
nine absent), all remaining errors. None of the other 40 indirect names
or the 25 shared names survives. Counting the additional judged pair,
212/231 wrong names are withheld. These labels establish distinct
recordings, without establishing an official version history.

Including the additional judged pair, a hit threshold cannot match
the waveform rule’s 19 errors exactly.
The boundary hits tie. Floors of 3,837 and 3,838 leave 20 and 18 errors
respectively and both retain just 62 correct names. The same bracket
holds counting all wrong names. In one absent crossfade the waveform
rule removes the correct partner and leaves only a wrong answer.
Filtering can worsen a tracklist without adding a detection.

### Evidence outside the reference alignments

Among 24 reporting directions the reference search found at least one
span for all 16 direct version directions, two of four shared directions
and none of four weak controls. Fifteen had multiple returned spans,
including copies. This is a union over retrieved offsets, without proof
that all possible repetitions were found. Across arms, 149/189 correct
first-deck names had a map. Just 38 had five passing patches outside it.
All 211 direct errors had maps. None passed even before testing location.
That zero cannot establish a benefit from using a map.

For a closer look at the 18 mapped directions, take only the exact
source file on the present arm. Count a direction with five passing
patches outside on one line. For the exploratory inside column require
a passing line and every passing patch on every passing line to fit
inside some returned span, including the lag range.

| Render | Source passes | Only inside | Five outside |
|---|---:|---:|---:|
| Cue | 17 | 6 | 4 |
| Extended | 18 | 0 | 13 |
| Speed | 17 | 1 | 13 |
| EQ | 14 | 3 | 5 |
| Cross | 13 | 9 | 0 |
| Dual | 1 | 0 | 0 |

These are operational controls for support confined to shared spans
and support in potentially distinguishing context. The panel does not
certify an identical waveform throughout a cue or uniquely attributable
material beyond it. Under EQ and the crossfade the count outside fell
even though the source played. Mono renders use constant deck
speeds without beat alignment or vinyl drift. The 32-file index was
chosen for the challenge and changes posting frequencies. We have
neither independent deck captures nor a verified third borrowing edit.
The evidence does not justify suppressing names or warning that a play
is wrong. D7 can still consider a factual description of shared audio.
