# Repeating both window studies offline

Run from the root of a clean Git checkout containing the workspace
and [runner](../../scripts/analysis/reproduce_mixing.py). This repeats
[1062](../experiments/1062-public-repeat-results.md) and then
[1081](../experiments/1081-mixing-results.md) on the same recordings.
Use the shorter [original recipe](../publication/unmixdb-window-test.md)
if you only want the first experiment.

## Inputs

For exact digests start with the [1081 environment](../session-184-checklist.md)
on x86-64 Linux, Python 3.15.3, Rust 1.99.1 and FFmpeg and FFprobe
9.0.3. Decoding, floating-point summation and serialization all matter.
The command can run on Linux or macOS with Git, Python 3.11 or later,
stable Rust with Cargo and a linker, FFmpeg and FFprobe on PATH.
Install the toolchain and cache the locked host dependencies before
disconnecting. To prepare the cache on a connected build machine run

```sh
cargo fetch --locked --target "$(rustc --print host-tuple)"
```

Put the original three development archives from UnmixDB, Zenodo
record 1422385, in a local directory. Keep their original names.
The runner accepts only the files for 044, 222 and 281. See
[the original recipe](../publication/unmixdb-window-test.md) for
sizes and SHA-256. No mixes, archive of earlier measurements, listening
answers, test panels or stored file lists are needed.

## Command

Use a fresh destination on a local filesystem supporting hard links.
Allow 80 GiB free before starting. The generator checks again for
45 GiB before each batch. Run from the checkout with the path to the
archive directory and an absent output directory, for example

```sh
python3 -IB scripts/analysis/reproduce_mixing.py --archives-dir work/archives --out work/repeat --jobs 5
```

The runner sets `CARGO_NET_OFFLINE=true`. Use 1 through 8 jobs
(default 2). The command runs sequential stages. Keep the output
local, including the names, detailed results and generated audio.

1. The original command checks all three archives, builds the locked
   release workspace, verifies 843 audio digests and the design, indexes
   only the target libraries and searches the 702 control queries with
   each target present and again with its fold omitted. It applies the
   original score and both paired replays. Check `control/summary.json`
   for 34 comparisons, `control/versions.json` for tool and source
   versions and `control/run.log` for the individual commands.
2. Check the original score digest and rescore the control through
   the extension scorer. Require the exact `control-check.json`.
   [1080](../experiments/1080-mixing-conditions.md) specifies how to
   generate the next 5,616 queries. The three batches of 39 targets
   use the same release binaries and six indexes. Each batch under
   `study` holds a design in `plays.json`, queries, labels and six
   searches under `R`, each with a log, evidence and reports.
3. Check all three design digests, including every render hash,
   then verify the rendered bytes, phase pairs, labels, libraries,
   reports and native replays. Require the SHA-256 of `result.json`
   to match 1081, covering both scores, cells and seeded intervals.
4. [1100](../experiments/1100-window-audit.md) adds a retrospective
   analysis. It compares the actual counted entries and resamples
   the paired outcomes. On success check the final message and
   `statistics.json`. Its histograms and exact fractional endpoints
   permit independent checks without attaching names to outcomes.

A nonzero exit means the repeat is incomplete. Check the last stage,
its log, available space, local archives, cached dependencies and
tool versions. Decoder or arithmetic differences may change the
digests even if counts agree. Keep the failed output for diagnosis
and use a new directory on retry. Do not adjust the expected hashes.

## What matched

[1101](../experiments/1101-window-audit-results.md) repeated the command
on the reference environment with five jobs and a local Cargo cache.
The reduced fixture had its own Git revision and 232 source and test
files. Take the [186 list](../session-186-checklist.md#building-the-test-tree)
and add the following modules under `scripts/analysis` with suffix `.py`

```text
mixing_conditions mixing_score hit_sufficiency reproduce_mixing
window_statistics test_mixing_conditions test_hit_sufficiency test_window_statistics
```

The runner reads the transitive Python imports as code. The reduced
checkout has no original research data or private tests' inputs.
No network or original checkout was available inside the run.
The [checklist](../session-187-checklist.md) records the source manifest,
tools, checks and limits. Verify the actual distribution separately.
The full repeat has only been tested on Linux.

Look for 463, 559 and 563 control plays and 2,402, 3,093 and 3,062
extension plays under L, L+S and L2r respectively. Both scores agree.
The [paired tables](2026-12-26-window-statistics.md) distinguish
credited plays from exact hit selections. Reference SHA-256 values
for the original score and the extension result, respectively, are

```text
4ea469580ee6fa51c1bb62ea9c04dd59eac5f4e2fc74004cf90ba4fd74d52c56
84b7dae1a36e0708ffad644ba59ef832881825ab923875852ae0a1c250d454ec
```
