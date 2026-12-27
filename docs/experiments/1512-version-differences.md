# 1512. The direction changes within the excerpt

[Plan](1510-version-layers.md), [trace](1511-version-trace.md) and
[run](../session-229-checklist.md#replay). One pair. R is mean correlation
of band dynamics. Agree is within 3 dB after band adjustment. C and Q
are anchored excess on the candidate and query sides. Self compares
the rendered query to the source instead, in the C direction. Inside
uses only the 28 complete seconds between trace endpoints. The first
and last seconds overlap them partly. All rates are % of active cells.

| Speed | R | Agree | C | Q | Self | Inside C / Q |
|---:|---:|---:|---:|---:|---:|---:|
| −8 | .915 | 85.67 | .188 | .142 | .008 | .193 / .132 |
| −5 | .909 | 83.88 | .198 | .110 | .024 | .213 / .119 |
| −3 | .895 | 83.28 | .265 | .172 | .008 | .278 / .185 |
| −1 | .922 | 86.07 | .268 | .140 | .004 | .284 / .129 |
| 0 | .875 | 80.10 | .233 | .186 | 0 | .249 / .167 |
| +1 | .881 | 81.51 | .215 | .211 | 0 | .224 / .201 |
| +3 | .862 | 80.34 | .240 | .188 | 0 | .256 / .201 |

At 0%, all excess counts cells ≥10 dB apart even without an anchor.
[Seconds](1515-version-seconds.md) counts blocks with anchored C excess.

| Seconds | Active | Agree % | All C / Q % | Anchored C / Q | Seconds |
|---|---:|---:|---:|---:|---:|
| 0–10 | 10,076 | 75.6 | 2.878 / 1.588 | 25 / 15 | 5 |
| 10–20 | 10,023 | 80.0 | .898 / 1.247 | 31 / 5 | 6 |
| 20–30 | 7,372 | 86.4 | .176 / .502 | 8 / 31 | 6 |

The primary comparison holds for the first two thirds and fails in
the last. Self had zero throughout at 0%. Every speed has the same
C versus Q ordering by third despite different source endpoints.
The middle third reverses direction if we drop the anchor requirement.
A level difference alone cannot establish a contradiction. See
[controls](1513-version-controls.md) and [interpretation](../research/2026-12-28-version-layers.md).
