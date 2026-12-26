# Session 189 checks

- [x] Confirm clean `s189-explain-shifted` at
  `031569aabe28a859db4f8a77651249f0bd4d181d` and primary
  `work/s189/ACTIVE`. Keep the marker for integration.
- [x] Read the CLI and trace paths, ADRs 0017 and 0027–0029,
  1071, 1081, the publication holds and the fixture procedure.
  Use the session wrapper on two physical cores (14, 15 and their
  siblings), one for reviews. Allow 25 GiB disk, 8 GiB RAM. The
  initial 260 GiB free space check included concurrent work and
  30 GiB headroom. Keep builds, logs and synthetic inputs in primary
  `work/s189` (S). No collection, data runs, private suite or downloads.
- [x] Check the actual decoded interval, both placements on one fit,
  retained ladder evidence and the limits of playback and grouping.
- [x] Review the implementation before committing. Check synthetic
  examples against `identify`, run `scripts/check-public.sh` and inspect
  help, manual and completions.
- [x] Obtain a fresh final review, resolve findings, recheck both
  verdict diffs, record the handoff and sign off the local head.

## Synthetic examples

From the repository root with a private Cargo target, empty
configuration and cache, no inherited Gunfinger paths and a two-job
limit, run

```sh
cargo test --locked --no-default-features -p gunfinger --bin gunfinger explain::
cargo test --locked --no-default-features -p gunfinger --test end_to_end explain_
```

The second command creates `tmp/explain-shifted` under the target
directory. From that directory point `GUNFINGER_PEAKS_DIR` at
`$PWD/peaks` and use the built CLI on PATH.

```sh
gunfinger -q identify mix.wav --store-only --playback turntable \
  --start 10 --duration 21.5 --window-rule shifted -f json
gunfinger -q explain mix.wav --store-only --playback turntable \
  --at 21.25 --around 10.25 --window-rule shifted --windows
gunfinger -q explain mix.wav --store-only --playback gaps \
  --at 14 --around 3 --asset signal --window-rule shifted --windows
```

The [guide](cli.md#explaining-a-short-play) shows the default and
shifted candidate lines. At the base revision the default printed
`searched 0:10-0:29 around 0:21` and a 123-column candidate line.
The new header preserves the requested fraction and decoded end.
The default and shifted reports agree on the span, speed and original
counts. Each search has one fit. Only the shifted placement reaches
three windows. The trace still has two original first-pass lines.

The seven-second excerpt retains a 140-hit turntable line and no
candidate. The file is in the index. Searching for an absent path
gives a separate message. The unit checks cover missing measurements,
the 60-hit boundary, each placement passing alone, both passing and
a split decision where neither passes.

## Verification and recovery

The first independent Sol high review confirmed the confidence path.
We prioritised displayed chains over hidden ones, compared first-pass
rows with the option on and off and clarified that the equivalent
search for `explain --playback gaps` is `identify --playback both`.
The shared help for the `gaps` value described the restriction in
`identify` even in `explain`. We checked the separate description
and compared `identify --help` byte for byte with the base build.

S/job runs `scripts/check-public.sh` with test optimisation 1 and
test debug information off. The detached job uses tmux session
`gf189checks26`, socket S/tmux.sock. Inspect S/public.log for the
final exit status and S/public.resources before restarting. The
session wrapper sets offline mode and job limits. The job uses
CPUs 14 and 15 and the checkout's disposable `work/tests` fixtures.
S/check-cli checks `explain --help`, `man` and `completions` for bash,
zsh, fish, elvish and powershell. It checks Bash and Zsh syntax.
S/demo generates the transcript and report for S/verify-output.
Keep `scripts/check.sh` for full verification with authorised inputs.

S/public.log ended with exit 0. Both Clippy runs, 1,149 Rust tests,
14 Node tests and 45 Python tests passed. We then removed the
possible-hit deficit for ladder chains that never reached fitting.
Their hits cannot measure how far a fit would be from possible.
S/focused-final.log records the repeat of the five unit checks,
two CLI tests, Clippy, help and transcript checks. For the repeat of
the entire fixture suite see session `gf189-final-26`, S/final.log
and S/final.resources.
The repeat ended with exit 0. Both Clippy runs, 1,150 Rust tests,
14 Node tests and 45 Python tests passed on Linux without skips.
S/bash-smoke.log verifies that Bash suggests only `shifted` after
`explain mix.wav --at 15 --window-rule sh` and offers all four
playback choices. The other shells' scripts were inspected as text.

## Final review

The second independent Sol high review checked `ab3f295a` and the
saved outputs. It identified two corrections. The window heading and
data rows now use the same time widths, with the chain label on a
separate line when necessary. A test checks a fractional final window
at one and ten hours, including a hidden chain. The guide now specifies
the same matcher and effective index, including offline use, exclusions
and length limits. S/revised.log records the focused checks.
The final fixture run uses `gf189-postreview-26`, S/postreview.log
and S/postreview.resources.
It ended with exit 0. Both Clippy runs, 1,151 Rust tests, 14 Node
tests and 45 Python tests passed without skips. S/signoff.log
records the final transcript, CLI, link and diff checks. Both verdict
diffs were empty. Removed the scratch builds after verification.
