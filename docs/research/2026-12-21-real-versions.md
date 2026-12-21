# Checking versions on development audio

## Reproduction of 1000

Use a fresh absolute scratch directory S. B holds release gunfinger
and gunfinger-eval at 7f69ed23 (0971). L and N point to the small
library and the second library. Copy only the two shared-material
seed-2026-development plans under S/panels with their original names
and the merged 286-cluster duplicate-clusters.json under S. From root,
under the session wrapper, with Rust 1.98.0, Python 3 and FFmpeg:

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
Dual overlays the two versions for 60 s at +3% and -3% from their
respective passage starts. Both sums use equal weights. Except on cue,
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
with five passing patches on one line outside all these spans including the lag range.
Require a map for each comparison.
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
