# Session 185 checks

- [x] Confirm clean `s185-threshold-stability` at
  `3c68abb030b77dd1f812735a43d3af670d5a3536` and primary
  `S=work/s185` with ACTIVE. Use the batch wrapper for all work
  (185 on CPUs 8–13 and 24–29, six workers maximum, 185-review
  on 8 and 24 alone). Private scratch with umask 077. Allow 18 GiB RAM,
  80 GiB disk plus 30 GiB headroom. Initial space check passed.
- [x] Check the archive digests and build locked release binaries under S.
- [x] Test with synthetic inputs. Review methodology and implementation.
- [x] Commit the registration and record its full SHA in S/REGISTERED.
- [x] Run the fixed comparisons. Check whether enough distinct targets
  approach 240 and which set-aside changes affect postings.
- [x] Review results independently, verify checks and both empty verdict
  diffs, commit locally and leave S/ACTIVE and S/WORK-DONE for audit.

Use the [registered commands](research/2026-12-25-threshold-stability.md)
from the assigned checkout. S/target holds the frozen release build
(S/release.log, exit 0), S/compile builds S/search. The installed Cargo
needed its bin directory on PATH. S/tests runs rustfmt and, from
scripts/analysis, the following with TMPDIR set to S.

```sh
STABILITY_CLI="$S/target/release/gunfinger" STABILITY_HELPER="$S/search" \
  python3 -B -m unittest -v test_stability
```

All eight passed (S/tests2.log). The first synthetic test assumed a
2% cut moved postings on two files. Ties kept the lists unchanged.
Check the actual posting difference instead. Skip scripts/check.sh
and the full suite because they would read excluded inputs.

For recovery check S/REGISTERED against HEAD before scoring.
Use tmux `gf185-stability-a` and S/job under the batch wrapper.
Read the exit line of S/run.log and S/resources.log before analysis.
S/run holds the screen, selection, per-arm searches and summary.
Keep unique reports and the registration. Do not start a second draw.

The first independent Sol high review prompted direct comparisons of
fixed and recomputed filters on identical files, eligibility by rule
and checkpoint recovery. S/tests3.log includes the new synthetic mask
and reuse checks. S/original.log covers the unchanged synthetic
test_reproduce_public and test_unmixdb_window suites.

S/REGISTERED contains `d686f341c084b825cffb05d8a98b2041b8a2431e`.
S/binaries.sha256 matched after completion. The one run verified
archive and source digests, indexed 219 files, completed in 16 min
8 s on a shared machine and ended exit=0. No restart or change to
the registration. The 3,978 screen searches and 356 distinct paired
queries used 12 conditions per side and a separate default search
at each baseline. Both eligibility minima passed. S/run/summary.json
has SHA-256 `ad7c941a4fc67b297642ba3d52ce0a468b026a4a13adc89f7145e6ac03cb9d3d`.

Run `bash "$S/inspect"` with S exported for the separate recount.
S/verify.log confirms 5,046 query digests, selection, memberships,
row counts, all paired names and gains and losses. S/diagnose.log and
S/extra.log check leading fits, fixed filters, duplicate files and
screen errors. The release integration fixture and unchanged tests
passed on Linux. No macOS run. All derived files stay local.

Final independent Sol high review checked the aggregates and paired
intervals. A synthetic batch substitution showed that recovery cannot
verify filter provenance. Use only untouched batches from the same
run. Added supplementary redraw medians excluding clean queries.
S/tests-final.log and S/original-final.log confirm 9 and 24 passes,
including the release fixture. S/verify-final.log and S/extra-final.log
match the first recounts exactly. Checked the release digests, frozen
sources, local links, experiment lengths and both empty verdict diffs.
