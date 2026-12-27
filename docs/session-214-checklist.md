# Session 214 checks

[Scope and base](brief-214.md). S is primary work/s214, P is primary
work/s213. Keep ACTIVE for integration. Use the assigned day wrapper
for every command and both sequential reviews. Shared CPUs 0–11,
32 GiB RAM, 60 GiB additional storage, 30 GiB free afterward.
Use umask 077 and `python3 scripts/analysis/space.py 90 "$S"`.

- [x] Clean branch, master, ACTIVE, affinity and space (312 GiB free).
- [x] Verify the evidence inventory and study design.
- [x] Review the protocol and implementation with invented tests.
- [x] Commit registration and record its full revision in S/REGISTERED.
- [x] Replay and score both versions. Verify aggregates independently.
- [x] Review the results, rerun checks and retain evidence for 217.

## Registered comparisons

[1360](experiments/1360-placement-stability.md) fixes the analysis.
One label per query. Merge touching or overlapping spans by file as
in 0850. L is Default. Search (X) accepts L or the second search.
Recount (Y) accepts either complete grid decision on a first-search
fit. The shifted components alone are second and shifted respectively.
Use the retained rule-specific spans. Check the two standalone shifted
components against L at the opposite placement in both directions.
Also compare X and Y with copying either L success to both starts.
This describes exact grid exchange if evidence translates perfectly.
Never transfer hit IDs between fits or open recorded audio paths.

A 15 s label starting at phase [0,5) intersects just two original
windows with positive duration. In [5,10) it reaches three except at
exactly 5. Shifted boundaries exchange these opportunities. Neither
grid restricts evidence to the label. Retain every observation and use
the actual start-specific counts even for zeros. Hold observed contexts
fixed in target resampling. It cannot model dependence between targets
sharing a context. Deletion ranges check influence only.

Exact name means the target file occurs anywhere. Clean means it is
the only file. A wrong name includes a co-report. On omission any
file is wrong. Also count changes of file sets, including substitutions.
Score intervals separately, including paired IoU transitions. Positive overlap is primary. Best IoU ≥0.30
credits one event at most, all others are false. Count affected queries.
Check each placement against the name and clean flags. State 10 means
early only, 01 late only. Rows are the starting policy, columns the
replacement. Count changed credits within each start separately.
Never rank by agreement alone. Use all pairs even if no credit is
possible. Conditional proportions with empty denominators are undefined.

In each reference cell spread e early gains over the early misses
(late-only and neither), similarly l late gains. Use probability zero
for zero gains including empty pools. Add to twice the expected number
completed from each one-sided group and the product of probabilities
times neither. With n neither, a early only and b late only, newly
reached pairs range from max(0,e−b,l−a) to min(n,e+l). Each uses one
gain before the next earns twice. Subtract these bounds in reverse
order from original twice plus e+l. No assumption of equal difficulty
outside this hypothetical allocation. Report observed counts even if
the reference is forced by the margins.

Use Python Random(21401).choices on sorted targets, 117 per draw, same
draw for all policy summaries and differences. Drop 250 draws in each
tail after sorting each metric. Divide by 2,808. No empty overall
denominators. Give the target distribution, extremes after dropping
12 highest or lowest contributions (2,520 pairs left), and range of
rates after dropping all targets exposed to each context, including
their other contexts. These are separate sensitivity checks. For zero
affected blocks give 1−0.05^(1/n) under hypothetical independent equal
risk for n=117 targets or 24 contexts separately. No render-level bound.

## Commands

Use the day wrapper from the repository root. S/execute takes a log
stem then the command, checks space and affinity and writes S/STEM.log
ending EXIT=n and S/STEM.time. Use fresh destinations after failure.
The fixture suite uses temporary directories under S and an otherwise
absent work link to S/fixture. Remove the link after the suite.

```sh
scripts/check-public.sh
(cd scripts/analysis && python3 -ESB -m unittest test_window_statistics test_hit_sufficiency test_mixing_conditions test_reproduce_public test_unmixdb_window test_public_rescues test_fixed_hit_replay test_window_repeat test_placement_stability)
(cd "$P" && sha256sum --status -c retained.sha256)
python3 -IB scripts/analysis/window_repeat.py "$P/before" "$P/out/final" "$S/replay"
cmp "$P/pairs/pairs.jsonl" "$S/replay/pairs.jsonl"
cmp "$P/pairs/summary.json" "$S/replay/summary.json"
python3 -IB scripts/analysis/placement_stability.py lines-chains-v2 "$P/before" "$S/v2.json" --pairs "$S/replay" --figure "$S/v2.csv"
python3 -IB scripts/analysis/placement_stability.py lines-chains-v3 "$P/out/final" "$S/v3.json" --pairs "$S/replay" --figure "$S/v3.csv"
```

Check the manifest SHA-256 against the [handoff](session-notes.md#session-213)
before checking listed files. Both replay directories contain only
non-audio evidence. The two inputs to window_repeat.py are distinct.
Require --pairs when scoring each run. Verify its four score and
statistics pins, four designs, and every replayed extension decision
against the corresponding side of the pinned pair file. Keep detailed
replays local.

## Before scoring

S/manifest.log passed all 174 files. S/public.log passed formatting,
both Clippy checks, 1,156 Rust, 14 Node and 46 Python fixtures without
skips. S/tests.log passed 106 targeted tests including those 46.
The download fixture uses mocks. The full suite needs private inputs.
The first independent Sol high review prompted the deterministic
exchange comparison, mandatory per-version decision check, paired IoU
transitions and explicit geometry and resampling limits above.
S/tests2.log passed all 108 tests after review without skips.

## Replay

S/REGISTERED contains `94c3c3a9fcec858c1220f6e52495ec9f3984aa5f`.
S/reproduce checked HEAD, manifest and hashes and ran the paired replay
and both comparisons above. S/reproduce.log, S/v2.log and S/v3.log
ended EXIT=0. Maximum RSS 320,876 KiB across these jobs. No timing
claim. S/independent.py regrouped the verified pair rows by target,
actual context and position, duration, join and speed. It recomputed
overlap and union membership, all 59 tables per version, reference
expectations with rational arithmetic, target sign distributions
and both deletion checks. S/independent.log ended EXIT=0.

[Results](experiments/1361-placement-results.md) and
[figure file](research/2026-12-27-placement-stability.csv). The
versioned JSON contains aggregate cells, policy matrices, alternative
endpoints, exchange comparisons, target histograms and uncertainty.
The CSV files agree except for the version field. Keep both versions
local with these SHA-256 digests.

| File | SHA-256 |
|---|---|
| v2.csv | `89ec80cad1c050bd5a3a64338c3c1a3c146db9fb29551df1e5a5c52a75370e1a` |
| v2.json | `a26c3f2c9754b64202cd168caf81f49cc70761b0e3f7aefc82abb135f55b6199` |
| v3.csv | `65fbed2b3863459e97ba34d19666a60e3c29c1018bbc7f6e15a009800fe13915` |
| v3.json | `6ba314ffb091a1599fd74232e240c95bc1fbfefddb77ff4abdbdb62c60e0cd29` |

S/verify.py checked the seven analysis tables against v3.json, all
177 CSV rows, linked file destinations and the four SHA-256 values.
S/verify.log ended EXIT=0. The independent regrouping also checked
that the positive-overlap union credits equal the logical union of
the corresponding standalone credits on every pair. No label starts
exactly at phase 0 or 5 in the archived extension.

## Final review and retention

The second independent Sol high review prompted clarification that
19 of 936 starts refers only to the 468 blends lasting 15 s with
seven-second fades. No scoring change. S/tests3.log passed all 108
tests without skips. S/independent2.log repeated the separate count.
S/final.log rechecked all 174 files and scored each version directly
against P/pairs. Both JSON and CSV outputs matched byte for byte.
All three logs ended EXIT=0.

Removed the temporary build and generated fixtures, duplicate paired
replay and duplicate score files. The first directory removal left
empty fixture subdirectories, removed after inspection. Keep P intact
and S/ACTIVE through integration. Rerun the two scorer commands with
--pairs "$P/pairs" and fresh output paths to verify the retained
results. To repeat S/independent.py, first recreate S/replay with
the registered window_repeat.py command.
