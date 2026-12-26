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

## The extra window

**Four hits from two peaks in one frame supplied the third window
in every exception.** The nine query-file pairs came from six
queries in two synthetic families. Both indexes repeated the same
pairs. Three pairs named B and six named C. Each join contributed
three pairs. Repetition across joins, files and indexes does not
give independent examples.

At 3.008 s onset the nominal last half spans [15.008,27.008) s.
Each of the nine pairs had one passing fit, at turntable speed 1.
Analysis started at sample 39,786–39,808 and ended at 283,768–288,000
(exclusive). The 128-sample hop and 1,024-sample frame thus ran
from the fit's own origin. In the deciding window the central frame
started 32–34.75 ms before the splice and ended 93.25–96 ms after it.
Interpolation moved the timestamps by at most 1.5 ms either way.
They fell at 14.97175–14.9775 s, all before the 15 s boundary.
Using the integer frame start would put every one in the same window.

Each anchor paired with both of two target peaks timestamped inside
the copy. The four winning entries in [5,15) were four distinct
query pairs. The run minimum is three **hits**, so two peaks suffice
here. The original grid also selected all four entries but put them
in [10,20). The additional grid separated them from the later hits.
Each fit had equal total hits on the two grids. That equality alone
would not establish which entries both selected.

| Window on additional grid | Winning hits | After excluding crossing frames |
|---|---:|---:|
| [5,15) | 4 | No qualifying line |
| [15,25) | 256–348 | 256–348 |
| [25,35) | 5–58 | 5–58 |
| Total on each fit | 265–410 | 261–406 |

Ranges are across fits. The two later counts stayed unchanged on
each fit. Reselecting from all remaining hits failed the three-window
requirement on all nine while retaining the 240-hit minimum on all
nine. This establishes necessity on those fits. The exclusion did
not rerun discovery, fitting or suppression.

## One hop earlier and the opposite side

Each row represents 72 partial queries and 144 possible B/C pairs.
The last four columns partition the misses on the additional grid.
No pair fell in the hits-only category. A segment with at least
240 hits takes precedence over another segment with three windows
on the same missed file. No relative passed on the original grid.

| A | Copy | Onset (s) | Affected | Pairs | Windows short | Hits short | Both short | Unreported |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Present | Last | 2.992 | 9 | 14 | 89 | 0 | 26 | 15 |
| Present | Last | 3.008 | 6 | 9 | 89 | 0 | 24 | 22 |
| Omitted | Last | 2.992 | 9 | 14 | 91 | 0 | 27 | 12 |
| Omitted | Last | 3.008 | 6 | 9 | 89 | 0 | 26 | 20 |
| Present | First | 2.992 | 0 | 0 | 120 | 0 | 9 | 15 |
| Present | First | 3.008 | 0 | 0 | 119 | 0 | 9 | 16 |
| Omitted | First | 2.992 | 0 | 0 | 122 | 0 | 8 | 14 |
| Omitted | First | 3.008 | 0 | 0 | 121 | 0 | 9 | 14 |

At 2.992 s the last half begins 8 ms before the boundary. All 14
passes in three families again had four hits from two anchors in
one crossing frame in [5,15). The timestamps preceded the splice
by 3.5–36.25 ms. Removing crossing hits left 261–501 hits and two
windows in every case. The later onset retained nine pairs and lost
five to window shortage on both indexes. We pair file outcomes,
without assuming identical fits across searches.

On the other cue the shared half ends at 15.008 s at the later
onset. Even with this nominal opportunity no relative passed.
Unreported means no reported alignment for that file. We cannot
infer zero hits from a missing report segment.

The unchanged count of 89 window shortages with A and the copy last
hides six pairs entering that category and six leaving it. The table
lists every change from 2.992 to 3.008 s. Windows denotes a window
shortage and both denotes a shortage of both windows and hits.

| Earlier → later | Last with A | Last without A | First with A | First without A |
|---|---:|---:|---:|---:|
| Pass → windows | 5 | 5 | 0 | 0 |
| Windows → both | 1 | 2 | 0 | 0 |
| Windows → unreported | 5 | 6 | 2 | 2 |
| Both → unreported | 3 | 3 | 0 | 0 |
| Unreported → windows | 1 | 1 | 1 | 1 |
| Unreported → both | 0 | 0 | 0 | 1 |

## Verification and limits

[Commands](../session-199-checklist.md) and [result](../experiments/1221-boundary-results.md).
All 3,456 reports matched, including controls. Each rule traced
842,173 hit entries across 1,600 fits, all reported. No fitted
candidate was empty, suppressed or below report level. A separate
recount read the winning IDs directly and checked the maxima after
exclusion. The earlier failed prediction about nominal boundaries
stands. The frame covers both sides, but neither a timestamp nor
frame overlap shows which samples contributed the decisive spectral
energy. Neighbouring frames, pair targets and hash collisions also
limit attribution. This diagnostic gives no minimum copy length or
field rate. Leave detection, D1, D7 and validation unchanged.
