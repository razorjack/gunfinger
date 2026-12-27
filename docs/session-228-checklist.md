# Session 228 checks

- [x] Verify [scope](brief-228.md), clean checkout, branch, base and
  primary `work/s228/ACTIVE`. Read the filtered startup, publication
  decisions and earlier methods and results through 1482.
- [x] Check the allowlists, provenance substitutions and invented
  failures. Obtain independent read-only method and code review.
  Commit 1500 and record the full revision in S/REGISTERED.
- [ ] Verify packages, tests, wrong versions and missing dependencies.
  Repeat the original and corrected studies serially. Check historical
  v3 separately. Compare the two fresh runs individually and together.
- [ ] Check engine arithmetic and both CSVs. Build and audit the draft
  offline. Document the mapping, unresolved checks and reader steps.
- [ ] Obtain independent final review, repair, retest, replay and
  inspect both verdict diffs before handoff. Leave ACTIVE for integration.

S is primary `work/s228`. Initial `python3 -B scripts/analysis/space.py
205 work/s228` passed on the destination. Reserve 90 GiB scratch and
16 GiB RAM. Recheck for other workers' 75 GiB, our remaining allowance
and 40 GiB free at launch. Use eight workers or fewer. Retire only
our own disposable builds and generated inputs after checking evidence.
Shared timings are for recovery alone.

## Procedure

Use `python3 -IB scripts/analysis/research_package.py export ROLE DIR`
and `verify ROLE DIR` with the same trusted tools. Use fresh directories.
Run the [registered checks](experiments/1500-research-packages.md)
in network-isolated namespaces with only the package, system tools,
local cached dependencies, per-command scratch and named inputs.
Use `scripts/check-public.sh` on current, then the offline
`scripts/analysis/reproduce_mixing.py --archives-dir /archives --out
/out/repeat --jobs 8` per selected runner. Check
`scripts/analysis/hit_sufficiency.py public /run/control`. Retain
only reports, logs, manifests and other nonaudio evidence for replay.
From reader use `check_paired_starts.py /run --matcher VERSION` and
`docs/publication/paper/check_results.py` with each option separately,
then together. Follow [227](session-227-checklist.md#offline-comparison)
for the aggregate and both CSVs. Exclude source checks that would read
unassigned historical evidence. Keep S/NAME.log with exit and S/NAME.time.

## Before registration

The first Sol high review found three gaps. Record the six modules
moved from current to reader. In that export require a pinned digest
for the matcher even when a Git ID would satisfy the original checker.
Adapt the two invented fixture revisions. Reject executable files
without owner execute permission, including 0610. S/tests3.log covers
18 packaging and 70 isolated reader tests and the recipe order.
The all-target Cargo probe lacked a Windows crate. Host-only metadata
passed. FFmpeg needed the system library paths and cargo fmt required
`--version`. S/sandbox through sandbox4 record the attempts.

## Reader repair

S/pre.log compared the runner exports with 223. S/controls.log checked
six expected failures. The historical repeat started in gf228-v2-repeat
with S/launch v2, S/v2-launch.log and S/v2-study.log. Verify the last
exit in each. S/engine1.log could not mount into a read-only directory.
S/engine2.log passed with an independent reader copy and separate
verified input. Site builds 1 and 2 lacked the home illustrations and
linked checker files. Build 3 passed. The reader still included internal
article comments. [1501](experiments/1501-reader-sources.md) records
the repair. S/tests4.log passed 19 package and 70 reader tests.
