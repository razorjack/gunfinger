# Session 187 checks

Clean [base and scope](brief-187.md). S is primary work/s187. Keep
ACTIVE for integration. Batch wrapper run187-189 with argument 187
(187-review for independent reviews), umask 077, CPUs 0–4 and 16–20,
five jobs, 17 GiB RAM and 90 GiB additional disk. Allow 30 GiB headroom.
Run `python3 -B scripts/analysis/space.py 120 "$S"` before large jobs.

- [x] Verify branch, head, status, affinity, access and storage.
- [x] Design the offline repeat and retrospective checks. Can both
  studies run from the reduced sources without archived inventories?
- [x] Run synthetic checks and obtain independent review. Commit
  registration and write the full revision to S/REGISTERED.
- [ ] Repeat from empty scratch, compare the pinned results and
  audit the paired gains, losses and hit selections under both scores.
- [ ] Check the historical denominators from documents alone.
- [ ] Review results independently, recheck, commit and hand off.

## Registered command and recovery

Set ARCHIVES to the directory holding only the three pinned ZIPs and
OUT to an absent directory under S. From the reduced Git checkout run

```sh
python3 -IB scripts/analysis/reproduce_mixing.py --archives-dir "$ARCHIVES" --out "$OUT" --jobs 5
```

[1100](experiments/1100-window-audit.md) uses the [186 source list](session-186-checklist.md#building-the-test-tree)
plus mixing_conditions, mixing_score, hit_sufficiency, reproduce_mixing,
window_statistics and their synthetic tests. Use cached locked dependencies
and a network namespace without external access. Preserve source hashes,
fixture revision, resources and logs under S. Run detached as gf187-repeat-a
on a dedicated socket under S. Inspect S/run.log for the last stage and
exit line, S/resources.log and S/out/repeat/control/run.log before recovery.
Never overwrite a partial run. Compare the three generated plays.json
digests and both score file digests with the permitted 184 outputs.
Keep reports, evidence, comparisons and logs. After verification remove
only the fresh build, redundant sources of audio and generated WAV copies.

Use the synthetic Python suite from scripts/analysis with TMPDIR under S

```sh
python3 -ESB -m unittest test_window_statistics test_hit_sufficiency test_mixing_conditions test_reproduce_public test_unmixdb_window test_public_rescues test_fixed_hit_replay
```

All 80 passed in S/tests1.log. Keep scripts/check.sh for authorised
private integration. No detection change or set scan.

Independent high-effort Sol review before registration prompted checks
of both selections against the surviving IDs, restored entries, separate
hit and window sufficiency, both primary interval populations and a
reference environment in the [recipe](research/2026-12-26-repeat-mixing.md).
All 82 synthetic tests passed after review (S/tests2.log).
