# Brief for session 147: figure data for the website, exported from real runs on an openly licensed track

Session 147 ran on the night of 2026-12-19 to 2026-12-20, unattended, on
the Linux machine, beside other sessions of that night. The rules shared
by that night's sessions are in `work/night-2026-12-19/common.md` (main
checkout, not tracked); its rules bind this session where the file below
does not differ. The session's own file follows verbatim.

## The session's file

### Session 147 (publication): figure data for the website, exported from real runs on an openly licensed track

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then CLAUDE.md's items 16 and 18, `work/advice/astra-2026-12-19.md` ("Three interactive figures"), design note section 43 (where the invariant engine stands), ADR 0026, and session 140's manifest (`docs/experiments/data/0820-public-mixes-manifest.tsv`).

- NN is 147. Branch `s147-figure-data`, made from `night-2026-12-19`. Experiments 0880-0889. Add your documents to CLAUDE.md's item 18 as one sentence at its end.
- Yours: export code in `crates/gunfinger-eval` (a new subcommand or flags that write what the engines already compute; no change to what they compute), scripts in `scripts/analysis/`, and `docs/publication/figures/` (session 143 writes other files under `docs/publication/`). Session 144 works in the core and product crates: do not edit them. If the data you need is private to the core, add a read-only accessor in the eval crate's own code path or record the need as a request.
- CPU: 4 threads. No NAS slot: everything here runs on a handful of public tracks. Time: WORK-DONE within 3.5 hours and by 08:15 at the latest.
- Material: source tracks of the **development** public mixes only ("Break the Mixter" volume 1, "Toucan Music presents 2010"), or UnmixDB's open half (sets 044, 222, 281). The kept mixes and tracks only they play are never decoded. Pick tracks whose licence allows redistribution with attribution, and record the licence and attribution with every exported file.
- **Clean room.** The explanations are of our two engines as our code and the two papers in `work/papers/` describe them. Never open another implementation's source code; never read `work/panako/`.

## Why

The user will build a website for gunfinger with animated, interactive supplements that show how the two engines work and what the project found. The figures must be drawn from real data, not from sketches: a reader who drags a slider should see what the code computes for a real excerpt. A browser cannot run the engines, so the data behind each figure is exported once, as small static files, with the excerpt's audio where the licence allows.

No website code is written tonight. This session produces the data files, their documented formats, and a plain static preview that proves each file holds what its figure needs.

## The figures

1. **How each engine survives a speed change.** One excerpt of about 20 s. Exported: the spectrogram the ladder sees and its peaks; the pairs (anchor, target, hash); the constant-Q representation the invariant engine sees, its event points and triplets. Then the same excerpt at a series of speeds (turntable: -8% to +8% in steps of 1%, and a few beyond; key-locked at the same tempos): which peaks and event points survive, which pair hashes still match at which rung of the ladder (and that none match without the right rung), which triplet hashes match with no rung at all, the fitted time and frequency scale, and the hits rejected by the fit. One failing example beside a success (a speed beyond the ladder's range; a condition under which triplets are lost, for example heavy noise or an equaliser, as session 117 and 121 measured).
2. **The window grid over a short play.** One generated play of 20 s embedded between other material, searched at a series of phases against the 10 s grid (every 0.5 s over 10 s): the timed hits of the true candidate, which windows qualify, whether the rule accepts, for today's rule, the second grid, and the two-window rule; the same for a passage that two related versions share, where a looser rule names the wrong version (take the definitions and the evidence format from session 137's branch `s137-window-rules`; use its registration commit from `work/s137/REGISTERED`, merged into your branch; that file may not exist when you start: do figures 1 and 3 first, and if it is still missing when you reach figure 2, take the branch's head and say which commit you used). Underneath, the population curve: recall against phase over many plays, from 137's or 141's saved results when they exist, otherwise from 0712's.
3. **Thresholds and risk.** From session 138's data (`docs/experiments/data/0803-risk-curves.json`, `scripts/analysis/risk_curves.py`): for each engine, per attainable threshold, recall with its interval, related versions named, other wrong names, at 30 s and 60 s and by condition; the defaults marked; points with too little support left out, not interpolated.

## Steps

1. Choose the excerpts and record why (clear onsets and tonal content both present; licence; attribution).
2. Implement the exports and their tests (a round trip on a synthetic signal with known peaks; counts in the export equal the counts the search reports).
3. Write each figure's data as JSON under `docs/publication/figures/data/` with a documented format (`docs/publication/figures/README.md`: every field, its unit, how it was computed and by which command and build), small enough to load in a browser (state sizes; downsample spectrograms for display and say how). Audio excerpts, if the licence allows, as short compressed files with their attribution beside them; otherwise the recipe to cut them from the public file.
4. A static preview, one self-contained HTML file per figure under `work/s147/preview/` (not tracked; plain scripts, no build step, no network requests), that draws the data plainly: enough to see that the files carry the figure. It is a check, not the website's design.
5. For each figure, three to five sentences of what a reader should see in it, with the numbers from the data, and what the figure must not be read as (for example: one excerpt is an illustration, the population curve is the evidence).

The reviewer should look for: figure data that was computed by a separate reimplementation instead of exported from the engines' own code path, a private track anywhere, a kept mix's track, counts in an export that differ from the search's own, and files too large to ship.

Your final message: the excerpts and their licences, the files with their sizes, what each preview shows in two lines, and what the website's author needs to know to use them.

## State at the start

- Branch `s147-figure-data` from `night-2026-12-19` at `e5301561`, started
  at 00:17 on 2026-12-20. Session 137's registration commit
  `fa91108f` (`work/s137/REGISTERED`) existed at the start and was merged
  at once (merge `7fd7c128`), so figure 2 can use its `--ladder-evidence`
  and `scripts/analysis/window_rules.py`.
- CPU: 4 threads. Builds `-j 4`, tests `RUST_TEST_THREADS=4`, runs
  `--jobs 4` or fewer, all under `nice -n 15`.

## Plan (times indicative)

- 00:20-00:40 read; choose the excerpt; this brief.
- 00:40-01:50 the export command `figure-data` in `gunfinger-eval` with
  tests; figure 1's data; figure 3's script.
- 01:50-02:20 review (Codex `gpt-6.2-sol`, high); fixes; commit.
- 02:20-03:00 figure 2's data; previews; README with formats and sizes.
- 03:00-03:40 experiments 0880-0883, notes, numbers review, WORK-DONE.

## Decisions

- **D1, the excerpt.** "World of Fantasy (Beat Doctor remix)" by
  Psychadelik Pedestrian, position 4 of "Toucan Music presents 2010"
  (development), CC BY 4.0 (the page's words in the manifest 0820), from
  140.0 s to 160.0 s of the file. Of the development tracks only three
  carry a licence without a non-commercial clause (CC BY): this one,
  T10 position 5 and B1 position 2. A screen with FFmpeg's
  `aspectralstats` and `astats` over 20 s windows (script
  `work/s147/scripts/choose.py`) put 140-160 s of this track lowest in
  spectral flatness among its loud passages (median 0.014 over the
  window's frames: tonal) while its
  level jumps (more than 4 dB from one 50 ms frame to the next) come about
  4 a second (drum onsets). T10/5's loud passages are noisier (flatness
  0.10-0.18), B1/2's flatter (0.045-0.075).
- **D2, the audio.** CC BY 4.0 allows redistribution with attribution, so
  the 20 s excerpt is committed as a short Opus file with the attribution
  beside it. Whether the website publishes it is the user's decision; the
  README says so.
- **D3, figure 2's material.** Index: the 21 files of "Toucan Music
  presents 2010" (18 tracks and the second files of positions 2, 13 and
  15). Plays of 20 s at turntable 0.97 (session 137's -3%), hard cuts,
  between "Break the Mixter" volume 1 positions 5 and 9 (not indexed),
  phases 0-9.5 s. The true play is T10/4 from 60 s (the CC BY track). For
  the shared passage, a screen of T10/2 and T10/13 at 20 s steps
  (`work/s147/grid/explore.json`, phase 0) found T10/2 "You Make Me (Beat
  Doctor remix)" from 60 s: its compilation edit (T10/2-mixpage) gets 224
  hits in 3 windows, under 240 and above the 187 at which 0790 matched the
  two-window rule. The pair is related by title and length; nobody has
  listened to it.
- **D4, the review** (Codex `gpt-6.2-sol`, high) found eight problems,
  all fixed before the commit of the code and before the final runs:
  renders now cover a fixed 20 s of source at every speed; the invariant
  view's attribution is capped at one line hit per posting and its
  posting marks and triplet overlay are labelled approximate (the engine
  does not report membership), the triplet join uses the posting's place;
  the invariant mapping no longer borrows the ladder's display offset;
  figure 2 exports the second grid's own evidence beside the replay and
  the onset in the population's origin; the preview's aggregation and
  axes; the export validates its excerpt and lead-in and carries the
  credit in every condition file.

## Runs

- 01:03: the final exports from build `ac24c1d3`
  (`work/bin/s147-final/`, SHA-256 `01ea1a10...`), tmux `s147-final`,
  `work/s147/run-final.sh`, log `work/s147/run-final.log` (each step's
  own log beside it).
- 01:22: the exports again from build `df594fca` (the command line
  written with file names only; SHA-256 `9540bab6...`), tmux
  `s147-final2`, the same script; the previous run's figure 1 files and
  evidence kept in `work/s147/prev-fig1/` and `prev-grid.jsonl` for the
  comparison.

## The numbers review

- **D5.** Codex `gpt-6.2-sol` (high) checked 0880-0883 and the README
  against the data. Its ten findings were corrected: slowed renders last
  longer than 20 s and reach a third window, so 11 ladder and 9
  invariant detections meet their 3-window rules (0881 had said none);
  the ladder's neighbouring rungs and the invariant engine's weak lines
  at the range's edge described as the data show them; figure 2's file
  format in the README; the licence of T10/2's second file (CC BY-NC 3.0
  by the mix page's notice) and credits added to figure 2's play files;
  0883's comparison at 60 s, the budgets (four, each read two ways) and
  the source of its intervals; 0882's wording at phase 5.5 and on the
  alternate file; render sizes, commands and field descriptions; 0880's
  account of the tests and the excerpt screen. Figure 2's and figure 3's
  numbers were found correct.
