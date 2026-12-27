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
- [x] Compare the tables, key prose and figure. Retain discrepancies.
- [x] Verify source references, tests, offline draft, links and claims.
- [x] Review independently, retest, check retention and sign off.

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

## Recovery and evidence

Registration `0f272989` is in S/REGISTERED. article1 failed on the
[missing union](experiments/1481-engine-curves.md). article2 passed
after the shared-column fix. article3 also checked every length’s
exact-cluster credit. Run `bash "$S/checks" N` under the session
prefix with a fresh suffix N to repeat the Python checks above.
Batches 1–3 passed. Batch 3 checked 29 article changes in memory,
44 tests across four suites and 1,512 number references. No skips.
See [results](experiments/1482-engine-results.md) and the
[reader check](publication/paper/check.md#17-checking-the-engine-comparison).

The site wrapper uses a Linux namespace without external networking.
It copies tracked website files to S/draft, uses the local read-only
npm cache and mounts the approved site inputs read-only. ci1 installed
offline with scripts disabled. sitecheck1 passed with five unit tests.
build1 stopped because the tracked window figure input was not mounted.
Added that single build input. build2 and static1 passed. Checked 14
pages, 620 local links and assets, 257 sections, eight draft pages,
47 direct links to other research drafts, 14 table rows including
headings, six figure rows and ten article claims. No browser tests.

The initial local history filter let private examples appear in tool
output. Reported to the integrator. Switched to selected numeric fields
and counts only for historical material. No prior output passed to
reviewers. Keep the affected transcript private.

## Final review and retention

Sol 6.2 high found that the speed result could move to the strictest
ceilings and the 210-query advantage could lose its interpretation.
Added those two mutations and one changing the five-point criterion.
All three escaped the earlier check (reviewcontrols, exit 1). After
binding the setting and conclusion to the figures, batches 4 and 5
rejected all 32 changes. Each passed all 44 tests and 1,512 source
checks. sitecheck2, build3 and static2 repeated the site results above.

Kept the commands, 69 logs with exits and resource files, two CSVs
and the rendered article digest in S. Peak recorded resident size
was 743,560 KiB. Removed the disposable site tree, temporary files
and build cache. Batch 5 reproduced the checker output after cleanup.
Recreate the site starting with ci. Use a fresh job name for each log.
The three nonzero exits are article1, build1 and reviewcontrols above.
No Rust, private evaluation, browser or distribution checks.
