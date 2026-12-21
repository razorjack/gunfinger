# Which hits suffice when the grid moves?

Of the 96 generated plays recovered by searching again, **94** also pass
a five-second recount using only first-search hits timestamped inside the
label. **48** pass when the recount must retain exactly the previously
counted in-label entries. The first result supports a majority on this
design. The second leaves a majority unresolved.

## Repeat the analysis

[1030](../experiments/1030-fixed-hit-replay.md) fixed this retrospective
comparison at `1cd2acacb2422d2c41e381e8bc329a2e0840e33f` on
`37da261c7c9f32879b93751e0ca42d17e4b227fb`. We used the
[1021 reproduction](2026-12-21-public-reproduction.md) built from
`f2cc8d386762abcb37f209ca80efd7156427bf66` and checked the original [1011 output](2026-12-21-public-rescues.md)
(analysis registered at `633818e895f99d51a5ef58ccb24d1b57889971ce`). The evidence and the earlier
measurements were already available. No further search or fitting.

After [the recipe](../publication/unmixdb-window-test.md) through scoring,
in the directory containing Q, R and score.json, with `root` set to the
checkout, run the following with Python 3.10 or later (here 3.15.3).

```sh
python3 -IB "$root/scripts/analysis/public_rescues.py" Q R > rescues.json
python3 -IB "$root/scripts/analysis/fixed_hit_replay.py" . rescues.json \
  --early early.json > aggregate.json
```

The second command reads the design and digest list, present report,
six evidence files and two scores. It needs no audio, key or bundle.
Omit `--early` for aggregate output alone. The optional trace requires
a new file. Keep all outputs local under [D21](../decisions-queue.md#publication).

## What the counts mean

In [0850](../experiments/0850-unmixdb-window-test-registration.md), L is the original
search. L+S accepts either search on its own fit. L2r accepts either
grid on the first search's retained fits. Join L+S to the recount only
by query and exact target. The successful second search need not have
the same fit. All recounts read only `first`. No alignment suppressed
before export can be recovered.

The harness [writer](../../crates/gunfinger-eval/src/ladder_evidence.rs)
reconstructs the fit and saves each matching posting in peak-pair order.
It writes the anchor's query frame and the residual in reference frames.
Its floor is 40 entries collected within ±25 frames, before applying
the ±24 reach. The query frame is the analysis span's start frame plus
the anchor frame divided by fitted speed. Nominal frames run at 62.5 Hz.
Within a single detection, the original vector index identifies a hit.
Equal times and residuals may occur more than once. We preserve that
multiplicity, as [the core](../../crates/gunfinger-core/src/search/refine.rs)
does. There are no independent hash or posting identifiers with which
to authenticate those occurrences or join them across fits.

Assign frame `q` to `floor((q + shift) / 625)`, with shift 0 or 312.5.
Keep both edge fragments. In each bin take the first longest run in
ascending residual order spanning at most two frames. Keep runs of
three or more. Require at least 240 distinct entries across at least
three qualifying bins. No pooling between grids.

For each L miss recovered by L+S, one retained first-search target
alignment must fail the full count at zero, then pass at +5 s in
each successive treatment. Each play counts once.

- **A** reselects the runs on the full saved hits.
- **B** reselects using only frames between the label endpoints,
  inclusive as in `Within` in the [scorer](../../scripts/analysis/unmixdb_window_score.py).
  B requires A on that alignment. It uses the label and is diagnostic.
- **C** freezes the IDs counted on the full original grid whose
  timestamps lie inside the label. Regroup those alone. Every frozen
  ID must still count, so even one lost to an incompatible band or a
  bin below three defeats C. C also requires A and B on that alignment.

Require both the candidate's span and its containing merged file event
to overlap the label. Repeat with intersection over union ≥0.30.
The public scorer spans the first and last selected anchor and merges
touching or overlapping spans per file. On all 239 L misses, merging
events from the +5 s grid alone gave the same play credit as merging
events from both grids (L2r), under both scores. We checked same-fit
A witnesses separately on the 96 second-search rescues. The public
scorer uses the deployed count rule for the recount. The CLI keeps
the first-grid span when the shifted decision raises confidence
([ADR 0028](../adr/0028-windows-every-5-s-on-one-search.md)).
No CLI output or selected core IDs were recorded for this experiment.

## Fixed five-second shift

[1031](../experiments/1031-fixed-hit-results.md) gives all six cells.
The 702 plays cover 117 targets in 044, 222 and 281, each at one phase
and speed 0.97, with cuts and fades at 15, 20 and 25 s. All 463 L
successes survive both unions. Of 239 L misses, the two searches and
the recount recover 94 in common, two only with the second search,
six only with the recount and 137 with neither. Thus 559 versus 563
includes a net difference of four. The six recount-only rescues
(four targets) are outside the denominator. The two second-only plays
are fades on two targets. [1011](2026-12-21-public-rescues.md) traces
the disagreements to six window counts and two hit counts.

All 96 rescues have one measured first-search target fit. No missing or
unverifiable fit enters this comparison. The play intersection and
same-alignment A witnesses both number 94. All 94 already had at least
240 counted entries in fewer than three bins on the original grid.
Across all 239 misses, neither full nor clipped zero passes the count.
Full and clipped +5 each earn credit on 100 plays.

| Among 96 rescues | Count passes | File event emitted | Play credited | Same fit through all stages | Targets |
|---|---:|---:|---:|---:|---:|
| A | 94 | 94 | 94 | 94 | 63 |
| B | 94 | 94 | 94 | 94 | 63 |
| C | 48 | 48 | 48 | 48 | 38 |

There are no losses at event scoring under either definition. Of 94 A
successes, **38** select exactly the full zero-grid set and **33**
select exactly its in-label subset. All 48 C successes retain the
frozen set within both A and B. A includes extra entries in 15 of
them, B in ten. Sufficiency of those frozen IDs therefore does not
imply that the full recount selected only those IDs.

In the 46 B successes outside C, at least one frozen ID drops out.
As an explanatory check after scoring, we located the losses within
the shifted bins. In all 46, at least one bin spanned more than two
residual frames. No occupied bin held fewer than three frozen entries.
Between one and twelve IDs dropped out per play. In all 46 the remaining
runs still cleared the numerical count and window minima. The registered
no-loss condition still fails. These failures cannot establish that
replacements were necessary.

To check this breakdown in the replay, for each B success with
`f['C'].ids != f['frozen']`, use that fit's `Candidate` as `c`.
The following quantities count lost IDs and identify the two possible
bin failures before discarding any entries. This diagnostic leaves
the registered score unchanged.

```python
bins = defaultdict(list)
shifted = grid(c, 5)
for i in f['frozen']:
    bins[shifted[i]].append(c.devs[i])
lost = len(f['frozen'] - f['C'].ids)
small = any(len(v) < 3 for v in bins.values())
wide = any(max(v) - min(v) > 2 for v in bins.values())
clears_minima = f['C'].passes()
```

## Uncertainty

| Fraction of 96 | Estimate | 95% over 117 targets | Omit one surrounding excerpt |
|---|---:|---:|---:|
| Play intersection, A and B each | 97.9% | 94.7–100% | 97.7–98.9% |
| C | 50.0% | 39.6–60.2% | 48.9–52.2% |

Draw 117 targets with replacement in sorted name order, carrying all
six renders together. Each of 10,000 samples uses the ratio of summed
counts to summed rescues. None had zero rescues. With Python
`random.Random(171).choice`, take sorted values 251 and 9,750
(one-based). The 54 targets without rescues still enter the draws.
The historical 1011 analysis resampled the **97 targets with a miss**
using seed 2360. Its 94/96 interval of 94.7–100% happens to match.
The last column removes all targets sharing each of the 24 surrounding
excerpts in turn. This checks sensitivity to a single partner, without
modelling all dependence or variation across new phases or music.

## Continuous placement and the four early cases

The [0851 diagnostic](../experiments/0851-unmixdb-window-test-result.md)
allows a different grid start on every play. We split one period at
every in-reach crossing, grouping simultaneous moves. Integer units
represent the saved binary frames exactly. At a crossing the new bin
applies, so the state holds until the next crossing. For each interval
we take the union across target fits and separately check merged events.
For all 239 misses, the exact and historically rounded shares agreed
on whether any placement passed on in-label hits.

| Of 239 L misses | Clipped passes somewhere | Clipped never passes |
|---|---:|---:|
| Full passes somewhere | 165 | 0 |
| Full never passes | 0 | 74 |

Both event scores also give 165 on each bank. All 96 second-search
rescues are among the 165. Among the 74 misses at every placement,
four have no retained target, four lack measured hits below the floor,
62 have fewer than 240 in-reach in-label entries on every fit and
four reach that raw minimum without a passing placement. None was
excluded. The original 0851 interval for 165/239 is 58.9–79.6%.

At 15 s and phase below 5 s, four L successes (two cuts, two fades,
two targets) have only two qualifying bins after clipping. In each
case the label occupies parts of [10,20) and [20,30) seconds.
For the two plays at phase [3,4), eight counted entries in total
at or beyond 30 s supplied the third bin. For the two at [4,5),
ten entries before 10 s supplied it. Three further out-of-label
entries fell within the second pair's [10,20) bin. All four thus
use a qualifying bin wholly outside the label. Timestamps alone
cannot identify the sound responsible. Even an in-label anchor
need not put its whole peak pair or analysis window inside the play,
and the partner is present during fades.

## Checks and wording for the paper

Each of 702 queries has one present record and one record in its assigned
omitted fold. The recipe design and digests, first-grid report detections
and times, saved score tables, per-play decisions and 1011 aggregate
output agree. Both searches' 1,390 timed
detections replay at their native grids with matching counts, windows
and spans (within 1 ms). Only L has an independent report comparison.
For L+S the second spans come from the evidence and its native replay.
Adding a period moved no hit relative to its bin. Reversing grid and
candidate order left merged recount events unchanged. No false events
or other files on the present arm, no names on 702 omitted-fold controls
(maximum 27 for L and 32 for L+S in at least three windows). Those
controls cannot rank risk on related versions.

For [claims A1–A4](../publication/paper/claims.md), keep three findings
separate. A possible wording for the later revision follows.

> On 702 generated development plays, 165 of the 239 original misses
> passed at some grid placement on saved hits timed inside the label.
> Searching again at a fixed five-second shift recovered 96 misses.
> In a retrospective replay, 94 of those 96 also passed at that shift
> on a retained first-search alignment using only in-label timestamps
> and reselecting the local bands. Requiring every previously counted
> in-label hit to survive regrouping gave 48 of 96.

Qualify the phase example with the four outside bins. Keep the two
second-only cases specific to these rules. The result supports reuse
of raw hits. A majority explained by exact regrouping remains open.
These are generated plays on seen recordings, with no conclusion about
audibility, independent real mixes or a default change.
