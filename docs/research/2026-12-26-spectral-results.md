# A fixed-map contrast cannot separate the strongest copy

[1173](../experiments/1173-spectral-results.md) fails the
[development screen](2026-12-26-spectral-protocol.md). The strongest
correct projected score was 9/28. On the same query, a synthetic
alternative containing the entire play also reached 9/28 when the
source was absent. The registered comparison requires a score strictly
above the unsafe maximum. No primary placement cleared it.

## Opportunity and timing

[1171](../experiments/1171-spectral-reach.md) checked historical
reach. The new primary sample offered 123 creditable proposals on
45 of 60 target files among 236 shifted misses. Of these proposals, 65
were at nominal background and 58 at +6 dB. The proposed evidence
interval lay wholly inside the play on 91. On 122 the fitted line
was within 24 reference frames of the generated map at the centre
and both ends. Twelve used key lock. For 95 the slice started off
the hop grid measured from query zero. Replaying the slice at its
actual origin preserves the fitted lattice.

On 95 of 123 the contrast was positive. Requiring a strict peak at
every contributing outer location lowered the score on 68 and left
71 positive. With this restriction the maximum was 12/47. Neither
the outer nor the all-block ablation changed any T decision. The
discarded points affected scores but supplied no necessary gain.

## Primary exact-file credit

Every credited primary answer was clean. L uses native counts.
B adds the shifted recount with original spans. The last three
rules keep B and add only proposals passing their own strict cuts.

| Rule | Clean | Blank | Target files credited | Nominal / 120 | Louder / 120 |
|---|---:|---:|---:|---:|---:|
| L | 2 | 238 | 2 | 2 | 0 |
| B | 4 | 236 | 2 | 4 | 0 |
| B plus contrast | 4 | 236 | 2 | 4 | 0 |
| B plus strict peaks | 5 | 235 | 2 | 4 | 1 |
| B plus hits | 4 | 236 | 2 | 4 | 0 |

All credits came at unity speed (80 plays per speed). The single
extra strict-peak credit was on a target B already identified in
another placement. It does not justify choosing the control. No
addition lost a correct or clean B event in any arm.

## Which wrong proposals reached scoring?

Each row reuses the 240 primary queries. “Both” includes the correct
source and the synthetic file. “Copy only” omits the source. “Absent”
omits both. The index also holds other files in every case. The table
counts proposals after all vetoes. No exposure retained more than one.
Maxima apply only to unsafe proposals. A dash means none reached the
test. Blocks count distinct target files with an unsafe proposal per row.

| Catalogue | Probed | Wrong file | Unsafe | Blocks | Contrast | Strict | Hits |
|---|---:|---:|---:|---:|---:|---:|---:|
| Source | 123 | 0 | 0 | 0 | – | – | – |
| Absent | 0 | 0 | 0 | 0 | – | – | – |
| Both 8 s | 33 | 3 | 3 | 2 | 1/24 | 1/47 | 240 |
| Copy only 8 s | 101 | 101 | 101 | 43 | 2/29 | 1/22 | 468 |
| Both 10 s | 13 | 2 | 2 | 2 | 1/45 | 2/45 | 133 |
| Copy only 10 s | 123 | 123 | 123 | 45 | 3/41 | 1/22 | 608 |
| Both 12 s | 3 | 1 | 1 | 1 | 3/38 | 1/19 | 61 |
| Copy only 12 s | 135 | 135 | 135 | 47 | 11/38 | 17/48 | 610 |
| Both 15 s | 1 | 0 | 1 | 1 | 0 | 1/22 | 124 |
| Copy only 15 s | 130 | 130 | 130 | 46 | 9/28 | 19/48 | 484 |

Of 662 probes, 495 were for a wrong file. They reached 181 distinct
synthetic files out of 240, drawn from 47 target files. The
partial-copy omissions alone supplied 359 such probes on 47 targets.
With both files indexed, another six wrong partial copies survived.
A rival veto removed 906 candidate fits across the matrix. The
indistinguishable 15 s arms count any addition as unsafe, including
one eligible correct origin with both indexed. This accounts for
the difference between 495 wrong and 496 unsafe proposals.

## Baseline errors and additions

The plain omission and all four copy-only catalogues were blank
on both baselines except for the 15 s substitutions below. With
both files indexed at 8, 10 or 12 s, L and B had the same counts
as on primary, including blanks. No unrelated names or timing errors
occurred anywhere. All wrong events were also distinct query-file
pairs within their catalogue.

| Indistinguishable | Rule | Raw source | Clean | Co-report | Substitution | Blank |
|---|---|---:|---:|---:|---:|---:|
| Both | L | 2 | 0 | 2 | 0 | 238 |
| Both | B | 4 | 0 | 4 | 0 | 236 |
| Copy only | L | 0 | 0 | 0 | 2 | 238 |
| Copy only | B | 0 | 0 | 0 | 4 | 236 |

B made eight assertions with both indexed and four with the source
omitted on the same four queries across two targets. Each query could
have been rendered from either file. The exact origin remains known
to the generator. Neither catalogue can certify it from this cue.

T and the hit control made no additions anywhere. Strict peaks gained
one clean answer each on primary, both 8 s and both 10 s. No control
added a co-report, substitution, false event or ambiguous assertion.
The 15 s copies set both spectral maxima. A 12 s copy set the hit
maximum. These cuts use all observed errors before thresholding on
this same batch. They provide no independent estimate of safety.

## Limits

The 60 source files, 20 background files and 20 donor files came from
the old development pool. The 57-file catalogues reuse fillers and donors
across groups. The native PCM digests distinguish files but cannot
exclude musical relationships. Even at minimum feasible overlap with
previous material, no target passage was disjoint. On average 99.89%
of each target passage and 99.85% of each background had been used.
Other blocks here covered 80.68% of background time on average.
The four renders vary phase and level on a common passage. They do
not increase the number of independent recordings. The synthetic
alternatives test a known shared centre, with 64 extra native samples
and short exterior joins. They cannot establish performance on actual
relatives. Stop this branch. Leave the separate gain study, product,
validation boundaries and release decisions unchanged.
