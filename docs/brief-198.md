# Session 198. Placement of a fixed cue

Branch `s198-cue-placement` from local master
`d85e2332f656dcaf5d8fc9f5c5795362596dccc2`. Can moving silence
from after a cue to before it reverse the asymmetry in
[1201](experiments/1201-shared-length-results.md)? Does nominal
coverage of three windows predict which copies the CLI names?

Keep 12 s copies in the two 24 s partial cues, with both unplayed
files and the same controls. Pair each cue with itself at different
onsets. Check the original and additional grids separately. Use only
[1150](experiments/1150-shared-signals.md) families 192000 through
192023, the two calibration archives, tracked methods, synthetic tests
and public fixtures. No other draws or data, tuning, changes to the
product, decisions, validation or publication. See the
[checks](session-198-checklist.md) for staging and recovery.

[1210](experiments/1210-cue-placement.md) fixes the two crossover
predictions. Test nominal opportunity separately across the full
design, including placements eight milliseconds either side of an edge.

[1211](experiments/1211-original-grid-reader.md) corrected the default
report reader. [1212](experiments/1212-cue-placement-results.md)
confirmed both crossovers and contradicted the prediction that
nominal boundaries account for every confident relative.
