# 1572. Sampling live capacity through discovery and fitting

[1570](1570-dense-memory.md), [fixtures and commands](../research/dense-memory/README.md).
See the [request table and limitations](../research/2026-12-29-dense-memory.md).
With native growth, the 1542 sample reached 33,399,300 bytes at one
worker on wide. Even one of the three reached 41,725,956. Both exceed
16 MiB. On skew the sample reached only 12,992,516 and 13,713,412,
yet the one-job discovery worker reached 17,260,993 and the later
fitting worker reached 25,183,560 bytes. A worker estimate based
on the completed window alone misses both fitting and cluster selection.

On wide one part gathered 1,914,624 hits after filtering. One asset
reached 79,776 aligned hits and 79,584 candidate ranges. On skew
483,328 hits reached a part and 241,664 reached one alignment.
A surviving chain led to 563,200 visits and 559,616 accepted fit hits.
Both clean and measured searches kept both confident copies.

On long with one worker, separate capacities reached 131,072 bytes
each for peaks and points, 393,216 for fit hits, 82,176 for merging
the block, 2,592 for merged lines and 1,024 for pending results.
At the measured request peak 141,504 bytes of completed rung outputs
were still live with 131,072 each of points and cached peaks.
The scoped discovery scratch retired before fitting.

For native growth on wide with one worker, adding the previous buffer
at each of the five checked growth sites gives a maximum 39,506,729
bytes across events, against 35,641,385 observed. On skew the figures
are 37,783,704 and 25,200,792. These estimates allow one moving
allocation at a time. See [replacement tests](1573-growth-refusal.md).

The repeat kept both three-job native request peaks on the dense
inputs. The largest wide worker changed from 42,802,725 to 43,851,301
bytes. On normal the three-job peak changed from 594,026 to 596,714.
Workers retain capacities from different rungs and can reach their
peaks at different times. This comparison samples two schedules.
