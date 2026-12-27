# 1481. Different columns for sampled and selected thresholds

The [registered check](1480-engine-check.md) stopped at the first
sampled development threshold that coincided with a chosen rule
(article1, exit 1). The aggregate stores the union of both classes
(`wrong`) for selected thresholds only. All eight coincident rows
have four rates on the sampled curve and five on the selected row.
The shared fields agree.

Compare the four shared fields at coincident thresholds and still
use all five selected rates to constrain hours. Add tests for an
absent union and disagreement in a shared column. No change to either
ceiling, the choice of thresholds or the endpoints. Repeat from the
beginning.
