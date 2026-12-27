# Session 226 checks

- Confirmed clean `s226-index-updates` at `ab21f06d`, primary
  `work/s226/ACTIVE` and no earlier progress. Read the filtered startup
  records. Keep ACTIVE for integration.
- Use primary `work/s226` (S) for scratch, temp files, target and logs.
  Initial `python3 -B scripts/analysis/space.py 205 work/s226` passed
  from primary master. Allow 45 GiB scratch, 14 GiB RAM, 120 GiB
  for peers and 40 GiB free. Use cached dependencies only.
- Inspect index construction, search and grouping. Determine which
  storage can survive renumbering and changes in the global cutoff.
- Review method and implementation, run scoped checks, commit 1490
  and record REGISTERED before comparisons. Repeat in locked offline
  release mode. Audit controls and evidence, obtain fresh final review,
  retest, replay and record WORK-DONE.

## Before registration

Read decision 24, ADR 0031, 1424–25, 1430–32, 1470–74 and the
watcher and scan exchange studies. Checked the count/fill path, packed
IDs, stable hit ordering, scan policy, both refinement lookup paths
and exact segment grouping. The ordinary client cannot mutate an
index. Use a disposable copy with the adapter and counters in
`index.rs` alone. See [replay](research/index-updates/README.md#replay).

From the assigned checkout set S to primary `work/s226`. The scripts
in S use umask 077, stable Rust 1.99.1, offline Cargo, six build jobs,
two test threads and one search worker. `$S/job` checks 205 GiB
before each command and saves arguments, stdout and timed stderr
with the final status in `NAME.cmd`, `NAME.out` and `NAME.log`.
The first build passed. Clippy in `lint2` rejected items after the
included test module. Moved the include after the helpers. The Rust
checks passed in round 3. `$S/check 4` passed formatting, release
Clippy with warnings denied, nine Rust tests including two from
225, five Python checks and the 17 watcher and 13 exchange tests.
All 44 ran. Source inventory and SHA-256 values matched before and
after the build. No study comparisons yet.

The independent Sol high method review requested query-level witnesses,
failure handling in replay, fuller work accounting and pinned Python
checks. Added a separate instrumented query on each isolated state.
Only the index accessor entries count calls. The search sources stay
byte-identical. The replay now requires successful commands and the
specific fault diagnostic. The audit runs in the verified tree. Count
resizes and both offset passes. A small fixture checks two writes per
survivor. `lint5` caught a helper name collision with 225. Renamed it.
`$S/check 6` passed all checks with ten Rust tests and 35 Python tests.

## Registered comparison

Write the registration commit to `$S/REGISTERED`, then use
`$S/execute first 6`, `$S/execute repeat 6` and `$S/controls first 6`.
The scripts check the revision, source inventory and exits, then
compare the two captures and audits. The negative control requires
exit 1 for the altered capture alone. Run
`$S/job recount python3 -B "$S/recount.py" "$S/first.out"` separately.

Registration `bb18b6c87d072246c5ce36844480f77619e257b0` preceded
the first capture. `$S/job sourcecheck python3 -B "$S/sourcecheck.py" "$S/src6"`
confirmed that removing the appended adapter and three counter calls
restored all 39 core sources byte for byte. The four earlier study
sources also matched. `recount` verified 20 fields, including all
stale counts and copied segments. `$S/job detail python3 -B "$S/detail.py" "$S/first.out"`
checked changed fields and ranked lengths. The fault failed at
`ordered search` as required (`first-reject.log`, exit 1).
Keep both the altered capture and the diagnostic.
Both capture and audit pairs matched with exit 0. Check
`(cd "$S" && sha256sum -c first.sha256 repeat.sha256)`.
See [parity](experiments/1491-index-parity.md) and
[work](experiments/1492-index-work.md).
