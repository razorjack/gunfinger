# 1584. Enabled and unlimited calls agree with the parent

[Registration](1580-search-buffer-budget.md), [commands](../session-236-checklist.md#candidate).
Tested crate diff SHA-256
`40e2dcefe41449dbb5fdc0d9b87a9c807659ce583f5b070ae466253be4b09f19`.

The direct pair on the [parent fixtures](1581-budget-parent.md) and
its replay passed all 19 commands and 15 report checks per CLI, including
replacement decisions, warm reuse and invalidation. The 13 checker tests
passed. The CLI has no byte limit.

On all 17 independent cases the two existing calls and the 1 GiB call
matched explicit searches and the parent bytes. This includes settings,
clocks, ordered groups, copies, grades and progress. Gaps searched
samples 220712..800216 without the cover and no samples with it.
The existing recovery test before grouping kept 510, 317 and 317 hits
in order, preferring the confident 317 over the possible 426.

All five dense cases at one and three workers matched the complete
parent captures on both unlimited and 1 GiB calls. One noise sequence,
no estimate on music. Compared every progress pair in order for one
worker and as a multiset for several.

Separately, a disposable copy printed the actual detections immediately
before grouping. All 17 enabled cases and both sets of five enabled
dense cases matched the explicit parent detections. Changing the weak
source end by one floating-point step failed that comparison alone.
The release executables have no observer. Neither these cases nor
the ordinary unlimited harness comparisons establish a whole-call
memory limit.
