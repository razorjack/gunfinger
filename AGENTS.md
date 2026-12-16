# AGENTS.md

Gunfinger is a local Rust CLI that identifies tracks from a personal collection
inside DJ mixes (jungle and drum & bass, vinyl sets where pitch and tempo move
together within about ±8%). Unknown audio must stay unknown: a confident wrong
identification is worse than a miss.

## The product's scope

Gunfinger is fired and forgotten (ADR 0017): the user
runs it, reads the result and is done. Nobody reviews the output, so
precision comes first; then listing every matching file and flagging
disagreeing titles without choosing one; then finishing unattended runs
reliably; then speed. The user owns the tags, and titles are only as
good as the tags indexed. Do not propose editing workflows (confirming,
rejecting or renaming plays, decisions kept across runs), a stored model
of tracks above files, tag fixing or library cleaning, or ways to pick
one of several titles. The listening tools (`audition`, `pair-review`)
are development tools for evaluation ground truth, not product features.

## Before changing a decision

Read, in this order:

1. `docs/brief.md`: the brief. Items tagged [FIXED] are not up for
   debate. Never edit this file.
2. `docs/status.md`: current state, exact commands and numbers.
3. `docs/adr/`: the decision records. Change a decision only with a new ADR
   that supersedes the old one.
4. `docs/experiments/`: what has been measured, including what lost.
5. `docs/calibration.md`: every number chosen against this library, what it
   rests on and what to change when the library grows.
6. `docs/references.md`: the papers and datasets behind the design and
   the open questions, with the sections that matter. Cite them by its
   short keys, such as (Wang 2003, §2.3).

## Repository rules

- `corpus/` is private, copyrighted audio. It is read-only and never committed.
  `corpus/.gitignore` (containing `*`) is the only file written there. Check
  `git status` before every commit and never use `git add -A` blindly.
- All derived data (peaks, generated audio, logs, reports) lives in `work/`.
  Evaluation JSON copied into `docs/experiments/data/` holds file names only.
- Branch `master`. No remotes, no pushing.
- `scripts/check.sh` runs the checks (fmt, clippy with `-D warnings`,
  tests). Keep it green.
- Run every corpus experiment with `--release`.
- Saved indexes (ADR 0011, ADR 0014) are checked against the files,
  profile and `hash::design()`, not the code. A change to how postings
  are made from peaks changes `hash::design()`'s tag, or its runs use
  `--saved-index rebuild`.
- Each experiment gets `docs/experiments/NNNN-slug.md` (hypothesis, change,
  command, measured result, conclusion; at most 40 lines), written before the
  next experiment starts.
- Repository text (docs, comments, help text, commit messages) is written in
  the committer's voice: decisions are ours, verdicts are by ear, and "my"
  is used only for the razorjack mixes. Details of the development machine
  and its use stay out, unless they change how a reported number reads; then
  one short caveat goes beside the number.

## Platforms

Gunfinger is cross-platform: the CLI, the harness and the listening tool
support at least macOS and Linux (ADR 0020).

- Platform-specific behaviour goes through one function per need, with a
  branch for each supported platform, and each branch is tested. In the
  harness the function takes a `platform::Platform` and returns the
  command (`audition::desktop`, `robust::speech_synthesis`), so both
  branches run in tests on either system.
- Messages and docs that name a tool or a package manager name one for
  each platform (`decode::INSTALL_FFMPEG`).
- `scripts/check.sh` also runs clippy for the other platform's target
  when that target's standard library is installed, and prints a line
  when it skips. With rustup: `rustup target add x86_64-unknown-linux-gnu`
  on macOS, `rustup target add aarch64-apple-darwin` on Linux. The
  development Mac has Homebrew's Rust and no rustup; Homebrew's keg-only
  rustup holds a toolchain of Homebrew's version (`rustc --version`)
  with the target. Run the checks this way before committing a change to
  platform-specific code:

  ```sh
  brew install rustup    # once
  "$(brew --prefix rustup)/bin/rustup" toolchain install 1.98.0 \
    --profile minimal -c clippy -c rustfmt -t x86_64-unknown-linux-gnu  # once
  PATH="$(brew --prefix rustup)/bin:$PATH" RUSTUP_TOOLCHAIN=1.98.0 scripts/check.sh
  ```

  Inside the repository, rustup commands that show the active toolchain
  (`rustup show`, `rustup toolchain list`) install `stable` first,
  because of `rust-toolchain.toml`.

## Crate boundaries

- `gunfinger-core`: decoding, peaks, peak store, hashing, index, matching.
- `gunfinger`: the CLI.
- `gunfinger-eval`: development harness (manifests, sweep, scoring).

The core follows the pipeline: `decode` (FFmpeg and FFprobe as child
processes, stopped when they write nothing for two minutes: `decode::watch`,
ADR 0018) → `spectrogram` → `peaks` →
`store` (the peak store, source of truth) → `hash` → `index` → `speed` (the
ladders of turntable and key-locked rungs) → `search` (`lines` per window,
`chains` across windows) → `confidence` → `plays` (segments of one asset
grouped, same-audio plays merged) → `gaps` (the stretches no
confident play covers, which the CLI prints and the harness lists;
ADR 0023; and the estimate of how many tracks each holds, from
`repeats`, the gap matched against itself, within the range its length
gives; ADR 0024). `residual` takes a record known to play in an
excerpt out of it, so that a quieter record under it can be searched
for (the masked residual of ADR 0025), and `decode::Decoder::render`
decodes the stretch of a library file that a play places there, for
that mask. `profile` holds the front-end
parameters; changing one invalidates every peak record. Around it:
`library` finds the audio files, leaving out what the
`.gunfingerignore` at the root lists (`library::ignore`, a subset of
`.gitignore`; ADR 0009) and counting what vanishes while it is listed
(ADR 0015), `indexing` brings the peak store up to
date (and remembers files that failed or are outside the track length
range), `tags` holds the artist, title and album the store keeps for each
file, `parallel` runs one item per worker thread, `timecode` parses and
formats times.

Beside that pipeline stands a second engine, `invariant` (ADR 0026),
written from Six & Leman (2014) and Six (2021) and kept in the tree
while it is measured; the product CLI does not use it.
`invariant::profile` holds its front-end parameters, `transform` is a
constant-Q transform (Brown & Puckette's kernels on the core's FFT),
`events` picks event points (the maxima of tiles, refined once; with
`profile::Refinement::Parabola`, opt-in as `refined`, placed below a bin
and a step, in a store of their own; briefs 101 and 104), `hash`
makes triplets of an anchor and its partners and packs each into a hash
that a change of speed leaves alone (its `Design`, a value of the
profile outside the records' identifier, holds version 0's choices,
version 1's (`Design::VERSION_1`, a query without its quota; the
engine's default since session 96, under `INVARIANT_RULE`, while version 0
keeps `INVARIANT_RULE_VERSION_0`) and brief 93's opt-in lookup of
neighbouring classes and bands), `index` files the hashes in
buckets with the time ratio in the posting, for near-exact lookups, and
`lines` aligns one asset's hits in one window by trying the ladder's
speeds as slopes, or with `invariant::SpeedRange::Wider` (opt-in,
session 100) the ladder's grid over a wider range, at the slopes the
hits' own time factors admit. `index::Builder` builds the index in batches of records, so a
collection never sits in memory at once; the search runs a query's
windows on threads. `invariant::Options` holds the opt-in changes of
session 92, both off by default: `PitchRule::Tied` and a bucket limit
(`Index::fullest_cut`). Its lines go through `search`'s `chains`, and its
detections carry `Pass::Invariant`. Event points are kept in the peak
store's record format, in a store of their own; `engine` names the two
engines for `indexing`.

In the CLI, `identify` searches and builds a `report` (the JSON report),
`explain` shows the evidence at one moment of a mix, and `show`, `listen`
and `review` read a saved report. Reports render through `output`
(`table`, `timeline`, `export`), and `gaps` adds the stretches of 45 s
or more without a confident match to the tracklist, the table and JSON
(ADR 0023), each with its estimate of tracks from the repeats `identify`
stores in the report (ADR 0024). `config` resolves
flags, environment and the configuration file; `console` and `style` own
messages and colour; `catalog` loads the index from the peak store, for
the library's files or, without a library, the store's own records;
`survey` compares the peak store with the library for `doctor` and
`prune`, telling records of files gone from the library from those of
ignored files; `names` reads track names from tags; `playback` picks the
ladder; `under` is `identify --under` (ADR 0025, Proposed, off by
default): each confident entry's file is taken out of the recording
with the core's `residual`, and what is left is searched for a quieter
track.

The harness adds `sweep`, `scan`, `calibrate`, `regress` (the sweep,
the three development mixes' scans and Stakka's leave-outs, with
`provenance`, what a baseline was made from, and `digest`, SHA-256),
`robust` (transformed excerpts), `synthetic` (the scale proxy), `clusters` and
`related` (self-match of the library; `clusters::library_wide`
clusters every file of the index, its candidates from an excerpt and
each measured with the whole file, into a scratch file, session 86), `pair` (two files' alignments and
the time their hits support), `recall` (a panel drawn from the larger
library's records, beyond the corpus recordings), `survival` and `hash_cost` (hash
measurements without a search) on top of `manifest` and `scoring`;
`titles` reads our judgments that two files carry the same track title
(`docs/same-titles.txt`, ADR 0022), which scoring follows.
`verifier` is a peak verifier after Qfp, a diagnostic behind `--verify`
that leaves detections unchanged; `rarity` counts a detection's hits
again at its alignment, each weighted by its hash's list length
(`--rarity` on `shared` and `recall`, brief 85), another such
diagnostic; `shared` searches queries cut from a passage two
recordings share (with `--harmonic`, `harmonic` measures each
candidate's harmonic and percussive parts, FitzGerald 2010, against the
query's at the candidate's alignment, a diagnostic of brief 66), and
`identifiability` compares the files of two recordings over that passage
in audio, peaks and pairs (proposal 5's diagnostic, `docs/panels/`); `shared_mixes` renders mixes that play
a panel's played files whole among drawn tracks (`mixes::draw_around`),
searches them with the played recording indexed and left out, and
measures each detection for session 21's candidate statistics;
`holders` runs its lookup in the library's map of shared passages for
a list of files and spans; `break_search` lists every file holding a
passage of one file, with every posting list and with the fullest set
aside (session 74), on the turntable ladder or with the key-locked
rungs as well (`--passage-ladder both`, session 86).
`rescore` scores saved `mixes` and `grid` reports again from their
detections and writes each beside the saved one; `families` builds a
key of recording, title and relation families from stored relations
(clusters, library map, verdicts, same-title judgments, the shared
panels' families) and scores saved `sweep`, `recall` and `mixes`
reports by family, with intervals from resampling whole families or
mixes (session 87);
`seconds` scores saved `mixes`, `shared-mixes` and `scan` reports
second by second (Sonnleitner et al. 2016, §5), under today's rule or a
minimum span; `gaps` lists the stretches of the same reports that no
confident segment covers and estimates how many tracks each holds from
its length, against the truth (`docs/research/2026-10-21-gap-measures.md`);
`self-match` matches each listed gap against itself with the core's
`repeats` and writes the product's estimate beside its blocks.
`parts` lists the other library's files whose start or end lines up
with a recording other than the rest (a cut from a mix, a mixed CD's
track), with every part, for `questions parts` to ask by ear.
`stereo` decodes a query's two channels for `robust`'s stereo faults
(`--query-channels`, a diagnostic) and measures how wide a source is
(`stereo-width`). `second_records` indexes a second record beside some
of the other library's files (`--second-records`, such as the repaired
form of a rip with an inverted channel) and keeps, at the file, only the
stronger of its two records' plays (brief 82).
`gap_search` searches the stretches without a confident match again on
extra rungs or the key-locked ladder alone and joins the two searches'
detections with the core's `search::joined` (`--gap-rungs`,
`--gap-key-lock`; brief 84); `mixes --playing` plays every second play
of short mixes past the ladder's end or key-locked.
`scan --leave-out-slots` leaves runs of named manifest slots out of the
index, so that each run leaves a gap of known tracks.
`mixes` generates mixes of library tracks with exact truth (`mixes
--kind drops` for double drops); `external-mixes` (`mixes::external`)
searches mixes made elsewhere with the index of the whole library and
scores them against a truth file as `mixes` scores its own (UnmixDB,
whose truth `scripts/analysis/unmixdb_truth.py` writes; brief 97); and `render` renders test audio with
FFmpeg (excerpts at another speed, turntable or key-locked, filtered
and encoded) under the core's stall timeout, and reuses a render only
when its receipt holds the same recipe (sources, steps, renderer);
`grid` places brief plays across the window grid;
`loss` counts where a real mix loses evidence; `versions` is the
diagnostic version verifier; `residual` holds the harness's names for
the core's mask; `counterexamples` searches small generated mixes under
sampled transformations and minimizes each failure; `passages` searches
recurring unidentified passages across a batch of generated mixes.
`padding` adds records to the index for scale experiments, including a
larger library the corpus was drawn from (`--other-peaks-dir`), whose
copies of corpus files `library_map` finds and whose rips of the corpus
recordings `clusters::find_around` finds; with it, the index is saved in
`work/indexes/` and runs that leave files out remove them from the
loaded index (ADR 0014).
`set_aside` holds a set-aside threshold by posting count, a variant under
measurement: `set-aside-threshold` derives it from the whole index and
writes it beside the saved index, `--set-aside-from` applies it, and
`--replay-index`, `--replay-leave-out` re-create a prune in memory from a
saved index (session 88; ADR 0014's share stays the default).
`invariant` runs the second engine (ADR 0026): `invariant-store` fills
its store (`--sources-from` fills it with the files a ladder store holds
records of, such as the NAS collection's), `invariant-stats` measures its index, `event-density`
calibrates the tile, `event-survival` (`invariant::survival`) counts
event points and hashes that survive a change of speed without a
search, `query-cost` times a query for either engine, and the global
`--engine invariant` makes `sweep` and `scan` search with it; its
reports go to `reports/engine-invariant/`. `invariant::in_place` lets
`robust`, `mixes` and `shared` search with it too: each builds the
ladder's index as before and an invariant index of the same assets in
the same order beside it, so the command scores both alike (`seconds`
reads the invariant mixes reports written with the same options);
`invariant-store --sources-from` with `--invariant-peaks-dir` set to
`--invariant-other-peaks-dir`'s directory gives the other library's
files invariant records for `shared`.
`invariant-nas` (`commands/invariant_scale.rs`, `invariant::scale`)
runs the invariant engine at the size of the other library by the
padding protocol (ADR 0014), reading the collection's store of the chosen
profile's event points (`--collection-peaks-dir`; a store of the other
front end is refused, `scale::check_front_end`): `stats`, `sweep`, `scan`, `cost` and
`specificity` (`invariant::specificity`: how many values of the hash
the postings use, how they crowd, its entropy, beside the ladder's pair
hash from its saved index; brief 96).
`invariant::margin` is `calibrate --engine invariant`.
`invariant::ladder_count` counts the ladder's exact pair hashes at each
invariant detection's alignment and fitted speed, per window and at four
decoys, from the ladder's own store (the global `--ladder-count`,
opt-in, with `--engine invariant` on `sweep`, `scan`, `mixes`,
`external-mixes` and `robust`, and on `invariant-nas sweep` and `scan`;
reports under `ladder-count/`; brief 107). The joint rule it was
measured under (0502, met in 0505) is applied by scripts to the
reports, not by the code. `sweep --speeds
half-bin|key-lock` plays the panel at the half-bin speeds or key-locked,
for either engine (brief 91). `invariant::variant` names the engine's
profiles: without options, version 1; the global `--invariant-variant
NAMES` measures version 0 (`v0`) or a variant (reports under
`reports/engine-invariant/variant-NAMES/`), each under its own rule
(version 0's, version 1's) where it has one, `--invariant-rule`
sets the rule it is measured under (a design with no rule of its own
needs it wherever its detections are levelled; `a58-or-t3-44` is the
union "A58 or T3-44" at the profile's quota, `confidence::Union`, whose
counted windows `chain_windows` gives every invariant detection; brief
112), every invariant report records how it was made
(`variant::Made`: profile, quota, speeds, playback, rule, panel), and
`event-survival --variants`
screens several beside version 0, under speed and under five damages
(briefs 93 and 101); `quota-N` sets the reference's quota per second (brief 98),
which an invariant index records and its search checks; the global
`--invariant-speeds SLOWEST..FASTEST` fits lines over a wider range
(brief 100; reports under `speeds-SLOWEST-FASTEST/`), and `sweep
--speeds wide|wide-key-lock` and `event-survival --speeds wide` play
past the ladder's 8%. `scripts/invariant-protocol.sh PROFILE WORK BUILD` (PROFILE
`v1`, `v0` or variant names) runs the
engine's whole 262-track protocol for one profile in a scratch
directory, derives its rule from the calibration set, and writes the
table of `scripts/analysis/invariant_protocol.py` beside version 0's and
the ladder's.
`audition` is the listening tool (below). `platform` names the
system, for the few programs that only macOS or only Linux has (ADR
0020).
In the harness, `commands` holds each subcommand's arguments and entry
function, in a module of its kind (`commands/clusters.rs`,
`commands/listening.rs`, ...); the modules named above do the work.
Python scripts that summarise harness reports for experiments live in
`scripts/analysis/`.

`gunfinger-eval` depends on `gunfinger-core`, never the reverse. The CLI and the
core never see a manifest, a set name or a track title. No per-track, per-set
or filename-derived logic anywhere. The patterns of `.gunfingerignore` are the
configuration, read as written; never write or derive them.

## House style

Idiomatic Rust for a reader with a Rubyist's intolerance of accidental
complexity. Minimise conceptual complexity, not line count.

- Code reads top to bottom in domain vocabulary, in small functions whose names
  reveal intent. Types carry meaning where they clarify (`AssetId`,
  `SpeedRatio`, `Peak`, `PairHash`, `Posting`, `Evidence`); no wrappers for
  ceremony.
- Ownership is obvious. No `clone()` to silence the borrow checker, no lifetime
  gymnastics to save a harmless clone, no reflexive `Arc<Mutex<_>>`, no
  `Box<dyn Trait>`, single-implementation traits or generics without need.
- Enums over boolean flags. `?` and clear `Option`/`Result` flows. No
  `unwrap`/`expect` on production paths, no panics for user or environment
  errors.
- DSP code uses explicit loops that visibly follow the algorithm. Comments
  explain why, the maths, invariants and paper provenance, never syntax.
- Side effects sit at the edges (FFmpeg, files, CLI); the core is pure where
  practical.
- Errors are actionable: what failed, why it matters, what to do.
- Tests optimise for clarity, not DRY.
- Optimise only from measurement.
- No dead code. An experiment that loses is deleted from the tree; its result
  lives in `docs/experiments/`. The second engine is the one exception: ADR
  0026 keeps it in the tree, under the rules of `docs/session-rules.md`
  ("The invariant engine").
- Synchronous Rust only. No async runtime, database, network service, neural
  model, GPU, SIMD or `unsafe` (forbidden at workspace level).
- Gunfinger owns its fingerprinter. No third-party fingerprinting crate and no
  code copied from existing implementations.

## The listening tool

`gunfinger-eval audition` (ADR 0016) serves a page on `127.0.0.1` on
which listening questions are answered by ear. It is a development
tool: its answers settle evaluation ground truth, and nothing in the
product reads them (ADR 0017). The code is in
`crates/gunfinger-eval/src/audition/` (the module map is in
`audition.rs`), the page in `audition/web/`, embedded with
`include_str!`. `docs/audition-questions.md` documents the question
format field by field, the answer log and the HTTP routes.

Invariants:

- Agents never answer. Run `audition` for a check only with temporary
  files: `gunfinger-eval --verdicts /tmp/x/pair-verdicts.txt audition
  --answers /tmp/x/answers.jsonl` (`--verdicts` is a global option, before
  the subcommand; copy the real verdicts file there first). Before every
  commit, `git diff docs/pair-verdicts.txt` is empty and
  `work/audition/answers.jsonl` holds only the listening answers.
- The page knows no kinds of question; producers know nothing of HTTP or
  the page. A question is data: lanes of pieces on a timeline, markers,
  spans, choices, an effect.
- One placement rule: file time = `offset + speed × t`. Producers compute
  pieces with `audition::placement`; the page evaluates the rule only in
  `timeline.js`.
- A question's id comes from `QuestionId::derive(kind, parts)`. Answers
  attach by id, so changing the parts of an existing kind orphans the
  listening answers.
- `schema::check` runs in every producer and in the server. A choice key
  is never a control key (`schema::CONTROL_KEYS`, kept equal to the
  letters in `web/keys.js`).
- The server serves, decodes, describes and reveals only files named in
  the loaded question files, compared exactly. Every request carries the
  token and passes the `Host` check; every POST is JSON and, with an
  `Origin`, from the page's origin. FFmpeg runs as a child process with
  explicit arguments, never through a shell, under the core's stall
  timeout (`gunfinger_core::decode::watch`, ADR 0018).
- The answer log is append-only; undo appends a record. A verdict line is
  removed only while it is still the verdicts file's whole last line,
  byte for byte. Answers run one at a time in a server. A server holds
  the answer log's file lock while it runs, and a second server on the
  same log exits with a message instead of waiting; verdict lines are
  checked and written under the verdicts file's lock, by the server and
  by `pair-review` (ADR 0016, "One writer").
- No build step, no new crate, and the page needs no Node. Its
  JavaScript tests (`web/tests/`: Node's test runner, a fake
  AudioContext, no npm packages) run in `scripts/check.sh` when Node
  22.7 or newer is installed, and are skipped with a line otherwise.

Adding a kind of question:

1. A producer module, `audition/<kind>.rs`, that turns evidence into a
   `QuestionFile`: `files` as harness names (`names::Libraries`), lanes
   placed with `placement`, choices with their own keys, `Effect::Log`.
   Test it on fixtures (fixed lengths, or `audio::tests::tone` for real
   files) and run `schema::check` in the test.
2. A `QuestionSource` variant in `commands/listening.rs` and its arm
   in `questions`, writing `work/audition/questions/NN-<kind>.json` by
   default.
3. The kind in `docs/audition-questions.md`, with an example.
4. Only if its answers must be written somewhere besides the log: a new
   `Effect` variant (`schema.rs`) and its arms in `effects.rs`. The
   answer book and undo assume the verdicts file today; `effects.rs`'s
   module documentation lists what a new file needs, so undo never
   shortens the wrong file.

Testing: `cargo test -p gunfinger-eval audition` (the server tests use a
real socket; the audio tests generate tones with FFmpeg) and `node --test
crates/gunfinger-eval/src/audition/web/tests/*.test.mjs` (the player's
schedule under held keys). Trying the
page: start `audition --no-open` on temporary files as above, open the
printed URL (a browser, or headless Chrome over the DevTools
protocol: session 14's client is `work/s14/cdp/cdp.ts`, uncommitted and
not on the Linux machine, whose `work/` has no `s14`), and
read `window.audition.snapshot()` for the open question, the player's
position, lanes and sources, and the queue; `window.audition.open(id)`
opens a question and `window.audition.player()` returns the player. Keys
reach the page only once it has focus (click the title first).

## Index-size rule

The index must be space-efficient without losing fidelity. Every layout
decision reports bytes per posting and justifies each stored field. Choose the
leanest configuration whose sweep and development results are no worse than
the best. `gunfinger stats` reports the measurements.

## Evaluation rules

- Before committing a change that can affect detection, run
  `gunfinger-eval regress <baseline>` (after `gunfinger-eval baseline
  <name>` on the previous commit) and record what changed. Search is
  deterministic, so "identical" means bit for bit.
- Only `confident` detections count. One frozen confidence rule for every
  input. `possible` plays are shown to help and scored apart; they never
  identify a track or count as wrong (ADR 0006).
- Duplicate clusters come from library audio alone, never from set results.
- A confident detection of a file that `docs/same-titles.txt` judges to
  carry the truth's title is right, and the reports count such credits
  apart (ADR 0022: the sweep, `recall`, scans, generated mixes, `grid`
  and calibrate; `robust` counts them apart without crediting them;
  `seconds` and `loss` keep the cluster alone). The file holds our
  judgments, written by hand; agents never add entries, and it never
  joins clusters.
- The sweep must clear its diagnostic bar (≥95% recall within ±5%, zero wrong
  answers) before any set is scanned.
- `stakka-skynet-knowledge` and `razorjack-2003-03-29` (my own
  mix, experiment 0060) are the development sets. Iterate freely on them.
  The second's manifest was drafted from Gunfinger's output and checked by
  ear: its starts are Gunfinger's boundaries except track 4's,
  so do not measure boundary accuracy on it beyond that track.
- `ed-rush-optical-essential-mix` is the held-out test set. It is evaluated
  only after the `poc-freeze-1` tag, at most five times in total, and every
  evaluation is logged in `docs/experiments/test-set-ledger.md`.
  The NAS root holds `EM_1999_02_07_-_Ed_Rush_Optical.mp3`, by its name
  a copy of the test set's broadcast (not yet confirmed manually):
  never identify, decode or index it, and keep it out of every set.
- Never edit a manifest. Suspected ground-truth errors are listed under "To check
  manually" and still count as wrong.
