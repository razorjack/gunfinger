# Session 165 checklist

Base `5f3a5b48`, branch `s165-first-run`. Main checkout scratch
`work/s165/`, wrapper 165 on CPUs 10–15. Use 165-review for review.

- [x] Check branch, restrictions, affinity and startup records.
- [x] Walk the old instructions and check official release options.
- [x] Verify first and repeat use, diagnostics, multiple stores and offline use.
- [x] Check workflow, packaging, negatives and extracted CLI locally.
- [x] Run scripts/check.sh including cross-target Clippy and website checks.
- [x] Obtain read-only review, address findings, record limits and audit diffs.

## Replay and evidence

All commands ran under the session wrapper. In the main checkout’s
`work/s165/`, `home` assigns a disposable home, config and cache,
`fixture` creates a seeded 60 s noise track with tags and a 45 s AAC
excerpt. The old README used `cargo build --release --locked -p gunfinger`
(`old-build.log`), two shell exports and a repeated library argument.
The first search found Test - Track with 429 hits. Without the store
export the next shell saw no indexed assets.

With Rust 1.98.0 and FFmpeg 9.0.3 on x86-64 Linux, use the two settings
in [Getting started](../README.md#getting-started). From the root the
shortest tested installation and search with those settings were

```sh
cargo install --locked --path crates/gunfinger
gunfinger index
gunfinger identify "$HOME/Mixes/mix.m4a"
```

- `install.log`, `reinstall.log`, `walk`, `new.log`, `archive.log` and
  `legacy.log` cover the installed and unpacked binaries. Both matched
  with 429 hits. Reindexing extracted zero files. A separate library and
  store worked. Changing the root alone failed, as did a bad ignore file.
  A missing root and explicit store-only searches worked. Tested older
  settings, a nameless store, relocation, missing tools and tag recovery.
  Cargo warned about yanked `serde`, `serde_core` and `serde_derive`
  1.0.229. Review the pins separately before release.
- `clean-package.log` covers the [archive script](cli-archives.md).
  The 1,987,868-byte archive contained only the 4,854,064-byte CLI
  (check the size again after any rebuild). The earlier stripped
  binary still included build paths. With remapping the home prefix
  was absent. The local binary imports GLIBC_2.43.
- `actionlint` 1.7.12 with ShellCheck passed. Ran
  `python3 scripts/test-package-cli.py` and checked rejection of a
  wrong host and version. `mock_release.py` used a stand-in for
  `gh` to check the final shell step with two tag types, wrong, moved
  and missing tags, a duplicate release, listing failure and corruption.
  No hosted run, tag, upload, signing, release or deployment.
- `first-check.log` stopped after an existing diagnostic test caught
  the missing library path. Fixed and extended it to check both quoted
  paths with spaces (`advice.log`). `CARGO_PROFILE_TEST_OPT_LEVEL=2
  scripts/check.sh` passed (`check.log`), including both Clippy targets,
  1,123 Rust tests, 14 Node tests and 499 Python tests. No skipped steps.
- In `website/` ran `npm ci`, `npm run check`, `npm run build` and
  `npm run test`. The first site test rejected the example filename.
  Switched both guides to the existing `mix.m4a` example. The suite
  passed on rerun (`site-final.log`). Verified the built commands
  and configuration against the README.
- After review, repeated the CLI and archive walks, the full check script,
  workflow lint, the mock draft checks and collector tests. Added a test
  of recovery with an explicit store and a second configuration.
