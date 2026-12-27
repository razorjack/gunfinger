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
- [ ] Compare both studies, both searches and both index conditions
  by play, independently check the differences and verify retention.
- [ ] Obtain an independent final review and recheck before handoff.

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
