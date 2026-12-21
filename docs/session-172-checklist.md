# Session 172 checklist

`s172-scoring-audit`, base `37da261c7c9f32879b93751e0ca42d17e4b227fb`.
M is the main checkout, S is `$M/work/s172`. Use
`$M/work/day-2026-12-21/run171-172 172` before every command (reviewers
use 172-review), CPUs 2 and 3, nice 19. One job at a time.

- [x] Check branch, base, clean status, affinity, source versions and access.
- [x] Synthetic tests, method review, local registration, SHA in S/REGISTERED.
- [x] Verify replay, inspect aggregate checks and keep histograms private.
- [x] Record findings and limits, second review, diff and verdict checks,
      final local commit and SHA in S/WORK-DONE.

The pre-registration Sol high review prompted separate D4 sampling,
duration intervals, explicit historical checks, a leave-out check and
the restriction to historical 0832 figures for the shared second search.
Seven synthetic tests passed after the changes. Run from this checkout
under the wrapper with `umask 077`, `S=$M/work/s172` and stderr private.

```sh
python3 -B scripts/analysis/test_scoring_audit.py || exit 1
set +e
/usr/bin/time -v python3 -B scripts/analysis/scoring_audit.py >"$S/aggregate.json" 2>"$S/run.log"
rc=$?
echo "exit $rc" >>"$S/run.log"
exit "$rc"
```

The program also writes `$S/distributions.json`. Session 148's
`registered.txt` pins the 0904 amendment at `2d7cd283` and the digest
of `score-shared.sh` (verified). Read the paths only. Use its
`variant-shifted-240` reports and the development plans exclusively.

Registration `f113c21e8e240e6a852295d1c64e09f15a2bba8d` in S/REGISTERED.
Detached job `gf172scoreA` ran the scoring block in `$S/run-audit.sh`
via the wrapper. Preserved `registered.log` (exit 1),
`registered-aggregate.json` and `registered-distributions.json`.
See [1041](experiments/1041-scoring-replay.md) for the two N2 flags and
the subsequent membership check. Eight synthetic tests pass.

Job `gf172scoreB` repeated the scoring block at
`c1b166c001463936ef21248f2edb7791d2acf990`. See `run.log` (exit 0),
`aggregate.json` and `distributions.json`. Both jobs used the same
wrapper inside tmux. `python3 -B "$S/compare.py"` checked the permitted
differences and the private distributions (`compare.log`, exit 0).
`review.json` omits the family size list. Treat every output as private.

The following targeted synthetic tests passed (43 total, see each
`test-NAME.log` under S). The full suite reads excluded inputs.

```sh
for t in scoring_audit window_rules window_vote shifted_safety two_window_threshold
do
  "$M/work/day-2026-12-21/run171-172" 172 python3 -B "scripts/analysis/test_$t.py" || exit 1
done
```

The independent Sol high results review checked the aggregates and
1041 amendment and repeated all 43 tests. No scoring defect found.
Clarified the comparator, thresholds and denominator in the suggested
wording and distinguished published totals from the replay's key sets.
The original private scorer outputs remain unverified. The input
checksums in S/input.sha256 pin this audit's 24 local input and
provenance files. Both verdict diffs were empty before each commit.
