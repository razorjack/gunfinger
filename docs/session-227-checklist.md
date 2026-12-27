# Session 227 checks

- [x] Verify [scope and base](brief-227.md), clean checkout, branch,
  primary ACTIVE and CPUs 10–11. The destination had 311 GiB free.
  Require 130 GiB before batches (40 here, 60 elsewhere, 30 spare).
  Limit RAM to 8 GiB. Work serially with umask 077.
- [x] Check the 0803 digest before schema inspection. The source
  checker compares the joint rows with 0802 and calculates the first
  two tables' differences. The weights checks cover the 30 s partition,
  margins, risk flags and scenarios. Neither reconstructs the joint
  table from 0803 or checks the scope of the surrounding prose.
- [x] Review the method and invented tests. Register before comparison.
- [ ] Compare the tables, key prose and figure. Retain discrepancies.
- [ ] Verify source references, tests, offline draft, links and claims.
- [ ] Review independently, retest, check retention and sign off.

All paths below start in the assigned checkout. Use the absolute
`work/day-2026-12-27/run-227` in the primary checkout as the prefix
for every command, including reviews. S is primary `work/s227`.
Run checks with `bash "$S/job" NAME COMMAND ...` under that prefix.
Keep NAME.log with command, affinity and exit, and NAME.time for
resources. Shared times have no performance meaning.

## Method review

Sol 6.2 high requested a basis for monotonicity, explicit duration
labels in the other-only check, approximate wording at the crossover
and commands for the CSV and rendered checks. Added all four and a
duration mutation. Seven invented tests passed before the review.

## Offline comparison

Use the prefix and job wrapper above, with a different name per check.
The CSV commands use shell redirection inside the wrapped job.

```sh
python3 -B docs/publication/paper/check_engines.py
python3 -B docs/publication/paper/test_check_engines.py --article
python3 -B scripts/analysis/engine_weights.py counts > "$S/counts.csv"
python3 -B scripts/analysis/engine_weights.py scenarios > "$S/weights.csv"
cmp "$S/counts.csv" docs/research/2026-12-27-engine-counts.csv
cmp "$S/weights.csv" docs/research/2026-12-27-engine-weights.csv
python3 -B scripts/analysis/check_engine_weights.py "$S/counts.csv" "$S/weights.csv"
python3 -B scripts/analysis/test_engine_weights.py
python3 -B docs/publication/paper/test_check_numbers.py
python3 -B docs/publication/paper/test_check_results.py
python3 -B docs/publication/paper/check_numbers.py
bash "$S/site" ci
bash "$S/site" check
bash "$S/site" build
python3 -IB "$S/static.py"
```

Require identical CSV bytes, no unexpected skips or failures, all
internal targets and anchors, draft controls, article tables, Figure 1
caption and static rows including the observed share and tie. No
browser, remote links, delivery package or deployment.
