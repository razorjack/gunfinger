# Session 115 brief: refined event points, registered again on new recordings

Written on 2026-12-16, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md`
   (not copied here; it was updated at 02:40 with the per-session
   exposure files, the adviser and the merge by session 119), and the
   adviser's report
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-16.md`
   (its last section names this session).
3. This file, and `docs/session-115-checklist.md` (progress).
4. The notes "Session 101", "Session 104", "Session 106", "Session 109"
   and "Session 114"; experiments 0442, 0470-0473, 0490-0493, 0511,
   0513, 0542 and 0560.
5. "Running now" at the end of this file.

## The session's file (verbatim)

# Session 115: refined event points, registered again on new recordings

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md` first; its rules bind this session.

- NN is 115. Branch `s115-refined-new-recordings`. Fresh seeds 2150-2159. Experiments 0570-0579. Design-note section 25.
- Yours: `crates/gunfinger-core/src/invariant/events.rs`, `profile.rs`, the refinement's part of `hash.rs`, `invariant/scale.rs`. Session 117 changes the reference's selection in `hash.rs` and adds names to `variant.rs`; session 116 works on `search/chains.rs` and the rule; session 118 on a new scan path.
- Time: start about 02:50. WORK-DONE by about 06:15, so that session 119 can use the outcome. If it runs late, cut the secondary runs first.

## Why

Event points refined below a bin and a step (`refined`, the parabola of session 101; code in `f994921` and `21e4a7a`) gave more true hits (0442: +28% at half-bin speeds, +5 to +12% under damage, same index size, 11-16% fewer postings read). The variant failed its last registration on one bar (0490, 0493): a NAS-scale margin set by one pair, Bullet Time (Maldini VIP) [CUT] against The Nine. The user has since judged by ear that the two share audio, which makes the pair a relation and not a match between strangers; scored again, that bar would have been met (the added note in 0493). That was a reading on seen data. The user has approved a new registration on new recordings. The stores are on disk: `work/invariant/peaks-nas-refined/`, `work/invariant/peaks-262-refined/`, `work/s101/invariant-other-refined/`.

## Steps

1. Bring the refinement back, opt-in, on today's tree. Session 111 changed the line fit since (the span table, early exits), session 112 the report's configuration block and the rules, sessions 109 and 114 the panel command, which must accept a refined profile and the refined collection store and refuse the wrong one. Show that the restored code gives session 106's detections on one seen NAS sweep (its reports are under `work/s106/`), and that nothing changes with the option off.
2. Register. The candidate is `refined+query-dense+quota-40`, the base `query-dense+quota-40`, both under the same fixed rule, A58 (116 hits in 3 windows at quota 40), on the same renders, at NAS scale, with `--chain-windows` so that the union (A58 or T3-44) and the rule of 128 are counted beside. The panel is new recordings only: a present arm (about 200 clusters if a pilot allows; the search is about three times faster than when session 106 ran) and an absent arm with the whole cluster left out (about 300). Conditions at in-range speeds from the existing recipes: control, clipping, high-pass, broadcast, blends at 0 and -6 dB, noise, a needle skip, a pitch ride, key lock, and half-bin turntable speeds, where the refinement should gain most. Think the bars through and write down why. Suggested: primary, more right answers than the base over the damaged conditions by a margin you justify from 0472 and 0492 and a per-cluster test of the paired differences; no net loss on clean queries; on the absent arm no confident group (d) detection that the base does not make; related versions (group c) named no more often than the base plus a small stated allowance; the shared development panels (seen, 262 tracks) at most 92 queries naming a relative, as before. Do not use a ratio of the weakest right answer to the strongest other detection as a bar: one pair decides it. Report it only.
3. Secondary, registered as counts: `refined+query-dense` at quota 20 against version 1 (`query-dense`) on the same panel. It costs version 1's index, and nobody has measured it. It matters for session 119, which needs to know whether refinement helps at both densities.
4. The outcome, with gains and losses by condition and cluster, cost (index, postings read, seconds), and a plain recommendation: does `refined` enter session 119's candidate, at which quota, or does it leave the tree for good? If it passes, the code stays opt-in and reviewed; if not, it leaves before the merge. Update the decisions queue's item 12 either way: its note on the refined stores says what may be deleted.

The reviewer should look for: a store of the wrong front end read without an error, refined and whole coordinates mixed in the alignment or in the span table, systems searched on different renders or index contents, seen clusters in the draw, and wrong denominators.

Your final message: what was restored and how it was checked, each bar with its number and whether it held, the paired table by condition, the secondary result, every new group (d) pair by name, and your recommendation for session 119.

## The orchestrating thread's message of 02:40 (paraphrased)

The scored panel is drawn with `--exposed
.../work/night-2026-12-16/exposed-115.json`, pilots from session 114's
plain ledger. On the seen NAS sweep 2031 the candidate's Bullet Time
detection on The Nine (125 hits in 3 windows) also passes A58 at quota
40, where the base held 105 in 2 windows; the pair is now a documented
relation, group (c). When that sweep is replayed, list every confident
group (c) and (d) detection of both systems under A58 and the union,
and say plainly how many related versions the candidate names that the
base does not; a related version stays a cost, whatever the verdict.
Session 119's intended base is the union at quota 40, so the union's
counts should be as complete as A58's; the union may become the
primary rule if this session has not registered yet, with the reason
given either way. The session ends at WORK-DONE; session 119 merges and
runs the full checks.

## The state at the start (02:35)

- Branch `s115-refined-new-recordings` at `afc29e8` (master: sessions
  104-114 merged, the listening of 2026-12-15). `git status` clean.
- `refined` is out of the tree (`dbd3e1f`, session 106). Its code is in
  `f994921` (and `21e4a7a`). The refined stores are on disk:
  `work/invariant/peaks-nas-refined/` (40,666 records, checked in 0490),
  `work/invariant/peaks-262-refined/`, `work/s101/invariant-other-refined/`.
- Sessions 116-118 and 120 run beside this one in their own worktrees;
  CPUs 12-15 and 28-31 are session 118's. Every run of this session goes
  through `taskset -c 0-11,16-27 nice -n 15` and NAS-scale runs through
  `nas-slot.sh`; every time is indicative only.

## Plan with times

- 02:35-03:00 restore (revert of `dbd3e1f`, conflicts by hand), build
  `s115-a`, step 1's checks on seen sweep 2031.
- 03:00-03:30 pilot on seen recordings, scorer, registration, review,
  commit; the draw.
- 03:30-04:45 renders, the primary pair, then the secondary pair; the
  candidate's shared panels beside.
- 04:45-06:15 scoring, experiments 0570-0574, documents, numbers check,
  WORK-DONE.

## Decisions

- **D1 (02:38) The restore.** `git revert --no-commit dbd3e1f` on
  `afc29e8`, with conflicts resolved by hand: `commands.rs` keeps session
  112's `Levels` and passes `profile_of` (the refined profile) to
  `choose`; `variant.rs` keeps session 112's rules and takes a
  `Profile`; `invariant/scale.rs` keeps session 106's check of the
  indexed files' front end and makes it compare against the chosen
  profile's identifier (also in `indexed_lengths` and `build`); the
  removal's brief is not touched. A refined profile has no rule of its
  own, so a command that levels detections refuses it without
  `--invariant-rule` (new; the base's own rule is not borrowed). Hits
  still align on whole steps: an event point keeps its whole step and
  bin for the partners, the quota and the posting, and only the hash's
  fields read the offsets (`hash::EventPoint`), so the span table and
  the line fit of session 111 see whole coordinates under both profiles.
- **D2 (02:46) Step 1's checks (seen data).** Build `s115-a`: the
  candidate's NAS sweep 2031 under 128,123 with chain lines equals
  session 106's report (720 queries, 9,811 detections, every field
  compared) and its chain lines (the labels differ only by the work
  directory). The base `query-dense+quota-40` with the option off,
  build `s115-a` against the master build `s114-final` on the same
  sweep: see D3. Refused, as they should be: the refined profile on
  the whole NAS store, the whole profile on the refined NAS store, and
  the refined profile on the whole 262-track store.
- **D3 (02:52) Nothing changes with the option off.** The base's NAS
  sweep 2031 under 128,123 with chain lines, build `s115-a` against the
  master build `s114-final` (code equal to `afc29e8`'s): 720 queries,
  14,546 detections, every report field but the timings (the census
  included) and every chain line equal. The crates' invariant tests pass
  (107 and 56).
- **D3b (02:50) Slots.** The master build's check and the pilot's
  first pair overlapped by two minutes on the slot script's queue; the
  pilot's pair waited for free slots, so at most two of this session's
  NAS-scale runs searched at once.
- **D3c (02:51) The seen sweep 2031 under A58 and the union**
  (`work/s115/scripts/sweep_groups.py`; present verdicts, same titles
  and clusters). Base: 9 confident group (c) detections under each of
  A58 and the union, 8 under 128, none in groups (b) or (d), all The
  Nine's Evol Intent VIP on The Nine's query. Candidate: 10 under A58
  and the union, 8 under 128, none in (b) or (d): the same VIP at every
  speed and Bullet Time (Maldini VIP) [CUT] on The Nine at +3%, 125 hits
  in 3 windows (69, 47, 9), which passes A58 (62.5 scaled hits) and so
  the union. So on this seen sweep the candidate names one related
  version more than the base, under A58 and the union, and as many
  under 128. It is a cost, and the registration counts it so (A2).
- **D4 (02:55) The panel's conditions and speeds.** `robust`'s recipes
  under their names: `control`, `clipping-12db`, `high-pass-1khz`,
  `broadcast` (added to the panel command for this session: `robust`'s
  compressors and limiter, a small change to `nas_panel.rs`),
  `blend-0db` and `blend--6db` (the plain blends of `robust` and session
  109, as in 0442's screening, rather than session 114's beatmatched
  blends, whose partners failed to match on 32 of 200 renders),
  `pink-noise-snr-0db` (session 114's level), `needle-skip-2s`,
  `pitch-ride-2pct`, and key lock at -5% and +5% (own speeds). Every
  condition but key lock plays at two speeds: -3.31%, a half-bin speed
  (3.50 bins down, the half-bin shift of 0442's screening), and +3%
  (3.07 bins up, nearly whole). So the half-bin turntable speeds are
  measured on every condition and the control at -3.31% is the plain
  half-bin turntable play; 20 queries per recording. One panel file
  holds both arms; the present arm is searched with the absent arm's
  clusters left out of the index, as session 109 did.
- **D5 (02:55) The primary rule is the union, A58 or T3-44, at quota
  40** (the orchestrating thread's message allows it before the
  registration). Session 119's intended base is the union at quota 40,
  so a verdict under the union is the one it can use; the union makes
  every detection A58 makes confident and adds T3-44's, whose
  related-version cost on the shared panels is the union's whole extra
  cost (0542), so a gain under the union is charged that cost. A58 and
  the rule of 128 are counted beside every bar and decide nothing; the
  session's file named A58 as the fixed rule, and its counts stay as
  complete as the union's.
- **D5b (03:00) The adviser's report.** Its section on session 119
  asks that this session be checked under the union and that a new
  wrong identification from the Bullet Time pair be reported; D3c
  answers that on seen data (a related version, group (c), named once
  more by the candidate), and A1 and A2 count such detections on new
  recordings. Its other proposals concern sessions 116-118.

- **D6 (03:00) The pilot** (seen recordings: `refined_panel.py draw
  --pilot --seed 2159 --present 6 --absent 6 --exposed
  work/s114/ledger/ledger.json`, 240 queries; build `s115-b`; scored by
  `refined_panel.py score`, `work/s115/pilot/score-q40.json`). Timing:
  each of the base and the candidate, run side by side, took 3:33 for
  the panel, of which 157-159 s built the index; about 0.23 s of wall
  time per query (indicative: shared machine). The renders took 49 s.
  Under the union, both systems answered 0 of 12 needle-skip queries
  and 1 of 12 at pink noise of 0 dB SNR; control, pitch ride and key
  lock were at 12 of 12. Changed from the pilot, on the systems' common
  floor and not on any difference between them: the noise plays at 6 dB
  SNR (`pink-noise-snr-6db`), since at 0 dB both sit near the floor and
  the condition could show little difference either way; the needle skip stays as the
  session's file lists it, though it sits at the floor (0561). On the
  pilot's absent arm the candidate made one unresolved confident pair
  the base did not (a blend at 0 dB against a DJ mix file of the
  collection), and the base 15 under the union; both are seen data and
  only warn that the absent bar can fail through long files.
- **D7 (03:00) Sizes.** 200 present and 300 absent recordings, the
  session file's suggestion: 10,000 queries per system, estimated from
  the pilot at about 40 minutes per pair of systems side by side and
  about 35 minutes of renders, which leaves the secondary pair inside
  the night's time.

- **D8 (04:40) S1 scored.** `refined_panel.py shared` stopped on the
  candidate's chain lines: three renders of panel 1 hold the same weak
  detection (6 hits in 2 windows) with other windows, so a join by the
  detections alone was ambiguous. The join now takes the render's label
  first, then the detections (a small fix after the review, no second
  review). It still gives 0542's base counts (124, 65, 87). The
  candidate: 117 of 419 queries name a related version under the union
  (94 + 23), 70 under A58 and 92 under the rule of 100, the last two
  equal to 0472's. S1 holds (at most 129).

- **D9 (05:05) The outcome by the registration.** P1 (+97), P2, A2
  and S1 hold; A1 fails (8 new unresolved query-file pairs, bar 0). The
  variant ends: the removal (`git revert --no-commit 3c66ca3`, keeping
  `nas_panel.rs`'s `broadcast` and the scorer) was reviewed by Codex
  `gpt-6.2-sol` (high): every crate file but `nas_panel.rs` equals
  `afc29e8`; two low findings (a test of the shared join, wording)
  taken. Committed as `fae87cb`. The secondary pair was left running,
  since session 119 needs to know whether refinement helps at quota 20.

## The registration

Written and committed before the draw of the scored panel and before
any of its queries is searched. Scoring program:
`scripts/analysis/refined_panel.py` (`score --registered` and `shared`),
reviewed with the code before this commit.

**The panel.** `refined_panel.py draw --seed 2150 --present 200
--absent 300 --exposed
/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/exposed-115.json
work/s115/panels/s115-panel-seed-2150.json`, run once (session 109's
draw: clusters, eligibility, one 30 s excerpt per cluster from 15-85% of
the file, partners within the arm, the absent arm's whole cluster left
out of the index). The conditions and speeds of D4 and D6, 20 queries
per recording: 4,000 present (3,600 damaged, 400 clean) and 6,000
absent. After the draw, a check that no drawn cluster or partner is in
`exposed-115.json`. Seeds 2151-2158 are left unused.

**The systems**, on the same renders and the same index contents (one
panel file; each run's index audit must match it), build `s115-b`,
each run once with `--chain-windows`:
base `--invariant-variant query-dense+quota-40 --invariant-rule 128,123`
on `work/invariant/peaks-262` and `peaks-nas`; candidate
`--invariant-variant refined+query-dense+quota-40 --invariant-rule
128,123` on `peaks-262-refined` and `peaks-nas-refined`. Secondary:
version 1 `query-dense` and `refined+query-dense`, both
`--invariant-rule 50,45`, on the same stores respectively.

**The rules.** Primary: the union U, "A58 or T3-44", at quota 40, from
the chain lines (exact arithmetic, `window_rule.passes('AT', 44)`).
Counted beside, deciding nothing: A58 and the rule of 128 hits in 3
windows. Groups (a)-(d) by `nas_panel.group_of` with the present
`docs/pair-verdicts.txt`, `docs/same-titles.txt` and cluster files; a
blend's partner is neither right nor wrong. A query is right when a
confident detection is of group (a) or (b).

**The bars**, candidate against base, under U:

| Bar | Holds when |
|---|---|
| P1, present arm, damaged queries (every condition but control; 3,600) | the candidate's right answers exceed the base's by at least 1 point of the damaged queries (36), and an exact one-sided sign test over the clusters whose damaged queries net a gain or a loss gives p <= 0.05 |
| P2, present arm, clean queries (control at both speeds; 400) | the candidate's right answers at least the base's |
| A1, both arms | no confident group (d) query-file pair under the candidate that the base does not make on the same query |
| A2, both arms | the candidate's confident group (c) query-file pairs exceed the base's by at most max(2, 10% of the base's), rounded up |
| S1, shared panels' development halves (seen, 262 tracks), played file left out | at most 129 queries name a related version (the base: 124 under U, 0542, reproduced by `refined_panel.py shared`) |

**Why these bars.**

- P1's margin. On fresh corpus data at the rule of 100, the candidate
  gained 43 of 2,600 `robust` queries (1.65 points, 0471); its true hits
  rose 5.5-11.6% under each damage (0442), and at NAS scale the weakest
  right answers rose by 1.35-1.38 times (0492) while the fresh sweeps,
  at their ceiling, moved by +4 of 2,160 under A58. A gain of 1 point
  asks about 60% of the corpus's fresh gain on damaged queries of new
  recordings at the collection's size, where every query competes with
  40,000 files; less would not pay for a second store. The needle skip
  and much of the noise sit at the floor for both systems, so they
  dilute the margin; the denominator is fixed in advance anyway, to
  keep it from being chosen after the run. The sign test asks that the
  gain is spread over recordings, not carried by a few clusters whose
  queries move together.
- P2: refinement may help the half-bin control and cost the whole-bin
  one (0442: -0.8% and -0.7% at 0% and +8%); a net loss on clean queries
  ends the variant.
- A1 is session 119's admission rule ("no new wrong or unresolved
  confident detection") applied on both arms, query-file pair by pair,
  even beside a right answer. The pilot shows it can fail.
- A2: related versions are a wrong title in a tracklist, whatever the
  verdict, so they are charged. The allowance rests on the record: the
  candidate named 5 more related versions than the base on 87 at 262
  tracks (0472, panels built to contain shared audio), 1 more of 18 at
  NAS scale on fresh seeds under the rule of 128 (0492), and 1 more of 9
  on seen sweep 2031 under the union (D3c). Ten per cent rounds those
  up; a floor of 2 keeps a single relation played at two speeds from
  deciding it. One relation can still fail it through many queries,
  which is a real cost.
- S1 keeps 0440's bar in its form (the base's count plus 5, 92 = 87 +
  5 under the rule of 100) under the primary rule. The rule-100 count
  (92, 0472) and A58's are reported beside.
- The ratio of the weakest right answer to the strongest detection of
  another recording is reported only (the session's file): the weakest
  of the present queries' strongest right detections and the strongest
  detection of group (c) or (d) over both arms, each with its query,
  and the present queries without a right detection.
- The sign test's p is nominal: it treats clusters as independent,
  though each recording also plays as another cluster's blend partner.
  Reported beside, deciding nothing: P1's comparison without the two
  blend conditions (2,800 damaged queries), where no recording is
  heard in another cluster's queries.

**Review of this registration and its code** (Codex `gpt-6.2-sol`,
high; six findings, all taken before this commit): the shared count
reads the candidate's reports by its variant directory and requires 250
and 169 queries; `--registered` requires the panel's digest (written in
the draw's commit), quota 40 and the rule text of 128,123; the scorer
refuses base and candidate reports whose index audits or indexed counts
differ (both runs read one render directory and default search
settings, `work/s115/panel.sh`); the sign test is called nominal and a
comparison without blends is reported; the ratio is computed as the
session's file states it; D6's and 0571's wording corrected.

**Outcome.** Every bar holds: `refined` on quota 40 enters session
119's candidate set, opt-in, its code reviewed and kept. Any bar fails:
the variant ends and its code leaves the tree before WORK-DONE (the
commit that held it named in the notes). The secondary (quota 20,
`refined+query-dense` against version 1) is reported as counts under
U, A58 and the rule of 50, with the same tables; it decides nothing.

Rests on: 200 present and 300 absent recordings in 500 clusters, none
used as a query before (by `exposed-115.json`); the shared panels' 22
recordings in nine families (seen).

### The drawn panel (before any of its queries was searched)

`refined_panel.py draw --seed 2150 --present 200 --absent 300 --exposed
.../exposed-115.json`, run once at 03:02:
`work/s115/panels/s115-panel-seed-2150.json`, SHA-256
`839872ce1ae56b4e75389d6688aebead3d5ad567331ef65f6fda0f1bd9770842`
(written into `refined_panel.py` as `REGISTERED_SHA256`): 500
recordings in 500 clusters, 344 files left out, 10,000 queries. No
drawn cluster, member or partner is in `exposed-115.json`, and none is
in the panels sessions 116 and 120 had written by then.

## Running now

Nothing. Every run ended with `exit 0` (`work/s115/logs/queue.log`);
the renders and build `s115-a` were deleted at 06:05.
