# 1513. Timing, coloration and an added part

[1510](1510-version-layers.md), [definitions](1512-version-differences.md)
and [commands](../session-229-checklist.md#replay). Same run at 0%.
Per-band correction gave 100% agreement under quarter gain and
two-tap EQ alone. With the delayed copy in the middle ten seconds,
C / Q reached 1.891 / 0%, then 0 / 2.031% with roles reversed.
Both flanks had 100% agreement. Reversing roles changes the active
floor. At 500 ms displacement, R fell from .994 on self to .001.
Agreement fell to 21.73%, yet C / Q reached .182 / .295%.
Local anchors can occur even under wrong timing.

| Comparison | R | Agree % | First C / Q % | Middle | Last |
|---|---:|---:|---:|---:|---:|
| Pair | .875 | 80.10 | .248 / .149 | .309 / .050 | .109 / .421 |
| Fixed lag | .927 | 86.32 | .225 / .061 | .250 / .030 | .095 / .406 |
| Direct source | .895 | 83.57 | .210 / .140 | .304 / .041 | .137 / .423 |
| One gain | .875 | 74.15 | .264 / .142 | .345 / .051 | .096 / .151 |

Allowing ±80 ms raised mean absolute derivative cosine from .073 to
.288 but **lowered** spectral agreement. Median absolute lag was
1.81 ms. Three seconds moved over 20 ms. Direct source bypasses
the whole stereo render and codec path. The directional pattern holds
under both controls and one gain, with varying size.

The candidate's high-minus-low offset was −3.81 dB versus −.11 on
self. Linear interpolation at non-unit speed damps highs. At six
nonzero speeds self already gives −4.84 to −3.57 dB and the difference
between pair and self offsets is within .21 dB. The EQ control gives
−7.96 dB. These measurements cannot establish a darker rip.
