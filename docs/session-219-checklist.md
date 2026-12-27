# Session 219 checks

- [x] [Base and scope](brief-219.md), clean checkout, branch, primary
  `work/s219/ACTIVE`, startup, decision 24, ADR 0031, 1400–01, client
  and design. Trace CLI search, saving, grouping, gaps and fixture tests.
- [x] Review the synthetic comparison and rejection tests. Register
  1410 and write its full revision to `REGISTERED` before scoring.
- [x] Run on the unchanged release CLI twice. Check saved observations
  independently and preserve any failure.
- [x] Review conclusions, replay, check links and protected diffs,
  clean regenerable scratch and record `WORK-DONE`. Keep `ACTIVE`.

Primary scratch `work/s219` is private. CPUs 0–9, four build jobs,
at most two search workers, 24 GiB RAM and 45 GiB scratch. Require
75 GiB free before builds and runs to retain 30 GiB. Initially 313 GiB
available. Serial foreground jobs with command, affinity, resources
and exit in each log. No timing comparison. The locked offline release
build in `build.log` passed. Only targeted fixtures apply here.

## Registration

The first independent review identified possible state left between
CLIs, lost diagnostics on interruption, a missing stale-source control
and insufficient checks of grades and single-pass evidence. Isolate
temporary files too, check the shared directory, checkpoint each call,
record binary digests, invalidate one saved stamp and require the
registered counts. The constructed overlap verifies the core policy.
Session 220 still needs to test the choice in the extracted operation.
The release observer compiled with warnings denied (`fixture-build.log`).
Eight initial unit tests passed (`tests.log`).
After review all 11 tests passed, with no skips, and the standalone
Rust format check passed (`registration-tests.log`).

## Comparison

Registered at `8d7c2571525f90d1af8c821809ac5cce611f30c2` before
the two [recipe](research/cli-parity/README.md) runs. Both
`first.log` and `repeat.log` exited 0 with 19 matching pairs each.
The largest recorded resident set among the build and two runs
was 821,404 KiB for the build. No detached jobs.

[1411](experiments/1411-cli-results.md) gives the measured endpoints.
Both evidence files passed `check`. The separate `audit.py` in primary
scratch checked binary and input digests, paired output and the repeat
(`audit.log`, exit 0). Across fresh directories all 15 reports reproduced
after dropping library and query paths, source modification time and
library revision. No fields were removed within pairs. In temporary
copies, increasing both candidate hit totals by one for the recovery,
substituting turntable on both sides for the open gap, and claiming
no replacement after the stale stamp all failed replay as required.
No failed controls or skipped tests. The broad suite, benchmark scans
and regression were outside this fixture assignment.

## Final verification

The second independent review found that replay could accept incomplete
provenance and normalize timing-like text outside known progress lines.
Require the input and binary inventory, decoder paths, digests and core
diagnostics. Limit elapsed-time handling to the known messages.
A changed inode shows replacement without proving atomicity. Both
original captures passed these stricter checks. All 13 checker tests,
formatting and the independent audit passed (`review-tests.log`).
The link check initially kept punctuation in a numbered anchor.
After correcting that local check, all 37 links resolved.

Verified the input hashes and stamps and the last saved reports against
the captures (`verify-files.log`). Kept the two release executables,
captures, logs, checksums and replay scripts. Removed the generated
inputs, stores, indexes, duplicate reports and Cargo build directory.
After cleanup checksums, both replays, the independent audit, the 13
tests, formatting and links passed again (`post-cleanup.log`, exit 0).
