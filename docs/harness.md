# Choosing a harness command

Start with the [fixture, input paths and protocol](evaluation.md).
Use `target/release/gunfinger-eval COMMAND --help` for the argument
order and `--help` on nested commands for their inputs. Some common
options appear in help for commands that cannot use them. Check the
command's implementation before composing variants.

## Where did a match go?

Start with the same source, playback, excerpt boundaries and index in
both runs. Work from retrieval to scoring. A diagnostic on the winning
candidate cannot explain a file that never reached that stage.

| Question | Command or option | What to compare |
|---|---|---|
| Did landmarks survive? | `survival`, `hash-cost` | Residual speed error, pair and triplet survival at the known alignment, postings and lookups without searching |
| Did the search propose the file? | `sweep --trace-candidates`, `recall --trace-candidates` | First-pass candidates versus final detections. In a sweep inspect the set-aside lists too. |
| Did the line break? | `--ladder-lines PATH`, `--positions`, `loss` | Lines before chaining, aligned query and file endpoints, evidence in each development window against a clean render at different speeds |
| Is the evidence specific? | `--verify`, `--rarity`, `shared --harmonic` | Reference peaks recovered, hits weighted by posting-list length, harmonic and percussive agreement. These measurements do not change confidence. |
| Is the mix responsible? | `robust --only LIST` | A control beside selected EQ, encoding, pitch, noise, blend, speech, skip or channel conditions. `--query-channels` isolates a stereo fault. |
| Is the rip responsible? | `sweep --other-rips`, `recall --other-rips-only` | Remove the source and exact copies. The sweep selects observable cases. Recall treats sources without another rip like exclusions. |
| Is the channel mix responsible? | `stereo-width`, `variant-store --out DIR`, `second-records` | Compare downmix with summed powers (`--front-end`) or a repaired copy. Keep a separate store. With `--second-records DIR` the stronger record wins per file in the diagnostic, never a sum of hits. |

For broader coverage `recall` draws outside the corpus clusters at the
larger scale. It needs the audio to render development excerpts.
`--prepare` stops before searching. Choose `--queries` from `clean`,
`damaged`, `brief` and `brief-damaged`. Check [panel restrictions](session-rules.md#data-that-sessions-never-touch)
even when working from saved reports.

## Is this another recording?

- Use `pair` on two files to inspect multiple alignments, speed and
  supported time. A long span between the first and last hit can contain
  very little matching audio. `related` looks for shared material across
  the library. `parts` looks for edges of one file that match another
  recording. `versions` checks short patches against a rendered reference.
  An inaudible patch cannot contradict a match.
- Use `shared PLAN` for a known common passage. Compare `--only-index
  everything`, `--only-index "played left out"` and, where another rip
  exists, `--only-index "source left out"`. The last keeps the recording
  available. `identifiability` compares the reproductions in audio, peaks
  and pairs. `shared-mixes` puts whole records among other tracks so
  there can be evidence on either side of the common passage.
- `holders` finds other files covering listed spans. `break-search`
  reports passage matches with and without the fullest lists, separating
  the query's cluster. These lower search floors are for investigation.
  For a judgment by ear use [questions](audition-questions.md). The user
  alone answers via `audition` or the pack player `pair-review`.

## How much of a play survives?

`mixes` renders known tracks with transitions and exclusions. Use
`--kind drops` for double drops and `--playing` to vary playback.
`external-mixes --truth FILE` takes generated truth from another source
(`unmixdb_truth.py`) and searches against the entire supplied library.
`counterexamples` minimises sampled failures and keeps recipes.
`passages` looks for recurring unidentified passages across mixes.
Neither search estimates how common the failures are.

Use `grid` to vary onset in one-second steps. Separate three comparisons.

1. `--ladder-second-grid PATH` prepends silence (default 5 s). This can
   also change frame placement. `--scan-lead` and
   `shared --silence-offsets` test sensitivity to padding.
2. Add `--ladder-grid-shifted` for the historical second search on the
   original samples. The second field then records additions after
   merging. `--ladder-evidence PATH` saves timed hits for both grids
   where supported. Search time includes both. Match JSON lines by
   query identity because workers can finish out of order.
3. `--window-rule shifted-240` corresponds to CLI `--window-rule shifted`.
   Recount the same fitted evidence and accept a pass on either grid.
   Never add the two totals. `overlapping-200`, `overlapping-242` and
   `two-windows-240` are experimental controls. Use the
   [window studies](reading.md#windows-and-scoring-by-second) to check
   the definition and saved evidence floor before replaying a rule.

For gap searches the CLI's `--playback gaps` corresponds to harness
`--ladder turntable --gap-key-lock --gap-join confident-first`.
The harness join defaults to `hits`. `--gap-rungs K` instead extends
the speed range over gaps. Compare with `--extra-rungs K` throughout.

## What can a saved report tell us?

| Command | Input and output |
|---|---|
| `rescore` | Re-evaluate saved `mixes` and `grid` detections. A play gets its highest matching level even if a weaker level has more hits. Compare the adjacent `-rescored.json` with the original. |
| `families` | Group saved sweeps, recall panels and generated mixes by recording, title and relation. Compare item and family weighting and intervals from resampling families or whole mixes (0297). |
| `seconds` | Read `mixes`, `shared-mixes` and `scan` reports. Inspect time labelled correctly, wrongly or possibly, missed time, specificity and boundaries in `seconds/` (Sonnleitner et al. 2016, §5). |
| `gaps` | For the same report kinds compare uncovered intervals and length-based estimates with truth at several minima in `gaps/`. Use `scan --leave-out-slots 3,7-8` on a named development set to construct known omissions. |
| `self-match` | For mixes and scans **decode audio again** to measure repeated blocks and the product estimate against length alone (ADR 0024). |

Rescoring cannot tell us which candidates would have survived a different
index. Use `fullest` to inspect contributions to common lists,
`set-aside-threshold` with `--set-aside-from` for an experimental fixed
cut, or `--replay-index` with `--replay-leave-out` to reconstruct a prune
in memory. `--drop-fullest` removes lists even from measurement.
`--first-pass-only` retains first-pass filtering, unlike `--single-pass`.
`--ladder original` tries normal speed alone. For costs use `memory` for
a build and search, `query-cost` for single-thread queries. Synthetic
copies model load without establishing recognition accuracy.

## Comparing the second engine

Read the [engine rules](session-rules.md#the-invariant-engine) before
working here. In the core, `invariant::transform` computes a constant-Q
representation. `events` selects maxima, `hash` combines three points
and `index::Builder` files them in batches. The time ratio in a posting
narrows a lookup. `lines` tests slopes, then the engines share chaining.
The resulting detections carry `Pass::Invariant`.

- Prepare **separate** records with `invariant-store`. `--sources-from`
  takes file membership from a ladder store. It still needs audio.
  `event-density` measures tile choices, `event-survival` compares points
  and hashes without searching and `invariant-stats` measures the index.
  The front end determines the records. A refined store can supply whole
  positions for its matching profile with `--invariant-refined-records`.
  Plain records cannot recover fractional positions.
- `--engine invariant` selects version 1 by default, with a dense query.
  `--invariant-variant v0` reproduces the older design. For the research
  base R use `--invariant-variant query-dense+quota-40 --invariant-rule
  a40-or-t3-36` without pooling. R accepts 80 hits in at least three
  windows, or at least three windows with ten or more hits apiece whose
  sum reaches 72. `calibrate` derives a simple hit rule and refuses a
  union. Check the recorded profile, quota, speeds, playback, rule and
  panel. The rule alone does not change the output path.
- At small scale start with `sweep` and, after clearance, `scan`.
  Reports go under `reports/engine-invariant/`. For comparisons on
  `robust`, `mixes`, `grid`, `external-mixes` and `shared`, retain the
  ladder records for the same assets. For larger-library shared queries
  supply `--invariant-other-peaks-dir`. The historical
  [protocol script](../scripts/invariant-protocol.sh) takes
  `PROFILE WORK BUILD [JOBS]` and derives its own rule. It assumes
  specific stores and caches and runs scans automatically. Check access,
  prior sweep clearance, paths, build and profile before considering reuse.
- `invariant-nas --ladder-peaks-dir DIR --collection-peaks-dir DIR`
  needs the collection's ladder and matching invariant stores respectively.
  Use `files` to check membership, `stats` and `specificity` for index
  size and hash distribution, `sweep` and `scan` for the protocol,
  `cost` for timing, `panel` for collection excerpts and `pieces` for
  cuts of real mixes. With `--ladder-index`, panel and pieces can run
  the ladder. Verify which engine actually ran.
- `--chain-windows` shows counts before applying a union.
  `--break-lines` and `--second-grid` diagnose broken chains.
  `--pool-breaks` reports proposals separately. `--ladder-count` measures
  pair support at invariant alignments and decoys. The joint rule of
  0502 lives in analysis scripts. `--stretches` limits searched windows
  while retaining whole-query event points. `--search-work` records work.

## Extending the harness

Trace a related command from [commands](../crates/gunfinger-eval/src/commands/)
through `Harness` to the domain module and report writer. Keep argument
parsing and paths at the edge. Reuse `render` for cache receipts and the
stall watchdog. Put truth handling in the harness, test the scoring on
small fixtures and include absent, ambiguous and multiple-detection cases.
For a new setting test invalid combinations, name outputs so they cannot
replace the standard results and check provenance and old reports.
Run [the repository checks](../AGENTS.md#platforms).

Keep analyses in [scripts/analysis](../scripts/analysis/).
Read each script's input selection before running it. Some reconstruct
an old experiment from fixed paths. For new recordings check the full
exposure ledger and later extensions (session 153's ledger predates
its own draw). Never rebuild a ledger by opening reserved material.
Use `family_counts.py` for saved data outside `families`. Test with
`python3 -B -m unittest discover -s scripts/analysis -p 'test_*.py'`.
Use the [reading guide](reading.md) to find the script for a comparison.

For website data `figure-data speed` exports both engines on an excerpt,
`grid` exports placements and `mix` traces a real search. These commands
run searches. Site maintenance normally uses [existing exports](website.md).
