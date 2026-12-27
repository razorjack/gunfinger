# Session 223 checks

[Scope and base](brief-223.md). S is primary work/s223. Keep ACTIVE.
Prefix commands with the absolute day runner. Affinity 0–11 shared,
one job at a time, at most eight study workers, 32 GiB RAM. Up to
150 GiB scratch with 30 GiB free afterward. Use umask 077 and
`python3 -B scripts/analysis/space.py 180 "$S"` before large jobs.

- [x] Verify clean branch, master, ACTIVE, affinity and space.
- [x] Check packages and negative fixtures. Review the method, commit
  the registration and write its full revision to S/REGISTERED.
- [x] Run the isolated commands. Distinguish historical builds from
  fresh searches and saved-file checks. Account for all failures.
- [x] Check source numbers, offline draft build, links and markers.
- [x] Obtain independent final review, retest and verify retention.

## Procedure

Use S/job for each log and resource file, with an unused name.
S/pre runs the package tool, checks the failure of versions() outside
Git and runs the synthetic Python tests before creating each isolated
fixture with plain git init. S/locked.py checks the cached crates.
S/isolate exposes only the selected source, system tools, empty home
and per-operation mounts. Build v3 with `cargo build --locked --release
--workspace --target "$(rustc --print host-tuple)" --jobs 8`. Run
`scripts/check-public.sh` on current. Use dedicated tmux sessions
gf223-current and gf223-v2. Check S/NAME.log for EXIT and S/NAME.time,
then S/NAME-out/repeat/control/run.log before recovery. Check space,
REGISTERED, source hashes and affinity at launch. In the namespace run

```sh
python3 -IB scripts/analysis/reproduce_mixing.py --archives-dir /input --out /out/repeat --jobs 8
python3 -IB scripts/analysis/hit_sufficiency.py public /evidence/control
python3 -IB scripts/analysis/check_paired_starts.py --matcher v3 /evidence
```

Mount only one completed run as /evidence for the latter commands.
Use its own package for sufficiency and current for paired starts.
Use v2 for the original. Require exit 1 for the other matcher.
S/inputs.py checks the manifest against the [1440 pin](experiments/1440-paired-check.md)
and all 85 digests on the requested side before copying. Ignore the
unassigned entries. For the historical statistics replay use
`window_statistics.audit` and the runner's sorted JSON serialisation.
Compare with the pinned statistics and the retained bytes.

## Before registration

S/packages1 and packages2 passed seven then eight invented tests.
The first independent Sol high review prompted checks for external
Git metadata, checking the whole requested subset before copying,
a separate writable fixture mount and explicit per-version criteria.
S/mount exposed a missing FFmpeg library lookup. Mount the host
loader cache read-only and require both tools to succeed (mount2).
S/pre1 failed after 82 tests because the verifier assumed its own
directory had a repository parent. Restrict that lookup to export.
S/pre2 passed 82, 85 and 121 tests respectively without skips.
S/cache1 verified 99 locked crate archives. Nine were unavailable.
The builds below checked whether those nine were required on Linux.

## Registered runs

Registration `ff01487366000c9c67ded7398ab4c557b41c0b75` matches
S/REGISTERED. From this checkout use `bash "$S/start" current current`,
then `bash "$S/finish" current v3` after EXIT=0. S/start uses
S/socket-NAME and runs S/job with S/study inside the wrapper. The
runner checks the archive sizes and hashes before extraction.
S/finish checks HEAD, matcher, 34 comparisons, designs and all four
output digests against the v3 package's references in S/fresh.py.
It runs sufficiency and S/pair, changing only the version option for
the failure check. Read NAME-digests, NAME-suff, NAME-good and
NAME-wrong logs. S/keep.py NAME clean rechecks 103 hashes before
and after removing extracted files, renders, inventory, indexes and
build. Use verify instead of clean for a repeat. Keep NAME.sha256.
The second job uses v2 for both arguments after current cleanup.

Both tmux jobs ended EXIT=0. Inner time recorded 46:47.67 and 42:52.89,
peak process RSS 4,891,516 and 4,935,216 KiB respectively, on a shared
host. Scratch after each run was 44 GiB. S/compare.py checked source
differences (compare). S/build.log records the separate historical v3
build. The nine absent crates did not block any Linux command.
S/public.log records formatting, two Clippy passes, 1,159 Rust tests,
14 Node tests and 46 Python tests, no skips. The isolated package had
no data mount. Use the full suite only with access to its inputs.

For replay run `bash "$S/replay" saved` with an unused prefix in place
of saved. It runs S/inputs.py, S/pair and S/statistics-replay separately
for v2 and v3. Each 63-file reader copy and 64-file statistics copy
passed, including the expected failures. Compare saved-vN-good,
saved-vN-wrong and saved-vN-stats logs. S/archives uses the current
package without Git on the two minimal reader copies. All these jobs
use S/job. The two fresh runs used their complete outputs for S/pair.

## Draft checks

S/numbers-before checked 1,506 references before editing. The same
count passed after editing. None checked against the withheld kit.
After restoring the cached install with S/site, use
`bash "$S/retest" 3` with an unused suffix to repeat the 11
package and nine paper tests, number checks, website checks, build
and S/site-check.py. The first run used separate calls. The website
source came from `git archive HEAD:website`, extracted to S/website.
S/site uses the checkout read-only for normal site inputs, the local
npm cache and an isolated network. S/ci.log records
`npm ci --offline --ignore-scripts`. Five unit tests passed with no
skips. No browser, screenshots or remote link checks.

The first static check counted 611 internal links including 249
sections. After adding two shortcuts, links3 checked 613 including
251 sections across 14 pages. All 14 commands before the manual route
were present. Checked both article routes, versions, draft marks,
metadata and the Table 3 link. Keep S/website/dist for the audit.

## Final review and retention

The second independent Sol high review found that hard links inside
Git metadata could pass verification. The disconnected recipe also
omitted rustup's two requested components. Both added tests failed
before the fixes (review-negative). Require a single link for each
regular file in the fixture, including metadata. Install rustfmt and
Clippy before disconnecting. Cargo's offline switch applies to Cargo.
S/exports-final.log confirms identical manifests from new exports.
S/retest with suffix final passed all checks above without skips.

S/cleanup.py rechecked the two 103-file manifests and all four saved
copies before removing those copies, redundant empty cluster files,
build outputs, installed modules and temporary caches. Keep S/website/dist,
the fixtures and archive-only sources, scripts, logs, manifests and
two reduced fresh outputs. S/audit-final.log ended EXIT=0 after cleanup.
Both fresh outputs passed their digests, paired checks and wrong-option
controls again. The retained site passed the link checks. S held 478 MiB.

From the checkout root, with S set and the day wrapper as above,
run `"$S/job" audit-repeat bash "$S/audit" repeat` using an unused
suffix for both names. This needs neither the ZIPs nor the 213 archive.
For a separate historical replay, S/replay recreates both sets of
copies from the permitted archive. Keep ACTIVE for integration.
