# Claims of the paper's first draft

Session 150, 2026-12-20. One row per claim that `draft.md` makes. The
draft's prose uses descriptive names; this table uses the project's
names so that each row can be checked against its experiment files.

## Names used here and in the draft

| Here (project) | In the draft | What it is |
|---|---|---|
| the ladder, L | the pair-hash engine; its *three-window rule* | Wang-style peak pairs searched at 82 speed settings (41 ratios 0.92-1.08, turntable and key-locked); confident at 240 hits in 3 windows of 10 s (ADR 0001, ADR 0008) |
| R | the triplet engine | speed-invariant event-triplet hashes after Six & Leman 2014 and Six 2021; quota 40, rule A40 or T3-36 (ADR 0026, design note section 43) |
| L+S, L+2 | the *second search* | a second search with the 10 s windows 5 s later; a file is confident if either search passes 240 in 3 windows (ADR 0027) |
| L2r | the *shifted decision* | the three-window rule applied a second time, windows from 5 s, on the first search's hits (ADR 0028, `--window-rule shifted`) |
| W2 | the *two-window rule* | H hits in 2 windows of one grid |
| V3 | the *overlapping-window rule* | windows every 5 s on one search's hits, 3 counted, H distinct hits |
| A15, S15, Z20 | the *span*, *supported-seconds* and *gridless* rules | 0790's table |
| cost, "related named" | the *related-version count* | queries of the 419 shared-material queries (22 recordings, 9 families, 262 tracks) on which a rule names a related version (0760, 0790) |
| (c), (d), d2 | verified relation; unresolved; unresolved with no shared artist or title | the error groups (common rules; 0801) |

## Kinds of support

- **P-reg**: private collection, registered before the run, on recordings new to the query ledger.
- **Pub**: public data that a reader can regenerate (UnmixDB's open half, the two development public mixes); registered where stated.
- **Seen**: exploratory or retrospective, on recordings or arms scored before.

## Status counts

**Ready: 15** (A1-A5, B1, B3, B4, B5, C1, C3, D1-D4). **Needs one more experiment: 5** (B2, C2, N1-N3). **Drop: 4** (X1-X4).

## The claims

### A. Short plays are lost to the placement of the windows

| # | Claim | Kind | Experiments and data | Material | Interval | What would falsify it | What a referee will object | Status |
|---|---|---|---|---|---|---|---|---|
| A1 | Most short plays the three-window rule misses already hold enough matching hits; they fail only the window count. | P-reg; Pub (registered); Seen | 0794 (D4: 1,225 of 1,582 misses hold 240 hits in under 3 windows); 0851 (c), 0852 (166 of 239 by search condition); 0791 (255 of 264); data `0794-window-rules-figure.json`, `0851-unmixdb-window-plays.json` | fresh: 5,600 plays, 400 recordings; public: 702 plays, 117 recordings; seen: 900 plays, 150 recordings | public placement share 0.690 [0.589, 0.796] over recordings (0851); none for the private counts | placement's share below 0.5 on fresh recordings or another public set | "Your plays are generated between passages of other recordings at one speed (-3%) with 3 s fades; real short plays overlap longer and drift." Also: the count of hits is the pair-hash engine's own, so the claim is about this engine's rule. | Ready (scope: generated plays, this rule) |
| A2 | Whether a short play is found depends on its phase against the 10 s grid as the window condition predicts. | Pub; Seen | 0852 (15 s cut: 2 of 54 at phase under 5 s, 51 of 63 at 5 s or more); 0793, 0794 (D5, continuous start); 0703; 0882 | 702 public plays; 5,600 fresh plays (D5); 480 seen queries (0703) | none (counts by phase); 14-34 plays per whole second (0852) | flat recall over phase at 15 and 20 s | Phase is a property of the generator; in real mixes phase is not uniform. The integer sweep could overweight borders: answered, it differs from the continuous share by under 1 play in 900 (0793) and 5.3 in 5,600 (0794). | Ready |
| A3 | A second decision on the same hits, with the windows shifted by half a window, makes almost every rescue that a second search makes. | P-reg; Seen | 0794 D4 (469 of 476, share 0.985 [0.974, 0.996], 262 recordings with a rescue); 0791 (139 of 140, 0.993 [0.977, 1.000]); 0908 (2,897 against 2,894); public beside: 0851 (L2r 563 against 559, not registered) | fresh 5,600 plays, 400 recordings | over recordings, as given | the share's lower end under 0.5 | "Retained alignments only": candidates each search's suppression dropped are not in the evidence (0790's limit). The second search is the authors' own construction; a referee may call it a straw man. | Ready |
| A4 | A second placement of the windows raises recall on short plays without losing any; lowering the hit threshold at an equal related-version count does not. | P-reg; Pub (registered) | 0712 (636 to 777 of 900, 0 lost); 0761 (+15.6 [+13.3, +17.8] against the threshold lowered to 187; 637 against 636); 0851 (a) (+13.68 [+11.11, +16.24]); bundle: 0712, 0760, 0761 regenerated (0841) | 900 plays, 150 recordings (private, new to the ledger); 702 public plays, 117 recordings | as given, over recordings | a lowered threshold matching the gain at equal cost | 0761's match is on one panel of 9 families, two of which hold 199 of 419 queries; the public reading transfers the threshold (no related versions in UnmixDB). | Ready |
| A5 | The window effect is confined to plays shorter than about 25 s. | P-reg; Pub; Seen | 0794 (plays of 20 s and longer found in 389-400 of 400 per cell by every rule but the three-window rule), 0851 (25 s: +1.28 [0.00, +2.99]), 0703 (30 and 40 s: nothing lost by phase) | as A1 | as given | losses by phase at 30 s or more | Fades longer than 3 s and blends were not varied. | Ready |

### B. Rules matched in related versions on one panel are not matched in risk on another

| # | Claim | Kind | Experiments and data | Material | Interval | What would falsify it | What a referee will object | Status |
|---|---|---|---|---|---|---|---|---|
| B1 | Matched to the second search's related-version count, a rule of fewer windows on one search finds about 22 points more short plays, mostly of 11 and 15 s. | P-reg; Pub (registered, transferred thresholds) | 0790 (registration), 0794 (3,772 against 2,894; -21.95 [-22.68, -21.18]; 558 of the extra plays at 11.0 s, 316 at 15 s), 0851 (b) (647 against 559; -12.54 [-14.39, -10.54]) | fresh 4,000 plays of 11.0-25 s, 400 recordings; public 702 plays | over recordings | the registered difference within -3 to +3 | The alternative was chosen on seen plays and matched on a seen panel; that is what the registration said, and the claim is the reading, not an endorsement of the rule. | Ready |
| B2 | The same rules name files the second search does not: unrelated files on recordings absent from the index, and related versions on short shared passages that the matching panel did not contain. | P-reg (fresh absent arm); Seen (3,000 absent recordings of session 135; shared panels by offset) | 0794 (fresh absent margin: -4 hits for the overlapping-window rule at 200, -10 for the two-window rule at 187, +43 for the second search); 0793 (session 135's 3,000: -41, -29 against +12); 0903, 0906 (6 of 3,000 absent recordings named beyond the three-window rule); 0905 (two-window rule at 240 and overlapping rule at 242: 204 wrong result-file pairs against 169, 35 added, 4 passages of 10 s newly wrong; bars N1, N3 fail) | 200 fresh absent recordings (3,000 queries); 3,000 absent recordings (seen); 750 shared-passage queries, 22 recordings in 9 families (seen) | none for the margins (single strongest file); counts on fixed panels | the one-search rules naming no file beyond the second search on a larger fresh absent panel and on fresh shared passages | The margin is a single strongest detection, so it is noisy; the d2 class is a name rule, not a verdict; no detection was heard. The shared-passage panels are seen and hold wrong answers in 2 families. | Needs work: a fresh, registered shared-passage panel with 10-20 s passages at random phase, and a larger fresh absent panel with evidence saved (one session each, about 3 h of NAS search) |
| B3 | Hence a rule comparison at an equal related-version count on one panel does not establish equal risk; risk has to be measured on each kind of error, on panels whose passages are as short as the plays the rule is meant to find. | Seen (an argument from B1-B2) | 0790, 0792 (on the cost panel the window rules separate little at 240: 105-108; long passages), 0794, 0795, 0905, 0909 | as B1-B2 | none | a panel design under which the matched count predicts the absent-arm and shared-passage risks | "This is one case." It is: one engine, one pair of rule families. Present it as a demonstrated failure of the matching protocol, not a general law. | Ready as a methodological point; generality needs B2's experiments |
| B4 | A margin of the threshold over the strongest unrelated file, measured on 120 absent recordings, did not hold on 3,000. | Seen | 0793 (margins 72-85 hits on 120 recordings; negative on 3,000 for every matched one-search rule), 0771 | 120 and 3,000 absent recordings | none | - | Two panels differ in design as well as size (plays at -3% against intact excerpts at 0%); 0793 says so. | Ready (as a caution) |

### C. The two engines compared at an equal risk

| # | Claim | Kind | Experiments and data | Material | Interval | What would falsify it | What a referee will object | Status |
|---|---|---|---|---|---|---|---|---|
| C1 | The triplet engine's lead on 30 s excerpts at the engines' own thresholds disappears when the pair-hash engine is lowered to the triplet engine's related-version count. | Seen (registered scoring of saved reports) | 0741 (+10.9 [+7.8, +14.1] to -2.2 [-5.8, +1.5], inconclusive), 0743; bundle: 0742 regenerated, 0741 not covered | 1,080 queries, 120 clusters (30 s) | over clusters | - | The match is one point on a 9-family panel; at the other matched point the triplet engine keeps +5.1; the pair-hash engine at 131 names an unrelated file on an absent arm (0742). | Ready as a retrospective reading |
| C2 | With thresholds chosen on development recordings to meet ceilings on related and other wrong names per hour, and read on other recordings, the pair-hash engine finds more 30 s excerpts at every registered budget with a claim, and the engines do not differ at 60 s at the most lenient budget. | Seen (registered, retrospective) | 0801 (registration), 0802 (B4 strict: -9.5 [-12.7, -5.8] at 30 s, -0.2 [-2.8, +4.7] at 60 s), 0803, 0805; data `0803-risk-curves.json`, `fig3-risk.json`; bundle: 0802-0803 regenerated (0841) | test side 9,777 queries of 2,379 families; 2,200 present 30 s queries (307 recordings), 482 at 60 s (60 recordings) | over families, calibration repeated per draw | a prospective panel reversing the sign | Every arm was scored before at the own rules; the 30 s pool depends on the mix of recipes (post hoc, without the break conditions the difference is +1.7 at B4); the classes (f), (d1), (d2) are not heard (0804's pack waits). | Needs work: a prospective reading on new recordings (the panel recipe of 0800 with fresh draws; about 4 h of NAS search for both engines), and the 58-question listening pack |
| C3 | By condition, the triplet engine leads under pitch rides at every budget with a claim. | Seen | 0803 (+39.1 [+28.3, +52.8] at B4; ride throughout +35.0 [+23.2, +55.4]) | test side, 30 s | over families | - | Pitch rides are generated; how often real mixes hold them is unknown. | Ready (secondary) |

### D. Transfer, real mixes and reproducibility

| # | Claim | Kind | Experiments and data | Material | Interval | What would falsify it | What a referee will object | Status |
|---|---|---|---|---|---|---|---|---|
| D1 | On UnmixDB's open half, at the thresholds matched on the private panel, the engines are level at one point and the triplet engine leads at the other, mostly under distortion and bass. | Pub (rescoring of seen reports) | 0705 (own rules 2,795 against 2,368 of 3,542), 0853 ((i) -0.40 [-2.65, +1.90]; (ii) +8.58 [+5.25, +12.17]) | 3,542 audible plays of 117 recordings in 1,212 mixes (12 renders per playlist) | over recordings | - | Threshold transfer, not equal risk: UnmixDB has almost no related versions. | Ready, worded as transfer |
| D2 | On two real public mixes, every system names the same 31 of 33 tracklist positions in order with no wrong name, at a public index and with the private collection of 40,666 records around it. | Pub (registered scoring; descriptive) | 0870-0873; data `0870-B1-proposed-times.tsv`, `0870-T10-proposed-times.tsv` | 2 mixes, 33 positions, 2 h 13 min | none | a wrong name or a lost position with the collection around | Electro breaks, not drum and bass, so the collection cannot hold related versions of them; no timed truth; no play under 30 s. | Ready (descriptive only) |
| D3 | Every published value of the private comparisons that the evidence bundle covers is regenerated from the bundle by an offline program; the public window test regenerates bit for bit. | Pub | 0841 (241 of 241 comparisons; rerun by this session, `work/s150/bundle-check.txt`), 0843, 0854 (843 of 843 digests) | bundle: 22,749 queries, 55,574 searches, 6,650 timed candidates | - | a failing comparison | The bundle checks arithmetic, rules and pairing, not the labels, the extraction or the searches; releasing it is undecided (decisions queue item 21). | Ready |

### Added after session 146 merged (06:05)

| # | Claim | Kind | Experiments and data | Material | Interval | What would falsify it | What a referee will object | Status |
|---|---|---|---|---|---|---|---|---|
| D4 | Each part of the pair-hash engine is needed for some material: the speed search for plays off the original speed, the key-locked settings for key-locked plays of 5% or more, the second pass for pitch rides and blends (+2.7 points at an equal related-version count). | P-reg | 0890 (registration), 0891, 0892, 0893 | 120 new recordings, 14 conditions, 1,680 plays (blocks 1 and 2; block 3 not run) | over recordings | an arm without a part matching the default | Generated conditions; the set-aside of common hashes is not ablated. | Ready (Section 3.1) |
| B5 | Dropping the window condition at an equal related-version count finds 118 of 120 plays of 15 s against 49, with no file named on 80 absent recordings; this does not show the condition is useless, because its protection appears by placement on short shared passages (B2, 0905), which a count over whole queries does not see. | P-reg (ablation); Seen (0905) | 0891, 0892, 0893 beside 0905 | 120 new recordings; 80 absent (upper bound near 3.75% per recording); 28 seen relatives | over recordings (plays) | - | 0893's own sentence ("shows no protection") read without 0905; the draft prints them together. | Ready, only beside B2 |

### Needs one more experiment (besides B2 and C2 above)

| # | Claim the draft would like to make | What is missing | Experiment and cost |
|---|---|---|---|
| N1 | The window effect occurs in real DJ mixes. | No real mix with timed short plays: the two public mixes have no detected span under 30 s (0872); the private development mixes score 40 of 40 lines and cannot show a gain (0713). | Real mixes with tracklists and plays under 25 s, marked by ear before search (user material; about 4 h of listening per two mixes, 0874's estimate) |
| N2 | The shifted decision is as safe as the three-window rule on fresh material. | Its shared-passage result (175 against 169 wrong pairs, 0905) and absent result (0906) are on seen panels. | A registered fresh panel for the shifted decision (ADR 0027's missing steps; one NAS session) |
| N3 | The result holds on the JKU Mixotic set. | Not downloaded; the user cannot fetch it at present (decisions queue, 2026-12-19). | Mixotic 044, 222, 281 as development, the other seven and UnmixDB's kept half as one final test |

### Dropped from the paper

| # | Claim | Why |
|---|---|---|
| X1 | A second grid of windows is the remedy for short plays. | Superseded: the second search's own evidence adds 7 plays in 5,600 (0794); the shifted decision on one search gives the same recall (0908, 0909). Reported as a finding about the mechanism, not as a method. |
| X2 | The strongest false matches are mostly related versions (measured shares). | The blind listening pack (0804, 58 questions) has not been heard; without it the shares are name-based. |
| X3 | Leads on 30 s excerpts that vanish at 60 s. | Supporting evidence only (review notes, claim 5); one sentence in the engine comparison. |
| X4 | Pooling evidence across a break in a play. | Known (review notes, claim 7); not needed for the argument. |
