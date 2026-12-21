# Session 176 checks

Base `c90d5f64`. M is the main checkout, S is M/work/s176. Prefix
commands with `$M/work/day-2026-12-21/run176 176` (176-review
for the independent reviews). Affinity 0–3 verified. One job at a time.

- [x] Check branch, access, public claims, kit and recipe. Register 1060.
- [x] Exercise failure cases with synthetic inputs. Review before commit.
- [x] Run the committed command from a clean build. Check the exit,
  digests, controls, comparisons and both retrospective analyses.
- [x] Check the rendered route, review the aggregate and hand off locally.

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
The correction passed a separate Sol high review and 43 tests
(S/tests2.log). S/job2 ran the [command](experiments/1062-public-repeat-results.md)
on CPUs 0–3. S/repeat.log ends exit=0. S/repeat holds the fresh build,
Q, L, R, the three analyses and summary.json. S/verify.py checked
all 34 recorded comparisons and rejected changes in memory to omitted
names, event recall, Table 1, strict count and interval. Invalid job
counts, conflicting input modes and reuse also failed (S/verify.log).

S/render uses the site's Markdown renderer in scratch with Node 24.
S/render.log covers both short commands, two tables and the kit link.
All ten rendered shell blocks passed bash -n and sh -n (S/commands.sh).
Only the local ZIP route ran end to end. Fetch used synthetic responses.
Checked macOS by inspection only. The runner uses pathlib, zipfile,
the Rust host triple and direct subprocess arguments. Decoder parity
and filesystem handling of combining characters remain untested there.

Final Sol high review confirmed the aggregates and identified the scorer's
Python 3.11 minimum (tomllib). Both recipe routes now state it. The runner
checks before creating output. Repeated all 44 tests (S/tests-final.log),
render and shell checks (S/render-final.log), and aggregate verification
including the 1021 score digest (S/verify.log). No scoring or run changes.
