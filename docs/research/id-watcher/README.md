# Checking an old mix after additions

Standalone research package for [1430](../../experiments/1430-id-watcher.md).
Use the session revision, Python 3.11+, stable Rust and the cached locked
dependencies. From the repository root set `S` to an empty private scratch
directory. Keep all outputs local. On Linux and macOS run

```sh
umask 077
P=docs/research/id-watcher
export CARGO_TARGET_DIR="$S/target" CARGO_NET_OFFLINE=true
python3 scripts/analysis/space.py 5 "$S"
cargo fmt --manifest-path "$P/Cargo.toml" --check
cargo clippy --manifest-path "$P/Cargo.toml" --offline --locked --release --all-targets -- -D warnings
cargo test --manifest-path "$P/Cargo.toml" --offline --locked --release
python3 -B "$P/test_verify.py"
python3 -B "$P/test_tables.py"
cargo build --manifest-path "$P/Cargo.toml" --offline --locked --release
"$S/target/release/watcher-probe" > "$S/capture.jsonl"
python3 -B "$P/verify.py" "$S/capture.jsonl" > "$S/score.json"
```

Check each exit. For the measured runs prefix the probe command with
`/usr/bin/time -v` on Linux or `/usr/bin/time -l` on macOS, redirect
stderr to a separate log and record the exit with `echo "exit=$?"`
immediately. Each normal logical call executes two searches and the
control executes one. Count samples both ways. Regrouping does no search.
For replay run the last command to a fresh file and
compare with `cmp`. For repeatability repeat both final commands with
fresh names. Never append a partial run. JSON lines contain keys,
nonempty hash lengths and skipped IDs, actual grouped calls and raw
detections (local ID, mix limits, source limits, speed, playback, windows,
hits, grade). The Rust probe checks fitted pass with no optional counts,
settings, empty key-lock recovery ranges and structural equality to
the lower-level result on each normal call. One worker. The two searches
per call share a prepared index. The skip control runs only the lower
route because a second preparation would replace its policy.

## Inputs and labels

Use both seeds 22101 and 22151 on every row. Each defines one source
family. Rows reuse files, and single, copies and version reuse the same
mix. Count the eleven update scenarios separately and report distinct mixes
as well. No independence across files, copies, trials or repeat runs.
Use only the in-memory mono noise in [fixtures.rs](src/fixtures.rs),
8,000 samples/s. File keys sort lexically. Old files m and n, additions
as below. The same key within a trial denotes the same samples in all
indexes. Files b and d are exact copies of a and m respectively. File c
shares a's seconds 20–58 and differs outside. It never played. File z
is independent. The loop cases replace one file with 20 repetitions of
3.2 s of noise. The longer negative in old-loop changes library size.
These cases challenge the cutoff without changing the product rule.

Seconds below are half-open. Parentheses give the source start, zero
when omitted. Source end follows from duration at unity. In covered and
edges, alternate one-second bursts where old and new overlap. Begin
with a in covered and the old file at each edge in edges. Fill unused
time with independent noise.

| Trial | Length | Planted passages | Add |
|---|---:|---|---|
| single |144| m 0–40, a 44–100 (8), n 104–144 | a |
| covered |96| m 0–96, a 20–76 (8) | a |
| blend |96| as covered, sum both signals throughout the overlap, alternating gains (1, 0.25) and (0.25, 1) for a and m each second | a |
| short |108| m 0–36, a 36–72 (8), n 72–108 | a |
| edges |144| m 0–46, a 32–112 (4), n 98–144 | a b c d z |
| split |164| a 4–56 (8), m 60–104, a 108–160 (8) | a b c d z |
| copies |144| as single | a b c d z |
| version |144| as single, a remains absent from library | c z |
| negative |144| m 0–40, n 104–144 | z |
| old-loop |64| m 0–64 | d z |
| new-loop |64| a 0–64 | a |

## Paired comparisons

1. Build old, full and additions indexes independently. Compare the old
   and rebuilt whole query on previously available files. For additions
   compare each alternative to the rebuilt whole mix restricted to those
   keys. Compare retained old detections plus controlled additions after
   remapping to full IDs and regrouping against all full groups.
2. Use the same fitted combined playback on every call. Derive coverage
   from every segment of confident old plays, including possible segments.
   Use [ADR 0023](../../adr/0023-time-without-a-confident-match.md)
   gaps at least 45 s, including ends. Pad each qualifying gap by 0 or
   15 s per side, clip, round out to whole samples, merge touching or
   overlapping ranges. No call on empty. Search each interval separately
   with a fresh origin. Add the actual start sample divided by 8000 only
   to mix times. Join multiple results with fitted `search::joined`
   (strongest first, suppress same-file overlaps at similar speeds).
   Group again after restoration. Count each file once per trial and
   grade category, even on repeated passages. Check calls against the
   independent Python reconstruction, including separated ranges.
3. Rank nonempty hash lists by descending posting count. With N lists
   omit only those longer than list floor(0.01 N + 0.5) numbered from
   zero. Retain all boundary ties. Check actual scan decisions, additive
   lengths and retained lists. Give a fresh additions index exactly the
   full skip list, including hashes absent locally. Compare *every* raw
   detection by stable key in within-file order with full, including
   weak and possible, both clocks, playback, speed and complete evidence.
   Exact parsed values, no rounding or tolerance for parity. Count skip
   changes overall and on present hashes, and report group membership
   and exact ordered group agreement separately.
4. Only confident segments count for identification. For each file
   accept its own plant or that of its exact copy source. Require at
   least half the shorter mix span in common, speed within 0.01 of 1,
   and source times at both detected endpoints within 1 s of the
   planted mapping. A partial aligned excerpt can identify a file.
   Separately count complete occurrences with all four endpoints
   within 1 s of their planted limits. A confident
   call for an unplayed key is a wrong name. Count unmatched confident
   segments on played keys as timing errors even if another segment
   is right. Report loop aliases separately within these errors when
   shifting the expected source by a nonzero multiple of 3.2 s restores
   alignment. Give none of these segments credit. Include
   c unconditionally among wrong calls when confident. Compare correct
   and wrong sets in both directions. Count missing discoveries and
   extra wrong names by trial and family. Any lost file or extra wrong
   name rejects replacement. Even equal names need exact detections
   and groups for exact reuse.
5. On added keys contrast indexes at each fixed extent, and all three
   pairs of extents within each index. Report losses and gains relative
   to the first in each pair. Track the best aligned grade and number
   of queried samples per planted occurrence. Check actual old coverage
   across the full plant in covered and blend, a sub-45 s gap within
   1 s of the short boundaries, and a listed gap strictly inside the
   edge plant. Keep and report any failed manipulation.
6. Reject missing cases, wrong IDs, incomplete postings, changed grades,
   wiring or restoration errors. Require nonempty old, new and full
   positives, a merged group, changed scan decisions on present hashes
   on each side, empty and multiple gap examples per family. Report
   control inequality as failure even if names agree. Preserve failures
   before diagnosing or repeating. Never choose cases based on results.
   Record sample totals, search counts, workers, elapsed time and peak
   memory for the probe, including observations and verification work
   where applicable. These are resource checks only.

## Reading the results

After successful verification run
`python3 -B "$P/tables.py" "$S/score.json" "$S/capture.jsonl"`.
This checks each saved score against the capture, then prints one
row per update for each index, followed by family and combined totals.
The first two blocks per family reproduce the report's update table.
For `complete` in the old and new blocks, the helper reapplies the
registered four-endpoint check separately to each subset of raw
detections. The two counts must sum to the saved total. On each row
`changed` counts file checks with a raw difference from full whole
on the selected keys. `failed_updates` and `affected_mixes` count at
least one lost correct file or extra wrong name. Multiple occurrences
count separately in the grade columns. An unsearched occurrence had
zero overlap with the queried ranges. The regroup row inherits whole
coverage and requires no search. The final block holds either the index
or the excerpt fixed. See the [report](../2026-12-27-id-watcher.md)
for interpretation. The verifier checks the design and comparisons,
not the provenance of a capture. Regenerate it with the registered
source to verify that too.
