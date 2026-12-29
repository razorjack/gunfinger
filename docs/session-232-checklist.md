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

## Registered runs

Recorded `e443860daf3cced0ca82d06180c07601174d91b0` alone in
S/REGISTERED before measurement. With the same prefix as build7,
use `$S/job first sh docs/research/library-resources/replay.sh $S/reviewed3 capture first`
and substitute repeat for both occurrences of first. See S/first.log,
S/repeat.log, S/reviewed3/{sources,binaries}.sha and the two capture
directories under S/reviewed3. A failed weak clock control must exit 1
with the ordered capture error. Keep it alongside the passing run.
Both jobs exited 0 with negative exit 1. With the same prefix,
`$S/job recount python3 $S/recount.py $S/reviewed3/first $S/reviewed3/repeat`
checked complete bytes and recounted [1541](experiments/1541-resource-parity.md)
and [1542](experiments/1542-resource-drain.md). See S/recount.log.

## Final review

A second independent read-only review found three untested schedules.
[1543](experiments/1543-resource-lifetime.md) records the fixes and
extra tests. With the build7 prefix use
`$S/job build8 env CARGO_TARGET_DIR=$S/target-final sh docs/research/library-resources/replay.sh $S/final check`.
This uses a fresh target and regenerated sources. Keep the original
registration and runs intact.
The fresh build, client Clippy, rustfmt and all ten scoped release
tests passed. Revised code at `fad25f49`. To replay in this session
set S to primary `work/s232` and R to the absolute path of the primary
`work/day-2026-12-29/run`. Use fresh names for jobs and directories.
The commands below name the retained runs. Recount alone suffices to
verify the saved outputs. Run each command from this checkout.

```sh
L=docs/research/library-resources
"$R" 232 "$S/job" final-first sh "$L/replay.sh" "$S/final" capture first
"$R" 232 "$S/job" final-repeat sh "$L/replay.sh" "$S/final" capture repeat
"$R" 232 "$S/job" final-recount python3 "$S/recount.py" \
    "$S/reviewed3/first" "$S/reviewed3/repeat" "$S/final/first" "$S/final/repeat"
```

S/job refuses to overwrite a log. The fresh sources, executable digests,
binaries and both captures are in S/final. Keep S/REGISTERED pinned
to 1540. Leave ACTIVE and the checkout for the integration audit.
Both revised runs and the four-way recount exited 0. Both negative
comparisons exited 1 as required. The complete captures and summaries
matched the registered bytes. Verified the final source and binary
inventories again, all new links, the changed paths and empty verdict
diffs. Scratch occupied 499 MiB. No further jobs or reviews pending.
