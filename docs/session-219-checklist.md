# Session 219 checks

- [x] [Base and scope](brief-219.md), clean checkout, branch, primary
  `work/s219/ACTIVE`, startup, decision 24, ADR 0031, 1400–01, client
  and design. Trace CLI search, saving, grouping, gaps and fixture tests.
- [x] Review the synthetic comparison and rejection tests. Register
  1410 and write its full revision to `REGISTERED` before scoring.
- [ ] Run on the unchanged release CLI twice. Check saved observations
  independently and preserve any failure.
- [ ] Review conclusions, replay, check links and protected diffs,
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
