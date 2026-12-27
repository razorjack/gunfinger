# Session 213 checks

[Scope and base](brief-213.md). S is primary work/s213. Keep ACTIVE
through integration. Use the assigned day wrapper for every command
and review, CPUs 0–11 shared, 32 GiB RAM, 155 GiB additional storage,
umask 077. Keep 30 GiB free. Check with
`python3 -B scripts/analysis/space.py 185 "$S"` before large jobs.

- [x] Verify clean assigned branch, master, ACTIVE, affinity and space.
- [x] Review the method and synthetic tests. Commit 1350 and write
  the full revision alone to S/REGISTERED before scoring.
- [ ] Run the historical command on the corrected checkout. Diagnose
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
