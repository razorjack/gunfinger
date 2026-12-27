# Session 221 checks

- Base and scope in the [brief](brief-221.md). Verified clean branch,
  primary `work/s221/ACTIVE`, CPUs 0–11 and 90 GiB free with
  `scripts/analysis/space.py`. Use the day runner for all commands.
  Limit 32 GiB RAM and 60 GiB additional storage with 30 GiB free.
  Keep all logs, target, temp and evidence under primary `work/s221`
  (S). Serial jobs. Eight build jobs, one test thread, one search worker.
- Read filtered startup, watcher proposal, earlier wiring comparisons,
  retrieval aggregates, evaluation rules and current core. A local
  shell expanded an ADR selector before its filter and printed historical
  examples. Keep identifiers out of further output and evidence.
- Keep ACTIVE through integration. Both reviews and registered runs
  are recorded below.

## Before registration

The first independent review requested a simultaneous blend, checks
on actual coverage, a separate count of timing errors and loop aliases,
comparisons holding either extent or index fixed, and physical search
counts. Added these and tests before scoring. The reviewer also reported
historical references in the supplied startup copies.

Logs in S include commands, affinity, resources and exits. `rust1`
and `unit1` passed. `method2` stopped at a Rust array length mismatch
after adding the blend. Included it in the case list. `method3` passed
format, release Clippy with warnings denied, locked offline build,
two Rust tests and 14 Python tests. `public-static` passed workspace
format and both no-default-feature Clippy checks from the public script.
No skips. Restricted runs to the new fixtures. Did not run the broader
fixture suites, private checks or any detection regression.

Use the [registered commands](research/id-watcher/README.md) under the
runner with S exported. The local `$S/job` helper takes a fresh log stem
and command, checks 40 GiB free and times it. Run the probe and verifier
twice and compare both outputs. Stop and record a failure before retry.

## Registered runs

Registration `e107582bcb32b2218e622c0039034502d892b95e` matched
`S/REGISTERED` before measurement. An invalid shell option stopped
a command before the commit. No probe had run. The corrected command
committed the registration and wrote the marker first.
The `capture` and `verify` jobs exited 0 and wrote `capture.jsonl`
and `score.json`. `recount` checked groups, IDs, parity, names and
totals separately. `tables` tabulated the registered score fields.
The `repeat` job used the same release executable. Checked exits
for it, `reverify` and `compare` before removing duplicate outputs.

The repeat, second verification and two byte comparisons exited 0.
[1432](experiments/1432-watcher-index.md) gives both hashes and run
resources. `detail` checked individual fields and cutoff counts from
the retained run. The two verifiers took 1.19 and 1.32 s and peaked at
51,988 and 50,608 KiB. See the [report](research/2026-12-27-id-watcher.md)
and [tabulation](research/id-watcher/tables.py).

`mutations` rejected a missing update, swapped IDs, a missing skipped
hash, a missing copy and a changed control hit count propagated through
both groups and retained raw results. Run `python3 -B "$S/mutations.py"`
with P exported. All mutations are in memory.

## Independent final review and replay

The second independent review requested a reproducible update table,
added-file completeness counts for each index, and a narrower claim
about old evidence. It also reported historical references in a local
source excerpt. The skip-list control applies only to additions. The
cause of changes to old files remains open.

The tabulator now checks the saved score against each captured trial
and reapplies the registered endpoint rule to old and added subsets.
The registered scorer and probe are unchanged. `review-tables` and
`post-review` passed. Checked all 44 rows across both indexes and
families against the report. Formatting, release Clippy, two Rust,
14 verifier and three table tests passed without skips. All five
negative controls failed as intended. Both tabulations matched.

`cleanup` removed the build and redundant outputs after comparison.
`retained` verified both hashes, reproduced the score and final tables
byte for byte and repeated the independent recount, links, report
and mutation checks. All exited 0. Keep the 30 MiB scratch including
`capture.jsonl`, `score.json`, `final-tables`, logs and replay scripts.
No jobs remain. Leave ACTIVE to the integrator.
