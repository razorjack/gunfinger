# Session 171

- [x] Clean branch `s171-fixed-hit-replay` at `37da261c`. Read the assignments,
  project rules, review §§1–3 and 9.1, publication plan, records and code.
- [x] Main checkout paths below use M=/home/razorjack/Projects/opensource/gunfinger,
  D=$M/work/day-2026-12-21, S=$M/work/s171, P=$M/work/s170/results.
  Wrap commands with `"$D/run171-172" 171` (0,1 verified, nice 19).
  Reviewers use 171-review alone. No performance inference.
- [x] 45 synthetic tests, first independent review, inspect both diffs and
  verdict diffs, commit 1030 and write S/REGISTERED.
- [ ] Compare 1011 and 1021, trace the early cases privately, check
  fixed +5 and continuous placement separately. Keep logs under S.
- [ ] Record findings, second independent review, recheck, inspect diffs,
  commit locally and write S/WORK-DONE. No merge or publication.

From the worktree root with the wrapper above, TMPDIR=$S, run
`python3 -B -m unittest scripts/analysis/test_{fixed_hit_replay,public_rescues,unmixdb_window,window_rules}.py`.
See S/tests.log. Review led to report span and merged credit checks,
period and rounding diagnostics and the private trace command.
