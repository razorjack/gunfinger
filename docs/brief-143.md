# Brief 143: one evidence format, and one offline command that regenerates the published tables

The session's file, verbatim, follows. The rules shared by the night's
sessions are in `work/night-2026-12-19/common.md`
(`/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md`);
they are not copied here.

---

# Session 143 (publication): one evidence format, and one offline command that regenerates the published tables

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then CLAUDE.md's item 18 (the literature notes and the decisions of 2026-12-19) and `work/advice/astra-2026-12-19.md` ("Harness and release").

- NN is 143. Branch `s143-evidence-bundle`, made from `night-2026-12-19` (the base plus session 138's risk curves). Experiments 0840-0849. Add your documents to CLAUDE.md's item 18 as one sentence at its end (other sessions append there too; keep your addition to one sentence so the merge stays simple).
- Yours: `scripts/analysis/` (new files and their tests) and a new directory `docs/publication/`. Do not edit any Rust crate: sessions 137, 139 and 142 work in them tonight. If a format needs a field that only the harness can write, record that as a request in your notes and work from what the saved reports hold.
- CPU: 6 threads. No NAS-scale search and no NAS slot: this session reads saved reports and evidence. Time: start about 00:10; WORK-DONE by about 03:30.

## Why

The work now turns to publication: a website with the findings, and possibly a paper. The audio of the private collection can never be released, and neither can its peaks or hashes (they would let a third party test whether a recording is in the collection, and with enough of them rebuild a fingerprint index). What can be released is the evidence each claim rests on: for each query, which candidate got how many hits in which window, at which offset and speed, and what the truth was, with files named by opaque identifiers. A reader with that bundle can recompute every table, try another rule, and check the arithmetic without any audio.

Today that evidence is spread over reports of different shapes written by 130 sessions, read by scoring scripts that each know one shape. Two findings carry the publication so far, and both need to be reproducible from released files:

1. Short plays are lost to the placement of windows, not to weak evidence (0704-0705, 0712, 0760-0763; session 137 is re-measuring this tonight on fixed evidence with `--ladder-evidence`, in the worktree `s137-window-rules`; read its registration and format when it exists, do not wait for its results).
2. Engines compared at an equal rate of related versions named (0740-0743, 0800-0805 with `scripts/analysis/risk_curves.py` and `docs/experiments/data/0803-risk-curves.json`).

## Steps

1. **Inventory.** For the experiments above, list which saved files under `work/` hold the per-query evidence, their shapes, and which numbers of which experiment each reproduces. Say plainly where the evidence is gone or was never saved (then the published number cannot be regenerated, and the bundle says so).
2. **One schema.** Define a versioned, documented format (JSON Lines or Parquet-free plain files; no dependency beyond Python's standard library to read it) with three tables: *material* (opaque id per recording and per query, the family or cluster it belongs to as an opaque id, length, what kind of query: condition, play length, break kind, speed, seed), *opportunity* (one row per query and engine configuration: the truth, the answer, the strongest related and unrelated candidates with their hits, windows, span, offset and speed, cost fields where saved), and *evidence* where it exists (timed hits per candidate, as session 137 saves them). Write the schema as `docs/publication/evidence-schema.md` with the meaning and unit of every field, and how the error groups (a) to (d), (d1)/(d2) and (f) are derived from it. Design it so that session 137's evidence and a future public-data run (UnmixDB's open half, the public mixes) fit without a new version.
3. **Opaque identifiers.** Derive them with a keyed hash whose key stays in `work/` and is never committed, so identifiers are stable across exports and cannot be reversed to a path, artist or title. Titles, artists, paths, peaks, hashes and anything else from which a recording could be recognised stay out; state this as a rule in the schema page and enforce it in the exporter with a test (a fixture with a path-like and a title-like string must fail the export). Public material (UnmixDB, the public mixes) may carry its real public names in a separate column that is empty for private material.
4. **The exporter and the regeneration command.** `scripts/analysis/evidence_bundle.py export` reads the saved reports and writes the bundle under `work/release/<date>/` (not committed tonight: releasing is the user's decision). `scripts/analysis/evidence_bundle.py check <bundle>` recomputes, from the bundle alone, the published totals of at least: 0712 (636 and 777 of 900), 0761 or 0762's rule table, and 0802/0803's risk curves at the budgets the outcome names, and fails if any differs from the committed experiment. Tests on small fixtures; the real check run recorded as an experiment with the totals side by side.
5. **A second rule on the bundle.** Show the format carries a claim it was not built for: from the bundle alone, score one rule that no saved report scored (for example the two-window rule at a threshold the grid did not hold) on the opportunities where timed evidence exists, and say where it cannot be scored and why.
6. **Size and privacy.** Report the bundle's size, row counts, and what an adversary could learn from it: can a reader tell that two opaque ids are versions of one track (yes, by design: say so), can they tell which track it is (they must not), does any field leak collection size or listening habits beyond what the publication states anyway. This paragraph goes to the user with the decision to release.
7. Write `docs/publication/README.md`: what the bundle is, how to check it, which claims it covers and which not yet.

The reviewer should look for: a total "reproduced" by reading the committed result instead of recomputing it, identifiers that are plain hashes of paths (reversible by anyone who guesses the path), a text field that carries a title or path into the bundle, and a schema that only fits tonight's reports.

Your final message: the inventory (what can and cannot be regenerated), the schema in ten lines, the check's totals side by side with the experiments', the bundle's size, and the privacy paragraph.

---

## State at the start (00:05, 2026-12-20)

Branch `s143-evidence-bundle` at `fe66d431` (`night-2026-12-19`: the base
plus session 138's risk curves). Session 137 runs in `s137-window-rules`;
its seen evidence of 0712's panel (`work/s137/seen/evidence.jsonl`, 2,100
queries with both grids' timed hits) is complete on disk, and its
registration 0790 is committed on its branch. No search and no NAS read
in this session; 6 CPU threads.

## Plan (times indicative)

- 00:10-00:40 read; inventory of the saved files behind 0712, 0761-0762
  and 0802-0803.
- 00:40-01:50 schema, keyed identifiers, `evidence_bundle.py export`
  reusing the checked loaders of `grid_cost.py` and `risk_curves.py`.
- 01:50-02:30 `evidence_bundle.py check` (standard library only, reads
  the bundle alone), the second rule, tests on fixtures.
- 02:30 review (Codex `gpt-6.2-sol`, high), the real export and check.
- 02:50-03:30 experiments 0840-0843, `docs/publication/`, notes, status,
  roadmap; WORK-DONE.

## Decisions

- **D1, reuse of the scorers' loaders.** The exporter reads the saved
  reports through `grid_cost.py` (`panel_rows`, `ladder_queries`,
  `invariant_queries`) and `risk_curves.py` (`load_material`, `assign`,
  `classify`), so every check those loaders make (panel digests, the same
  queries in both engines, confident flags reproduced by each run's rule)
  runs at export, and each exported level is compared with
  `risk_curves.load_material`'s. The checker, by contrast, is written anew
  and imports nothing: it must run from the bundle alone, and a second
  implementation of the arithmetic is itself a check.
- **D2, one class per candidate.** The finest classes of 0801 (a, b,
  partner, c, f, d1, d2); 0712's and 0762's group (d) is f, d1 and d2. On
  0712's 2,100 queries the collapse equals `grid_cost.py`'s group for every
  ladder and R detection (checked at export). The shared panels carry
  their scenario role instead.
- **D3, the export floor.** The NAS ladder reports hold 953,885 candidates,
  25,828 of them at 20 hits or more. The bundle keeps candidates from 20
  hits (the lowest rule any published table reads, 0803) and records the
  floor per run and configuration; `check` refuses a rule under it. Every
  other run is exported whole above its own saved floor.
- **D4, identifiers.** HMAC-SHA256 under a 32-byte key made by the exporter
  in `work/s143/bundle-key.txt` (mode 0600), truncated to 64 bits with a
  kind prefix; a collision fails the export.
- **D5, the published values.** `check` holds the values printed in the
  experiment files as constants and compares each recomputed value at the
  digits printed; a published zero must be zero. Nothing is read from the
  saved score files.
- **D6, 0742's one reclassified pair.** The bundle's classes use the frozen
  cluster map by file (0800); 0742 used the panel file's clusters, so one
  s109 absent pair is (a) in the bundle and (d) in 0742. `check` counts it
  as (d) to regenerate 0742 and requires exactly that one pair.
- **D7, the second rule.** Three grids every 10/3 s on session 137's seen
  evidence: a replay that session 137's registration does not list (it
  replays the integer starts and the union of 0 and 5). Reported as a
  development reading of seen data, without a cost (the timed evidence of
  the shared panels was incomplete).
- **D8, review 1** (Codex `gpt-6.2-sol`, high, of the code and the schema
  page): 12 findings, all taken. The key path may not lie in the output
  directory and the key file must be private; public names may not hold a
  directory, and the manifest's strings are checked; the reader checks row
  counts, unique keys and evidence references both ways, the queries
  behind 0712 and 0800, and every floor a rule reads (both grids,
  calibration); published zeros are compared exactly; the 0742 exception
  is pinned to one pair; the bootstrap resamples clusters, as
  `grid_cost.py`; candidates say why they are untimed; `_strongest` no
  longer ranks a candidate without a level above one with a level; the
  schema gains optional `play_classes` (per-play class in a mix) and
  `reference_seconds` (public material only); the replay tests split a
  window. Its first finding, that published experiment texts name
  recordings beside exact hit counts and so label identifiers, is a
  release condition and goes to the user (0843, decisions queue).
- **D9, the numbers review** (Codex `gpt-6.2-sol`, high, of 0840-0843
  and the other documents against the outputs): it reran `check` (all
  comparisons passed) and found that session 137's shared-panel evidence
  (419 queries, `s137/lines/`) was complete before the export, against
  0840 and 0842. Taken: the exporter adds it as run `s137-shared`, `rule`
  scores the three-grid rule's cost (106 of 419, as two grids replayed),
  the bundle was written again and checked (241 comparisons). Also taken:
  point values are matched at the printed precision, not "exactly";
  0841's counts describe comparisons, not values; 0842 states "at least"
  in its rule; 0843's sizes and the candidates of the NAS runs apart from
  the shared panels; the duplicate share is of the files observed; the
  mutation run is saved (`work/s143/mutation.txt`); 0781's 776 was on
  session 136's re-renders; the README's stranger arms and "every rule"
  limited to the saved floors. The code change (one more source read by
  the same loaders, one more summary in `rule`) had no second review, as
  the common rules allow for small fixes.
