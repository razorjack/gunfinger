# Session 179 checks

[Scope](brief-179.md). Scratch `S` is the original checkout's `work/s179`.
Prefix commands with `work/day-2026-12-24/run179 179` there and use
`179-review` for the two sequential read-only reviews.

- [x] Clean branch and master at f04595d6. CPUs 0 and 1, nice 19, idle I/O.
- [x] Check papers, original evidence, prior advice and primary sources.
- [x] Check the locked build in scratch, help, recipe, tests and saved summaries.
- [x] Inspect site, disclosures, built files and browser captures.
- [x] Scientific review, fixes, final review and rechecks.
- [x] Record recommendations, update handoff and inspect both verdict diffs.

## Recovery

- Jobs under tmux via `$S/job`, with the wrapper above. Each writes
  `$S/<name>.log` with final exit status and `$S/<name>.resources`.
  `gf179-rust-a` (rust), `gf179-refs-a` (texts), `gf179-node-a` (ci)
  finished. The original Wang URL failed. Checked the Princeton copy.
- `$S/python.sh` and `python3 -IBS "$S/verify.py"` check synthetic
  fixtures and the named saved results. No real-data runs.
- `gf179-web-a` (site) runs checks, build, inspection, tests and captures.
  Exit 0. First review complete. See the final checks below.

## Scientific checks

Read the plans and results named in the [audit](publication/audit-179.md)
and [claim map](publication/paper/claims.md), the integration diff, earlier
advice, source notes, scoring and replay code. In `$S/papers/` the files
0–8 in order are Wang, Sonnleitner, Schwarz, Quirante Catalán, Cortès,
Ayari, Ellis, Six and Leman, Six. See `$S/urls` for the original links.
For 0 use the Princeton link now in both articles.

From `docs/publication/paper`, run
`python3 -B check_numbers.py --bundle-check "$M/work/s152/check.txt"`
and `python3 -B -m unittest test_check_numbers`. Before the change the
row check accepted 559 instead of 463 for the default in Table 3.

## Reproduction and site

- `$S/rust.sh` used an archive of the workspace manifests, lockfile,
  toolchain, Rust sources and embedded web files. Ran
  `cargo build --offline --locked --release --workspace --target "$host" --target-dir "$S/target" --jobs 2`
  with `host=$(rustc --print host-tuple)`, then CLI and harness help.
  Compared the inputs since `1ac54319`. No harness tests or data.
- `$S/python.sh` in the archived tree checks the runner, generator,
  scorer and replays with their imports and the 0854 digest list. See
  `python.log` for 53 tests and `more.log` for the separate 42 synthetic
  evidence tests. `$S/more.sh` also redrew both SVGs and the point table
  in scratch and compared the bytes, then inspected the credited audio
  metadata. Verified the credit against the Toucan release page.
- Node 24.18.0, `npm ci`, `npm run check`, `npm run build`,
  `npm run test`, `npm run screenshots -- "$S/screens"` from `website/`.
  `gf179-web-b` (finalsite) after scientific review adds checks on
  all fragment links, exact canonical addresses, maps, audio files
  and the personal draft. 19 browser and static checks passed.
  `$S/inspect.py`, `dist.py` and `capture.mjs` check built content,
  routes, counts, markers, bars and code blocks against their inputs.
- Both site jobs exited 0. Inspected `$S/screens/inspect/` for the
  page and figure captures. Full pages, figure states and both paper
  plots are under `$S/screens/`. Checked the named 1071–1072 aggregates
  with `$S/agg.py`. No post hoc search or new registration.
- `gf179-web-c` (finish) rebuilds after the kit and recipe clarification.
  `$S/joins.py` compares the kit commands, archive sizes and digests.
  `$S/material.mjs` refreshes the affected captures. See `$S/finish.log`.
  All four unit tests and 19 site checks passed. The extra capture
  selected the heading instead of its section (finish exit 1). Fixed
  the selector in scratch and repeated just that step as `gf179-kit-a`
  (kit exit 0). Inspected the new captures.
- After the second review, `gf179-web-d` (recheck) exited 0 with all
  four unit tests and 20 site checks passing. Checked both Toucan
  release notices and credited the examples. No link to the wider
  manifest or internal brief in the build. Verified 417 local references
  including 123 fragments, and the repository paths locally. Rechecked
  716 numbers and all four paper tests. No skipped unit tests.
- See the [handoff](session-notes.md#session-179) for both reviews.
  Both verdict diffs were empty. Removed the scratch source and build
  trees, npm cache and local site build after the checks. Kept the logs,
  reference copies and captures. Master handles integration.
