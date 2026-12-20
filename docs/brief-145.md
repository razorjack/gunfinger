# Brief for session 145: both engines on two real public mixes, with a public index and then with the private collection around it

Session 145 runs on the night of 2026-12-19 to 20, unattended, on the
Linux machine, beside other sessions of that night. The rules shared by
that night's sessions are in `work/night-2026-12-19/common.md` (main
checkout, not tracked); they bind this session where the file below
does not differ. The session's own file follows verbatim.

## The session's file

### Session 145 (publication): both engines on two real public mixes, with a public index and then with the private collection around it

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then CLAUDE.md's item 18, `docs/research/2026-12-19-public-mixes-review-notes.md`, session 140's experiment files (0820-0822; 0820 names four positions where two candidate files exist and only listening or a search can tell which was played: for the development mixes index both candidates and report which one the mix matches) and its manifest `docs/experiments/data/0820-public-mixes-manifest.tsv`, and `work/datasets/public-mixes/README.txt`.

- NN is 145. Branch `s145-public-mixes-search`, made from `night-2026-12-19` (which holds session 140's manifest). Experiments 0870-0879. Add your documents to CLAUDE.md's item 18 as one sentence at its end.
- Yours: scripts in `scripts/analysis/` with tests; no Rust change is expected (the product's `index` and `identify`, the harness's `scan`). If a harness change is needed, keep it to `crates/gunfinger-eval` and small; session 144 works in the product and core crates.
- CPU: 6 threads (8 once the orchestrating thread says so); one NAS slot for the runs that load the NAS index. Time: registered within 60 minutes; WORK-DONE within 3.5 hours and by 08:15 at the latest.

#### The rule above all

The user decided the roles on 2026-12-20 (`docs/decisions-queue.md`, "Decided"). **Development: "Break the Mixter" volume 1 and "Toucan Music presents 2010".** Kept for one final registered test: "Break the Mixter" volumes 2 and 3 and "Toucan Music presents 2017". **No file of the kept mixes, and no source track that only they play, is decoded, fingerprinted, indexed, searched or listened to.** A source track that a development mix and a kept mix both play (check the manifest) is treated as kept: leave it out of the index and say which positions that removes. Build your file lists from the manifest by mix, and have the script that builds them refuse any path under a kept mix's directory; test that refusal.

#### Why

Everything the project measured on real DJ mixes is private: the three development mixes cannot be released, and neither can the collection. These two mixes are real mixes by real DJs whose source tracks are downloadable under open licences. A result on them is one a reader can rerun from the audio: the product's command, a public index, a public mix, a tracklist. It also answers what no generated test can: what a real public mix contains (how long its plays are, how far speed is changed, how much is blended), and whether the engines' behaviour on private mixes shows up on public ones.

The tracklists are untimed: they give the order of the tracks, not start and end times. Scoring is therefore by order and identity, and the times the engines report are proposals for the annotation the user may later check by ear.

#### Steps

1. **The public index.** Index the source tracks of the two development mixes with the product's command into a scratch store under `work/s145/` (never into the user's stores), for the ladder and, with the harness, for the invariant engine (R and P2 as the session rules define them). Record the commands, builds and the store's digest.
2. **Register** the scoring before the first search: a track of the tracklist is found when the engine names it confidently, and the order of the confident plays is compared with the tracklist's order (report the longest common subsequence, plays out of order, and tracks named that the list does not hold, each named). The tracklists are the public pages'; one position of a mix may be unknown or disputed (the manifest says). State what counts as an error and what as a finding about the tracklist.
3. **Search** each development mix with `identify` (the ladder: default; with `--shifted-windows`; with `--under`) and the harness's invariant engine (R, P2). For each: tracks found of those indexed, the reported start and end of each play, speed (the review expects real speed changes: the sources' tempo tags run from 151 to 190 BPM), hits, windows; for tracks not found, the strongest candidate below the confident level and what kept it from confident (hits, windows, span). Where the engines disagree on a play, list it for listening.
4. **What these mixes contain** (this is a result on its own, and the publication needs it to say how real mixes differ from generated ones): distribution of play lengths as detected, of speed changes, of the overlap between successive plays; stretches with no confident match and their lengths; how many plays are shorter than 30 s (the lengths at which the window effect acts).
5. **The private collection around it.** Search the two mixes against the NAS index plus the public tracks (the harness's means of combining a small index with the saved NAS index for one search; write no private store, and hold a NAS slot). Do the public tracks stay found, does any private recording get named confidently, and are those names related versions that the collection really holds (a public track that is also in the collection would be a real match: list such cases by artist and title in `work/` only, and in tracked files only as counts, since the collection's contents are private).
6. **Proposed annotations.** Write, per development mix, a table of position, artist, title, proposed start and end, speed, and which engines agree, as `docs/experiments/data/0870-<mix>-proposed-times.tsv` (public facts and measurements only), marked as proposals not checked by ear. Estimate what checking by ear would take the user.

The reviewer should look for: a kept mix or its tracks touched (check the file lists and the logs), a private title or path in a tracked file, an order score that counts an out-of-order repeat as an error without saying so, and proposals presented as truth.

Your final message: tracks found per mix and engine, what was not found and why, what the mixes contain (lengths, speeds, blends), the outcome with the private collection around, and what remains for the user's ears.

## State at the start

- Branch `s145-public-mixes-search` from `night-2026-12-19` at
  `e5301561` (session 140's manifest merged). Started 00:16 on
  2026-12-20.
- Build `work/bin/s145-a` from `e5301561` (no code change by this
  session): `gunfinger` for `index` and `identify`, `gunfinger-eval` for
  the invariant engine (R, P2) and the NAS-scale runs.
- Data: `work/datasets/public-mixes/` (session 140; README read), the
  manifest `docs/experiments/data/0820-public-mixes-manifest.tsv`.

## Plan (indicative times; the machine is shared)

1. 00:20-01:10: file lists and the scratch corpus from the manifest
   (`scripts/analysis/public_mixes.py lists`, refusing kept paths); the
   scoring program; registration 0870, committed by 01:16. The public
   stores (ladder by `gunfinger index`, invariant by `gunfinger-eval
   invariant-store` for R and P2) are built meanwhile: indexing is not
   a search.
2. Review of the scripts (Codex `gpt-6.2-sol`, high), fixes, commit,
   before any search.
3. 01:30-02:00: the searches at the public index: `identify` default,
   `--shifted-windows`, `--under`; R and P2 by the harness's `scan`.
4. 02:00-02:40: the NAS index plus the public tracks, one NAS slot: the
   ladder by the harness's `scan --other-peaks-dir`, R and P2 by
   `invariant-nas scan`.
5. 02:40-03:30: scores, experiments 0871-0875, proposed times (0870
   data files), numbers review, documents, WORK-DONE by 03:45.

## Decisions

- **D1 (positions shared with kept mixes).** The manifest shows no
  source track of B1 or T10 that a kept mix also plays: no SHA-256 and
  no artist and title in common (checked by `public_mixes.py lists`,
  which leaves such a track out). No position is removed. Three works
  cross the split as other recordings (T10 #5, #11, #13 against B2 #7,
  T17 #8, #16; 0822). The rule names source tracks, so the development
  recordings are indexed; the kept recordings are not touched, and
  0822's proposal (score those kept plays separately in the final test)
  stands.
- **D2 (the harness needs start times).** `gunfinger-eval scan` reads a
  `tracklist.toml` with increasing `start` values, and the tracklists
  are untimed. The scratch tracklists carry placeholder starts one
  minute apart, marked in each file; the scan's search does not use
  them and the scorer reads only detections and per-track strongest
  candidates, never the harness's own scoring by time.
- **D3 (the harness's ladder scan).** The product's JSON lists plays of
  60 hits or more only, so the strongest candidate below that level for
  a track L misses is read from the harness's ladder scan of the same
  mix at the same store (named L-scan), which reports every detection
  of 2 windows or more.
  L-scan is scored but neither compared nor drawn on for the times.
- **D4 (smoke test).** Report formats were checked on one source track
  (T10 #18) as its own query, 90 s by `identify` and whole by the
  harness's scans; no mix was searched before the scorer's commit.
- **D5 (stores).** Scratch stores under `work/s145/stores/` (ladder 37
  records by `gunfinger index`; R by `invariant-store` with the default
  front end, as `peaks-nas`; P2 with `--invariant-front-end pooled-3`
  and the refined variant, as `peaks-nas-pooled-3-refined`). Digests of
  the sorted files' SHA-256: ladder `e7b0d973046a73d4`, R
  `3b7a2fbaba4572ad`, P2 `ffade6a381f602c3`
  (`work/s145/store-digests.txt`). Build `s145-a`: `gunfinger`
  `367c4e46...`, `gunfinger-eval` `68ef2159...`.
- **D6 (kept tracks inside the collection).** The NAS-scale runs
  search the collection's own records, which the file lists do not
  control. A kept track the collection holds would be indexed there. A
  check by fingerprint would need the kept files read, which is barred,
  so the check is by name: the 40,666 collection paths
  (`invariant-nas files`, `work/s145/private/nas-files.json`) were
  searched for each kept position's title and artist (letters and
  digits only, parentheses dropped; 41 positions with a title of five
  characters or more). No path holds a kept track's artist and title.
  Six kept titles occur in paths of other artists' tracks, and one kept
  artist name occurs only in other artists' titles. The five shorter
  titles, checked afterwards by the numbers review, match no path by
  artist and title either. The runs go
  ahead. The limit: a rip of a kept track under another name cannot be
  excluded, and any confident collection name in those runs that reads
  as a kept track would be reported.
  The same reading for the development tracks (for step 5): no
  collection path holds a development track's artist and title, and no
  development artist name of five letters or more occurs in a path;
  development titles occur in paths of other artists' tracks only
  (`work/s145/private/namecheck.json`).
- **D7 (review 1, Codex `gpt-6.2-sol`, high, before any search).**
  Findings taken: `lists` now refuses a corpus holding files it did not
  put there and a development mix with a kept file's digest (tests
  added); the product's plays are read by segment with each segment's
  confidence, so the 20 s merge acts alike on every engine, `--under`
  plays are merged apart and `same_audio` files count as names; the
  exporter of times checks each file against the position's public
  files, and scores refuse an output path inside the repository; the
  reasons for not being confident give raw and counted figures beside
  the rule instead of naming one branch; the overlap of successive
  plays is the seconds both cover; disagreements include different
  files of one position; L-scan's strongest detection is attached to
  L's misses; `compare` reads the collection runs (distinct files, kept,
  lost and gained positions). The registration was revised to say all
  of this, that off-list plays are left out before consecutive plays of
  one position are counted once, and that lengths are detected spans.
  Kept tracks in the collection: D6.
- **D8 (tempo tags).** The session file cites tags of 151 to 190 BPM;
  0822 attributes them to the drum and bass mixes B2 and B3, which are
  kept. B1 (electro breaks) and T10 hold no such claim, so no speed is
  expected in advance; the speeds are measured.
- **D9 (the harness's own score lines).** With the collection around,
  the harness's ladder scan of B1 printed "2/15 referenced tracks
  identified, 13 wrong identifications" while every one of its 17
  confident detections names a public file of the right position. The
  cause was not traced; the likeliest is that its scoring credits corpus
  files through the collection's map and clusters, which for the
  scratch corpus are an empty map and singleton clusters. Its summary
  lines are not read. As D2 says, the scorer
  reads only the detections.
- **D10 (numbers review, Codex `gpt-6.2-sol`, high).** It reproduced
  the scores from the 18 raw reports and confirmed the headline. Taken:
  the missed positions are described as not located (the tracklists'
  order says where to listen, not where they play); 0872 gives the
  registered figures first and the one-file reading (32 spans) apart,
  with the spans' true range (46 to 387 s) and T10 #11's -0.04%; the
  UnmixDB figure cites 0723; the weak collection detections in the two
  stretches are counted in 0873; the exporter names a position's other
  file by its directory, since T10 #15's two files share a basename
  (code fix with a test, TSVs regenerated); the listening estimate
  states each allocation (3 to 5 h); memory in GiB; the NAS ladder's
  scan time separated from its index setup; the notes' claim about the
  logs narrowed; the collection name strings removed from D6.

## State at the end of the runs (01:25)

- Public-index runs and their score: 0871, 0872, the proposed times
  (0874), commit `347ebe76`.
- Collection runs (`work/s145/scripts/nas.sh`, tmux `s145-nas`, ended
  01:21, every exit line 0): 0873.
- The numbers review of 0871-0874 and the summaries (Codex
  `gpt-6.2-sol`, high) and its corrections (D10), then the final
  commit and `work/s145/WORK-DONE`. No crate changed, so no regression
  was run; the analysis scripts' tests pass.
