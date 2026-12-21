# 1010. Do the same plays pass on fixed evidence?

Retrospective plan on **seen** 0850–0852 plays (UnmixDB 044, 222,
281, seed 2410, −3%, 117 targets, six renders each). We expect most
second-search rescues to survive the half-window shift. No selection,
new validation or change to a rule. The 463, 559 and 563 margins at
240 hits in three windows leave the intersection unknown.

Run `python3 -IB "$root/scripts/analysis/public_rescues.py" Q R > rescues.json`
on [recipe](../publication/unmixdb-window-test.md) outputs after commit.
Require 0854 digests, exact design, unique joins to the report, both
arms and correct folds. Check native replays, confidence and controls.
Check the published cell totals and independently reconstruct the
target decisions from the two searches and the first search's hits.

Use 0850 events, by query, target and positive overlap. Check nesting
of L in L+S and L2r. Among L misses split both, second search only,
shifted replay only and neither. L+S uses each search's own alignment.
L2r applies both decisions to the first search's full saved candidates.
Unlike private D4, require labelled overlap. Unlike 0851(c), never trim
hits or optimise placement. Check shifted rescues at 5 s alone.
Repeat with merged event IoU ≥ 0.30. Report plays
and distinct recordings, duration, join, phase and evidence on disagreements.

Primary share as in 0790 D4, both divided by both plus second only.
Draw recordings with a miss, with replacement, keeping their six renders
together. Use sorted targets, 10,000 draws, seed 2360 and 0794's central
95% order statistics on ratios of sums. Count and omit zero denominators.
Report null for undefined estimates and flag degenerate intervals.
Separately give the fraction of recordings with a rescue on which
**all** rescues survive, with a descriptive 95% Wilson interval even
at a boundary. This measures a different outcome. No acceptance test.
