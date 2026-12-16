# Session 119 brief: what passed tonight, merged, composed and measured once

Written on 2026-12-16, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md`
   (not copied here), and the adviser's report
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-16.md`
   (its section on session 119 and the last section).
3. This file and `docs/session-119-checklist.md` (progress).
4. Experiments 0580-0583 (pooling), 0570-0579 (refined event points,
   session 115), 0590-0591, 0600-0605, 0620-0622 and 0640-0649 (session
   122's rule); the notes of sessions 115-122.
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 119: what passed tonight, merged, composed and measured once

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md` first; its rules bind this session, except that you are the one who merges and runs the full checks.

- NN is 119. Branch `s119-composed`, made from `s116-across-breaks` at `1070ad2`. Fresh seeds 2190-2199. Experiments 0610-0619. Design-note section 29. New recordings: `exposed-119.json` (about 8,300 clusters, kept apart for you).
- Time: start about 05:20 on 2026-12-16. Everything, the write-up included, ends by 10:30. Scored runs start by about 08:15 at the latest and end by about 09:30. Size the panel to that.

#### The state of the other sessions at 05:15

| Session | Branch | State |
|---|---|---|
| 115, refined event points | `s115-refined-new-recordings` | primary runs scored soon; WORK-DONE expected before about 06:15 |
| 116, pooling across a break | `s116-across-breaks` | done, every bar of pooling held (0580-0583); the shifted grid failed its error bar |
| 117, reference selection | `s117-reference-selection` | done, variants failed and left the tree; screening tools and four panel conditions stay |
| 118, invariant first | `s118-invariant-first` | done, failed on cost; code identical to master's |
| 120, second record under a blend | `s120-second-record` | done or nearly, the variant failed at quota 40 and left the tree (read its WORK-DONE) |
| 121, steadier upper octaves | `s121-upper-octaves` (from 117) | running; do not wait for it |
| 122, the rule after the listening | `s122-rule-after-listening` | the rule A40 or T3-36 for quota 40 derived (0640, 0641) and registered (0642); its scored run ends about 06:15 |

Each session's outcome is in its experiments, the notes' "Session NN" and `work/sNN/WORK-DONE`. Do not trust a summary where the experiment says otherwise.

#### Steps

1. Merge the finished branches into yours (117, 118, 120 first), keeping all documents in session order; small conflicts are likely in the panel command, `variant.rs`, CLAUDE.md's item 16, the roadmap, status and notes. Build, test. Then run `scripts/check.sh` and both `regress --strict` runs against the `listening-2026-12-15-linux*` baselines once, and write the commit they passed at into `work/s119/MERGE-1` (the orchestrating thread fast-forwards master to it). Merge 115 and 122 as they finish; the final state gets the same checks once more at the end.
2. While the checks run: bring pooling into the engine proper, opt-in. Tonight it is a script (`scripts/analysis/breaks.py` over `--break-lines`). Write it in the core or the harness so that `scan`, `invariant-nas panel` and `robust` report pooled plays with both positions, and show on session 116's saved panel that it gives the script's decisions exactly. The same for 122's rule if it passes, as a named `--invariant-rule`. If this threatens the timetable, score with the scripts and say so; the measurement comes first.
3. Admission. A change enters the candidate only if its own registered bars passed. Then check the combination on seen data (the panels of 116, 115 and 122 are seen once scored): each change's gain with that change removed from the whole, and the null again, since the changes meet: pooling's constants (79 scaled hits, 20 per side) were derived under the union, refined points change the strangers' hits, and a lower rule changes what pooling adds. Derive nothing again from the new recordings. On pooling's 37 unresolved pairs of the relatives arm, all already named by the base on the same recording's intact play: treat a pair as inherited when the base names the same file confidently on the same recording's intact control, and count the stricter reading (every query and file) beside it. Register this before the run.
   The candidate's base is the dense query at quota 40. If the evidence says version 1 at quota 20 is the better base for something, say so; run it beside in any case.
4. Register and run once on new recordings at NAS scale, all systems on the same renders:
   - the candidate; quota 40 under the union; version 1 under the union; the ladder with its default matcher.
   - A present arm (about 150 clusters, 100 at least) over the conditions that tell the engines apart: control, pitch ride, noise at 0 dB, beatmatched blends at 0 and -6 dB, high-pass 1 kHz, bass kill, clipping, broadcast, key lock, needle skips at the midpoint and away from it, a long cue jump, a loop. An absent arm (300 clusters at least), and a relatives arm as large as the draw gives.
   - Bars, with reasons: the candidate against quota 40 under the union (each admitted gain survives; nothing lost on control), no new stranger on the absent arm, relatives within a stated allowance; and against the ladder, the families where it is ahead, level and behind, predicted in advance.
   - Fresh generated mixes (a few dozen) at 262 tracks, and the three development mixes at NAS scale (seen): plays, confident seconds, wrong entries, beside the ladder.
5. One question the user has asked before, answered from saved reports and these runs, without new machinery: if the candidate's confident answers were accepted first and the ladder searched only what they leave, which plays and seconds would be gained and lost against the ladder alone, which wrong or related titles would come in, and what would the search cost by session 118's figures (0600: the ladder 701 CPU s per hour of mix at NAS scale, the invariant search at quota 40 215 and at quota 20 about half that)? Session 118 asked something else: it kept the ladder's answers and cut its rungs.
6. The outcome for a reader who asks how far the engine has come: one table of the candidate, yesterday's engine and the ladder by family, the errors by group with names, the costs, and what is still behind. Then the recommendation for the decisions queue (items 12 and 14, and what version 2 of the profile would be). No default changes.
7. Documents as in common.md, plus the ledger extended for all of tonight's panels (its compact copy too). Full checks on the final state. Then `work/s119/READY-TO-MERGE` with your head commit.

The reviewer should look for: pooling in the engine deciding otherwise than the registered script, two changes' thresholds tuned together on scored data, an admission that its session's bars do not support, systems on different renders, seen clusters in the draw, and the inherited-pair reading hiding a real new error.

Your final message: what was admitted and why, the table by family and system, each bar and its number, every new group (c) and (d) pair by name, the answer to step 5 with its numbers, the costs, what you cut, and what you would do next.

## The state at the start (05:15)

- Branch `s119-composed` from `s116-across-breaks` at `1070ad2`
  (session 116 done: pooling held every bar, 0582-0583; the moved grid
  failed G6).
- Session 117 done (`c1ae520`): both hash variants failed S1 and left
  the tree; nothing of it enters the composition.
- Session 118 done (`3bb8445`): the schedule failed R3 on cost and left
  the tree; its cost figures (0600) serve step 5.
- Session 120: the second pass failed B1-B2 on the base (passed on
  version 1, secondary) and left the tree (`8185e35`); WORK-DONE not
  yet written at 05:15.
- Session 115 (refined event points): registered (0571), scored runs
  in progress; session 122 (A40 or T3-36 at quota 40): registered
  (0642), scored run ends about 06:15. Session 121 running, not waited
  for.

## Plan (times CET, indicative)

- 05:15-05:45 merge 117 and 118, build, brief; 120 when its WORK-DONE
  appears; then `scripts/check.sh` and both `regress --strict` runs,
  `work/s119/MERGE-1`.
- From 05:25 a child (Claude Opus 5.5, high, its own worktree) ports
  `breaks.py`'s pooled rule into the harness (`--pool-breaks`) and
  checks it against the script on session 116's present arm (step 2);
  the scored runs do not depend on it.
- 05:45-06:45 the composed scorer (`scripts/analysis/composed.py`), the
  panel design `s119`, the pilot (seen); read 115 and 122's outcomes.
- 06:45-07:30 admission on seen data (step 3), registration (0611),
  review, commit.
- 07:30-09:20 the registered runs: renders, quota 40 (with
  `--break-lines`, `--chain-windows`), version 1, the ladder on the
  present and relatives arms, the refined profile if admitted; fresh
  mixes at 262 tracks; the development mixes at NAS scale (seen, saved
  reports where the code is unchanged).
- 09:20-10:30 scoring, step 5, the outcome, documents, the numbers
  review, the final checks, READY-TO-MERGE.

## Decisions

- D1. Session 120's variant is not a candidate: its registered primary
  (the base at quota 40) failed B1 and B2 (0622); version 1's secondary
  pass is a lead for a new registration, not an admission. Sessions 117
  and 118 add nothing to the candidate (their variants failed and left
  the tree).

## Running now

- 05:20: the release build of the merged tree (117, 118) in the
  worktree's `target/`; the child's port of pooling in its own worktree.
