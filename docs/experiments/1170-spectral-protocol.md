# 1170. Does contrast on a frozen fit add clean short plays?

Development only. [Protocol](../research/2026-12-26-spectral-protocol.md)
and [commands](../session-194-checklist.md). Commit before either stage.

1. Audit the known exploratory ceiling on all 936 long fades at 15 s
   from [1081](1081-mixing-results.md). Search each native query again
   with the product shifted option B and original spans. Verify saved
   vectors, winners and alignments. Count creditable B misses after
   all vetoes before scoring. Stop below 47, on failure to reproduce
   385 or on any unresolved discrepancy. No spectral scores here.
2. Only on success, use one fixed development batch. 60 targets from
   the same 117, one passage and context each, two background levels
   and two phases, balanced speeds. Compare B plus projected power
   contrast T with B on all 240 primary plays. Keep native default L.
   Repeat with sources omitted and with synthetic alternatives sharing
   8, 10, 12 and 15 s, each with and without sources. Ten 57-file
   catalogues per group. No tuning or subsequent draws.

Use one-to-one exact-file IoU ≥0.30. Clean requires no unmatched
assertion. Freeze proposals before scores and truth. For each of T,
strict peaks and hit count, require strictly more than the highest
unsafe eligible score across the entire matrix or zero, whichever
is higher. Count any new call on indistinguishable cues as unsafe.
Verify combined decisions. Report baseline errors and added events.

Stop unless T gains ≥12 clean primary plays, exceeds the strict
control, needs a positive outer probe without a strict maximum on
at least one such gain and preserves baseline credit at zero new
errors. Require an eligible partial copy with its source omitted. Compare hits without selection.
Stop on broken identity, replay, generator, blindness or checks.
Document mechanical repairs separately. No efficacy-driven retries.
This tests attainable gain on a selected sample, with repeated
sources and generated copies. No calibration, confirmation, field
rate, release or change of rule.
