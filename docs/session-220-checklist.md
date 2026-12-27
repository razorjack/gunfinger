# Session 220 checks

- [x] Verify the [base and branch](brief-220.md), clean checkout, primary
  work/s220 (S) and ACTIVE. Linux, affinity 0–11, 32 GiB RAM. Reserve
  150 GiB scratch plus 30 GiB headroom. Check space at S before jobs.
- [x] Review the design and method independently. Commit the registration
  and record its full revision in S/REGISTERED before measurement.
- [ ] Pin scripts and binaries. Run 1410 against the unchanged parent.
- [ ] Verify parent small then NAS. Check each sweep before the five
  scans, calibration, strict comparison and fresh parent snapshot.
- [ ] Extract the operation. Test before grouping and compare a separate
  Rust client with explicit calls. Check the direct CLI pair and full suite.
- [ ] Pin the candidate diff and builds. Repeat both scales against
  the frozen reports and verified parent. Check all non-wall fields.
- [ ] Review independently, verify retained evidence, inspect protected
  diffs, commit locally and leave S/WORK-DONE for integration.

## Plan

Use one method choice for fitted, fitted with shifted grading or single
pass. Pair preparation with that method and derive the report identity
before loading or from the result. Keep the current profile as an input
precondition. Reuse the gap operation with the actual sample ranges
visible to the comparison. Test a constructed conflict on the path
between the first search and grouping. Leave masking on its existing
unshifted rule. Keep the original probes and scoring programs intact.

## Registration

The independent method review added decoder digests, controls for
different-speed suppression, fractional boundaries and grouped coverage,
a sorted progress comparison and checks of other catalogue callers.
The original end-to-end tests cover batches, index reuse and masking.
The 1410 observer calls the old join directly. Neither exercises the
new boundary before grouping. Keep both and test that path separately.

Use the private session runner for every command. S/job checks affinity
and free space, records arguments, resources and exit in S/log. The
first build stopped before Cargo because the toolchain was absent from
PATH. Use the installed stable toolchain directly (base-build-path).
Build with `bash "$S/build" base` and later `candidate`, separate targets.
