# Session 164 checklist

Base `b2620271`. Run commands through `work/day-2026-12-21/run164 164`
with Rust 1.98.0. Scratch and logs in the main checkout under `work/s164`.

- [x] Verify branch, scope and CPU affinity (0–9).
- [x] Capture offline output and inspect the supplied rules and fixtures.
- [x] Separate observed fields and confidence from printed labels.
- [x] Test direct comparisons, groups, omissions, exports and both reports.
- [x] Document limits and examples. Run scripts/check.sh and inspect skips.
- [ ] Obtain read-only review, address findings, check diffs and hand off.

## Reproduction

Use the wrapper above with `PATH="$HOME/.cargo/bin:$PATH"` and
`RUSTUP_TOOLCHAIN=1.98.0`. In these commands S is the absolute scratch path.
All binaries and pair comparisons are for software tests only.

- `cargo build --locked -p gunfinger` at base, after field comparison and
  after the paired grammar. Save `target/debug/gunfinger` under S as
  `before`, `stageA` and `after` respectively.
- Copy `work/s158/stakka-report.json` and `work/s163/report.json` to S
  as `original.json` and `curated.json`. Set library and query path in
  separate `*.offline.json` copies to absent paths in S.
  `bash "$S/replay" before` and likewise for each binary uses `show`
  with an empty executable search path. Compare all six formats with
  `cmp` and inspect the tracklist diff. The two snapshots cover one mix.
- In the supplied research directory run `python3 -B check_cases.py`,
  `python3 -B check_graph.py` and `TMPDIR="$S" python3 tag_probe.py`
  (generated silence only, output in `probe.json`).
- At the repository root run `cargo test -p gunfinger --bin gunfinger export::credits`
  and `python3 -B "$S/compare.py"`. The latter runs the binaries against
  synthetic reports with the same contexts as the Rust tests, including
  a third possible play for bridges. See `pairs.txt` and `counts`.
- `scripts/check.sh` logs in S. No real search, scoring or new baseline.
