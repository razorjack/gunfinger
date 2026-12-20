# Brief 153: wrong versions by placement on new recordings with an indexed relative, registered

Session 153 of the night of 2026-12-19 (product and publication). The
rules shared by the night's sessions are in
`/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md`
(not copied). The session's own file follows verbatim.

---

# Session 153 (product and publication): wrong versions by placement on new recordings with an indexed relative, registered

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then, and no more than these: ADR 0028 and decisions queue item 1; experiments 0905 (session 148: the one-search rules on the shared panels by offset), 0830-0832 (session 142: the same test for the second grid), 0146-0148 (where that test comes from), 0790 and 0794 (session 137: the rules' text, the evidence, the fresh panel and how it drew recordings), 0920-0923 (session 151: the absent arm on new recordings, and why it dropped a shared-passage arm), and `docs/publication/paper/open-questions.md`, item 1.

- NN is 153. Branch `s153-relatives-by-placement`, made from `night-2026-12-19` (every session of the night). Experiments 0940-0949. Add your documents to CLAUDE.md's item 10 as one clause at the end of its list.
- Yours: one scorer in `scripts/analysis/` with tests, reusing `window_rules.py`, `fresh_strangers.py` and the harness's `--ladder-evidence` and `--window-rule` unchanged. No Rust change unless a panel cannot be made otherwise; then small and in `crates/gunfinger-eval` only.
- **Do not edit `docs/publication/paper/`**: session 154 rewrites the draft at the same time. Put what the paper needs (the rows B2, B3 and N2 of `claims.md` as you would change them, and the sentences) into your outcome experiment; the orchestrating thread folds it in.
- CPU: 22 threads; NAS slots: three. Time: it is about 07:05. **Registered by 07:55; the search ends by 08:50 (size it from a timed pilot); WORK-DONE by 09:20.** A smaller registered panel that finishes is the goal.

## Why

Tonight's product recommendation is `identify --window-rule shifted` (240 hits in 3 windows of the first grid or of the grid 5 s later, on one search's hits): it finds the short plays a second search finds, at no added search time. Rules of fewer windows find a quarter more short plays. What separates them is one test on seen material: on the development halves of the two shared panels at 262 tracks (0905), two windows at 240 and overlapping windows at 242 add 35 wrong result-file pairs over today's rule and make four 10 s passages newly wrong, while `shifted` adds 6 and the second search 10. Session 151 registered the absent-recording half on 3,000 new recordings (`shifted` names nothing beyond today's rule; 0921) and dropped the shared-passage half, because passages bounded by the engine's own alignments would make the engine its own judge.

The half that is missing does not need shared passages to be known in advance. Take recordings that have a related version in the index (a remix, a VIP, an edit, a remaster: the collection's families), new to the ledger, and play **passages drawn at random** from them, at a continuous start against the window grid. Where a passage happens to be shared with the relative, a loose rule names the relative; where it is not, no rule does. Every rule reads the same plays from one saved evidence, so the comparison between rules is fair without anyone deciding which passages are shared. This is the shared panels' test on material nobody chose by ear and nobody has searched.

## Steps

1. **Design, timed pilot, registration** in one commit before any registered query is searched:
   - **Recordings:** present recordings new to the ledger (rebuild it first; session 151's 3,000 clusters and session 137's 600 are exposed) that have at least one file of another cluster in the index related to them by the frozen snapshot (documented relation, same title, or the family hash session 138 used: say which and how many of each; the snapshot's digests are in 0920). As many as the time allows; say how many such recordings exist.
   - **Plays:** from each recording, passages of 10, 15 and 20 s at starts drawn uniformly over the recording (several per recording if the count of recordings is small: say how the resampling then treats them), at one speed (say which and why), between surroundings from absent recordings, the play's start in the query drawn continuously over 0 to 10 s. Two arms from the same renders: the played recording indexed, and the played recording left out with its whole cluster.
   - **Rules:** today's, the second grid, `shifted-240`, `two-windows-240`, `overlapping-200`, `overlapping-242`, as 0920 defined them, replayed from the saved evidence, with the product's code path checked on a sample as 0922 did.
   - **Counts, per rule:** with the recording indexed: plays where the played recording is named; plays where a relative is named and the played recording is not (a wrong version); plays where a relative is named beside it. With it left out: plays where a relative is named; plays where a file of group (d2) is named. All as plays and as recordings, with intervals by resampling recordings.
   - **Registered readings:** (1) `shifted-240` names a wrong version (recording indexed) on no more plays beyond today's rule than the second grid does; (2) `two-windows-240` adds more such plays over today's rule than the second grid does (0905's finding); (3) the same two with the recording left out, for relatives named. State before the run what would count as 0905 not repeating (for example: no rule names a wrong version on any play, which would mean random passages rarely fall on shared material; then report how many plays had a relative with 60 hits or more, as the measure of how often the test could bite).
2. **Run and score once** by the registered script. Extend the ledger with the recordings used.
3. **Outcome:** each reading with its count and interval; beside it, the short plays each rule finds on this panel's indexed arm (the gain, on the same plays as the cost); what it means for decisions queue item 1 and ADR 0028's "What is missing" (update both), and the text for the paper's rows B2, B3 and N2 in your outcome experiment. List pairs for listening by name in the notes only.

The reviewer should look for: recordings the ledger shows were used, a relative that is in fact the same audio (a duplicate cluster is not a wrong version: say how you tell them apart), plays of one recording resampled as if independent, thresholds touched after the run, and a reading called confirmed when the panel had too few shared passages to test it.

Your final message: the panel as registered and as run, the table per rule on both arms, each registered reading with its outcome, and what it changes for item 1 and for the paper's second point.

---

## State at the start (07:01)

Branch `s153-relatives-by-placement` from `night-2026-12-19` at
`40ca6ef3` (sessions 151 and 152 merged). Machine load 1.1 at 07:04.
NAS share over the cable (local address 192.168.88.250, checked 07:07).
Build `s153-a` at `40ca6ef3` (`work/bin/s153-a/`).

## Plan (times indicative)

- 07:05-07:35: ledger, the count of new recordings with a relative, the
  scorer and its tests, a timed pilot on seen recordings, the draw, the
  review, the registration (0940).
- 07:35-08:50: the registered search, chunk by chunk, both arms of a
  chunk side by side in two NAS slots; the product check in a third.
- 08:50-09:20: score once, outcome (0941-0943), documents, WORK-DONE.

## Decisions

- **D1. The relation is a name rule (07:06).** The ledger rebuilt by
  `query_ledger.py ledger` (12,388 clusters, session 151's 3,000
  included). Every one of the 504 clusters with a same-title line (6
  clusters), a documented relation (78) or session 86's measured passage
  (the links of session 138's families) is in the ledger, so the frozen
  snapshot relates no new recording. The conservative option that keeps
  the test: a relation fixed by name before the run, independent of both
  engines: an indexed file of another cluster with the same artist key
  and the same title key (`stranger_tail.artists`, `title_key`). 2,402
  new eligible clusters have one.
- **D2. Duplicates are told apart by version words.** A relative whose
  name carries the same version words as the played file (brackets and
  trailing VIP, remix, edit, ...; format words removed) is `same-name`:
  possibly the same audio that session 86's clustering did not join. It
  is counted apart and never as a wrong version. 118 of 1,905 relative
  clusters are `same-name`.
- **D3. Plays.** One passage per recording (1,473 drawable, enough for
  one each, so no recording is played twice), start uniform over
  [0, length - 22 s], 10, 15 and 20 s from that start at -3%, cut between
  passages of one absent surrounding recording per play, new to the
  ledger and with no name relative indexed. The harness places the play
  at 5 s plus a seeded offset uniform over 0-10 s (1 ms grid); each chunk
  has its own panel seed so the offsets differ between chunks.
- **D4. Arms.** Two panel files per chunk with the same excerpts; the
  absent arm leaves out all 1,400 played clusters, the present arm only
  the surroundings. The pilot's renders of the two arms are
  byte-identical (180 files).
- **D5. Readings on plays newly wrong over today's rule**, with a
  testability floor of 5 recordings with a relative named under some
  registered rule, fixed before the run (0940).
- **D6. Size from the pilot (07:13).** 45 plays per arm in 53 s at 11
  jobs, both arms at once: 1,400 recordings in 7 chunks of 200 (600 plays
  per arm per chunk, about 9 minutes per chunk), cutoff 08:50.
- **D7. Product check** on chunk c1's present arm (600 plays), in a third
  NAS slot at 2 jobs while the main queue runs at 10 + 10 jobs.
- **D8.** `shifted-198` and `two-windows-187` (0794's matched
  thresholds) are reported beside, not registered.
- **D9. Review 1 taken (07:17-07:20).** Codex `gpt-6.2-sol` (high),
  read-only. High: (1) a label word alone made two names another version
  (`(Remix - Switch)` against `(Switch)`): generic label words no longer
  count, and the panel was drawn again with the same seed (recordings,
  starts, partners and left-out files unchanged, checked; 1,692 version
  links and 213 `same-name`, 168 recordings with only `same-name`
  relatives); (2) the pooled testability floor could pass on one rule's
  additions: each reading now needs its own two rules to add on 5
  recordings, and 0905's verdict is stated per arm with a `mixed` outcome.
  Medium: the 0905 count is kept apart from the primary; `beside`
  excludes `same-name`; every count has play and recording intervals;
  `product-check` exits non-zero on a failed bar; the score runs the
  replay check first and checks K against the log again; the queue
  starts no chunk at or after 08:50. Wording: 1,905 links to 1,898
  distinct clusters; the name rule needs both keys, (d1) one.
- **D10. Registered and running (07:20).** Registration `87253182`
  (`work/s153/REGISTERED`). tmux `s153-queue` (`work/s153/queue.sh 10`,
  log `work/s153/logs/queue.log` and one log per step) and `s153-check`
  (`check.sh panel 1532 2`). The render queue (18 jobs, renders only)
  overlapped the search's first four minutes (07:20-07:24): above the
  session's 22 threads for that time. Next: at the end of the queue or
  08:50, `work/s153/score.sh`.
- **D11. Run and score (07:20-08:38).** All 7 chunks searched by 08:23
  (K = 7); the product check on c1's present arm ended 07:44 and holds.
  Scored once at 08:38. Every reading is not tested (relatives named on
  6 recordings). Renders deleted at 08:41. The numbers review of
  0941-0942 by Codex `gpt-6.2-sol` (high) before the final commit.
- **D12. Numbers review taken (08:50).** Codex `gpt-6.2-sol` (high):
  every table, interval, replay total, product-check count and K match
  the reports. Corrected: `shifted` names the Galactica VIP on both arms
  (beside the played recording when indexed); the 6 recordings are
  detections, not a measure of shared audio, and the conclusion is that
  this draw did not test the comparison; B3 and N2 name the measured
  counts, the 0.10% bound belongs to 0921, a [0, 0] interval is an
  observed zero without an upper bound; the product check covers five
  rules; the gain is 696-2,096 plays; the load figures are marked as read
  in the session.
