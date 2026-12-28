# Session 228 checks

- [x] Verify [scope](brief-228.md), clean checkout, branch, base and
  primary `work/s228/ACTIVE`. Read the filtered startup, publication
  decisions and earlier methods and results through 1482.
- [x] Check the allowlists, provenance substitutions and invented
  failures. Obtain independent read-only method and code review.
  Commit 1500 and record the full revision in S/REGISTERED.
- [x] Verify packages, tests, wrong versions and missing dependencies.
  Repeat the original and corrected studies serially. Check historical
  v3 separately. Compare the two fresh runs individually and together.
- [x] Check engine arithmetic and both CSVs. Build and audit the draft
  offline. Document the mapping, unresolved checks and reader steps.
- [x] Obtain independent final review, repair, retest, replay and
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

## Source and site checks

S/REGISTERED is `9e4dd936`. S/READER is the subsequent export repair
`078a7a3e`. From this checkout use `S=/absolute/path/to/work/s228`
in the primary repository. S/job takes a fresh log name and a command.
S/box uses Bubblewrap with a new network namespace and read-only
sources. Run `python3 -IB "$S/validate.py" sources` to compare with
223. `"$S/final-packages" exported` repeated all four exports. S/post-reader.log and S/controls2.log passed.
S/engine3.log repeated the comparisons on the repaired reader. The
CSV SHA-256 values were

- counts `5f792cf8110f67db4a934e64f99a69093b830cce8e0ac9036556f6ef3b643e02`
- weights `90017adbacd00f4418ad55a58a3648c235b67b0e26f61936dcec0a07017bdec5`.

The command `python3 -IB "$S/site-src.py" linked` selected the tracked
site and required dependencies.
S/site-box ran `npm ci --offline --ignore-scripts`, `npm run build` and
`npm run check`. Five tests passed without skips. S/check-site.py checked
14 pages, 630 local links including 266 anchors, eight drafts, 29 direct
links to other research articles, both new command blocks, the credited
files, article text after stripping comments and withheld downloads.
The local build includes only named repository dependencies. Automatic
links to other checkout paths can differ. No remote or browser checks.

## Running and recovery

S/binaries scheduled the current public fixtures and v3 release build
with two workers in gf228-offline-fixtures. Check S/public.log,
S/historical.log and S/binaries.log. S/serial in gf228-serial-checks
waits for the v2 job. It checks exits, retains the verified nonaudio
files and checks v2 before launching the current job. Each study has
eight workers. Recheck S/serial.log, S/ROLE-launch.log, S/ROLE-study.log,
S/ROLE-pins.log and S/reduce-ROLE.log, then S/read-ROLE.log. Use
`python3 -IB "$S/keep.py" ROLE verify` for retained files. Never launch
a second job over an existing directory. Check S/v3-stats.log and
S/paired.log after the second run.

S/public.log failed five tests because the read-only export also
prevented writes to `work/tests`. S/binaries2 uses a separate writable
fixture mount in gf228-fixture-retry. See S/public2.log and S/binaries2.log.
Two fixture test threads can each launch a command with its own default
worker count. After noticing this, limited the running suite to two
CPUs and kept that limit in S/box for fixture repeats. S/recipe-site.log
rechecked the build and links after clarifying the writable directory.

## Original package

S/public2.log passed 1,159 Rust tests, 14 Node tests and 46 Python
tests without skips. S/historical.log passed the locked v3 release
build. S/v2-launch.log, S/reduce-v2.log and S/read-v2.log exited 0.
The two wrong-matcher logs exited 1 before any counts. S/v2.sha256
covers 104 retained files, including run and search logs. Its SHA-256
is `e6a55a2dd7dc765d84ebc6f653b3b10cc3de9bc04e17ee0e52d6cbcfc0edbd76`.
Scratch fell from 48 GiB to under 4 GiB before the current repeat.

## Interruption

[1504](experiments/1504-interrupted-control.md) records the first
current attempt. The earlier S/serial.log and incomplete current
logs are under S/interrupted. Resume from S/retry-current in
gf228-corrected-retry, S/retry.log and S/current-study.log. Require
the successful resource record, S/current-pins.log and statistics
before reducing the output. Check for VERIFIED in S/retry.log and
the final paired comparison before accepting completion.

## Corrected package

S/retry.log ended VERIFIED and EXIT=0. S/current-study.time has exit
status 0. S/current-pins.log and S/reduce-current.log passed. S/current.sha256
covers 104 retained files and has SHA-256
`1d80c07992a5e7cb7ef0aee3524f8ad2193dc775d28c6e98796053eb306c3912`.
S/read-current.log, S/v3-stats.log and S/paired.log passed. Both
wrong-matcher commands exited 1 with empty standard output as required.
The historical v3 command replays `window_statistics.audit` on current
in a separate namespace and checks both its digest and the saved bytes.

## Retained checks

S/links228.py checks local links added since the base, source and tree
IDs, all four manifests, Python syntax in the packages and both retained
evidence digests. S/check-records.py checks resource records against
exits including the negative controls. S/retained.log verifies both
complete runs before reducing the interrupted control. The earlier
attempt retains 22 nonaudio files with S/interrupted/retained.sha256.
Verify them with `sha256sum -c ../retained.sha256` inside
S/interrupted/control-files, keeping output private.
S/route-help checked all four manifests and command options without
a Git root in the namespace. Each extended command rejected an omitted
`--archives-dir` before creating output.

## Final review

A second independent read-only Sol high review found no issues. It
checked the earlier findings, code, instructions and recorded limits,
without access to the data or scratch. S/reviewed-site.log records
the repeat of five site tests, the build and static audit. The link
counts matched. S/retire-builds.py checked both sets of retained files
and removed disposable builds, temporary exports and caches. Keep
S/site/website/dist and the inputs listed by S/site-reviewed.json.

S/reviewed.log ended EXIT=0. All four fresh exports matched the recorded
manifests. The 19 package, 70 reader and eight engine tests passed.
Both 104-file inventories matched. Both single-run checks, sufficiency,
four expected failures, the paired comparison and the historical v3
statistics replay matched the first outputs. S/reviewed-resources.log
checked the exit and timing records. Scratch retained about 528 MiB.

From the branch root set S to primary `work/s228`. To replay after
cleanup use a new tag for both the log and output directories, e.g.

```sh
umask 077
"$S/job" audit "$S/replay" audit
```

This checks the exports, retained evidence, engine tables and existing
draft build. It requires the cached system tools, Bubblewrap and
Beautiful Soup. No archive reads, new searches or site rebuild.
Keep both verdict paths unchanged and leave ACTIVE for integration.
