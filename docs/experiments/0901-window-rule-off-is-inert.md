# 0901: `identify --window-rule` off is inert

**Question** (brief 148, step 2). With the option off, is every output of the product and the harness what it was before the change?

**Builds.** `s148-base` (`e64e1ced`, the branch's start), `s148-a` (`e92bb4de`, the first option `--overlapping-windows`) and `s148-b` (`2d7cd283`, `--window-rule`); `work/bin/s148-{a,b}/commit.txt` holds the commit and the binaries' SHA-256, `s148-base`'s the commit only. `identity.sh`: `identify` on the three development mixes (`stakka-skynet-knowledge`, `razorjack-2003-03-29`, `nocny-trans-vertical-2002-08-23`) at 262 tracks, 4 jobs, as JSON, tracklist and table, with the base build and with the session's build, option off; the outputs compared byte for byte (`work/s148/identity-s148-{a,b}/summary.txt`).

**Result.**
- **`identify`, option off:** 9 of 9 outputs byte-identical with `s148-a` and again with `s148-b` (3 mixes x 3 formats).
- **`regress listening-2026-12-15-linux --strict`** with `s148-b` (05:07-05:14, under `work/regress.lock`): "every report equal to its baseline's apart from timing", `exit 0`.
- **`regress listening-2026-12-15-linux-nas --strict`** with `s148-b` (`--other-peaks-dir` the NAS peak store; 05:14-05:35, under the same lock): "every report equal to its baseline's apart from timing", `exit 0`.
- **The 03:51 regression** (build `s148-a`) exited 1 on provenance alone ("none changed, provenance (panels) incomparable"): an untracked `docs/panels/sweep-seed-1441.json` written by session 144 had changed the panels' digest in the main checkout. Session 144 moved it away at 04:45 (D12); the runs above came after.
- **Harness, option off:** the matching variant's Debug output and every report's rule string are the old ones when `window_rule` is None (a unit test in `matching.rs` checks both), so report directories and provenance do not change.
- **Option on at 262 tracks** (each value, `s148-b`): on the three mixes no confident play, play or gap changes (13, 7 and 9 confident plays; `work/s148/scoring/devmix-262-*.json`); at NAS scale see 0907.

**Tests.** `cargo fmt`, `clippy --workspace --all-targets -D warnings` and `cargo test --workspace` pass on `2d7cd283` (gunfinger-eval 622 tests, gunfinger-core 346, gunfinger 106); `scripts/analysis/test_window_vote.py` 7 tests pass.

**Limits.** Three mixes and the two regressions' panels; byte identity of the harness's other commands rests on the unchanged code path and the regressions.
