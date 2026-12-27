# 1370. How much support does a decisive window have?

Retrospective on [1290](1290-splice-evidence.md), [1300](1300-frame-support.md)
and [1360](1360-placement-stability.md). Freeze the [analysis](../../scripts/diversity/analyze.py),
[probe](../../scripts/diversity/probe.py), [comparisons](../../scripts/diversity/contrast.py)
and [checks](../session-215-checklist.md). Outcomes known. No new
decision, tuning, held-out test or safety claim. Matcher lines-chains-v2.

Count one confident file per placement. For each passing segment and
eligible grid keep each first longest residual run within two frames,
minimum three entries. A window decides the file if deleting that run
alone on that grid, holding other grids fixed, leaves no grid of any
segment at 240 hits in three windows. Also count every passing window,
one-frame deletions together per 1300, competing maximum runs, other
grids and short exposures. Measure query pair, anchor, target, time
and frequency diversity within each run. Never pool hit IDs.

Primary per phase on shifted with A, 576 partial placements, 24 reused
families. Compare the first of exactly three windows on a sole passing
grid of each wrong file to A at matched support and geometry. Separate
prior calls from additions. Expect fewer anchor frames on errors before
matching. Require overlap, nontrivial support across families and stable
direction under the registered checks for even descriptive separation.
Report all failures. Include default, omissions and identical controls.

On 5,616 blends from 117 targets, locate sparse windows among 611
completions and 49 first credits. Reconstruct the losses and audit
both versions' file and credit agreement. Enrich all original successes
and compatible additions from the 1300 release probe. Require exact
parity before interpreting. Check all 1173 arms separately, 240 plays
on 60 reused targets, without enrichment. No natural-version negatives.
Stop on integrity failure. Preserve failed attempts and record any
mechanical repairs before resuming the unchanged comparison.
