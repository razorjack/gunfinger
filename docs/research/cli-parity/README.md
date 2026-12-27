# Compare two release CLIs offline

[1410](../../experiments/1410-cli-parity.md) tests the existing CLI.
Use its unchanged fixture and checker with the extracted CLI as well.
Use Linux or macOS with Python 3.11+, an installed project toolchain,
cached locked dependencies and FFmpeg and FFprobe on absolute PATH
entries. Use trusted local executables only. This isolates CLI settings,
files and caches. It is not a sandbox for arbitrary binaries.

From the unchanged parent with these scripts, set `S` to an absolute,
private (0700) fresh scratch directory. Keep it outside tracked files.
Point Cargo and rustc at the same installed toolchain. Check space first.

```sh
umask 077
export CARGO_TARGET_DIR="$S/target" TMPDIR="$S" CARGO_BUILD_JOBS=4
p=docs/research/cli-parity
python3 -EsB "$p/test_compare.py"
cargo build --offline --locked --release --no-default-features -p gunfinger -p gunfinger-core
r="$CARGO_TARGET_DIR/release"
rustc --edition 2024 -D warnings -O "$p/fixture.rs" -L "dependency=$r/deps" \
  --extern "gunfinger_core=$r/libgunfinger_core.rlib" -o "$S/fixture"
cp "$r/gunfinger" "$S/parent"
python3 -EsB "$p/compare.py" run "$S/fixture" "$S/parent" "$S/parent" "$S/first"
python3 -EsB "$p/compare.py" run "$S/fixture" "$S/parent" "$S/parent" "$S/repeat"
python3 -EsB "$p/compare.py" check "$S/first/evidence.json"
```

For the direct comparison keep those two executables. Build the candidate
separately with the same options and set `CANDIDATE` to its absolute path.

```sh
python3 -EsB "$p/compare.py" run "$S/fixture" "$S/parent" "$CANDIDATE" "$S/pair"
```

Each run creates a directory, refuses reuse and makes the files once.
Both CLIs run serially there under the same argument name. Each indexes
from scratch. We move the entire state directory aside between CLIs.
Only the two decoder tools are on the child PATH. We supply an empty
config, explicit store, library and worker count and private home, XDG
and temporary paths. A missing input still uses these settings. No
inherited CLI variables or fallback search of a configured library.
The runner checks input digests, sizes, timestamps and unexpected files
after each side. It records binary digests and checkpoints the command
and output as it runs. An incomplete capture fails replay.
Keep `evidence.json` for offline replay. It contains paths and raw
diagnostics and stays local. The checker reads only that JSON. It
requires the complete fixture inventory, decoder paths, digests and core
diagnostics. Replay cannot authenticate the recorded hashes by itself.

## What must agree

[Commands](compare.py) compare stdout and saved JSON byte for byte,
including every gap, segment, ordered copy, tag, setting, time,
revision and source stamp. No JSON exception. We compare exit codes,
replacement vs skip (old file held open), and stderr including
cache, invalidation and gap messages. We ignore only elapsed times in
known progress messages because they vary with scheduling. Indexing
uses one job to keep progress ordered. Compare within each pair.
A fresh run has a new root, file timestamps and library revision.

[Independent expectations](checks.py) also reject matching mistakes.
The [generator](fixture.rs) draws irregular decaying bursts of three
independent frequencies at 8 kHz. A playback speed divides onset and
duration. Pitch multiplies frequency separately. No study inputs.

- Seeds 301–304 generate the library. Two copies of 301 have different
  RIFF titles. Search from 3 s. Play 301 from file second 7 twice at
  1.032 in both dimensions, at recording seconds 3–41 and 93–131.
  Between them at 46–88 s play 302 from second 8 at 1.052 with pitch
  fixed. The sixth file contains just those 42 rendered seconds.
  Excluding it changes coverage on the very same samples. Check gap,
  turntable, key lock, default combined and single pass. Include a cold
  search, a saved report skip and a forced warm search with two jobs.
  Subtract one nanosecond from the saved source stamp only and
  require a fresh report. Show the saved combined report with the cover and check both titles.
- A separate 18 s play of 301 starts at 4 s from file second 9, with
  the same excerpt origin and speed. Compare original and shifted.
  The 60 s blend plays 303 from second 4 at 1.02 and adds 304 at
  quarter amplitude from second 6 at 0.98 for seconds 10–50.
  Require a confident masked recovery. Allow a possible partner in
  the first search. Seed 305 is absent. Reject incompatible options
  and a missing input. The [tests](test_compare.py) change one result,
  omit a case, corrupt clocks and copies, and simulate stale files.
- CLI verbose output gives counts and totals to tenths of a second.
  The parent observer indexes direct PCM and calls the public gap search.
  It also records sample ranges with `over_gaps`, requiring identical
  detections and stretches. Check the unrounded interval against the
  turntable report after subtracting the origin and padding by 10 s.
  Require nearest-sample bounds. The covered control searches no range.
  Neither printed report gaps (45 s minimum) nor totals establish exact
  candidate ranges. Compare those in the new operation before adoption.
- The constructed overlap uses public `GapJoin` below CLI grouping.
  A higher-hit possible survivor and an earlier equal-hit possible
  survivor must precede the confident winner. Compare the hits-only
  result too. The CLI's choice of join follows from code inspection.
  The report orders plays by time, so add a test of that choice inside
  the extracted operation. Feed the competing detections through its
  first and recovery passes. Check the winner and stable order before
  grouping. Keep the existing core tests too.

## Before adoption

A passing pair covers these examples alone. Preserve the old probe.
Add a separate client comparison against the new operation for every
grouped field, effective settings, progress, actual intervals and copy
ordering. Check decoded PCM separately. Extend coverage to partial
batches, changed queries, store-only masking, malformed reports and
longer, compressed or stereo inputs. The synthetic checks cannot replace
[the staged procedure](../../evaluation.md#before-changing-detection).
With explicit authorization, verify both parent scales before editing,
then run the candidate through the same procedure. Inspect each sweep
before scans. Keep the known errors and apply only decision 5's checked
exception. Compare all six reports per scale strictly to both the
verified parent and frozen baselines. Stop adoption on any unexplained
change. See [the full plan](../2026-12-27-libgunfinger.md#order-of-work-and-rejection-tests).
