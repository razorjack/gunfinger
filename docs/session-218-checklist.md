# Session 218 checks

- [x] [Brief and base](brief-218.md), clean assigned branch, primary
  `work/s218/ACTIVE`, filtered startup and 1381. Keep the marker.
  The session runner restricts all work to cores 0–11. Run serially,
  at most 12 cores total, 32 GiB RAM and 60 GiB scratch. Require 90 GiB
  free before builds and runs including 30 GiB headroom. Started with
  312 GiB available. Use private `work/s218/` for the external package,
  home, temporary files, stores, build targets and `logs/`.
- [x] Trace the CLI and core. Review method and consumer before registration.
- [x] Commit 1400 and write the full revision to `REGISTERED` before scoring.
- [x] Compare the generated cases, check the design against alternatives
  and record the consultation separately.
- [x] Verify the evidence, links, portable fixtures and final review.
  Check both verdict diffs, commit locally and leave `WORK-DONE`.

## Registration

The first review prompted independent clock checks, settings checks,
per-report failures, scratch guards and a common toolchain. The positive
tests native playback only. Using the [recipe](research/libgunfinger-probe/README.md)
with Rust 1.99.1 and FFmpeg 9.0.3 on Linux, `logs/unit` and `logs/build`
passed before review. `logs/unit2` (three tests) and `logs/build2`
passed after revision with package directory `reviewed`. Both builds preceded the searches.

## Comparison

An initial commit attempt under the isolated build home found no Git
identity. Used the configured identity outside the build environment.
Registered `0a3ed7492b3803d2e9ef7ccd91e1063fc2129c83` before scoring.
The recipe's two runs and row comparison exited 0 (`logs/first`,
`logs/repeat`, `logs/equal`). The maximum resident sizes reported by
GNU time on the two runs were 72,888 and 73,196 KiB. These figures
do not sum overlapping processes or measure a large index.

`scripts/check-public.sh` exited 0 (`logs/public`, 1,773,968 KiB
maximum resident size, 1,156 Rust and 46 Python tests). The foreground
suite took 21 minutes, longer than expected. Allow a detached session
for a future run. The full suite needs inputs outside this assignment.
All 14 Node tests passed. No skips reported. The design review narrowed
the proposal to orchestration and exposed the gap control limitation.
The feasibility note separates future snapshot and resource contracts
from the extraction. Test additions with the full skip set separately.

## Signoff

All three reviews finished in sequence. The final review caught the
explicit confident-first join in gap playback. The design now specifies
a distinguishing test, actual searched sample count, source stability
check and ownership of reservations after return. No change to 1400.

Removed regenerable builds, packages, test temporaries, WAV files,
stores and caches. Kept the probe lock, binary digests, reviews and
logs alongside both sets of rows and reports. After cleanup both
`check` commands, `cmp` and the three tests passed (`logs/replay1`
through `logs/replay4`). Checked all 48 new link occurrences including
anchors. Leave integration and retirement to the primary checkout.
