# 1041. Exact credit and the shared role check

[1040](1040-scoring-registration.md), `f113c21e`, saved inputs only.
[Commands and logs](../session-172-checklist.md). Can we reproduce 0794
and 0905? Does removing the same-title credits change either play table?

The first run exited 1. All 0794 checks passed. Both readings agree for
every rule and origin. Across 5,600 plays on 400 targets, 469/476 rescues
overlap. S minus V200 on 4,000 plays is −21.95 points. See the
[analysis](../research/2026-12-21-scoring-audit.md) for recording support.

All coverage, first-grid, level and wrong-set inclusion checks passed.
Of 17 verification flags, only the first panel's W240 and V242 with L
failed. In both, 204 wrong pairs and 573 true results agree with 0905.
N2 was unresolved on new passage-file pairs. The first development plan
has no separate family lists. We did not open the unsplit panel.

**Amendment after seeing the counts.** The plan itself shows positive
family membership. At `62d30314`, `shared_panel.freeze` copies the played
and related recordings from each family. After the played, related and
partner checks, files in another recording of that same family have role
`version` under `shared_outcomes.roles_of`. Use the 0792 connected families
and check their agreement with the generator's direction grouping. Keep
any remaining unknowns unresolved. A diagnostic found plan membership
for all affected files. Test this derivation on synthetic data and repeat
the full run. Require identical aggregates except for the role breakdown,
N2 and dependent checks, including identical private distributions.
No new credits, acceptance changes, threshold choices or additional data.
