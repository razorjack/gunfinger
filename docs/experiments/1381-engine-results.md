# 1381. A crossover at 3.65% interruptions

[1380](1380-engine-weights.md), committed at `53ddca05` before calculation.
Ran both CSV commands and the paired audit as registered. All 162
condition rows across nine settings agreed with the 0803 margins.
The 182 scenario rows exclude B1 and B3 with only the other-error
ceiling. Both failed the original tolerances.

At the primary B4 joint settings, pairs answered 1,825 and triplets
1,615 of the 2,200 present 30 s queries from 307 recording clusters.
Of the 536 interruptions, 238 were answered by pairs alone and none
by triplets alone. On the other 1,664 queries those counts were 88
and 116. The original article's −9.5 and +1.7 points reproduce.

Keeping the mix inside each group, triplet minus pair crosses zero
at 67/1835 of the weight on interruptions. The observed share was
536/2200. Retaining only the fixed or only the drawn interruptions
alongside the rest gives −6.33 or −3.02 points at remaining frequencies.
Dropping any single condition leaves the full gap negative. Without
interruptions, dropping the 138-query speed-change condition leaves
a negative gap too. At the usual settings the tie is at 4.15%.
At B4 with only the other-error ceiling the gap stays negative.

These are descriptive calculations on previously scored queries.
The original intervals cover the original comparisons. Calibration,
risk labels and thresholds remain fixed. See the [study and figure
specification](../research/2026-12-27-engine-weights.md) for all settings,
attainable ranges and limits on target influence.

Final review requested a portable check of the target coverage used
in the bound. The verifier now checks the control and the five cells
with triplet-only answers outside interruptions. Both tables reproduced
byte for byte. No change to calculation or interpretation.
