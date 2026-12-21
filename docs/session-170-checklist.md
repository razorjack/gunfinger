# Session 170 checklist

Base `f2cc8d38`, branch `s170-public-reproduction`. In the main checkout
use `work/day-2026-12-21/run169-170 170` for jobs (verified CPUs 4–9).
Here S is the main checkout's `work/s170`, W this worktree's
`work/window-test`. S is mode 0700. See S/logs for resource use and exits.

- [x] Check clean branch, empty target and scratch, restrictions and recipe.
- [ ] Verify release build (build.log), downloads (fetch.log), lengths,
      SHA-256 and safe member paths before extraction.
- [ ] Generate and compare Q. Build six isolated libraries, index and
      search only generated queries with empty labels and singleton clusters.
- [ ] Score R, export public only with a fresh protected key and check
      independently. Compare all results with both instructions.
- [ ] Check the reader's route from the site and review the relevant
      records after attempting reproduction. Verify any corrections.
- [ ] Review aggregate results independently, inspect diffs, commit locally
      and hand off. Skip the full suite because it reads restricted data.

Open questions concern access to inputs, exact decoder agreement and
whether the standalone check needs anything beyond the stated dependencies.
