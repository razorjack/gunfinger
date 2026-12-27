# Session 223 checks

[Scope and base](brief-223.md). S is primary work/s223. Keep ACTIVE.
Prefix commands with the absolute day runner. Affinity 0–11 shared,
one job at a time, at most eight study workers, 32 GiB RAM. Up to
150 GiB scratch with 30 GiB free afterward. Use umask 077 and
`python3 -B scripts/analysis/space.py 180 "$S"` before large jobs.

- [x] Verify clean branch, master, ACTIVE, affinity and space.
- [x] Check packages and negative fixtures. Review the method, commit
  the registration and write its full revision to S/REGISTERED.
- [ ] Run the isolated commands. Distinguish historical builds from
  fresh searches and saved-file checks. Account for all failures.
- [ ] Check source numbers, offline draft build, links and markers.
- [ ] Obtain independent final review, retest and verify retention.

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
Check both builds before judging whether those nine matter here.
