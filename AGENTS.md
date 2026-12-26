# Working on Gunfinger

Gunfinger looks for files from a personal music collection in DJ mixes.
Read the [tracklist example](README.md) before changing what we report.
Someone runs the command, reads the answer and is done (ADR 0017).
A confident wrong name is worse than a miss. After precision come listing
every matching file and flagging conflicting titles, then finishing
unattended runs reliably, then speed.

The user owns the tags. Never choose between titles, correct tags, clean
a library or introduce a stored track identity above files. Don't propose
confirmation, rejection, renaming or decisions carried between runs.
Listening judgments belong to evaluation alone.

## Start here

1. Read the [immutable brief](docs/brief.md) and
   [session rules](docs/session-rules.md). Never edit the brief or
   reconsider a [FIXED] item. Use [Start or resume](docs/session-rules.md#start-or-resume)
   every time, including after compaction and when taking over as master.
   The assignment names the session and branch. Keep the primary
   `work/sN/ACTIVE` marker until the integration audit finishes. Follow
   [session storage](docs/session-storage.md) for space checks and cleanup.
2. Use the [reading guide](docs/reading.md) for the task. For ordinary
   work, follow the relevant path through the code and tests.
   [Using the CLI](docs/cli.md), [running the harness](docs/evaluation.md)
   and [maintaining the site](docs/website.md) each have their own guide.
3. For any change that can affect detection, start with the
   [staged regression procedure](docs/evaluation.md#before-changing-detection)
   before editing. Inspect the sweep before scanning any set.
4. Before changing a decision, follow the longer route below.

**Stay within the assignment's data access.** Read the
[data restrictions](docs/session-rules.md#data-that-sessions-never-touch)
before listing files or running commands. Defaults can select private
files. Never glob sets, run the last test evaluation, touch reserved data
or write listening answers. Don't read other fingerprinting implementations
or `work/panako/`, even for a demo. Keep everything local. No push,
external upload, publication or deployment.

## Before changing a decision

Read in order. The task determines which records bear on the decision.

1. [Brief](docs/brief.md).
2. [Status](docs/status.md) for the short log, [applicable handoffs](docs/session-notes.md)
   for the working state, [roadmap](docs/roadmap.md) for the next step
   and [decisions](docs/decisions-queue.md) for what the user has settled
   and what still waits. Include the linked history for the decision,
   earlier user choices in the dated logs and any later integration.
3. [ADRs](docs/adr/). Check status and supersession. A decision changes
   only through a new ADR that supersedes it.
4. [Experiments](docs/experiments/) for commands, results, failed variants
   and limits. Read the registration alongside the result.
5. [Calibration](docs/calibration.md) for choices tied to library size.
6. [References](docs/references.md) for the papers and datasets. Use the
   short keys and cite the section, for example (Wang 2003, §2.3).

## Find the change

- **Audio to matches.** In [gunfinger-core](crates/gunfinger-core/src/),
  `decode` runs FFmpeg and FFprobe as child processes. Keep the two-minute
  stall timeout (`decode::watch`, ADR 0018). `spectrogram` and `peaks`
  turn samples into the records in `store`. `library` lists files,
  applies the user's literal ignore patterns and counts disappearances.
  Never derive or write these patterns. `indexing` updates records,
  tags and notes about failures and lengths.
- **Cost and correctness.** The peak store is authoritative. Changing a
  front-end parameter in `profile` invalidates every record. Saved indexes
  check files, profile and `hash::design()`, not code. If posting generation
  changes, change that design tag or run with `--saved-index rebuild`
  in scratch (ADRs 0011, 0014). For every index layout report bytes per
  posting (`gunfinger stats`), justify each field and choose the leanest
  layout that matches the best sweep and development results.
- **Matches to plays.** `hash` and `index` associate peak pairs with file
  times. `speed` supplies trial speeds. In `search`, `lines` aligns hits
  in one window and `chains` links windows. `confidence` grades detections,
  `plays` groups segments and merges copies. `gaps` measures uncovered
  time and uses `repeats` for track estimates. For `--under`, `Decoder::render`
  and `residual` mask a known record before another search.
- **What the user sees.** In [gunfinger](crates/gunfinger/src/),
  `config` resolves settings, `survey` compares library and store,
  `catalog` loads the index and `playback` selects the ladder.
  `identify` creates a `report`. Look in `output` for rendering,
  `names` for tag handling and `console` and `style` for messages.
  `show`, `listen` and `review` use a report. `explain` runs a search.
- **What we measure.** [gunfinger-eval](crates/gunfinger-eval/src/) depends
  on the core. Keep manifests, set names, truth and judgments out of the
  CLI and core. Never specialise by track, set, title or filename.
  The harness alone runs the core's second engine, `invariant` (ADR 0026).

## House style

Write synchronous, idiomatic Rust. Minimise conceptual complexity even
when it takes a few more lines. Prefer small functions in domain
vocabulary and a visible sequence of operations. Use types that clarify
meaning (`AssetId`, `SpeedRatio`, `Peak`, `PairHash`, `Posting`, `Evidence`)
and enums for choices. Avoid ceremonial wrappers, single-implementation
traits, `Box<dyn Trait>`, unnecessary generics and reflexive `Arc<Mutex<_>>`.
Make ownership clear. Don't clone to silence the borrow checker or add
lifetimes to save a harmless clone.

Use `?`, `Option` and `Result`. No `unwrap` or `expect` on production paths.
User and environment errors never panic. Say what failed, why it matters
and how to recover. Keep I/O at the edges. In DSP, show the algorithm
in explicit loops. Comment non-obvious constraints, maths and sources.
Write tests for clarity even if that repeats setup. Optimise from
measurements alone.

No async runtime, database, Docker, network service, neural model, GPU, SIMD or
`unsafe`. We write the fingerprinter ourselves. No third-party fingerprinting
crate or copied implementation. Remove losing experiments and dead code.
Keep the record of the result. ADR 0026 retains the second engine under
the [engine rules](docs/session-rules.md#the-invariant-engine).

Write in the committer's voice. Decisions are ours, verdicts are by ear
and “my” refers only to the razorjack mixes. Keep machine details out
unless a number needs a short caveat beside it. Paraphrase the user.
Use spaced en dashes in prose and ASCII punctuation in code.

## Platforms

Support macOS and Linux throughout (ADR 0020). Isolate each platform
choice in one function, test both branches and name tools or package
managers for both systems in messages and docs (`decode::INSTALL_FFMPEG`).
Harness functions such as `audition::desktop` and `robust::speech_synthesis`
take a `platform::Platform` and return a command so either host tests both.

Run `scripts/check.sh` from the root. It checks formatting, Clippy
(including the search profile, warnings denied), Rust tests, listening
page tests and Python analysis tests. Check the skip messages.
The full suite reads committed plans, judgments and authored display
cases at run time. For restricted assignments check access first and use
[the fixture suite](docs/evaluation.md#a-first-check) with
`scripts/check-public.sh` where appropriate. For
platform changes before commit, install the other target's standard
library for cross-target Clippy. With rustup use `rustup target add
aarch64-apple-darwin` on Linux or `rustup target add x86_64-unknown-linux-gnu`
on macOS. On the Mac with Homebrew Rust, match `rustc --version` using
keg-only rustup. For example, for 1.98.0 use

```sh
brew install rustup
"$(brew --prefix rustup)/bin/rustup" toolchain install 1.98.0 \
  --profile minimal -c clippy -c rustfmt -t x86_64-unknown-linux-gnu
PATH="$(brew --prefix rustup)/bin:$PATH" RUSTUP_TOOLCHAIN=1.98.0 scripts/check.sh
```

With `rust-toolchain.toml`, even `rustup show` and `rustup toolchain list`
can install stable in this directory.

## The listening tool

For `audition` and `pair-review` read [the listening guide](docs/audition-questions.md)
before working with questions, HTTP, playback or logs. Test with temporary
files only. Agents never answer. The embedded page needs no build or
packages. Its tests need Node 22.7 or newer.

## Evaluation rules

Before changing detection, follow the [evaluation protocol](docs/evaluation.md).
It covers both scales, the three development mixes, the sweep required
before scanning any set and the strict comparisons required before commit.
The three development sets are `stakka-skynet-knowledge`,
`razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23`.
Only confident matches count. Keep the same frozen rule for every input.
The sweep must reach at least 95% recall within ±5% and zero wrong
answers. Stop before set scans on failure. Only the
[checked development comparison](docs/evaluation.md#check-the-frozen-development-sweep)
may continue after reproducing known NAS errors under decision 5.
The sweep still fails. Derive clusters from library audio alone.
Keep same-title credits separate from duplicates (ADR 0022).
Never substitute a real data run for fixture tests without authorization.
