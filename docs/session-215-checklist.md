# Session 215 checks

[Scope and base](brief-215.md). S is primary work/s215. Use the assigned
day wrapper on every command including reviews. Shared CPUs 0–11,
32 GiB RAM, 120 GiB additional storage. Use umask 077. S/execute takes
a new log stem and command, checks affinity and 150 GiB free with
scripts/analysis/space.py, then records S/stem.log ending EXIT=n and
S/stem.time. Keep ACTIVE for integration. No performance inference.

- [x] Clean branch and master, ACTIVE, affinity, 312 GiB free.
- [x] Verify inventories and historical implementation.
- [x] Review method and fixtures. Commit 1370 and record REGISTERED.
- [ ] Replay and score. Audit grouped summaries independently.
- [ ] Final review, tests and retention for 217.

## Inputs

Use the absolute primary work directory for the following read-only
inputs. [Inventory](../scripts/diversity/archive.py) checks names,
regular files, path components and pins before processing. No directory
discovery. Check only authorised entries in checksum lists.

- s206 and s207 registration and completion markers, results.sha256
  and result.json. Also s206 prior.json, identity.log, score.log,
  run-base and run-pair frozen.json. Only their listed cli.log, two
  catalogue JSONs and default and shifted reports for the 120 numbered
  placements per family in 192000–192023. No signal generation.
- s208 markers, results.sha256, result.json, inputs.json,
  run/frozen.json and its 96 listed JSONL files. From the input list
  take s184 control/Q/plays.json and study batches 0–2 plays.json,
  s194 pilot batches 0–2 truth.json, queries.json and the ten catalogue
  JSON maps each. Use the s213 pairs summary and pairs.jsonl pinned
  in its handoff for extension decisions only.
- For missing dimensions use only s184 control/L/present/library's
  117 listed references and listed study query WAVs selected in 1370.
  Copy verified inputs into empty scratch directories for the release
  probe. No ZIP, omitted library, pilot media, other audio or new signals.
  No reviewer access to any study data.

## Registered analysis

Reproduce the 1280 score from all 23,040 reports, rerunning the
selection and chain checks on both traces. Check the 1290 per-file
records including crossing-frame exclusion. Keep identical, unshared
and unrelated controls outside the contrast. Check omissions in each
phase separately. For 1300, verify raw fits and replay grouped events
before and after the frame deletion, comparing the recorded totals on
every arm. Keep full-copy errors against origin separate. Hold grid
eligibility, fits, grouping, suppression and spans fixed.

Count posting entries with multiplicity. Distinct ordered query point
pairs, anchors and targets use point indices local to this fit. Repeat
is entries minus pairs. Target reuse is pairs minus targets. Count
distinct integer STFT frame starts, their range in input samples and
sum of squared frame shares. Count distinct eight-bit anchor levels
(hash shifted right 13 bits) and entries below 50, 50–99 and 100 or
above. The first cut is the quantizer knee. Report largest shares by
level and frame. No conversion to exact frequency, no attribution of
reference peaks and no assumption of independence. Short means at
most one second of nominal label in the ten-second window, including
zero. Report ties, best and worst two-frame survival over all equal
maxima independently per window, and windows where frame counts vary.
Consider a segment twice if both grids pass. Count a file only once.

Use the partial side with the unique three seconds first for **both**
cases and controls (1282, 1293). Use all correct A assertions including
co-reports, requiring one passing grid across segments with exactly
three qualifying windows as for errors. Pair prior errors to ordinary A,
new errors to all A under compatible selection. Keep the 0 and +64
sample phases and commands separate. Within each, compare every eligible
case to all available controls, then same query only, then exact first
window count, grid and position. Primary matched comparison requires equal onset and the same three
window indices after removing the period delay. Match total
grid hits within 10% of the case and nominal exposure within 10 ms in each window.
Also show exact totals, primary within family, primary on short
exposures and primary using each side's fewest-hit window (first tie,
match its position). Report unmatched cases. No substitutes.

For each measure report fraction of controls above case plus half
ties. Average within case, then within error family, then across error
families. Delete one family at a time from both roles, recheck overlap
and reweight. Include empty deletions. Bound frame comparisons with
least and most favourable tied winners. Call the direction stable
only with at least three supported error families, half the cases,
and frame concordance above half throughout the primary, exact total,
within-family and weakest checks including deletions and tie bounds.
Apply the support minima before deletion. Bound ties anew within each
deletion. An empty check fails. Other measures are descriptive. Neither cases
nor controls sample missed fits. Treat the comparison as conditional
on search and confidence, never a classifier evaluation.

Use 1350 to check names and exact-file positive overlap and IoU ≥ .30
per query on Default and Recount, including omission. Pair using 1360
design checks. Keep gains with compatible selection apart. Verify
unchanged passing evidence for shared successes. Use the first-search
change flags on ordinary plays only. They refer to the entire query,
including weaker detections. No vector identity between versions.
Count targets with losses, show sensitivity to individual targets and
keep the 24 reused contexts fixed. No revision to 1080's intervals.

## Commands

From the repository root, prefix each command with the assigned wrapper
and S/execute followed by a fresh log stem. It sets S, TMPDIR, stable
Rust and CARGO_TARGET_DIR under S. S/public uses an otherwise absent
work link to S/fixture for the duration of scripts/check-public.sh,
with one Rust test thread. The full suite needs private inputs.

```sh
python3 -ESB scripts/diversity/archive.py
python3 -ESB -m unittest discover -s scripts/diversity
python3 -ESB scripts/diversity/probe.py
cargo test --manifest-path "$S/source/Cargo.toml" --locked --offline --release -p gunfinger-core --lib compatible
cargo build --manifest-path "$S/source/Cargo.toml" --locked --offline --release -p gunfinger
python3 -ESB scripts/diversity/analyze.py synthetic synthetic
python3 -ESB scripts/diversity/analyze.py probe replay
python3 -ESB scripts/diversity/analyze.py score score
```

Generate only the 1300 reduced workspace from b94bfa00 with the reviewed
observer. Compare the duplicate pair iterator to native IDs and hashes.
Use the same 82 rungs with ten query jobs, one search worker each.
The 1300 trace includes all detections. Check the original header,
query, detections, flags, spans, pivot, raw vectors in order and native
winners exactly after removing only the extra tags. Use names only
after membership checks. Verify all shared passing fits between
selections except chain ordinal before reusing support. Recompute
all raw winners including both grids. No assignment of peak identity
from a raw time alone. Keep scratch captures separate from the score.

## Preparation

S/public.log passed 1,156 Rust, 14 Node and 46 Python fixtures without
skips. This foreground check exceeded the 20-minute estimate (30:31).
S/inventory.log checked the pins without reading scores. S/fixtures.log
failed on a missing tag in an invented negative case. Added explicit
rejection. S/fixtures2.log passed. S/generate, unit and build logs
record the scratch probe and six release fixtures. S/tests ran
test_diversity, test_splice, test_frames (both noise probes),
test_compatible, test_chain_discovery, test_short_timing,
test_placement_stability and test_window_repeat. All 103 passed.

Independent Sol high review prompted matching all three windows,
combining deletion and tie bounds, checking dropped hits across all
partial assertions separately from wrong losses, and verifying imported
sources and protocol against registration. S/tests2.log passed all
106 tests. Use the private tmux socket S/socket and session gf215-study
for S/job study. S/study-job.log and the individual synthetic, probe
and score logs end with exit status. Check each before recovery.

## Replay and output repair

S/REGISTERED is `cbe66b74037694814dde5023d9047ac30e20c542`.
S/study-job.log, S/synthetic.log, S/probe.log and S/score.log
ended EXIT=0. S/independent.log ended EXIT=1 on the name collision
in [1371](experiments/1371-diversity-count.md). Retain both outputs.
Record the repair commit separately to check the exact files used.
