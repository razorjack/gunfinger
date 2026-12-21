# Session 170 checklist

Base `f2cc8d38`, branch `s170-public-reproduction`. In the main checkout
use `work/day-2026-12-21/run169-170 170` for jobs (verified CPUs 4–9).
Here S is the main checkout's `work/s170`, W this worktree's
`work/window-test`. S is mode 0700. See S/logs for resource use and exits.

- [x] Check clean branch, empty target and scratch, restrictions and recipe.
- [x] Verify release build (build.log), downloads (fetch.log), lengths,
      SHA-256 and safe member paths before extraction.
- [x] Generate and compare Q. Build six isolated libraries, index and
      search only generated queries with empty labels and singleton clusters.
- [x] Score R, export public only with a fresh protected key and check
      independently. Compare all results with both instructions.
- [x] Check the reader's route from the site and review the relevant
      records after attempting reproduction. Verify any corrections.
- [x] Review aggregate results independently, inspect diffs, commit locally
      and hand off. Skip the full suite because it reads restricted data.

Open questions concern access to inputs, exact decoder agreement and
whether the standalone check needs anything beyond the stated dependencies.

Registration `0d218936`. The first run uses S/clean and S/job to record
resource use in S/logs. S/first runs verify.py and the commands extracted
from both guides by S/prepare.py. See first.log and the log for each stage
(unzip, generate, compare, index, search, score, export, check).
All three direct downloads passed. The first 843 comparisons and the
design digest matched. Each store extracted its entire library.

The [audit](research/2026-12-21-public-reproduction.md) answers the open
questions. W holds the original run. S/results holds verified copies of
Q, R, score.json and B. Truth paths still point into W. S/logs includes
aggregate.txt, version.txt, obstacles.txt, isolated.log, fixtures.log,
site-prepare.log, rebuild.log and rendered-check.log. All timed stages
exited 0. S/site/website/verify.mjs checks the two built pages.

Independent read-only review (Sol, high) confirmed the numbers against
the aggregate logs. Corrected the resampling description in the audit
and both guides. The two-page build and browser checks passed again
(post-review.log). The material page now includes the reviewer's
standalone instructions.

At integration, from S/results with the wrapper above, run
`python3 -IB "$M/scripts/analysis/public_rescues.py" Q R` and compare
the JSON with M/work/s169/rescues.json. See S/master/replay.log and
check.txt for the replay and the separate public bundle check. In
S/master, rows.log compares the two runs by label and sorted line,
joint.log records the independent reconstruction and site.log covers
the two updated pages.
