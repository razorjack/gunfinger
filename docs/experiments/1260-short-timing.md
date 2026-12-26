# 1260. Does a one-window delay change confident names on 15 s cues?

Freeze [runner](../../scripts/analysis/short_timing.py), [scorer](../../scripts/analysis/short_score.py),
[fit checks](../../scripts/analysis/short_fits.py) and [commands](../session-203-checklist.md).
Use [1150](1150-shared-signals.md) families 192000–192023 only.
Replay all 60 originals per family. For all 30 short queries add 10 s
of tail padding. Compare this early placement separately with 1150.
Within 33 s move the unchanged cue 80,000 samples later. Repeat with
both onsets increased by 64 samples. Never change the references.

**Primary.** With A indexed and shifted, at the original phase, predict
at least one A gain or loss in the 288 partial pairs. Predict the
[1250](1250-period-translation.md) frame control restores the early
winning hits and decision on more than half of all such changes.
Require both. No changes fails both. Separately predict more net A
losses on delays from aligned than from half-hop starts, comparing
the same 288 cues across phases. Report each phase and side too.

Compare confident file sets from separate release searches with
and without A, default and shifted. Count gains, losses, blanks,
co-reports, substitutions, newly affected and cleared queries, copy
additions, drops and swaps. Split by side, join, onset and family
coverage. Keep compatible names on fully shared queries separate.
Reconcile all changes against the trace. Distinguish missing chains,
suppression and floor from hit and window shortfalls. Compare local
crossings with report changes. Require both fits reported, equivalent
alignments, changed then restored phase, silent margins and matching
winners within each translated window for attribution. Repeat only
the existing local measurement. Never feed it into a report.

Check samples, substitution, reference offsets, digests, membership,
settings, levels, first-grid evidence and exact historical segment
replay. Require ≥46/48 clean historical 24 s unshared cuts per rule
with A. Include all short unshared, unrelated and identical controls.
Forbid unrelated names anywhere. Stop on integrity or control failure.
Preserve failures and record mechanical repairs before resuming.
No exclusions, new draws, variants, tuning, policy or field inference.
