# 1330. Does direct window assignment change development answers?

Repeat [1321](1321-anchor-correction.md) under [decision 5](../decisions-queue.md#decided).
Parent `422c821dde4ae9a911961af69ca584a20e815b47`, Linux release.
Apply only the registered patch from primary work/s210, SHA-256
`bcd604604a06daec858366d10a486b9ef4cdcee443172396bf4c3caf6d110456`.
Keep the patch outside Git. See [commands](../session-211-checklist.md).

Compare small then NAS on the parent before applying the correction.
Repeat on the candidate. Verify 0971's frozen December 15 inputs,
the parent sweep byte for byte, and all 720 ordered seed 2026 questions
(80 files in 79 clusters) per scale with `development_sweep.py`.
Pin the checker and release builds before use. Inspect every sweep.
Require at least 57/60 recalled at each speed within ±5% and no wrong
answers. For development regression alone permit a failed NAS sweep
if its confident errors are a submultiset of the frozen query and file
pairs. Expect all seven errors on one pair. Record disappearances and
changed fits. Stop for new errors, unverifiable inputs or low recall.

Run the five standard scans and calibration where eligible. Require
no confident file or credit gains or losses, no omitted slots credited,
no scan errors and at least 80% of available references on full scans.
Check 240 hits in three windows unchanged. Compare with frozen reports
and the fresh parent using `regress --no-rerun --strict`. Account for
all non-wall fields, including weak evidence, timing, order and scores.
Report every strict failure even if explained. No tuning or reruns.
These are reused inputs. A failure remains a failure. No adoption.

SHA-256 of the checker, parent harness and S/method.sha respectively

`3519211bfb987a83a248da43e25cc4df362bf03ceef81a149c6bb6169ba2a382`
`6361105896b0ff9d804d582bd033bd65bf6dff2ae13f1138cbbfc944c25564c4`
`1be30e0f04b38a60781bf430e2b7eda2b534912c93c07191963103f1beabe4ac`
