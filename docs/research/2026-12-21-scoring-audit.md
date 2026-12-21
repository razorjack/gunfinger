# Which window results depend on the scoring rule?

The 469 shared rescues and the 21.95-point recall gap survive exact recording
credit. The threshold comparison depends strongly on play length. The
calibration match also leaves a large difference in wrong files on selected
shared passages. These are retrospective checks on generated development
queries. [1040](../experiments/1040-scoring-registration.md) fixes the questions,
[1041](../experiments/1041-scoring-replay.md) records the role amendment and
[1042](../experiments/1042-scoring-results.md) gives the result.

## Paper §§4–5.2, claims A1 and A3

L requires 240 hits in three first-grid windows. S adds a second search
shifted by 5 s. D adds a 5 s recount of the first search's retained fits.
The recount keeps each fit's saved hit list. Moving boundaries can change
which hits count in each window. W needs two first-grid windows. V needs
three windows over both grids, counting each hit index once per candidate.
W and V use first-search evidence only. Numbers after letters give hit
thresholds. S and D each include L.

Of 9,000 queries, exclude 3,000 absent queries and 400 present controls.
The 400 present targets each supply seven durations with cuts and fades,
at −3% between unindexed passages. The 0794 D4 population is all 5,600
plays. L misses 1,582. For 1,225, a correct candidate reaches 240 hits
but lacks three windows. Another 246 fall short of 240 and 111 have no
correct candidate. Of the misses, 113 lack saved first-search target hits.

| On L misses | Plays | Distinct targets |
|---|---:|---:|
| S and D | 469 | 259 |
| S only | 7 | 7 |
| D only | 10 | 10 |
| Neither | 1,096 | 400 |

S rescues 476 plays on 262 targets. D rescues 479 on 261. Together they
rescue plays on 264 targets. Target counts overlap across rows. Every shared
rescue has a common credited file. The share of S rescues also recovered
by D is 469/476 = 0.9853 [0.9737, 0.9956], above 0790's majority criterion.
The seven failed this particular recount. Suppressed fits are unavailable,
so we cannot establish that only a second search could recover them.

**Credit sensitivity, new.** The historical score accepts the target cluster
or a frozen same-title link (ADR 0022). For each row below, zero plays
depend solely on the link, both over 5,600 and over the 4,000 through 25 s.
The same holds for the second search alone (4,018 and 2,418) and the
shifted recount alone (4,023 and 2,423). Thus no L eligibility, rescue
category or paired discordance changes when we require the exact cluster.
A credited play can have additional outputs. This test asks whether the play
would lose credit, without adjudicating those outputs.

## Paper §5.3, claim B1 and Table 2

The Fresh column has five durations and two joins per target. The two
exclusive columns compare each row with S on those same 4,000 plays.
Parentheses count distinct targets in that cell.

| Rule | Related / 419 | Fresh / 4,000 | All / 5,600 | S only | Row only |
|---|---:|---:|---:|---:|---:|
| L240 | 105 | 2,418 | 4,018 | 476 (262) | 0 |
| S240 | 108 | 2,894 | 4,494 | 0 | 0 |
| D240 | 106 | 2,897 | 4,497 | 7 (7) | 10 (10) |
| W240 | 106 | 3,643 | 5,243 | 3 (3) | 752 (385) |
| V240 | 106 | 3,647 | 5,247 | 3 (3) | 756 (386) |
| W187 | 108 | 3,792 | 5,392 | 1 (1) | 899 (398) |
| V200 | 108 | 3,772 | 5,372 | 1 (1) | 879 (397) |

**Registered primary.** S240 minus V200 is −878/4,000, or −21.95 points
[−22.68, −21.18]. Both found 2,893 plays and neither found 227. This
meets 0790's criterion for the alternative (at most −3 points with upper
endpoint below zero). Against S at 240, V240 gains 753 plays and W240 gains
749. Lowering V's threshold adds 125 more. The primary contrast changes
both the window rule and threshold. Only S240 versus V200 was primary.

| Duration, 800 plays each | S240 | V200 | S only | V only | V minus S |
|---|---:|---:|---:|---:|---:|
| 11 s | 33 | 591 | 0 | 558 | 558 |
| 15 s | 467 | 783 | 1 | 317 | 316 |
| 20 s | 796 | 798 | 0 | 2 | 2 |
| 22.1 s | 798 | 800 | 0 | 2 | 2 |
| 25 s | 800 | 800 | 0 | 0 | 0 |
| 30 s | 800 | 800 | 0 | 0 | 0 |
| 44.1 s | 800 | 800 | 0 | 0 | 0 |

**Duration sensitivity.** The two shortest durations supply 874 of the
878 net extra plays. With equal weight per retained duration and join,
S240 minus V200 is −10.00 points [−10.72, −9.28] on 15–25 s (3,200 plays),
−0.17 [−0.33, −0.04] on 20–25 s (2,400), and −15.68 [−16.20, −15.12]
over all 5,600. These additional intervals describe this design. We have
no duration weights for actual DJ sets.

For each interval, sample whole targets with replacement 10,000 times
in sorted cluster order using Python's `Random(2360).choice`. Divide
summed contributions in each draw. D4 uses targets with at least one
L miss (all 400) and skips zero-rescue draws (none). Every difference
uses all 400. Take sorted entries 250 and 9,749 counting from zero.
Intervals condition on the rules, partners and design. The opaque order
in 0931 changes the simulated endpoints slightly. We reproduced the
original ordering, without opening the bundle.

**Calibration, Table 2 Related and Table 3 row 1.** With the played
recording omitted, count each development query once if any designated
relative passes.
The saved 0792 summary has 419 queries in the same nine families used
below, 199 in two. At each family deletion the code recomputes S's ceiling
on the remaining queries and finds the first feasible H from 60 through
400. The full and deletion minima span 187–216 for V and 185–214 for W.
D198 also reaches 108. V200 and W187 tied at 897/900 seen plays. The
seen absent margin broke the tie for V after the eligibility check (0790).
The saved counts of queries with an `other` file are 61 for S240, 63 for
V200 and 62 for W187. Equal related-query counts say little about
multiplicity or other errors. We checked the registered cost summary,
without rerunning calibration, its per-query intersections or selection.

## Paper §5.3, claim B2 and Table 3 row 4

The 0830 harness clips 10, 20 and 30 s to each available passage and
removes repeated lengths. It prepends 0–9 s of silence. Every cut runs
with everything indexed and with the played recording omitted. A third
index omits just the source where an alternate copy is indexed. We check
these cases against the baseline reports and recording lists. Actual
index contents cannot be inspected in this audit.

| Development panel | Families | Played files | Directions | Cuts | Alternate cuts | Results | Target present |
|---|---:|---:|---:|---:|---:|---:|---:|
| First | 6 | 14 | 16 | 46 | 20 | 1,120 | 660 |
| Second | 3 | 8 | 10 | 29 | 18 | 760 | 470 |

Thus 750 rendered queries give 10 × (2 × 46 + 20) and 10 × (2 × 29 + 18)
results. The target is present in 10 × (46 + 20) and 10 × (29 + 18).
A passage here is one direction, cut and index across all ten offsets.
Count distinct wrong files within each result, even beside a correct file.
A recording-file pair uses the played file and the wrong file across cuts
and indexes. Keep partners separate. None passed.

| First panel | Wrong pairs | Added vs L | Results wrong | Passage-file pairs | Passages wrong (new) | Recording-file pairs | Families wrong | True / 660 | Second panel true / 470 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L | 169 | 0 | 149 | 20 | 18 (0) | 5 | 2 | 388 | 286 |
| D | 175 | 6 | 155 | 20 | 18 (0) | 5 | 2 | 414 | 306 |
| W240, V242 with L | 204 | 35 | 184 | 24 | 22 (4) | 5 | 2 | 573 | 389 |
| V240 | 204 | 35 | 184 | 24 | 22 (4) | 5 | 2 | 573 | 390 |
| V200 | 258 | 89 | 218 | 39 | 35 (17) | 8 | 3 | 583 | 390 |
| W187 | 281 | 112 | 241 | 38 | 34 (16) | 8 | 3 | 586 | 392 |

**Registered checks on seen passages.** 0904 specified D, W240 and V242
with L fallback. The replay reproduces 0905's published counts for all
three. We compared exact result-file keys across the replayed rules.
We could not verify key equality with the original scorer's private
outputs. D passes N1–3. W240 and V242 with L accept identical sets of
result-file pairs. Both fail N1 on two 10 s cuts from one family,
each newly wrong in two indexes. Each rule adds 35
wrong pairs, above N3's 2% of results (22.4). N2 forbids a new unrelated
passage-file pair or newly named partner on any result. It holds throughout.
The second panel has zero wrong pairs and passes all three tests for every
rule here. No rule drops a baseline wrong pair or true result on either panel.

**New set comparisons.** With fixed candidates and roles, both V200 and
W187 retain every one of the 204 wrong pairs. V200 adds 54 to V242 with
L. W187 adds 77 to W240. Of the two matched sets, 29 wrong pairs occur
only under W187 and six only under V200. Both fail N1 and N3 on panel one.
Each newly affects seven cuts across three families. All additions over L
are designated relatives or other versions in the same family (56 and 33
for V200, 82 and 30 for W187). At both 242 and 200, adding L to V changes
no accepted result-file key on either panel. At 242 this is empirical.
V240 adds two accepted keys on each panel over V242 with L, without
changing the wrong sets.

The first panel's 230 target-present 10 s results illustrate what the
pair count includes. L and D find no targets and name no wrong file.
V200 finds only the target in 142 results, only a wrong file in one, both
in 14 and neither in 73. W187 gives 139, one, 18 and 72 respectively.
Offsets and index variants repeat the same material. These fixed counts
give no error rate for unseen families or for grouped CLI output.

## Provenance and limits

- [1040 scorer](../../scripts/analysis/scoring_audit.py), tested checkout
  `c1b166c001463936ef21248f2edb7791d2acf990`, Python 3.15.3.
  [Commands and logs](../session-172-checklist.md). The earlier reports
  and evidence remain necessary. No retrieval or listening here.
- 0790 `fa91108f`, 0792 `bb7891e5`, 0794–0795 `3283101f`
  with 0794 updated at `523770cb`.
  Verified the registered panel, cost, original command scripts and scorer
  digests. Read both label blobs from the registration and checked their
  hashes and the NAS map against `equal_cost`. Checked the union of
  `query_ledger.CLUSTER_FILES` against every target and partner. The
  remaining local map hashes pin this replay. We lack independent original
  digests for every map and output. All 9,000 first-grid detection lists
  match on file, hits, windows and confidence. All 18,485 measured candidates
  replay at their own grid within the original span tolerance. Two clamps
  fall below 40 hits. The 20,910 in the draft also include a separate run.
- 0830–0831 `255f4f54`, 0830 update and 0832 `7ef3dcc4`, 0904
  `2d7cd283`, 0905 and 0908 `00655374` with updates at `67a110dc`.
  The two development plans are unchanged. We checked every 142/148
  result by direction, cut, index and offset, including durations,
  omitted files and detection multisets with roles, speeds and spans.
  Recomputed levels and roles using the run and frozen maps. The 1041
  amendment proves positive version membership from development directions
  only. 0832's separate second-search additions were unavailable here.
  Its 179 wrong pairs and 415 + 306 true results remain historical.
- Preserve the original populations. §7's bundle, the other absent,
  public and random panels and the real mixes were outside this check.
  Under D21–22 retain the private distributions, file sets, timings and
  evidence locally. Rare target contributions could link tables across
  releases. Aggregate counts, definitions and intervals support arithmetic
  checks without disclosing rows. They cannot authenticate the labels or
  reproduce a bootstrap without the underlying contributions.

## Suggested wording for a later draft

On 400 targets, requiring an exact recording match left every play's
credit unchanged. Across 5,600 generated plays, the second search rescued
476 default misses. The five-second recount recovered 469 of those plays.
Seven passed only the search and ten only the recount.

On 4,000 generated plays lasting 11 to 25 seconds, overlapping windows at
200 hits (V200) found 878 more plays than the second search at 240 hits
(S240). The 11- and 15-second conditions accounted for 874 of that net gain.

On the first shared-passage development panel, replaying the matched
thresholds gave 258 wrong result-file pairs for overlapping windows at
200 hits (V200) and 281 for two windows at 187 hits (W187), against 169
by default. The errors involved three families. Neither rule produced
a wrong pair on the second panel.
