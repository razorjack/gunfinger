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
- Next check the probe and verifier, obtain independent method review,
  register, run, replay and get independent final review. Keep ACTIVE.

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
