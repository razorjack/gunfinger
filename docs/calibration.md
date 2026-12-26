# Calibration register

Gunfinger's thresholds and design choices were measured on one library: 262
tracks, 29.3 hours. Chance alignments get stronger and posting lists longer
as the library grows, so some of these numbers will move: a threshold
follows the score of the highest-scoring wrong track, which depends on
the number of tracks (Wang 2003, §2.3.1; `docs/references.md`). This page
lists what was chosen against this library, what each choice rests on,
how to measure it again, and what to change or undo if the measurement
moves.

Read this as a record of how we chose the numbers. The “If it moves”
and “To adopt” columns describe proposals at the time. Current decisions
and unresolved conflicts are in [the queue](decisions-queue.md),
particularly item 5 on the seven accepted errors. The hardware and
library snapshot matter (0152–0153). See [evaluation](evaluation.md)
for the current protocol and [the harness guide](harness.md) for the
invariant research base R, the later refined variants and window rules.

## Frozen Linux development comparison

On seed 2026 with the December 15 snapshot, the 240-hit rule in
at least three windows accepted all 559 identifying detections per
scale. The [parent](experiments/1331-development-parent.md) and
saved correction had the same margins.

| Scale | Weakest identifying | Strongest false | Threshold minus strongest false | False accepted, parent | Correction |
|---|---:|---:|---:|---:|---:|
| [Small](experiments/1332-development-small.md) | 690 | 100 | +140 | 0/406 | 0/406 |
| [NAS](experiments/1334-development-scans.md) | 704 | 282 | −42 | 7/31,489 | 7/31,483 |

These are hit counts on the sweep, first development scan and both
leave-outs. The NAS threshold admits the [seven known errors](experiments/1333-development-nas.md)
on one pair. The 2.50 ratio of weakest identifying to strongest false
does not put the threshold between them. The NAS sweep fails.
[Decision 5](decisions-queue.md#decided) leaves the rule unchanged.
Earlier rows below describe other measurements and library states.

## Library-dependent choices

| Choice | Value | Code | Rests on (at 262 tracks) | If it moves |
|--------|-------|------|--------------------------|-------------|
| Confident rule of the default (fitted) matcher | 240 hits, 3 windows | `confidence.rs` `FITTED_RULE` | over four sweep draws and the development scans, with the link rules: strongest false 99 (the passage the Clockwork remix shares with the original), weakest identifying 658 (Illuminati - Melange at -3%), margin 6.65× (experiments 0026, 0030, 0047). Since ADR 0022 a detection of a file judged to carry the truth's title (`docs/same-titles.txt`) is right and no false candidate: over the NAS sweeps of seeds 2026-2028 with the Stakka scans, false accepted 25 → 7 (all Cool Rock Stuff ~ the Mobb Deep / Urban Takover upload), strongest false 282 and weakest identifying 675 unchanged (experiment 0233); with seed 2029 as well, the same (7 accepted, 282, 675; 18 same-title credits; experiment 0239). On 2026-10-30 the Cool Rock pair was judged by ear to carry different titles, so the strongest false (282) is a confirmed different version | Keep it about twice the strongest false candidate and well below the weakest identifying one, as for `MIN_HITS`. |
| Confident rule of `--single-pass`, hits | 200 | `confidence.rs` `MIN_HITS` | strongest false candidate 95 hits (a remix; 97 with both playbacks, experiment 0016), weakest identifying 501 (experiment 0004); over four sweep draws 97 and 403 (experiment 0025) | Keep it about twice the strongest false candidate. If that collides with the weakest identifying detection, hits alone no longer separate them; the statistic needs rethinking (ADR 0001). |
| Possible tier | 60 hits | `confidence.rs` `MIN_POSSIBLE_HITS` | strongest unrelated false candidate 28 hits; audio not in the index 19 (experiment 0006), 28 over four sweep draws (experiment 0025), 22 under the fitted matcher (experiment 0047); strongest chance alignment with 30 reversed copies per record (8,122 assets) 30 hits (experiment 0012). On real records under the default matcher: 21, 27, 34, 64 and 64 hits at 209, 1,205, 3,202, 9,196 and 26,969 assets (sweep 2026, experiment 0052) | Raise it to at least twice the strongest unrelated false candidate. If that reaches 200, delete the tier (ADR 0006). Proposed, not applied: 60 while that chance stays below 30 hits (to about 3,000 assets), twice it above (130-140 at NAS scale). The jump to 64 hits is one pair, Clockwork against Simon Static - Rubba Rock, and it is not chance: by ear they share a stab sample (2026-10-12), as every strongest match between different recordings checked since session 10 shares material. The two strongest not checked before (41 and 40 hits, both below the tier) share material too, by ear (2026-10-14): every match checked from 40 hits up shares material, and no chance match has been heard above 40 hits. The third development mix's possible plays (96 to 197 hits) all share material with the track playing (experiment 0102). The proposal took the 64 for chance; we decide, and 60 stays. These breakpoints are measurements of this collection, not a rule for any library. |
| Pairs per anchor and peak density | fan-out 2 (Wang 2003, §2.2), ±12 × ±12 | `hash.rs` `FAN_OUT`, `profile.rs` | leanest variant with the best margins (experiment 0004) | If margins shrink at scale, rerun the density variants of experiment 0004 on the larger library. |
| Duplicate clusters | one alignment covers ≥ 80% of the shorter file, in its own seconds; candidates on the turntable ladder (±8%), the better of the ladder's alignment and the pair's at its fitted speed; the verdicts by ear override, and a `different` verdict that a chain of joins contradicts stops `clusters` | `gunfinger-eval` `clusters.rs`, `docs/pair-verdicts.txt` | same-recording pairs ≥ 0.984, all others ≤ 0.31 (experiments 0002, 0049); the same clusters from stored peaks (experiment 0023). At NAS scale 0.840 against 0.766, 28 pairs between 40% and 80% (experiment 0049); joins have a median 18.6 hits per second of aligned span, the sparsest 0.7 (DJ Trace - Sonar against its "Mark System Revision", judged a different recording by ear) | Rerun `clusters` after adding tracks (`clusters --from-peaks` first, to compare cheaply); check that the gap holds. An edit with a cut in the middle is never a duplicate under this criterion; the verdicts by ear decide such pairs. Listen to the joins `clusters` lists as sparse (under a tenth of the median hits per second): coverage alone does not show how much evidence an alignment has. `pair` reports supported time, the seconds holding aligned hits: the Sonar joins 0.39-0.43, random joins 0.98-1.00, China Cup against its Prototype upload 0.96-0.98 at two offsets (experiment 0057). |
| Posting layout | 16 asset bits, 16 frame bits (17 and 15 until session 9) | `index.rs` `Posting` | 65,536 assets and tracks up to 17:28 at most (ADR 0010); the NAS store passed 32,768 records on 2026-10-09 (32,905) | A hard limit. Past 65,536 assets shard by asset range (ADR 0007, option A). The default track limit, 17:00 (`config.rs` `DEFAULT_MAX_TRACK`), stays below 17:28. |

Not library-dependent: the speed ladder (0.4% steps, experiment 0001), the
3-window minimum (a 30 s excerpt spans 3 windows; a 15-20 s play only at
some places on the window grid, experiment 0020), chain linking, the
second suppression's share (0.6%, the chain link rule's 1.5 steps of the
ladder: overlapping detections within it are one alignment; the
confident repeats and versions the old rule dropped lie at most 0.40%
apart, the sides of a 1% ride at least 0.90%;
ADR 0021, experiment 0179; a ladder with another step moves it, so
measure it again with `--apart-in-speed`), the 90 s gap between segments
of a play, and the 90 s scoring tolerance.

## The invariant engine's rules (sessions 91 and 96)

The second engine (`--engine invariant` in the harness, ADR 0026) has
rules of its own, and the product does not use the engine. Its default
profile is version 1 (session 96; design note §8), whose rule is
`confidence.rs` `INVARIANT_RULE`: confident at 50 hits in 3 windows,
possible from 45. It was derived by experiment 0304's procedure (below)
from version 1's own calibration set at 262 tracks, the same queries as
0304's (84 recordings), in experiment 0343: weakest identifying detection
58 hits, strongest false 25 (the Stakka remix of Clockwork, a documented
relation), so twice the strongest false is 50, below 58; the possible
tier is 5 hits below the rule, set mechanically, not by 0304's judgment
of documented relations. Under it, at 262 tracks, version 1 gave 5,000
right answers on the panels with exact truth, 0 wrong, and 147 of 419
shared-panel queries naming a related version (0343). At the NAS
collection's size the rule is open: session 96 derived 67 hits in 3
windows (possible 62) by the same procedure against detections of
recordings with no known relation (0391), and it failed its registration
on fresh sweep seeds by one query, a right answer of 62 hits that version
0's rule keeps (0393), while no detection without a known relation was
confident under it or under 50.

### Quota 40's rules (session 98, opt-in)

`--invariant-variant query-dense+quota-40` (version 1 with a reference
quota of 40 triplets per second; design note §9) is measured under rules
of its own, given with `--invariant-rule`; none is a constant in the
code. At 262 tracks, 0304's procedure on its own calibration set gives
100 hits in 3 windows, possible 95 (weakest identifying 208, strongest
false 48, the Stakka remix of Clockwork; 0411). At NAS scale, 0391's
procedure on its five seen sweep seeds gives 128, possible 123 (the
geometric mean of the weakest right answer 155 and the strongest
detection with no known relation 105; brief 98 D7), and it met its
registration on fresh seeds 2035 and 2036: no confident detection with
no known relation, no right answer of version 1 lost (0413). Both rest
on this library; adopting the profile would take one of them as its
constant (decisions queue item 12).

Refined event points (`refined+query-dense+quota-40`, sessions 104 and
106) were registered under these two rules fixed in advance (0470).
They held at 262 tracks, but at NAS scale the strongest detection with
no known relation on the seen seeds rose to 125 hits in 3 windows, 3
below 128, and the smallest margin fell to 1.68 (0490); the profile is
not a candidate and left the tree (0493).

### One rule in quota-scaled hits (session 102; since session 108 the first clause of the candidate below)

A candidate statement of the rule for version 1 and the quota of 40 at
every size, not a constant in the code: a detection is confident when
its hits on one chain times 20 over the reference's quota reach **58**
in 3 windows or more (version 1 58 hits, quota 40 116). It was derived
by 0304's procedure pooled over both profiles at 262 tracks and at NAS
scale on seen data (a collision: version 1's strongest detection of no
known relation at NAS scale, 77 hits in 2 windows, above its weakest
right answer, 43; 0450). In quota-scaled hits the four rules derived one
by one are 50 and 50 at 262 tracks and 67 and 64 at NAS scale: on
these configurations the quota's ratio brings the profiles' rules
close, and the size remains. Registered and
met on fresh sweep seeds 2042 and 2043 at both sizes and fresh mixes of
seed 2044: no confident detection of no known relation, no sweep answer
lost against any configuration's own rule, 1 and 2 of 168 mix plays
lost, no wrong entry (0451). Its costs: on the seen 262-track protocol
it loses 61 and 78 answers against 50 and 100 (mostly damaged `robust`
queries; 0450), and it does not carry over to UnmixDB's open half, where
quota 40 still finds fewer whole plays than version 1 (2,567 against
2,734, no wrong entry), where a denser reference gives a median 1.52 times
the hits against 1.74 on the fresh drum and bass sweeps (0452, the
cause not isolated). Adopting it would need
the engine to compute the scaled count (`INVARIANT_RULE` per quota) and
an ADR if the product ever used this engine; no default changed (0453).

### Rules on the windows (session 105, measured, not a candidate)

With hits per window beside the reports (`--chain-windows`), a rule
on the windows was derived by 0304's idea on its own statistic, pooled
over version 1 and quota 40 at both sizes: **T3-38**, at least 3
windows of the chain holding each at least 5 hits x 20 / quota, and
those windows' scaled hits summing to at least 38 (version 1 38 hits,
quota 40 76). The derivation collided (strongest detection of no known
relation 33, weakest right answer 43, both version 1 at NAS scale;
0481). On seen data it made no wrong answer and no detection of no
known relation confident in any configuration and gained 147 and 161
262-track answers over A58, 137 and 158 of them damaged `robust`
queries. On
fresh data it failed its registration on two bars: at NAS scale
version 1 made one detection of no known relation confident at exactly
38 (windows of 10, 19 and 9 scaled hits), and quota 40 lost 22
`robust` answers against A58, the limit 20 (speech inserts, blends at
0 dB); at 262 tracks the null, the sweeps and the mixes held (0482). On
UnmixDB's open half (seen) it finds 2,846 and 2,702 whole plays against
A58's 2,734 and 2,567, with no wrong entry (0483). A58 stays the
candidate statement; T3-38 is not one. The rule on 2 windows tested
(the second strongest at least 17 over 15 s) let 12 and 3 detections of
no known relation through at NAS scale, one with windows of 41 and 36
hits over 19 s (0481); other 2-window statistics are untested.

### A58 or T3-44 (session 108, the candidate statement; opt-in in the harness since session 112)

The candidate statement of the rule for version 1 and the quota of 40
at every size, in place of A58 alone, not a constant in the code: a
detection is confident when A58 holds (hits x 20 / quota at least 58 in
3 windows or more), or when at least 3 windows of its chain hold each
at least 5 scaled hits and those windows sum to at least **44** scaled
hits (version 1: 58 hits, or windows of at least 5 hits summing to 44;
quota 40: 116, or windows of at least 10 summing to 88). The second
clause adds only detections between 44 and 58 scaled hits, so no answer
A58 gives is lost. T3's setting was fixed before any fresh render from
seen data alone: the strongest detection of no known relation seen had
a T3 statistic of 38 (33 before session 105's fresh sweeps), and the
setting is 38 times that last jump (38 / 33), rounded up (0485).
Registered and met on fresh sweep seeds 2074 and 2075 at both sizes,
`robust` 2076 and mixes 2077: no confident detection of no known
relation or wrong entry, none of A58's answers lost, and 83 and 112
more `robust` answers than A58 against a bar of 40; the sweeps and the
mixes give exactly A58's answers (0486). On UnmixDB's open half (seen)
it finds 2,828 and 2,694 whole plays against A58's 2,734 and 2,567,
with no wrong entry (0487). Its limits: its gains are all damaged or
blended audio; on the fresh mixes it adds no brief play (on UnmixDB, seen, 55 and 79
more); both clauses need 3 windows, so no 2-window answer; the
margin rests on one observed jump, and the fresh sweeps' strongest
detection of no known relation (27) did not test it hard; at NAS scale
quota 40 names a VIP of the played title (The Nine (Evol Intent VIP))
confidently on two more queries than A58.

On new recordings (session 109; 0511-0513): on a registered NAS-scale
panel of 540 recordings never used as queries, the union answered 295
of 480 damaged queries of 80 indexed recordings against A58's 265 and
the rule of 50's 281, with no answer lost; with the recording's whole
cluster left out, it made confident exactly A58's detections of other
files, and R50, A58 and the union each named another file confidently
for 3 of 400 absent recordings, the ladder (no bar) for 2 of them
(same-titled rips, a bootleg, a version, none in the verdicts). The
registered null (no confident unresolved detection) failed for every
invariant rule, so this panel
gives no zero-event bound; the union's evidence on new recordings is
its gain, not its null. Secondary (0514): under quota 40 the union
answered 292 of the 480 damaged queries against A58's 222, and made 3
more absent-arm detections confident than A58, on two of the same
pairs.

Its cost on related versions (session 112, reproduced from session
105's saved chains, seen; 0542). On the shared development panels with
the played file left out (250 and 169 queries over nine families,
`window_rule.py`, `related_by_panel`), the queries on which some
detection of a related version passes:

| Rule | Version 1, panel 1 + 2 | Quota 40, panel 1 + 2 |
|---|--:|--:|
| Own rule (50; 100) | 104 + 43 = 147 | 77 + 10 = 87 |
| A58 | 91 + 29 = 120 | 62 + 3 = 65 |
| A58 or T3-44 | 108 + 51 = 159 | 95 + 29 = 124 |
| T3-38 | 112 + 58 = 170 | 114 + 53 = 167 |

The ladder names a related version on 105 (0343). The union names one
on more queries than either profile's own rule, and for the quota of 40
on 37 more than its own rule and 59 more than A58; every query it adds
over A58 comes from its second clause (T3-44 alone gives the same
counts). These panels are built to contain shared audio, so the counts
are no estimate of wrong entries in a mix, but the union's specificity
on related versions is below A58's at both profiles, which session
108's bars on fresh sweeps could not show.

Since session 112 it is an opt-in harness rule, `--invariant-rule
a58-or-t3-44`, at the quota of the profile in use: the invariant
search's evidence carries the counted windows (their number and hits),
reports under it record them as `counted`, and the replay of session
108's fresh runs reproduces 0486 exactly (0540). Adopting it as a
default would need the user's decision (decisions queue item 14), a
new version of the profile or a changed version 1, and an ADR if the
product ever used this engine. No default changed.

### Version 0's rule (session 91)

Version 0 (`--invariant-variant v0`) keeps its provisional rule,
`INVARIANT_RULE_VERSION_0`: confident at 40 hits
in 3 windows, possible from 35 hits. It was registered in experiment 0304
from sweep seed 2026, the Stakka scan and Stakka's two leave-outs, by
the procedure above and ADR 0013: 84 distinct recordings (the sweep
panel's 79 and Stakka's 11, 6 of them in both). Weakest identifying
detection 47 hits, strongest false 20 (2 windows, the Stakka remix of
Clockwork), margin 2.35×. The confident rule is twice the strongest
false detection; the possible tier is twice the strongest false
detection without a documented remix or version relation (16 hits,
Aphrodite - Siren Bass naming Ed Rush & Optical - Fixation), rounded
up to a multiple of 5. Every false detection of the set has hits in 2
windows only, so the window condition does most of the separating.
Tested in session 91 on sweep seeds 2027-2029, half-bin
speeds, key lock, `robust`, generated mixes, the 2003 and Nocny scans
and the shared panels' development halves (0305-0309, 0320): no
confident wrong answer on an unrelated recording. Versions that share
material are another matter: with the played file left out, the
shared panels' remixes, VIPs and edits are confident on 149 of 419
queries against the ladder's 105, and on panel 2 on 46 against 6,
because a relation keeps up to 0.47 of the ladder's hits while the rule
is a sixth of the ladder's. If the engine's
fingerprint or search changes, or the library grows, measure it again
the same way; at NAS scale the first filter is expected to let chance
hits through (0300).

## Baseline to compare against

This is the historical comparison at the original size. The standard
regression now includes all three [development sets](evaluation.md#development-sets)
at both scales. For a live comparison use the named baseline and its
provenance.

| Measurement | At 262 tracks |
|-------------|---------------|
| Sweep (seed 2026) | 100% recall at every speed, 0 wrong, speed error ≤ 0.016% |
| Development set | 11/11, 0 wrong; leave-out 3: 8/11, 0 wrong; leave-out 11: 0/11, 0 wrong |
| Second development set (`razorjack-2003-03-29`) | before the harness scan. `identify` against the NAS store: 12/12 confident, 0 wrong (checked by ear), weakest track 2,233 hits (experiment 0060). At 32,905 records: all 12, Phantom Force from a PHUD1 rip at 6,513 hits, and one confident title not played, a mixed-CD track whose last 1:11 already plays Phantom Force (1,364 hits; experiment 0063) |
| Test set (corrected manifest) | 14/16, 0 wrong; Sin (123 hits) and Sick Note (233 hits in 4 windows) found as possible; no possible play matches no track (ledger, evaluation 3: the default matcher of ADR 0008 with both playbacks). Evaluation 2, the single pass with turntable alone: 15/16 with Sick Note confident at 209 hits under its rule of 200 |
| `calibrate`, confident rule | weakest identifying 501 hits, strongest false 97, margin 5.16× (both playbacks; turntable alone: 95, 5.27×) |
| `calibrate`, possible tier | false candidates ≥ 30 hits: only the Stakka remix of Clockwork; strongest unrelated 28; audio not in the index 19 |
| `calibrate` over sweep seeds 2026-2029, default matcher (ADR 0008) | weakest identifying 658 (Illuminati - Melange at -3%), strongest false 99, margin 6.65×; audio not in the index 22 (experiment 0047). On the Linux machine with the Stakka scans (session 57): 675, 100, 6.75×; 21 (experiment 0239) |
| The same, `--single-pass` | weakest identifying 403 (Fibre Optix - Sin at -3%), strongest false 97, margin 4.15×; audio not in the index 28 (experiment 0025) |
| `mixes --count 12`; `grid`, default matcher | 106 confident, 9 possible, 0 wrong; confident at 10, 15, 20 s: 0, 67, 146 of 160, 0 wrong (single pass: 107 and 8; 8, 76, 148; experiment 0047). `grid` on the Linux machine: 0, 65, 144, as with session 32's first build there, so the Linux machine's store and peaks (session 32) and not a rule move it (experiment 0239) |
| Query time, development mix | turntable alone 22 s, of which 2.6 s lookups, lines and chains (experiment 0005); both playbacks 261 CPU seconds against 166 for turntable alone (experiment 0018) |
| `gunfinger stats` | 74.4 postings/s, 5.07 bytes per posting, buckets p99 55 |

## Measured at NAS scale (session 5)

Moved verbatim to `docs/history/calibration-history.md` in session 76,
with the paragraphs of sessions 6, 9, 10 and 11 that followed it: NAS-scale
measurements at earlier store revisions, under which no rule changed.
Today's NAS-scale values are in the first table's "Rests on" column
and the roadmap's "Behaviour at scale".

## After indexing more tracks

For an authorised library change follow [the evaluation procedure](evaluation.md#before-changing-detection)
at both sizes. Save the original reports and provenance first. Use a
separate peak store and regenerate the applicable clusters and copy map
before comparing. Never update shared inputs as a side effect of a check.

Repeat sweeps 2026–2029 with the saved panels. They keep the same
sources and excerpts. New rips of an excluded recording must also stay
out. A missing source invalidates the comparison. After sweep clearance,
repeat all development scans and the seeded Stakka leave-outs of 3 and
11. Compare calibration at both sizes, including the strongest wrong
candidate and the weakest identification. Use a separate directory for
extra seeds so the regression reads only its standard inputs.

Report changes in coverage, posting cost (`gunfinger stats`) and time
(0005) beside the scores. A changed store revision makes the inputs
different even if the detections agree. Record the experiment and
refer any rule change to the user. Do not run a test evaluation.

## Changes since `poc-freeze-1`

Moved verbatim to `docs/history/calibration-history.md` in session 76: the
table of changes since the proof of concept, with each change's effect on
results and how to undo it, up to ADR 0021.

## Measured, not adopted

| Candidate | Evidence | To adopt |
|-----------|----------|----------|
| Empty the fullest 1% of posting lists (`Index::without_fullest(0.01)`) | passes the full protocol (experiment 0017): sweep 100%, development 11/11, leave-outs 0 wrong; margin 5.86× (weakest identifying 445, strongest false 76); audio not in the index 15; 62% fewer postings scanned, no speed change at 262 tracks (0013) | call it in `catalog.rs` after `Index::build`, rerun the protocol and one test evaluation; every hit count drops by about 17% |
| The second pass at the fitted speed without skipping the fullest lists | at 240 hits: sweeps 540/540 for seeds 2026-2029, development 11/11, leave-outs 0 wrong; weakest identifying 660, strongest false 97, margin 6.80×; audio not in the index 24; robust, both ladders, 1,997 confident against 1,959 today, no wrong answer (experiments 0024, 0026, 0027) | superseded by the default (ADR 0008), which keeps its evidence at lower cost |
| The second pass with the fullest 1% emptied (`--drop-fullest 0.01`) | at 240 hits passes the protocol (weakest identifying 520, strongest false 91, margin 5.71×) but keeps 72-96% of today's own-track evidence; robust 1,884 confident against 1,959 today (experiments 0026, 0027) | not recommended; the skip variant is better |
| Weak chain ends left out of the boundaries (`Options::trim_weak_ends`; harness `--trim-ends`) | detection levels unchanged under both matchers; mixes' overshoot 86.0 → 1.3 s under today's matcher but 218.8 s of true play lost on 72 of 115 plays; under skip at 240 overshoot 7.6 → 7.1 s for 221 s lost (experiment 0031) | not recommended; the link rules fix the overshoot at a tenth of the cost |
| The second pass fitting the speed per stretch of 3 windows (`Options::speed_per_stretch`; harness `--speed-per-stretch`) | under skip at 240 without the link rules: sweeps 540/540 for seeds 2026-2029, margin 5.53× unchanged, development 11/11, leave-outs 0 wrong; Star Trails 1,558 → 1,733 hits, robust pitch ride +9.1% hits, wow unchanged, Dominion -3.2%; strongest false in the mixes 42 → 50; no level changes; no measurable CPU (experiment 0032) | set `speed_per_stretch: true` in `Matcher::Fitted`'s options; rerun the protocol |
| A rule on the peak verifier's share of reference peaks found (`gunfinger-eval --verify`, tolerance ±1 bin, ±1 frame; Sonnleitner & Widmer 2016, §VI-C) | identifying detections find a median 0.84-0.85 of their reference peaks, chance 0.004-0.010. At equal hits it separates no better than hits: AUC 0.953 against 0.950 over 6-100 hits at 262 tracks, 0.827 against 0.865 against related records; weak blend partners (excess 0.16-0.24) verify like shared passages (0.11-0.41). At NAS scale another upload of the played recording finds a median 0.65 (experiments 0054, 0056, 0058) | not recommended as a rule; the share can order a listening list |
| Three extra rungs at each end of both ladders, to ±9.2% (`speed::ladder_with_extra_rungs`; harness `--extra-rungs 3`) | robust speeds ±8.2% to ±9%: 40/40 confident at every speed under both matchers, against 0-11 at ±9% today; sweeps 2026-2029, margins (4.15×, 5.53×), development 11/11, leave-outs 0 wrong, mixes and grid unchanged; false candidates +11% (today's) and +8% (skip); 14% more search CPU (experiment 0033). On other rips alone at NAS scale: 3 of 4 queries at 9.2-10% speed relative to the remaining copy recovered, none of 31 at 10.2-12.1%; 2 more wrong answers from China Cup's Prototype upload (experiment 0059; that upload, PRO 001, joined China Cup's cluster by a verdict on 2026-10-09) | build the ladders with 3 extra rungs in `identify` and `explain`; rerun the protocol |
| Peak neighbourhoods that widen with frequency, 9.4% of the bin within 4-24 bins (`Profile::spread`, variant a; a store of its own) | full protocol under both matchers: sweeps 2,160/2,160, development 11/11, leave-outs 0 wrong, mixes' levels unchanged; 9% fewer postings; development mix +34% true hits with 36% fewer postings looked up; margin 4.15× → 4.96× (today's), 5.53× → 5.82× (skip); robust level (1,955 against 1,959; skip 1,993 against 1,995); false candidates of 30 hits or more 55 → 94 and 41 → 65, nearly all related records; audio not in the index 28 → 43 and 24 → 50 hits. Variant b (4-16 bins): +41% true hits, robust 1,991, margins 4.31× and 5.64× (experiment 0034) | set `spread` in `Profile::CURRENT`, extract every peak record again, rerun the protocol and one test evaluation |
