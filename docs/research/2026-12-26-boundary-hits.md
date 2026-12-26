# Which hits count near the copied edge?

## Method

[1220](../experiments/1220-boundary-hits.md) reuses the
[placement study](2026-12-26-cue-placement.md). Pair the two phases
within family, side, join, index and file. Compare the sides separately.
The 24 s cue starts after 187 or 188 hops of 128 samples at 8 kHz.
A's last 12 s are copied in one cue (`before` means unique first),
its first 12 s in the other (`after`). The reference splice maps to
14.992 or 15.008 s in the query. A plays continuously there. B and C
are the unplayed alternatives. The three joins reuse the same signal.
Removing A changes the index and can change discovery.

We use the existing generator and reference checks and verify every
WAV against 1210. The CLI sees numbered inputs. The probe observes
all fitted candidates without cue, role, boundary or prior answer.
A single worker per CLI keeps the events ordered. We hash the logs
and reports before scoring. For each search check the revision against
the respective catalogue and the paths against its own root. Compare
the rest of each JSON report exactly except query modification time.
Check names, statistics, settings, lengths and levels. Require the
1210 controls and the 1212 summaries restricted to this group.

Follow the chain's line indices and asset through second suppression.
Count empty measurements, suppressed fits and weak survivors separately.
Match remaining fits to segments per asset in stable start order,
including each member of a grouped play. Check all fields, including
both time axes and the union of hit IDs. Only reported segments count.
On each grid a file passes if any one segment passes. Otherwise count
a window shortage if any reaches 240, a hit shortage if any reaches
three windows, both if neither, or no reported alignment. Count a
query once if either relative is confident, a pair once per relative.

Within a fit retain each hit vector index, including repeated postings.
Record query point indices for both ends of each emitted pair by
repeating the core's target iteration and checking anchor and hash.
A posting gives a reference frame, without the original reference
pair identity. Check the residual at the fitted pivot within ±24 frames.
For each grid replay the first longest run in increasing residual order
within two frames and keep lines of at least three hits. Compare exact
sets of selected IDs from the shifted command, including both grids,
and per-window original counts in both commands. Ties within a run
cannot split equal residuals. See [1030](../experiments/1030-fixed-hit-replay.md)
and [ADR 0028](../adr/0028-windows-every-5-s-on-one-search.md).

## Coordinates

Refinement analyses a sample span around the first-pass chain with
10 s margins clipped to the query. At fitted speed s the hop h is
round(128/s). The Hann frame size is round(1024/s) for turntable
playback and 1024 for key lock. With span start b and interpolated
peak p, the stored point frame is p × (h × s / 128). Recover p in
steps of 1/64 and check the forward calculation. The timestamp is
b + p × h in samples. Its STFT frame starts at b + round(p) × h
because interpolation is limited to ±31/64. A frame straddles the
edge only if its start is strictly before it and its exclusive end
strictly after it.

Use the actual floating-point frame f = (b / 8000) × 62.5 + point / s
for floor(f / 625) and floor((f + 312.5) / 625). Keep partial windows.
For the additional grid inspect window 1 when the copy comes last
and window 2 when it comes first. Compare assignment using the
integer STFT start. Record target timestamps inside the nominal copy
and how many winning IDs the original grid also selected. Remove
all hits from straddling anchor frames on the same fit, including
unselected hits, then reselect from the remainder. A surviving line
can use a different run. This checks necessity on fixed alignments
only. A changed waveform could change peaks, pairs and the fits.

Check the nine pairs, six queries and two families on the additional
grid alone before testing the predictions. Record qualifying line
sizes by window before and after the exclusion, including the two
windows next to 15 s. Check the three-window and 240-hit minima
separately. Frame support refers to the central STFT frame. Picking
a peak also compares neighbouring frames up to 12 hops away, and
interpolation uses neighbouring powers.
