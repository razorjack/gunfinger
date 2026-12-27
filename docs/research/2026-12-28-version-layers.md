# Why one wrong file passed at seven speeds

In the one-record traces, matching peak pairs span nearly 30 seconds.
The turntable ladder follows the change in speed. After
accounting for the query speed, the candidate runs through about
1.045 seconds for each source second. All seven saved fits clear
240 hits in three windows. Their common source and start make this
**one error repeated seven ways**. All seven still count.

## What the matcher could observe

[The trace](../experiments/1511-version-trace.md) uses just the query
and one candidate's stored peaks. The first pass finds an alignment
in all three windows. Refinement counts aligned hits again at the
fitted speed. Unmatched peaks do not subtract from that count.
Using only one file changes which posting lists the first pass skips,
so these times cannot recover the original search positions exactly.

With access to the candidate audio as well, we can compare local changes
in band power with the query. In [the 0% comparison](../experiments/1512-version-differences.md),
80% of active cells agree within 3 dB after allowing for stable spectral
differences. In [17 of 30 seconds](../experiments/1515-version-seconds.md) the
candidate has at least one cell with 10 dB or more excess energy and
a nearby band tracking the query. In those seconds agreement ranges
from 43.2% to 92.6%. In the middle ten seconds we count 31 such
cells against five in the other direction. In the last ten the counts
reverse to eight against 31. The same ordering recurs at every speed.

That is consistent with a local addition. It falls short of a selective
contradiction that could rule out the candidate. A missing peak can
reflect the peak picker, a quieter band or masking. A strong energy
difference with nearby support is more specific, but timing alone
can produce it. A nearby band's agreement does not prove equal EQ
or visibility in the measured band. Overlapping frames share samples.
A sustained extra part can also disappear into the estimated band
offsets. [The controls](../experiments/1513-version-controls.md) show
both the response to an added part and the effect of poor alignment.
The apparent high-frequency loss is confounded by interpolation.
We cannot attribute these differences to a voice, a particular edit,
a mastering process or a rip.

## What needs both files

Only the diagnostic knows how the source was rendered. It can compare
against the source directly and extend the line beyond the query.
[The largest later excess](../experiments/1514-version-context.md)
is outside all seven excerpts. The matcher cannot use those later
differences to identify the version in the supplied audio. The shared
passage is informative even when the file name is wrong (D7 and D24).

For listening locally, compare source **1:09.28–1:19.28** with
candidate **1:12.25–1:22.70** inside the query. Outside it compare
**2:10–2:20** with **2:15.69–2:26.13**. These are projections.
Identifying what is audible requires listening.

## Limits

[0990](../experiments/0990-version-order.md) shows that even order
can survive an edit. [1001](../experiments/1001-version-results.md)
lost correct names under a waveform requirement. The October
[verification study](2026-10-16-version-verification.md) distinguishes
support, missing material and masking. Here the nearby-band check is
a diagnostic only. [1173](../experiments/1173-spectral-results.md)
did not establish a general gain from spectral contrast either.

A separate, authorised study would need independent recording families,
known additions and unchanged versions under level, EQ, compression,
timing and blend changes. Freeze comparisons before measuring them.
Evaluate by family with the played version absent and present, counting
both wrong files and correct names lost. This case cannot establish
a threshold or estimate accuracy. D5 and the tracklist stay unchanged.
