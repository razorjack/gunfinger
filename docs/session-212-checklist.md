# Session 212 checks

- [x] Reserve primary work/s212 (S) with ACTIVE. Use the same
  work/day-2026-12-26/run-211 wrapper, cores 0–11, offline tools and
  private logs. Check 90 GiB free before starting, including headroom.
- [x] Verify the [registration](experiments/1330-development-regression.md),
  retained builds, unchanged Rust inputs from 422c821d and exact patch.
  Before editing run `bash "$S/verify" base` under the wrapper with
  M the primary root and P its work/s211. Check both sweep audits
  and strict comparisons on the original reports under the regression
  lock. No new draws, renders, scans or changes to the baselines.
- [x] Apply the exact patch and compare the binary diff before commit.
- [x] Recheck both candidate comparisons and the next parent check.
- [x] Verify tests, handoff, protected paths and local commit.

## Verification

The Rust inputs at `a60a8635` match session 211's parent. Use its
[registered comparisons](experiments/1330-development-regression.md)
and both independent reviews of the correction from session 210.
Check `git diff --binary -- crates | cmp - "$P/candidate.patch"`.
The same comparison with `--cached` protects the staged patch.

- `bash "$S/verify" candidate` repeats the four strict comparisons
  on the retained reports with the original candidate executable.
  `bash "$S/verify-build" candidate` repeats them with the new build.
  Both scripts check the seals, 200 JSON checksums and audit output
  against session 211. See S/log, including rebuilt-* for the latter.
  All strict exits and changed report lists matched. Rechecked
  P/verify-runs.py and P/master-scans.py with S set to P under lock.
- `cargo fmt --all --check` passed. S/test runs the 63 release search
  and 11 regression tests. All passed, as did `cargo test --offline
  --locked --release -p gunfinger report:: -- --test-threads=1`
  (nine tests). S/log/build-cli records the offline locked release
  workspace build. S/release.sha pins the copies in work/bin/s212.
- Session 211 ran scripts/check.sh with the same Rust patch. Here
  rerun the 13 checker tests and the Python suite with S/python-check.
  The first run put TMPDIR under the checkout. Two public mix fixtures
  correctly refused to write scores there. Using an isolated temporary
  directory outside the checkout, 810 tests ran with five optional
  skips. See S/log/python-final. Verified that both corrected sweeps
  work in the parent role and report the original error counts.
