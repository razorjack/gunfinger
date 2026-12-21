# Session 171

- [x] Clean branch `s171-fixed-hit-replay` at `37da261c`. Read the assignments,
  project rules, review §§1–3 and 9.1, publication plan, records and code.
- [x] Main checkout paths below use M=/home/razorjack/Projects/opensource/gunfinger,
  D=$M/work/day-2026-12-21, S=$M/work/s171, P=$M/work/s170/results.
  Wrap commands with `"$D/run171-172" 171` (0,1 verified, nice 19).
  Reviewers use 171-review alone. No performance inference.
- [x] 45 synthetic tests, first independent review, inspect both diffs and
  verdict diffs, commit 1030 and write S/REGISTERED.
- [x] Compare 1011 and 1021, trace the early cases privately, check
  fixed +5 and continuous placement separately. Keep logs under S.
- [x] Record findings, second independent review, recheck, inspect diffs,
  commit locally and write S/WORK-DONE. No merge or publication.

From the worktree root with the wrapper above, TMPDIR=$S, run
`python3 -B -m unittest scripts/analysis/test_{fixed_hit_replay,public_rescues,unmixdb_window,window_rules}.py`.
See S/tests.log. Review led to report span and merged credit checks,
period and rounding diagnostics and the private trace command.

Registration `1cd2acacb2422d2c41e381e8bc329a2e0840e33f` in S/REGISTERED.
Input hashes in S/inputs.sha256. Job `gf171-fixed-1030` on S/tmux.sock
runs S/run-replay.sh under the wrapper, recording S/replay.log with
resources and final exit. From the worktree root its scoring command is

```sh
"$D/run171-172" 171 python3 -IB scripts/analysis/fixed_hit_replay.py \
  "$P" "$M/work/s169/rescues.json" --early "$S/early.json" > "$S/aggregate.json"
```

Use new output names on repeat. Keep the early trace private.

S/replay.log ends in EXIT 0. Input hashes matched after scoring.
S/verify.py independently counted the fixed shift with a moving lower
endpoint. S/explain.py also checked the out-of-label bins and grouped
C losses by cause after scoring. Both logs end in EXIT 0. Keep
S/early.json and all evidence local. No changes after registration to
the analysis code, inputs or decision rules.

The second independent review confirmed the aggregates and led to two
wording changes. The rounding check compares play classifications.
The merged event check covers all 239 misses. Same-fit witnesses use
the 96 rescues. See S/final-tests.log for the last synthetic run.
