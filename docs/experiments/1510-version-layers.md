# 1510. Does the wrong file contain a selective excess?

Post hoc study of [1333](1333-development-nas.md) after the correction
[1422](1422-parent-sweeps.md). One pair. No identification rule.
Use the seven linked held-out errors only. Require the corrected report
digest, seed, one start and pair, proper routing and current file metadata.
Render as in the sweep (seek rounded to ms, 44.1 kHz turntable, stereo
128 kb/s MP3, 30 s output). Use the [study](../research/version-layers/src/main.rs)
with the unmodified fitted ladder on one stored record. Compare strongest
fitted result (first on ties), windows, hits and confidence separately.
The skip list changes. Report missing fits. Saved outcomes omit positions. Give projected
source spans and trace endpoints separately. Never infer full-index spans.

Compare each query against the candidate on the fitted line through its
first hit. Compare to its source at known speed as a codec and interpolation
control. Use 8 kHz mono. Per second maximise absolute first-difference
cosine (stride four, ±80 ms), then compare the central 840 ms.
[Measure](../research/version-layers/src/layers.rs) 32 bands of seven bins
from bin 3, 512-sample Hann, hop 128. Subtract each band's median dB
difference over the passage. Also use one gain (median of those medians).
Count cells within 3 dB and excesses ≥10 dB each way where either side
reaches 35 dB below the query's 95th percentile frame maximum (floor −80).
An anchored excess also needs another band in the same four with active
query, agreement within 3 dB there, log-power correlation ≥.6 and both
SDs ≥3 dB that second. Report percentages of active cells and mean
band correlation. These checks cannot identify the cause of an excess.

Primary description at 0% in successive 10 s thirds. Does candidate
anchored excess exceed both the reverse direction and the same direction
in the source control? Check all speeds and sections. At 0% also remove
the render path, disable lag correction, test gain ×.25, two-tap EQ (.6,.4),
circular shift 500 ms and add a 375 ms delayed half-level copy during
the middle third, then reverse roles. Expect the addition to increase
anchored excess on its own side against unchanged flanks and shift to
lower correlation against self. Preserve failures. Project the same 0%
line onto all complete 10 s source blocks outside every query, refitting
band offsets per block. Low agreement there can also mean drift or cuts.
Report within-second coexistence and fit coverage. See the [checklist](../session-229-checklist.md).
