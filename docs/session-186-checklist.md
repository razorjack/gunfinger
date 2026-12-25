# Session 186 checks

Clean `s186-public-tests` at `3c68abb030b77dd1f812735a43d3af670d5a3536`.
S is primary work/s186. Keep ACTIVE for integration. Prefix commands
with primary work/day-2026-12-25/run184-186 and argument 186
(186-review for read-only review). Verified CPUs 14–15 and 30–31,
two jobs, umask 077. Allow 35 GiB disk plus 30 GiB headroom and
10 GiB RAM. Use `python3 -B scripts/analysis/space.py 65 "$S"`.

- [x] Check scope, storage, defaults, audits and the recipe's inputs.
- [x] Separate the private checks and exercise synthetic equivalents.
- [x] Verify the allowlisted export from empty build directories. Check
  formatting, lints, tests, missing-input failure and CLI operation.
- [x] Obtain independent review before committing and scoring.
- [ ] Repeat 1062 with two workers in isolation. Check the digest,
  both scores, controls and paired results. Keep outputs local.
- [ ] Review again, record limits, check diffs and hand off.

Can a reduced tree run the tests and recipe without reaching the
original checkout? Leave the full private suite to authorised integration.

## Building the test tree

S/export.py writes 224 files to a new directory. S/try1.files lists
the initial inputs. No copy of Git metadata, hidden configuration,
original display cases, documentation, panels, judgments, research
exports or 0851 and 0854 inventories. The allowlist is

- Cargo.toml, Cargo.lock, rust-toolchain.toml and clippy.toml
- The three crate manifests and their tracked Rust source and tests
- The ten embedded listening page assets and three JS test files
- scripts/check-public.sh, the [four Python tests](evaluation.md#a-first-check)
  and the following modules under scripts/analysis

```text
space reproduce_public unmixdb_window_plays unmixdb_window_score
public_rescues fixed_hit_replay unmixdb_truth equal_cost mix_pieces
nas_panel query_ledger rule_candidates window_rule window_rules
```

The runner imports some private research tools indirectly. It needs
their Python code only. In the export, replace the dormant data root
in query_ledger and the listening command's mount default with absent
paths. Replace the private pair assertion in titles.rs with a failure
after the missing-file check. This removes its literal paths and keeps
a private run from passing in the export. None of the three replacements
affects a public test or a recipe operation. Keep the private assertion
in the original. This is a dependency check, not a disclosure audit.

S/locked.py checks cached crate archives against Cargo.lock. S/isolate
uses Bubblewrap on Linux with a fresh network namespace, only loopback,
system tools, the installed Rust toolchain, the scratch cache and empty
home, temporary and output directories. The original checkout is outside
the namespace. S/job records a log, resource figures and final exit line
per job. Check space at launch. No overlapping builds or reviews.

## Fixture checks

- S/try1.log, fresh `scripts/check-public.sh` with test optimisation 1
  and test debug information off. Both Clippy runs, 1,145 Rust tests,
  14 Node tests and 45 Python tests passed. No skips. ShellCheck
  prompted ignoring Python environment settings and site packages.
  Repeated the four modules with `python3 -ESB` in S/python.log.
- S/negative.log, default Clippy and
  `cargo test --locked -p "$crate" --bin "$crate" private_` for
  gunfinger and gunfinger-eval in the export. The first run failed on the
  display cases, the first absent plan and the missing title file.
  The public script refused an argument. Never run these negative
  controls on real files.
- S/smoke.log and S/smoke2.log, both help commands, the demo manifest
  below [A first check](evaluation.md#a-first-check), index and stats
  with an empty configuration. A steady tone yielded zero postings.
  Repeated with 20 seconds of seeded pink noise.
- S/boundaries.py compared the nine modules up to their test sections,
  the display assertion loop, and the manifests apart from test features
  with the base revision. No change to production source or Cargo.lock.

## First review

Independent Sol high review prompted exclusive creation of the temporary
title file, synthetic saved-index roots and a separate test for each
plan. S/export.py now records all paths and SHA-256 digests after
the three substitutions. S/check-source verifies both inside the
namespace before building. S/guard.log shows that renaming one file
or adding one newline fails even with the right file count.

S/checked.log records the clean rebuild and repeat after review.
The same 1,145 Rust, 14 Node and 45 Python tests passed without skips.
S/absent.log confirms that each of the four default checks now reports
its own missing input. The two test builds used separate empty targets.
ShellCheck and the production source comparison also passed.

## Repeating the recipe

Use the [local archive command](publication/unmixdb-window-test.md)
from a new export. S/prepare-recipe runs plain `git init` and commits
only the allowlisted files with a fixture identity. The runner records
that temporary revision. It cannot certify the eventual distribution.
The detached job gf186-offline-repeat uses S/launch and S/run-recipe
with only the three pinned ZIPs from primary work/s176/input mounted
read-only as /input. Inside the namespace run

```sh
CARGO_NET_OFFLINE=true python3 -I scripts/analysis/reproduce_public.py \
    --archives-dir /input --out /out/repeat --jobs 2
```

Check S/repeat.log for the exit line and S/out/recipe.resources for
the inner run. Preserve S/out/repeat, including summary.json. S/verify.py
checks all 34 entries, the revision and the three [reference checksums](research/2026-12-21-public-reproduction.md).
No kit, real mixes, private baselines or further comparisons.
