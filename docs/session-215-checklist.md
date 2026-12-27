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

S/REPAIRED is `e5d7f424b3a9d72bfe052cca2665968319c94272`.
S/tests3.log passed all 107 targeted tests. S/fixed.log,
S/independent2.log, S/details.log, S/extra.log, S/other.log and
S/paired.log ended EXIT=0. Maximum reported RSS across synthetic,
probe and score was 537,036 KiB, not a simultaneous pool total.
S/independent2.py verified 6,421 synthetic and 5,475 music file rows
across commands, the matched frame results and family deletions,
the 414 CSV rows and exact agreement after the count repair.
The music file and CSV are unchanged byte for byte.

## Reproduction and secondary counts

[Errors](experiments/1372-diversity-errors.md), [music](experiments/1373-diversity-music.md)
and [interpretation](research/2026-12-27-window-diversity.md).
Keep the revision markers and run from the final checkout. The
protocol in this file through Preparation must match registration.
Use the wrapper and S/execute as above. No new audio replay is needed.
The scoring command reads S/synthetic/calls.json and S/captures.
Require a fresh destination every time. For the following commands
the two score directories are S/score (original) and S/fixed (repair).

```sh
python3 -ESB scripts/diversity/analyze.py synthetic verify_signals
cmp "$S/verify_signals/calls.json" "$S/synthetic/calls.json"
python3 -ESB scripts/diversity/analyze.py score verify_music
cmp "$S/verify_music/result.json" "$S/fixed/result.json"
cmp "$S/verify_music/music.json" "$S/fixed/music.json"
cmp "$S/verify_music/figure.csv" docs/research/2026-12-27-window-diversity.csv
python3 -IB "$S/independent2.py"
python3 -IB "$S/paired.py"
```

S/paired.py follows the original 1350 decisions in query order per
target and batch, checking duration, join, start and Default status
against S/fixed/music.json. Pair on 1360 fields, count how many of
each pair's original shifted successes survived, then remove each
of 117 targets in turn. S/details.py and S/extra.py count 3–4 hits
among decisive windows and tabulate the overlap between crossing
and two-frame losses. These are descriptive checks after scoring.
Do not treat the two commands as independent trials.

- [x] Replay and score. Audit grouped summaries independently.
  S/repeat.log, S/repeat-synthetic.log and S/repeat-score.log ended
  EXIT=0. The repeated calls, repaired results and CSV matched byte
  for byte. The CSV SHA-256 is
  `8cad99e7de080a6626d52b7feca2e24c12f37d56d4074935237e2528b9f576a2`.

## Final review and retention

S/REVIEWED is `46c61d41226a96a18d2ce04db1b2163ed451e8fd`.
The second independent Sol high review prompted
[1374](experiments/1374-diversity-verification.md). S/regenerate.log
checked 46 identical files. S/tests4.log passed all 109 targeted tests.
S/reviewed.log scored the original captures. S/first.log independently
verified every field of the 16 first-window rows against synthetic
calls. The earlier outputs matched byte for byte. Keep all three
markers for the final checkout. The repair checkout uses only the
first two. Add this comparison to the score replay above.

```sh
cmp "$S/verify_music/first.csv" docs/research/2026-12-27-first-windows.csv
```

Removed the scratch build, temporary fixtures, probe sources and
verified duplicate replays. S/post.log stopped before scoring because
the output name was also the script name. Keep the failed attempt.
Use S/postcheck with a fresh destination and log to repeat after
cleanup. No change to the scorer or evidence.

- [x] Final review, tests and retention for 217.
  S/postcheck.log ended EXIT=0. All four outputs reproduced after
  cleanup and the independent checks passed. Removed the verified
  duplicate. S/retained.sha256 covers the markers, six JSONL captures,
  call data, both scores, first.csv and audit scripts. Its SHA-256 is
  `02f4e244f4a2215c439256024771c83215b5f523107ec1a2f050ffb11ea41692`.
  Check from S with `sha256sum --status -c retained.sha256`. For
  S/first.py restore the three identical files from S/fixed alongside
  S/reviewed/first.csv first. Keep ACTIVE for integration.
