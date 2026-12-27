# Session 224 checks

[Scope and base](brief-224.md). Primary scratch S is `work/s224`.
Keep ACTIVE through integration. Use the absolute day runner for
every command. Affinity 0–11 shared, serial jobs, 32 GiB RAM and
60 GiB additional storage with 30 GiB free. The startup check
`python3 scripts/analysis/space.py 90 "$S"` passed. S/job checks
affinity and space and saves the command, resources and exit in S/NAME.log.

- [x] Verify branch, base, clean tree, marker and access. Read the
  earlier checks. The unmodified source check passed 1,506 references
  (numbers-before). It also checks rows, signed gaps, two intervals
  and selected phrases. It does not open run directories.
- [x] Test invented inputs and modified articles. Get an independent
  method review, repair, commit the protocol and write REGISTERED.
- [x] Verify inventories and replay isolated runs. Compare plays
  separately and retain only aggregate results.
- [x] Check the draft, reader route, tests and offline build.
- [x] Independent final review, repairs, replay, retention and sign-off.

## Method review

The independent review found that reversing the population definitions
or relabelling a correction could preserve the checked numbers. Check
those phrases together with the figures. Match the control decisions
by play to the pinned score. The invented gain now reaches both studies
and the intervals. Paired examples and a replacement at equal margins
test the comparison. The first 16 paper tests and then 19 passed,
plus 93 analysis tests (regression). No skips. Manifest planning read
only the two pinned inventories. No evidence scored before registration.

## Replay and recovery

At `ed9998d7` the first v2 run (first-v2) failed in the printed
interval after replay. See [1461](experiments/1461-interval-format.md)
and diagnostic. At `a2b450c2` both isolated checks (second-v2,
second-v3), both expected rejections and the paired starts passed.
The comparison (second-both) stopped at a missing key. The invented
loss reproduced the failure (miss-before), then passed (miss-after).
See [1462](experiments/1462-missing-bands.md) and bands for the
independent count. Neither repair changed a pin or scoring operation.

## Local commands

From the repository root set S to its absolute primary location and
D to the day directory there. Prefix every command with the absolute
day runner. Use a new suffix in place of `audit1` for another run.
Check the retained inventory before writing new logs.

```sh
"$D/run" python3 -IB "$S/keep.py" check
"$D/run" "$S/job" audit-run1 bash "$S/replay" audit1
"$D/run" "$S/job" audit-units1 python3 -B -m unittest discover -s docs/publication/paper -p 'test_check*.py'
"$D/run" "$S/job" audit-fixtures1 bash "$S/fixtures"
"$D/run" "$S/job" audit-source1 python3 -B docs/publication/paper/check_numbers.py
"$D/run" "$S/job" audit-links1 python3 -IB "$S/site-check.py"
"$D/run" "$S/job" audit-docs1 python3 -IB "$S/markdown.py"
```

S/inputs.py pins the 223 manifests before parsing, checks all 103
relative names on each side, excludes 19 logs and verifies 84 regular
unlinked files. Each reader invocation gets fresh read-only copies
of only its required inputs (81 per side, 63 for paired starts).
S/clean.py verifies membership and digests before removing those
copies. The two wrong-version checks must exit 1 without counts.
S/replay stops on unexpected errors. Read the corresponding exit and
stage before retrying. Keep the two original manifests and results
in 223. S/REGISTERED names the protocol commit.

S/site copies the tracked website to S for `ci`, installs with
`npm ci --offline --ignore-scripts` from the local cache, then runs
`check` and `build` separately. Use S/job with `bash "$S/site" ci`
before S/retest to rebuild after cleanup. The Linux namespace has no
external network. Three build attempts lacked read-only inputs for
the hand images and the two bundle script sizes. Adding those mounts
allowed build4 to finish. The first link audit expected a marker
after the personal page link too. Follow the site tests for draft
research links and check the title, status, robots and mark on each
draft page itself. No browser, kit, private suite or release check.

## Results before final review

At `8b12725b`, run-third and all positive reader commands exited 0.
The two wrong-version controls exited 1 as required. The separate
comparison verified the individual changes. See [1463](experiments/1463-article-results.md).
All 21 paper tests, 93 analysis tests and five website unit tests
passed without skips. The source check located 1,509 references.
The static audit (static5) checked 14 pages, 620 local links and
asset references including 257 sections, eight draft pages, 63 links
to other research drafts and five commands. No remote links checked.

## Final review and retention

The second independent review distinguished allowing losses from
observing them. The recipe now reports both quantities for each
version. Check the two table captions as well as their cells. The
new mutations caught missing checks for the original misses and
in-play hits (review-before). All 22 paper tests passed after repair.
Both reviews used Sol high with read-only access and no study inputs.

S/final-task.log covers `bash "$S/task" final`. Both isolated checks,
both paired-start checks and the comparison by query passed. Both
exchanged options failed as required. S/verify.py checked exits and
aggregate results against the previous complete run. The same 93
analysis tests, 1,509 references, five website tests and rendered
checks passed again, including the revised captions and loss counts.
No skips. Keep S/website/dist, logs, scripts, REGISTERED and inventory.
The inventory covers the retained build and replay files. Exclude
the changing session markers ACTIVE and WORK-DONE and the verification
log itself. Use the local commands above before integration.
