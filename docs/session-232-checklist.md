# Session 232 checks

- Verified the [base and scope](brief-232.md), clean checkout, primary
  `work/s232/ACTIVE`, startup records, decision 24, ADRs 0017–20 and
  0031, library design, 1400, 1420–25, 1430–32, 1470–74, 1490–93,
  226 handoff and packed edit, identification, grouping and worker code.
- Primary `work/s232` is S. The day wrapper in primary
  `work/day-2026-12-29` runs every job with 232 (6–11) and each
  sequential read-only review with 232-review (6–7). See S/start.log.
  Six cores total, 16 GiB RAM and 40 GiB scratch. Initial 125 GiB
  free-space check passed. Repeat before batches. Use S for all logs,
  targets and temporary files. No audio, earlier scratch, shared stores,
  listening, network or unrestricted suites. Locked offline release only.
- Review method and implementation, fix, check, commit and record
  REGISTERED. Run the comparisons, preserve controls and review results.
  Retest, replay, check scope and verdict diffs, record WORK-DONE.
  Leave ACTIVE for integration. See the brief for open questions.

## Method review and registration

The first independent read-only review requested coordinator and inner
loop stops, separate drain counts, broader meter and allocation coverage,
validation of every peak, removal and replacement and binary checks.
Added all six. Count caller computation outside the scoped worker group.
Check rounded frames, including a bad pair followed by a low frame.
Run a denser copy case and observe points, peaks, refinement hits and
merged lines separately. Publication is a return to one caller.

S/job records affinity, command, space check, time and exit line.
Use the absolute day wrapper with 232 from this checkout, then
`$S/job build7 sh docs/research/library-resources/replay.sh $S/reviewed3 check`.
Both builds, rustfmt, client Clippy with warnings denied and seven
release tests passed. Earlier build1 failed test-module ordering.
Builds 5 and 6 stopped on nonunique patch anchors before compiling.
Fixed both and retained the logs. No scores before [1540](experiments/1540-library-resources.md).
