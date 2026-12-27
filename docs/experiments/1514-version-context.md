# 1514. The larger differences lie outside this query

[1510](1510-version-layers.md), [definitions](1512-version-differences.md)
and [commands](../session-229-checklist.md#replay). Project the 0% line
in both directions. Exclude every 10 s source block touching any
rendered interval and every projection that runs outside the file.
The 25 complete blocks cover source seconds 10–50 and 100–310.
Each has its own offsets and active floor. Pooling cells gives 39.55%
agreement and .526 / .291% anchored excess C / Q. Mean R is .457.
The following blocks illustrate the transition. Times are local to the
source. The largest C percentage was selected after measurement.

| Start (s) | R | Agree % | C / Q % | Median absolute lag (ms) |
|---:|---:|---:|---:|---:|
| 100 | .902 | 86.26 | .138 / .055 | 2.69 |
| 110 | .958 | 83.05 | .509 / .015 | .81 |
| 120 | .670 | 45.23 | .924 / .304 | 2.75 |
| 130 | .686 | 51.55 | 2.099 / .053 | 3.75 |
| 140 | .627 | 46.74 | 1.494 / .163 | 2.38 |
| 150 | .537 | 37.94 | 1.306 / .614 | 7.31 |
| 250 | .005 | 15.83 | .165 / .097 | 57.00 |

At 130–140 s the candidate has 158 anchored excess cells against four
in the source among 7,528 active cells. The line projects this interval
to 135.69–146.13 s. This difference is consistent with extra material,
though the lower correlation also allows arrangement or timing changes.
By 250 s agreement with the projected line is poor. A cut, drift or
a different passage could explain it. No alternate alignment search.
No outside block can supply evidence about a version heard only in
the original 30 s query.
