# 0440: the invariant engine's partners and event points finer than a bin, registered

**Question** (brief 101, step 1; registered in the commit that adds this file, before any run of a candidate). At the fixed density of the base `query-dense+quota-40` (0411-0413), does the choice of an anchor's partners by position, or event points refined below a bin and a step with the hash's differences quantised after subtraction, give a query more true hits per second where the base loses (the damages), without loss on clean audio, and more right answers under the 262-track protocol?
**Why.** 0392 and 0412 found that the margin at NAS scale is set by how many aligned hits a right answer gathers. Two things decide how many of a reference's triplets a query forms again and hashes alike, and neither was measured: version 0's partners are the two loudest points of the box (design note, O11, "Partners"), and loudness moves under EQ and distortion, where the engine loses most (0307, 0401-0402); and event points lie on whole bins and steps, so a half-bin shift moves interval classes (0340: half-bin speeds at 0.72 of the whole-bin rate; `neighbours-intervals` +22% there by extra lookups).
**Candidates** (brief 101, R1, R2). Partners, each one triplet per anchor at most, so the quota keeps at most 40 per second as under the base: `partners-nearest` (the two earliest points of the box at least 32 steps after the anchor), `partners-loudest-nearest` (the loudest point of the box and the earliest at least 32 steps after the anchor other than it), `partners-loudest-of-8` (the two loudest of the 8 earliest points at least 16 steps after the anchor), `partners-halves` (the loudest point at 16-63 steps after the anchor and the loudest at 64-128). Finer frequency: `refined`, a front-end value with its own store, places refined by the vertex of the parabola through the logarithms of the 3 x 3 sums in bins and in steps (±31/64, stored to 1/64), whole places unchanged, hash fields computed from the refined places and quantised after subtraction, layout unchanged.

| Registered (R4) | Bar |
|---|---|
| S1 gain where the base loses | mean relative gain in true hits per second over five damaged groups (high-pass 1 kHz, broadcast, blend 0 dB, bass boost 12 dB, clipping 12 dB) at least +10% |
| S2 clean audio | no clean group (whole-bin, half-bin, key lock) more than 5% below the base |
| S3 density | postings per second at 262 tracks within ±5% of the base's 39.24, else gains divided by the posting ratio |
| S4 specificity | postings a lookup reads at most 1.5 times the base's |
| S5 `refined` | S2-S4, and half-bin at least +10% or S1 |
| P1-P3, the protocol, own derived rule | right at least 5,038 (base 5,018); wrong 0; related at most 92 of 419 (base 87) |

- To the protocol: at most two partners candidates (largest S1 among those passing S1-S4), and `refined` if it passes S5 and can start by 07:00 (cut first after the second partners candidate).
- **Partners do not matter at a fixed density** if every candidate lies within ±5% of the base in each of the eight groups; position loses to loudness if none passes S1 and one loses more than 5% on clean audio.
- Rests on: the screening's 24 recordings (0340's draw); the protocol's at least 224 distinct recordings (0321) and the shared panels' 22 recordings in 9 families.

**Conclusion.** Registered before any run of a candidate; results in 0441-0443.
