# Session 176 checks

Base `c90d5f64`. M is the main checkout, S is M/work/s176. Prefix
commands with `$M/work/day-2026-12-21/run176 176` (176-review
for the independent reviews). Affinity 0–3 verified. One job at a time.

- [x] Check branch, access, public claims, kit and recipe. Register 1060.
- [ ] Exercise failure cases with synthetic inputs. Review before commit.
- [ ] Run the committed command from a clean build. Check the exit,
  digests, controls, comparisons and both retrospective analyses.
- [ ] Check the rendered route, review the aggregate and hand off locally.

Can the installed decoder reproduce the digests? Can readers use local
ZIPs offline after installing tools and caching locked dependencies?
Skip scripts/check.sh and the full site because they read excluded data.
