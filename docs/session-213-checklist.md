# Session 213 checks

[Scope and base](brief-213.md). S is primary work/s213. Keep ACTIVE
through integration. Use the assigned day wrapper for every command
and review, CPUs 0–11 shared, 32 GiB RAM, 155 GiB additional storage,
umask 077. Keep 30 GiB free. Check with
`python3 -B scripts/analysis/space.py 185 "$S"` before large jobs.

- [x] Verify clean assigned branch, master, ACTIVE, affinity and space.
- [x] Review the method and synthetic tests. Commit 1350 and write
  the full revision alone to S/REGISTERED before scoring.
- [x] Run the historical command on the corrected checkout. Diagnose
  any failure separately. Recheck all applicable commands end to end.
- [x] Compare both studies, both searches and both index conditions
  by play, independently check the differences and verify retention.
- [x] Obtain an independent final review and recheck before handoff.

## Commands and recovery

Build an isolated reduced checkout as in [187](session-187-checklist.md)
with the 186 fixture substitutions. Use cached locked crates and an
empty home. Expose only the three pinned names from work/s176/input as
read-only files under /input in the offline job. From the reduced root

```sh
python3 -IB scripts/analysis/reproduce_mixing.py --archives-dir /input --out /out/repeat --jobs 8
```

This invokes reproduce_public.py on /out/repeat/control. Run the
standalone public hit_sufficiency.py check on that directory too.
Use dedicated tmux jobs gf213-<step>, S/<step>.log ending EXIT=n
and S/<step>.time. Check registration, affinity, source hashes and
space inside the job. Inspect the failed stage and preserve partial
outputs. Use new destinations on retry. Do not retry a digest
difference as a transient error.

From scripts/analysis run the 187 synthetic suite plus test_window_repeat.
Use scripts/check-public.sh on the isolated export without archives.
Keep full checks for assignments with access to the required inputs.

Independent Sol high method review prompted a separate diagnostic
route if historical output assertions block later stages, both
standalone recounts, explicit credit validation and comparison of
fields only for unique same-file detections. Measure possible losses
after event merging without assuming the two scores agree.

Registration `506145c56058a023b9c620a54c152e61bc751142` matches
S/REGISTERED. S/export.py initially miscounted the export and then
omitted the new comparison modules. Fixed the list before scoring.
S/export3.log and S/isolated2.log record the corrected 234 files and
89 passing tests. The synthetic download test mocks the connection.
S/locked.py checks local crate archives. S/isolate uses Bubblewrap
with a read-only checkout, empty home and no external network.
S/launch runs S/job on the private S/socket. The historical repeat
started in gf213-historical at the registered revision. Check
S/historical.log, S/historical.time and S/out/repeat/control/run.log.

S/historical.log ended EXIT=1 on the paired margin in 1351.
S/diagnostic.py copied only the allowlisted Python modules to
S/out/diagnostic. S/out/diagnose stopped on strict retention
(S/diagnostic.log EXIT=1). S/ctrl.log records all differences
from S/control.py before the next run. S/out/diagnose2 uses
the observed strict count and interval and reads a diagnostic
summary outside the failed control. S/diagnostic2.log records
the control rescore, three batches and result. Keep the failed
control without a summary. All resource logs for Bubblewrap jobs
measure the outer process only. They omit the inner peak RSS.

S/diagnostic2.log ended EXIT=0. S/files.log compares the historical
pins. S/analyse ran S/audit.py with the diagnostic version recorded
separately, window_repeat.py on 187 and the diagnostic output, and
S/independent.py on those results and 184. S/audit.log, S/pairs.log
and S/independent.log ended EXIT=0. S/mechanism.log and S/mechanism2.log
trace the changed decisions. S/tests4.log records 95 passing tests.

## Corrected command

At `35ba5311` S/export.py wrote 234 files to S/export.
S/export.sha256 has SHA-256
`fb63e5013efb0bb9b6441d8046b4f0099bff7a5a2f1590fe14599db5adc5cf10`.
The reduced Git revision is `9122297f17940cf3ddbe15b9a1322116a27571a3`.
S/isolated3.log records 95 tests without archives. In gf213-final
repeat the registered command with `--out /out/final`. S/final.log
ended EXIT=0. S/final.time recorded 42:59.93 on a shared host.
Scratch reached 88 GiB during the repeat. No performance inference.

S/verify ran the following checks serially. S/verification.log and
each step's log ended EXIT=0.

- S/pairs-final.log ran the paired tool on 187 and S/out/final.
  Both files match the diagnostic analysis exactly. S/independent-final.log
  checked all decisions, event spans, unique detection fields, native
  bands and the fixed-fit results. S/compare-final.log compares files and
  S/other.log counts changes by phase and gives interval endpoints.
- S/sufficiency.log and S/historical-sufficiency.log ran
  `python3 -IB scripts/analysis/hit_sufficiency.py public CONTROL`
  for S/out/final/control and the 187 control respectively.
  S/intervals.py from 187 verified 26 exact empirical laws by their
  tail masses. S/recheck.py repeated summary and statistics checks
  for both matchers, including rejection of exchanged expectations.
- S/public.log ran scripts/check-public.sh on the isolated export.
  Formatting, both Clippy checks, 1,156 Rust, 14 Node and 46 Python
  tests passed without skips. The 95 targeted tests include those 46.
  No full suite, site build or access to the other inputs.

## Retention

S/retain.py copied the 187 designs, truth, reports, vectors and
aggregates under S/before. S/retained.sha256 covers both runs and
the two paired files. S/cleanup.py removed the session's extracted
and rendered audio, libraries, builds, scratch crate cache, temporary
fixtures, redundant export sources and duplicate comparison files.
Keep the failed output, diagnostic logs, export, original registration
and final comparison. Use S/replay from the checkout to check all
174 hashes and regenerate both paired files without audio.
S/replay-log.log ended EXIT=0 after cleanup. The 12,636 paired rows
and aggregate summary matched byte for byte. S occupied 812 MiB.

## Final review

The second independent Sol high review identified two verification
gaps. The comparison now requires the original and corrected control
score digests in that order before creating output. The recipe now
distinguishes the standalone aggregate checks from the sufficiency
and extended commands that check exact score bytes. The offline
runner and scorers tested at `35ba5311` are unchanged.

S/tests5.log records 96 targeted tests without skips. S/reject-runs.log
records rejection of reversed and repeated inputs on the retained
runs. S/post-review.log records a second successful S/replay after
the new input checks. Export S as the absolute primary work/s213
path before invoking S/replay from the repository root.
