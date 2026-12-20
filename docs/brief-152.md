# Brief 152: the registered results of the night in the evidence bundle, checked offline

The session file, verbatim (the shared rules are `work/night-2026-12-19/common.md` in the main checkout, `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md`; they bind this session and are not copied here):

> # Session 152 (publication): the registered results of the night in the evidence bundle, checked offline
> 
> Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then `docs/publication/README.md` and `evidence-schema.md`, experiments 0840-0843 (session 143: the bundle and its check), the notes "Session 143" and "Session 141" (what each says an export of the other's data needs), 0790-0795 (session 137), 0850-0854 (session 141), 0900-0909 (session 148), and `docs/publication/paper/open-questions.md`, item 3, with `docs/publication/paper/check_numbers.py` and `check.md`.
> 
> - NN is 152. Branch `s152-bundle-fresh`, made from `night-2026-12-19`. Experiments 0930-0939. Add your documents to CLAUDE.md's item 18 as one sentence at its end.
> - Yours: `scripts/analysis/evidence_bundle.py` and its tests, `docs/publication/` (not `paper/draft.md` beyond what step 4 says). No Rust change. CPU: 4 threads. No NAS slot and no search: this session reads saved evidence and reports. Time: **WORK-DONE by 08:45**.
> 
> ## Why
> 
> The paper's first draft (`docs/publication/paper/draft.md`) rests its Sections 5.1 to 5.3 on two results registered tonight: session 137's fresh panel of 9,000 queries on 600 new recordings (0794) and session 141's 702 plays generated from public data (0851). The evidence bundle of session 143, which lets a reader recompute published tables without any audio, covers neither: it was exported before they existed. So the paper's central numbers are the ones a reader cannot check offline, and the draft's own list of holes names this third.
> 
> Session 143 designed the schema so that both fit without a new version (optional `mix`/`play` rows, public names for public material). Session 141 could not do the export in its time and wrote down what it needs.
> 
> ## Steps
> 
> 1. **Export** into a new bundle under `work/release/<date>-b/` (not committed; releasing is the user's decision, decisions queue item 21): session 137's fresh panel with its timed hits (`work/s137/fresh/evidence.jsonl` and its reports; the panel file and the registered script are named in 0790), its re-search of session 135's absent recordings with evidence, and session 141's 702 public plays in both arms (target indexed, target held out) with real public names in the public columns. Private identifiers stay opaque under session 143's key; the validator's refusals stay as they are. Keep the earlier bundle's content, so that one bundle carries everything.
> 2. **The check recomputes, from the bundle alone,** and compares with the committed experiments: 0794's registered comparison (2,894 and 3,772 of 4,000, the difference and its interval), the split of today's misses (1,225 / 246 / 111), the share of the second grid's rescues made by its second decision (469 of 476 and the interval), every rule's plays found and stranger margins in 0794's table; 0851's table by length and join for every rule, its three registered readings with intervals, and the absent control; and the totals of 0906 that follow from 137's evidence. Where an interval depends on a resampling order that the bundle cannot reproduce (as 0802's did), say so and make the order reproducible from opaque identifiers for new results.
> 3. **Prove the check recomputes:** alter one timed hit and one class in a copy and show which comparisons fail. Report the bundle's size, and what the new content discloses beyond 0843's paragraph (timed hits of 9,000 private queries: can anything about a recording be learned from the times and deviations of its hits? State what you checked).
> 4. **The paper's number check:** extend `check_numbers.py` so that every number of `draft.md` that the bundle now covers is compared with the bundle check's recomputation, not only with its experiment file; record the run in `check.md` (how many of the draft's numbers are now checked against recomputed values, how many only against text).
> 5. **The public half as a kit:** `docs/publication/README.md` gains a section a stranger can follow: download UnmixDB (which files, which digests), run the recipe of `unmixdb-window-test.md`, run the bundle's check on the public part alone, expect these counts. Test the public-only check from an empty directory with only the public part of the bundle present.
> 
> The reviewer should look for: a number "recomputed" by reading the committed result, a private name or path in a public column, an interval compared loosely where it could be exact, and a public-only check that silently needs a private file.
> 
> Your final message: what the bundle now covers, the check's comparisons (how many, which failed first and why), the size and the disclosure paragraph, how many of the draft's numbers are checked against recomputation, and whether the public kit runs from an empty directory.

## State at the start (06:00, 2026-12-20)

Branch `s152-bundle-fresh` at `dcc95fff` (`night-2026-12-19`). Session 143's bundle `work/release/2026-12-20/` (manifest `9878b044...`) covers 0712, 0760-0762, 0742, 0802-0803 and session 137's seen and shared evidence; not 0794, 0851 or 0906. The key is `work/s143/bundle-key.txt`. Inputs read (main checkout, read only): `work/s137/fresh/` (9,000 queries, 622 MB of evidence), `work/s137/s135/` (3,000 control queries of session 135, searched again with the evidence), `work/s141/plays/plays.json` and `work/s141/runs/` (702 plays, present and five held-out folds).

## Plan (times indicative)

- 06:35-07:30 export and check code (`evidence_bundle.py`), tests; export into `work/release/2026-12-20-b/`.
- 07:30-07:50 the check, the mutation run, the size and disclosure checks.
- 07:50-08:10 `check_numbers.py`, the public kit and its test from an empty directory.
- 08:10-08:40 review, experiments 0930-0934, notes, commit, WORK-DONE.

## Decisions

- D1. New vocabulary values within version 1 (the schema allows this): panel `s141-unmixdb-seed-2410`; runs `s137-fresh` (the fresh panel), `s137-s135` (session 135's absent controls searched again with the evidence), `s141-present`, `s141-held-out`; conditions `amid11s-*`, `amid22.1s-*`, `amid30s-*`, `amid44.1s-*`. No field is added.
- D2. UnmixDB's public name is `<set>:<file name>` (for example `set044:pntg001-02-charles_tone-she_had_an_idea.excerpt40.mp3`). The validator refuses a `/` in a public name and stays as it is; the colon keeps the order of session 141's targets, so its resampling of recordings (sorted by target) is reproduced exactly from the bundle.
- D3. Each UnmixDB play is two material rows (present and held out), since a query is one row and one arm; their identifiers differ by arm.
- D4. 0794's intervals resample private cluster keys in sorted order, which opaque identifiers change. The check recomputes each of them in the opaque order and compares each end with a stated tolerance (below), and prints the opaque-order interval as the bundle's own, reproducible value. Point values, counts and 0851's intervals are compared exactly at the printed digits.
- D5. Fresh plays carry `play_onset_seconds` (5 s plus the drawn offset, as `window_rules.play_onset`); it is a time in a generated query, not in a recording.
- D6. The exporter writes every detection the harness kept (floor 3 hits, as `s137-seen`), not session 143's 20 for the NAS runs: 0794's split of misses counts "no candidate" against detections from 3 hits. The bundle grows by 727,206 + 324,513 candidates (0933).
- D7 (review, Codex `gpt-6.2-sol`, high; six findings). Taken: (1) `export-public --any-plays` accepted any file name under a set directory and would have written it into `public_name`; every target and surroundings must now be one of the 141 excerpts listed in 0854's digests (a test with a made-up "Artist - Title" name). (2) `check_numbers.py` ignored signs and could not match a percentage; a signed number now needs a value of its sign, a percentage also matches 100 times a share, and `check.md` states that a match is a pool match. (4) 0793's strongest d2 and margins for all seven rules, and 0906's zero d2 for L+S, are compared. (5) The D4 split derives the second grid's decision from 240 hits in 3 windows, and a comparison checks that every saved flag of the fresh panel agrees. (6) 0851's unknown misses are compared separately (0). Recorded as a limit, not changed: (3) class `f` is assigned before the name link is tested, so an `f` file without a name link counts as d2 for session 137's scorer but not in the bundle; the check prints the strongest `f` beside each d2 maximum it compares (0931). Not taken: carrying session 135's two explained pairs as opaque identifiers (a new field or a vocabulary of pairs: version 2).
- D8. The bundle was exported again after D7 (the export code changed only by the inventory check). Its decompressed tables equal the first export's, but the `.gz` digests differed, since gzip writes the time into its header. The `.gz` tables are now written with a zero time and no file name, and the bundle was exported a third time: decompressed content identical to the first two, and two exports of the public part with one key give identical digests. The final check, the public part and the empty-directory test use the third export.
- D9. The numbers review (Codex `gpt-6.2-sol`, high) of 0930-0934 and the session's other texts: 11 corrections and 3 qualifications, all taken in the final commit. The throwaway-key public check was run again to keep its output (`work/s152/throwaway-key-check.txt`, 40 of 40); the first check's output (384 of 384) was overwritten by the final run, as 0931 says.
