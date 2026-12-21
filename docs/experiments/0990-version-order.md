# 0990. Can order distinguish versions with no unique block?

Registration, session 167. Run once from root with
`python3 -B scripts/analysis/version_order.py`. Check with
`python3 -B -m unittest discover -s scripts/analysis -p test_version_order.py`.
Describe 0981's sole possible detection and enclosing detections by second
pass window overlap and hits only. One reused development mix, no scoring.

Two designed families of two symbolic recordings each, abacad/acabad
(reorder) and efgehi/efgejk (different ending). Each symbol represents
one perfectly recognised audio block. For each direction take every
2–4 block cue in both indexes (pair present or played source removed).
Also erase block two with both indexed. Overlay every pair of three-block
cues from opposite sources with both indexed. Finally with both indexed
try one unseen edit copying A's first four blocks and two unseen decks
alternating those blocks against filler per family. No tuning or sampling.

Baseline names each indexed recording with two consecutive matching
blocks on one offset. Block rule additionally requires a block absent
from every other indexed recording within such a run. Order requires a
whole matching run of length >=2 absent as a substring from every other
indexed recording. Empty comparison set passes both tests. Count each
candidate once per case. Print cases, indexed true opportunities and
true/false names per rule in that order. Count repeated starts as
placements only. Primary fixture check requires order to improve true names over
block at equal zero false names on clean present reorder cues and lose
none on clean ending cues. Any false name in any arm disqualifies order
as sufficient identification. Stop there. Report unnamed indexed opportunities under masking and dual play.
Neither the fixture nor the export estimates field performance.

Result at 2de241de. In arm order present, absent, mask, both, edit, splice,
true/false names (24, 24, 24, 16, 1, 1 placements per family).
Reorder baseline 24/24 0/24 6/6 32/0 0/2 0/2, block 0/24 absent and 0/0 otherwise,
order 10/0 0/24 0/0 16/0 0/1 0/1.
Ending baseline 24/18 0/18 6/2 32/0 0/2 0/2,
block and order 12/0 0/18 4/0 16/0 0/0 0/0.
Fixture check passes. Sufficiency fails. Stop. See the [analysis](../research/2026-12-21-version-evidence.md)
for misses and 0981's overlapping windows. No change to detection.
