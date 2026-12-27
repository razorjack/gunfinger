# 1352. Strict retention changes on the control

The diagnostic copy in [1351](1351-window-control.md) passed paired
margins and replayed every fixed fit. Comparison with 1062 then
stopped at strict retention. Of 96 rescues among 702 plays on
117 targets, A and B still pass on 94. C rises from 48 to 49.
The 95% interval over 117 targets moves from [39.6%, 60.2%] to
[40.5%, 61.3%]. Both include half. Both scores agree.

S/control.py ran all comparison functions separately with mismatch
reporting. For each score five of the 34 recorded checks change
(totals, both Table 1 vectors, fixed counts and intervals), plus
the separate L2r cell check. Of the 94 successes allowing loss,
45 now lose entries and 12 of these have ties. A equals the frozen
set on 33 and equals all the original winners on 38 as before.
Feasible misses found by neither method rise from 63 to 64.
The intersection with the raw and two-window checks is unchanged.

Resume the diagnostic from the saved replay with the observed strict
count and interval in addition to 1351. Keep the failed run without
a success summary. Recheck all remaining assertions. Use the same
extension scripts and checks as registered. No new search on the
control until verification of the final command.
