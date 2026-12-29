# Session 233 checks

- [x] Check [base](brief-233.md), clean checkout, primary work/s233
  (S), ACTIVE, installed stable Rust, affinity and 210 GiB free.
  Keep ACTIVE for integration. Restrict work to CPUs 0 through 9,
  32 GiB RAM and 150 GiB scratch. Reserve another 60 GiB.
- [x] Independent method review, resolve findings, commit registration
  and record full SHA in S/REGISTERED before scoring.
- [ ] Seal scripts, sources, inputs and locked offline release builds.
  Run the [1410 recipe](research/cli-parity/README.md) twice on the parent.
- [ ] Verify parent small then NAS before editing production.
- [ ] Check deterministic shutdown, progress, retry and the pre-grouping
  join. Compare the candidate CLI and Rust client, run release tests
  and scripts/check.sh. Bind the exact diff and builds.
- [ ] Verify candidate small then NAS. Retain the frozen failures.
- [ ] Fresh independent final review, resolve findings, replay evidence,
  check protected paths, local commits, handoff and WORK-DONE.

For each build and scale under the primary regression lock use a fresh
work directory, check the frozen digests, store revisions and existing
panel, run the checked sweep and inspect every speed and error before
audit and scans. Compare all fields to the sealed 211 and 220 corrections
and verify the fresh parent snapshots. Use both strict flags. Stop on
any unexpected change. Keep reports, receipts and logs in S alone.

## Method review

The independent Sol high review required a frozen parent client capture
and exact sweep checks before scans. [1550](experiments/1550-prepared-cancellation.md)
includes both. Carry the same stop through silent recovery, check long
inner loops and both groupings, and keep internal shutdown separate
from the caller's flag. Join before propagating a panic or a start error.
A start error takes precedence over a racing cancellation. A callback
past its check may finish. Test the second start with a worker in flight.
