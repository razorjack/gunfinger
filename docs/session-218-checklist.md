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
- [ ] Compare the generated cases, check the design against alternatives
  and record the consultation separately.
- [ ] Verify the evidence, links, portable fixtures and final review.
  Check both verdict diffs, commit locally and leave `WORK-DONE`.

## Registration

The first review prompted independent clock checks, settings checks,
per-report failures, scratch guards and a common toolchain. The positive
tests native playback only. Using the [recipe](research/libgunfinger-probe/README.md)
with Rust 1.99.1 and FFmpeg 9.0.3 on Linux, `logs/unit` and `logs/build`
passed before review. `logs/unit2` (three tests) and `logs/build2`
passed after revision with package directory `reviewed`. No searches yet.
