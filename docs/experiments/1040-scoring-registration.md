# 1040. Do the private window comparisons survive stricter scoring?

Retrospective audit from `37da261c`, registered before computing new counts.
Use [the script](../../scripts/analysis/scoring_audit.py) and [checklist](../session-172-checklist.md).
Run `python3 -B scripts/analysis/scoring_audit.py` under the session wrapper.
Keep both output files private. No threshold selection or new retrieval.

- Reproduce 0790/0794 (`fa91108f`). Check S137_FRESH, pinned panel, costs,
  historical labels, NAS and local maps, target and partner clusters,
  report against design, both searches' own counts and spans on saved hits.
  Require all 9,000 queries. Exclude controls and absent queries from recall.
- Compare ADR 0022 (groups a+b) to a alone per play. Count title dependence
  by rule and origin and transitions through L eligibility. On 400 x 14,
  partition L misses by candidate, hits, windows and by S/D rescue overlap
  (S adds the second search, D recounts first evidence at 5 s, all at 240).
  Check shared files separately. Reproduce 469/476 on 262 targets, 7/10
  exclusive, lower share limit above half. Resample only targets with an L miss for D4.
- Primary S240 minus V200 on 400 x 10 through 25 s. Check 1 vs 879,
  -21.95 points and 0794 endpoints at printed precision. Reproduce 0790's
  alternative reading only at <= -3 and upper limit below zero. Resample
  whole targets in sorted cluster order 10,000 times, seed 2360, zero-based
  ranks floor(.025n) and n-1-floor(.025n), ratio of sums skipping and
  counting zero denominators. Compare W187, W240, V240 and D beside.
  Report each duration. Repeat paired intervals dropping 11 then 15,
  and on all lengths.
- Rebuild 0830 eligibility from clipped cuts and reported alternate indexes.
  Require all ten offsets, identical 142/148 first grids, levels and roles.
  Reproduce 0905 (0904, `2d7cd283`) on both development panels. Compare
  sets of accepted and wrong result-file pairs, true results and 0831 N1–3
  against L for shifted, W240, W187, V242 and V200 with and without L,
  and V240. Require nested sets before claiming the 204 floor.
  Only cite 0832 for the shared second search. Its additions are outside
  the allowed reports. Count families, passages, additions and drops. No population interval.
- Stop on incomplete inputs or failed integrity checks. Report discrepancies,
  retain unresolved N2 if a missing version list matters. No imputation.
  Compare semantic keys, ignoring report order and temporary identifiers.
