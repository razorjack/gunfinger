# What the listening changes about four historical comparisons

The two packs establish that the historical error groups mix valid
answers with wrong names. Some omission trials even left the source
recording in the index. Keep the registered numbers as measurements
under their original definitions. The counts below describe the evidence
for particular files. They do not measure error rates in mixes.

[Protocol](../experiments/1160-listening-protocol.md), [reader correction](../experiments/1161-listening-reader.md),
[answers by pack and band](../experiments/1162-listening-results.md),
[checks](../session-193-checklist.md) and [program](../../scripts/analysis/listening_audit.py).
The master had already explored the answers. This retrospective audit
reconstructed the comparisons independently. After the first pass we
added explicit cross-checks for the partner, earlier credit, distinct
sources and lone wrong version. All registered outputs stayed identical.

## What counts as evidence

One listener, 87 distinct unordered file pairs. The two packs used the
same six choices and wrote only to the log. We verified the byte prefix
before reading matching records, derived each ID, checked numbering,
lanes and ordered files, and kept the latest answer still in force
([ADR 0016](../adr/0016-listening-tool.md)). The two superseded choices
remain in the private history. Both unsure answers remain open.

Across both packs there are 12 copies, 18 other versions that credit
the title, 26 wrong versions, 27 other tracks sharing audio and two
chance matches. The existing decisions and December's approved but
unapplied 13 recording decisions and seven title credits are separate.
We checked the explicit no-credit exception. No title follows a chain
of title links. Copy paths test for contradictory judgements only.

The joins require both exact file strings, in either order. Where
the scorer saves a cluster key, that key names its lexicographically
first member (`query_ledger.load_clusters`). We can link the pair for
that member. The summaries alone cannot establish that it supplied
the excerpt, or identify any other member. We never match by a similar
name or transfer a judgement to a neighbouring file.

Under [ADR 0022](../adr/0022-same-title-detections-are-right.md) a title credit
does not join recordings. A copy left indexed invalidates an omission
even when the rule misses it. A different recording that correctly
names the title can earn credit without breaking a recording omission.
When a source is an audible partner, its copy or title is neutral in
`nas_panel.group_of`. A judgement on a pair alone cannot establish which
audio caused the alignment or whether another correct file also passed.

## 0794. Controls and short plays

[0790](../experiments/0790-window-rules-registration.md) matched the
rules on 108 related queries in a separate development comparison.
[0794](../experiments/0794-window-rules-fresh-registered.md) then found
2,894 versus 3,772 of 4,000 present plays lasting 11–25 s with the
second search and V3 at 200. Neither the 108 nor the paired recall
comparison is an equal count of wrong names verified by listening.

`window_rules.errors` stores separate sets of (source cluster, named
file) and (render, named file). Within each arm and rule each named file
points to a single source key in the first set. The render directory
identifies the condition. Every affected query here has one group d
file. Groups c and partner were empty. Counts below include controls
except in the short column. Extras are query-file pairs over L at 240.
They also count newly affected queries here.

| Rule | Present pairs | Present queries (controls) | Short | Extra | Absent pairs | Absent queries (controls) | Extra |
|---|---:|---:|---:|---:|---:|---:|---:|
| L, L+S, L2r, W2, V3, V4, A15, S15 at 240 | 2 | 8 (1) | 0 | 0 | 1 | 6 (1) | 0 |
| Z20 at 240 | 1 | 3 (0) | 0 | 0 | 1 | 2 (0) | 0 |
| L at 187 | 2 | 12 (1) | 4 | 4 | 2 | 9 (1) | 3 |
| L2r at 198 | 2 | 12 (2) | 2 | 4 | 1 | 8 (1) | 2 |
| W2, A15, S15 at 187 | 2 | 14 (2) | 4 | 6 | 2 | 9 (1) | 3 |
| V3, V4 at 200 | 2 | 12 (2) | 2 | 4 | 2 | 9 (2) | 3 |
| Z20 at 114 | 3 | 20 (3) | 9 | 12 | 2 | 21 (1) | 15 |

Two present pairs are wrong versions. Z20 at 114 also names another
track sharing audio once, outside the short column. Z20 at 240 drops
five present and four absent query-file pairs. On the primary short
plays V3 adds two wrong-version names. Between zero and two could be
alone. The score lacks a per-render join to successful identifications.

One absent pair is a copy under every rule. Its source accounts for
15 of the 3,000 omission queries on 200 recordings. The other pair
shares audio. V3 at 200 adds two copy returns and the shared file on
a control. W2 at 187 also adds two copies but returns that shared
file on a play. Z20 at 114 names the copy 11 times and the shared
file ten times. The label “unrelated” based on name keys cannot
support a claim of chance. We have no partner map for these plays.

## 0921. A new file versus a newly affected recording

[0920](../experiments/0920-one-search-rules-fresh-absent-registration.md) and
[0921](../experiments/0921-one-search-rules-fresh-absent-result.md)
use one control per omitted recording. We checked the six rules against
saved file strengths, including today's fallback at V3 242. Among named
rows each control maps to one distinct source file and conversely.
Query-file and recording-file totals agree. The scorer counts a
recording once if any file is new there, even when it already named
another file. The paired differences agree with the saved cluster sets.

| Control rule | Files across queries | Recordings | Wrong-version files | Shared | Copy | Earlier title | Recordings with extra file |
|---|---:|---:|---:|---:|---:|---:|---:|
| Today, shifted 240, two windows 240 | 7 | 6 | 6 | 0 | 1 | 0 | 0 |
| Second search | 9 | 7 | 7 | 0 | 1 | 1 | 2 |
| V3 200 | 10 | 8 | 8 | 1 | 1 | 0 | 3 |
| V3 242 or today | 8 | 6 | 7 | 0 | 1 | 0 | 1 |

The common extra file under the last three rules is a third wrong
version on a recording already affected. Only the second search adds
the approved pending title credit. Only V3 at 200 adds a further wrong
version and a track sharing audio. Thus the original shifted versus
second and V3 versus second comparisons, 0 versus 2 and 3 versus 2,
become 0 versus 1 and 3 versus 1 for directly supported wrong-file
additions. Restricting to newly affected recordings gives 0 versus 0
and 2 versus 0. Counting only wrong-version files gives two additions
for V3 at 200 versus one for the second search. One of the
3,000 source omissions failed under every rule. Keep the original
denominator and intervals attached only to their original endpoint.

Only V3 at 200 names a group file on the 996 blends. The same file
appears twice. The named queries are consecutive within a chunk.
`stranger_tail.panel_file` makes the second source the first query's
audible partner. Its exact pair with the file is a wrong version by
ear, also in the control. This corrects the earlier description of
a second copy. No neutral partner credit follows from that judgement.
One source per blend still lacks a direct check, so zero to two
blends could retain a wrong answer after checking both sources.

## 0941. Which version, and what else passed

[0940](../experiments/0940-relatives-by-placement-registration.md) and
[0941](../experiments/0941-relatives-by-placement-result.md) use the
same 4,200 renders of 1,400 sources in each arm. The scorer counted c
and name-labelled versions. It counted a wrong version alone when the
source cluster was missing, and beside when that cluster passed. It
kept same-name files separate. Its `played` flag excludes title credits.
It checks the target only, unlike the partner handling above.

Across all rules, the same pairs appear on both arms for each rule.
The six version pairs on six sources include four wrong versions,
one copy and one title credit. Nine same-name pairs on six other
sources include two wrong versions on different sources, three copies
and four unlinked files. Four distinct source recordings therefore
had copies indexed, threatening 12 absent plays. Only three of those
copies passed today's rule. Three pairs recur in reverse from 0921
and another from 0794. Do not count those as independent evidence.

| Rule | Original version plays per arm | Present alone / beside | Extra version plays (sources) | Extra wrong-version files by ear on plays | Same-name plays per arm |
|---|---:|---:|---:|---:|---:|
| Today | 6 | 1 / 5 | 0 | 0 | 5 |
| Second search | 6 | 0 / 6 | 0 | 0 | 8 |
| Shifted 240 | 7 | 0 / 7 | 1 (1) | 1 | 8 |
| Two windows 240, V3 242 | 7 | 0 / 7 | 1 (1) | 1 | 10 |
| V3 200 | 9 | 0 / 9 | 3 (2) | 3 | 14 |
| Shifted 198, exploratory | 8 | 0 / 8 | 2 (1) | 2 | 11 |
| Two windows 187, exploratory | 10 | 0 / 10 | 4 (3) | 3 | 14 |

Each extra version query-file pair corresponds to one newly affected
play and vice versa. Shifted 240, two windows 240 and V3 242 add the
same play. V3 200 adds another play on that source and one on a
previously affected source. All three are beside a correct answer when
present. Of four exploratory additions at 187, three are wrong versions
and one credits a title. None of the four registered readings reaches
the five-recording minimum. The present comparisons have no sources
with a new wrong version alone. The absent comparisons have one source
each with a new relative. The readings remain untested.

We checked the split between alone and beside against the producer
record and the exact file pairs in the saved score. Today's six version
plays involve five sources, each with a single named version. Three
sources have wrong versions, so three to four plays do, one alone and
two to three beside. One to two plays each involve the copy and the
title credit. The second search retains all six and puts every version
beside the source. Add the table's verified wrong-version additions to
the three-to-four range for other rules. This uses the first-grid
inclusion in `fresh_strangers.settle` and the second-search union.

Same-name files complicate any total. Today each of five sources has
one such play, so two plays include directly judged wrong versions.
The other rules reach six sources, with at most three plays each.
For T same-name plays, the two known wrong-version files together
occur on at least two and at most min(6, T − 4) plays. A second file
on a source can account for some plays. No per-play source-credit
flags survive for these files. We cannot split them into alone and
beside or assume that four unlinked files inherit another judgement.
Promoting a same-name pair to c would bring it into the original
wrong-version test even if its only relationship were shared audio.

## 0801–03. The companion's risk curves

[0801](../experiments/0801-risk-curves-registration.md) selected rules
on development families. [0802](../experiments/0802-risk-curves-calibrated-readings.md)
and [0803](../experiments/0803-risk-curves-by-condition.md) count at most one event
per query **per kind** over 9,777 comparison queries. Related includes
documented different recordings (c), measured passages (f) and name
links (d1). Other means d2. Both can occur together. Hourly rates use
all query audio. The related per-opportunity count additionally requires
an indexed relative. Own L and R use 240 and 72. Strict B4 uses 75 and
17. R's level moves both invariant thresholds together.

The saved strongest list has one row per engine and query with a
qualifying wrong candidate, even below threshold. Here we retain rows
passing the stated rule on the comparison side. Each row keeps only
the strongest wrong file across all classes. Counts describe those
rows, including repeated uses of a pair.

| Rule | Rows | Distinct pack pairs | Copy rows | Title rows | Wrong version | Shared | Chance | Earlier pending title rows |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Own L | 117 | 6 | 15 | 2 | 6 | 0 | 0 | 3 |
| Own R | 134 | 9 | 15 | 3 | 6 | 1 | 0 | 0 |
| B4 L | 368 | 17 | 23 | 26 | 17 | 8 | 0 | 9 |
| B4 R | 260 | 20 | 18 | 10 | 16 | 8 | 1 | 0 |

| Rule | d2 recording-file pairs | d2 query-file pairs | d2 events | Strongest d2 rows linked to packs |
|---|---:|---:|---:|---|
| Own L | 1 | 1 | 1 | 1 title |
| Own R | 2 | 2 | 2 | 1 title, 1 shared |
| B4 L | 18 | 28 | 25 | 1 title, 1 wrong version |
| B4 R | 76 | 82 | 48 | 1 title, 8 shared, 1 chance |

Here the strongest d2 rows happen to cover every d2 event. The separate
d2 lists retain one representative per recording-file pair. Both own
rules include the same absent title pair. Each has exactly one d2 file
per affected query. Crediting that pair alone removes one d2 event
from each, leaving zero and one, the latter a shared track. At B4,
the same credit on the linked row can remove zero or one event per
engine because another d2 file may remain. The R chance row moving
to c could remove zero or one other event and add zero or one related
event. The 34 surplus R query-file pairs allow either outcome. Moving
the eight linked shared rows as well gives bounds of zero to nine
in each direction on these rows alone. This holds the split fixed.

The strongest list lacks other files, exact query keys, correct-answer
flags, partner identities and eligibility. It cannot determine total
changes, new opportunity counts, calibration, resampled intervals or
the ranking. Keep the strict B4 differences of −9.5 points at 30 s
and −0.2 at 60 s under the old definitions only.

### What sampling can tell us

[0804](../experiments/0804-strongest-wrong-names-listening-pack.md)
takes the strongest wrong file for each engine and query, then the
largest relative strength per unordered unresolved pair. The frame
includes both engines, development and comparison queries and queries
excluded from the comparison. It has 4,284 pairs after exclusions.
Of these, 3,950 below 0.25 have zero selection probability. In the
four remaining bands, 13 of 169, 46, 16 and 103 respectively were
drawn. The delivery counts were 13, 10, 12 and 13. The ten deliberate
pairs and the 29 targeted questions in pack 14 carry no sample weight.

| Response | Delivered out of 48 | Unweighted % | Weighted sensitivity % |
|---|---:|---:|---:|
| Copy | 7 | 14.6 | 12.6–16.1 |
| Title only | 11 | 22.9 | 19.8–23.4 |
| Wrong version | 9 | 18.8 | 12.7–16.3 |
| Shared | 18 | 37.5 | 43.2–46.7 |
| Chance | 2 | 4.2 | 7.8–11.3 |
| Unsure | 1 | 2.1 | 0.4–3.9 |

Weight each band by its share of 334, keeping all 13 draws in the
denominator. The missing four carry 3.55 percentage points. For each
row separately assign none or all of that weight to the response.
These ranges describe sensitivity of the sample estimate to missing
answers. They exclude sampling uncertainty and do not bound the true
population shares. Unsure stays separate. Of 17 drawn d2 pairs, 13
share audio, two are chance and two were undelivered. Of 23 f draws,
17 are copies or title credits. At or above the own rule nine of
13 sampled pairs are copies or title credits. None of these fractions
is a correction factor for queries, hours or engine comparisons.

## Decisions and further work

For the paper, keep the original estimates and describe how the
proxies were constructed. Distinguish shared audio from chance, and
wrong names beside a correct one from wrong names alone. Report the
omission failures and keep the listening evidence retrospective.
No new preference among rules follows.

For the harness, preserve listener provenance and all six responses.
`nas_panel.relations` uses every generic `different` as a documented
relation. `group_of` can therefore move a chance pair into c. It can
also create an opportunity, join families and change the split or
partner exclusions. Ask the author to keep chance as evidence against
a duplicate join without asserting shared material. Until these uses
can be separated, keep chance in the listening record. Do not silently
fold shared tracks into wrong versions either. Leave both unsure
answers and all pending application decisions open.

A separately authorised audit would need the original cluster membership,
indexed and excluded files, exact target and partner per render, and all
passing file and source flags by rule. Check both endpoints of unlinked
pairs by ear. Preserve the old assignments for a paired comparison and
report failed omissions separately. A valid new omission experiment
requires removing all copies and searching again under a new registration.
For the companion also retain candidate levels by class, eligibility,
audio durations and family assignments. Check leakage across the old
split before any newly registered calibration and family resampling.
None of those inputs or operations was part of this audit.
