# Session 176 checks

Base `c90d5f64`. M is the main checkout, S is M/work/s176. Prefix
commands with `$M/work/day-2026-12-21/run176 176` (176-review
for the independent reviews). Affinity 0–3 verified. One job at a time.

- [x] Check branch, access, public claims, kit and recipe. Register 1060.
- [x] Exercise failure cases with synthetic inputs. Review before commit.
- [ ] Run the committed command from a clean build. Check the exit,
  digests, controls, comparisons and both retrospective analyses.
- [ ] Check the rendered route, review the aggregate and hand off locally.

Can the installed decoder reproduce the digests? Can readers use local
ZIPs offline after installing tools and caching locked dependencies?
Skip scripts/check.sh and the full site because they read excluded data.

Registration `99a21e60`. From scripts/analysis run
`python3 -B -m unittest test_reproduce_public test_unmixdb_window test_public_rescues test_fixed_hit_replay`.
42 passed (S/tests.log). Sol high review prompted an explicit Rust host
target, a download limit, observed and expected aggregates and tests of
oversize and late failure. S/input links only the three named cache ZIPs.
Run 1060 with CARGO_NET_OFFLINE=true, tmux gf176-repeat-a, S/job.log
and S/resources.log. Check its final exit line before reading results.

S/job.log ended exit=1 before indexing (1061). Repeat in S/repeat
with tmux gf176-repeat-b, S/repeat.log and S/repeat-resources.log.
