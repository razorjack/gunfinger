# 1571. Clean and measured answers on constructed indexes

[Registration](1570-dense-memory.md), [replay](../research/dense-memory/README.md#replay).
Five dependent queries from one noise sequence. Each capture builds
five indexes, runs prepared identification, then checks explicit traces
and grouping. Measured builds also repeat the prepared call separately
to inspect all detections immediately before grouping.

| Query | Postings | Skipped lists | Longest retained | Outcome |
| --- | ---: | ---: | ---: | --- |
| Normal | 4,420 | 7 | 3 | Confident pair, weak third |
| Long | 12,080 | 16 | 2 | Confident, 164 completed parts |
| Gap | 1,362 | 1 | 1 | Possible, 41 more rungs without callbacks |
| Wide | 1,919,232 | 1 | 2,304 | No chain |
| Skew | 1,129,472 | 1 | 1,024 | Confident pair |

The packed layout is unchanged. Four bytes per posting plus 8,388,612
bytes of offsets give 8.37 to 6,163.04 logical bytes per posting.
Three run modes across two builds matched byte for byte at one and
three workers in the first run. The same measured executable handled
native and budget growth. Every capture included five confident detections, one possible
and one weak before grouping. Gap recovery searched samples 0..240000.
The negative controls rejected a one-bit weak source end change and
a missing part growth event. See [capacity](1572-dense-capacity.md).

Fresh processes and regenerated inputs reproduced the complete bytes,
including all fit work counts on the measured paths. All twelve answer
files have SHA-256
`c814ebf4c740e48ae1512ec57bcd9e9025958ad0bdbc0da90cbda0f7f95af868`.
Both faults were rejected again. The two full commands took 116.14
and 115.26 seconds with maximum RSS 208,344 and 211,592 KiB on a
shared host. These include index builds and diagnostic work.
