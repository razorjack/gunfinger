# Evaluating Gunfinger

`gunfinger-eval` asks questions the CLI cannot answer. Did the right file
match? Would we name another recording if the right one were missing?
Did a code change alter even one detection? The harness can read truth,
generate audio with known transformations and score saved detections.
The CLI and core know nothing about the answers.

- [Check the harness without a collection](#a-first-check)
- [Budget disk space and retire finished sessions](session-storage.md)
- [Choose inputs and protect results](#paths-and-stores)
- [Test a change to detection](#before-changing-detection)
- [Read the scores](#what-counts-as-right)
- [Choose an experiment or diagnostic](harness.md)
- [Prepare questions for listening](audition-questions.md)

## A first check

Run `scripts/check-public.sh` from the root to check the workspace with
fixtures. It needs the [build prerequisites](../README.md#getting-started),
rustfmt, Clippy, Python 3.11 or later and Node 22.7 or later. Install
FFmpeg and FFprobe and cache the locked Rust dependencies first. With
the stable toolchain installed, prepare the host cache while online with
`cargo fetch --locked --target "$(rustc --print host-tuple)"`.
The check runs Cargo offline. Allow 5 GiB for builds, a writable
temporary directory, local loopback for HTTP tests and `work/tests`
for generated fixtures. It needs no Git history, collection or archives.

- Check formatting, then Clippy with warnings denied for all workspace
  targets and again for the core and harness with `search-profile`.
- Run `cargo test --locked --workspace --no-default-features`, including
  the synthetic CLI, codec, stall and listening tests. The script shows
  test output and fails on ignored Rust tests or FFmpeg skip messages.
- Run the listening page's Node tests with simulated playback.
- Run four synthetic Python modules by name, `test_reproduce_public`,
  `test_unmixdb_window`, `test_public_rescues` and `test_fixed_hit_replay`.
  These exercise the runner, generation, scoring and both paired replays.
  The [actual repeat](publication/unmixdb-window-test.md) needs Git revision
  metadata and the development archives separately.

**Full verification.** Keep using `scripts/check.sh` where authorised.
It also checks the other Rust target when installed and discovers the full
Python suite. The only workspace defaults disabled by the fixture command
are the CLI and harness `private-tests` features. They affect tests only.
The default Rust suite reads both session 21 shared-mix plans, checks
the original pair in `docs/same-titles.txt` and runs all 310 authored
display cases. Missing inputs fail those tests at run time. Never fill
in missing originals with generated files. The fixture suite exercises
minimal and extended plans, a synthetic title credit and three display
cases through the same parsers and assertions. Keep private expectations
out of a distribution even when a feature disables the test.

To run just the harness checks without private inputs, use

```sh
cargo build --locked -p gunfinger-eval
target/debug/gunfinger-eval --help
cargo test --locked -p gunfinger-eval --no-default-features scoring
cargo test --locked -p gunfinger-eval --no-default-features regress
```

Try a manifest check. This fixture uses two empty files because validation
checks names and timing without decoding. Use a fresh directory under
your session's scratch directory. Set `scratch` to that directory first.

```sh
d=$(mktemp -d "${scratch:?}/fixture.XXXXXX")
mkdir -p "$d/library" "$d/sets/demo"
touch "$d/library/one.wav" "$d/sets/demo/set.wav"
cat > "$d/sets/demo/tracklist.toml" <<'EOF'
title = "Fixture"
audio = "set.wav"

[[track]]
position = 1
artist = "Example"
title = "One"
start = "0:00"
reference = ["one.wav"]
EOF
target/debug/gunfinger-eval --corpus "$d" validate demo
```

Expect one referenced track and zero absent. A set has an audio path
relative to its directory and one or more `[[track]]` tables. Positions
start at 1 and increase by one. Starts increase strictly. Each reference
is a library-relative file name. An empty list means no reference.
A track may have a free-text `note`. Unknown fields fail validation.

**Always pass a set name.** Bare `validate` reads every manifest. Before
any work with real data read the [restrictions](session-rules.md#data-that-sessions-never-touch).
The following procedures describe authorised runs. They require inputs
outside the checkout. Never use a private set to try a command.

## Paths and stores

Build with `cargo build --release --locked --workspace`. Use the release
binaries for experiments. In a separate checkout use the assigned
absolute paths. Put harness path arguments before the command, as in
`gunfinger-eval --work "$run" --peaks-dir "$peaks" sweep --seed 2026`.

| Argument | Default relative to the working directory | What it controls |
|---|---|---|
| `--corpus` | `corpus` | Audio under `library/`, sets under `sets/` |
| `--work` | `work` | Reports, render caches, baselines and saved indexes |
| `--peaks-dir` | `work/peaks` | Ladder records produced by `gunfinger index` |
| `--panels` | `docs/panels` | Saved draws, including the files excluded from a sweep |
| `--verdicts` | `docs/pair-verdicts.txt` | Judgments by ear that override duplicate coverage |
| `--same-titles` | `docs/same-titles.txt` | Direct credits between different recordings |
| `--other-peaks-dir` | unset | Add the larger collection at its current revision |
| `--invariant-peaks-dir` | `work/invariant/peaks-262` | Event points for the second engine |

**Changing `--work` leaves the other defaults in place.** For a new draw
use a scratch `--panels` too. A missing seed can create a file. For a
comparison use the original panel unchanged. For a variant or another
seed use a separate work directory, even if a flag adds a suffix to the
report name. Supply `--jobs N` within the session's worker budget.
FFmpeg renders are reusable only with a matching receipt (source path,
size, modification time, recipe and renderer, 0280).

### Preparing a run

1. Obtain the permitted store, panel, labels and clusters for the same
   revision from the handoff. For an independent library, build into a
   fresh store with `gunfinger --peaks-dir "$peaks" index "$root/library"`
   using an isolated configuration. Never populate a shared store.
   “262 tracks” names the historical small protocol. Later runs use
   265 files (0300). Check each report's actual index size.
2. Place the matching `duplicate-clusters.json` in the run's `reports/`.
   For a new small library, `clusters` derives it from library audio alone.
   A single alignment must cover at least 80% of the shorter file.
   The current search includes turntable speeds through ±8% and a refit.
   Joins are transitive. A chain contradicting a `different` verdict
   normally stops the run. A proposed cut from `--cut-sparsest` needs
   listening. Never infer duplicates from a set result.
3. For the larger library also provide `library-map.json` and the merged
   `duplicate-clusters.json` in `reports/library-<store basename>/`.
   `map-library` finds copies with identical peak records. The larger
   library's `clusters --from-peaks` finds other rips around corpus
   recordings and extra named sources. **It can replace the merged
   clusters.** Without that library, `--from-peaks` compares with the
   small clusters in use. `--reuse-pairs` can apply verdicts to old pairs
   and drop removed files but cannot discover new ones. See the
   [NAS procedure](reading.md#maintaining-the-tools) before any change.
4. The larger index holds the corpus plus the remaining files under
   `second-library/`. Leave-outs remove the corresponding copies and
   cluster members. A manifest reference prefixed `second-library/` needs
   a current record there. Without that store it is set aside. A slot
   with no remaining reference counts as absent.
5. The larger run can load `indexes/library-<store basename>.index` under
   `--work`. Default `--saved-index use` **writes** on a miss. Use
   `off` for memory only or `rebuild` on a scratch copy after changing
   posting generation or secondary records. See ADR 0014. A sample,
   synthetic copies and `memory` bypass the saved index. The CLI has
   its own [cache](cli.md#the-peak-store-and-the-saved-index).

## Development sets

| Explicit set name | What it tests | Referenced slots at small / larger scale in the recorded runs |
|---|---|---|
| `stakka-skynet-knowledge` | All tracks present, also used with selected clusters removed | 11 / 11 |
| `razorjack-2003-03-29` | My 2003 mix, including gaps at small scale | 7 / 12 |
| `nocny-trans-vertical-2002-08-23` | DJ Vertical on Nocny Trans, including multiple versions | 9 / 17 |

The second manifest was drafted from Gunfinger's results and checked by
ear. Only track 4 has an independent start. Never measure boundary
accuracy on the others (0060). We fixed the third mix's role and wrote
its tracklist before searching it (0100). Assign any new set's role and
write independent truth before the first search. Never edit a manifest.

## Before changing detection

Use the previous commit's release build and the same platform at both
ends of a comparison (ADR 0020). Confirm the baselines, build digests
and store revisions in the latest applicable handoff. In 0971 the Linux
baselines were `listening-2026-12-15-linux` and
`listening-2026-12-15-linux-nas`. A later snapshot needs its own names.
Coordinate access to shared reports under the project's `work/regress.lock`
when sessions share them. On Linux, run the whole comparison script
under `flock` on that file. Keep the two scales separate.

### Establish the baseline

Use the prepared paths above. In the fragments below `ev` is a shell
function. Set `build` to the release directory, `root` to the corpus
root, `run` to the prepared work directory, `peaks` to the small store,
`panels` to the approved panel directory and `jobs` to the thread count.
Use the repository root for the two default label paths. At larger scale
pass `--other-peaks-dir "$other"` before **every** subcommand, including
`baseline` and `regress`. Use a different baseline name at each scale.

```sh
ev() {
  "$build/gunfinger-eval" --corpus "$root" --work "$run" \
    --peaks-dir "$peaks" --panels "$panels" --jobs "$jobs" "$@"
}
ev sweep --seed 2026
```

**Read the sweep before scanning any set.** About a fifth of the clusters
are excluded. The standard draw takes 60 indexed and 20 excluded excerpts
of 30 seconds, each rendered at 0, ±1, ±3, ±5 and ±8% and encoded as MP3.
Draw on the small library first. Check query counts, recall and speed
error per speed and every confident error, including on excluded sources.
Require at least 95% recall within ±5% and zero wrong answers.

The seven errors in the frozen NAS sweep still fail that bar.
Stop before scans on a failure except for the checked development
comparison below. [Decision 5](decisions-queue.md#5-the-bar-of-zero-wrong-answers-and-the-seven-cool-rock-detections) changes
only when that comparison can continue.

### Check the frozen development sweep

For this comparison use the following command **in place of** the
plain sweep above. Never run both. Under the primary regression lock
use separate fresh work directories at `$session/$build/$scale`,
where `build` is `base` or `candidate` and `scale` is `small` or `nas`.
Use the reviewed, digest-checked Linux release executables at
`$session/bin/$build/gunfinger-eval`. Put the corresponding unmodified
December 15 Linux baseline under `baselines/` in each work directory,
including all six reports and provenance. Stage the inputs above,
`panels/`, `pair-verdicts.txt` and `same-titles.txt` there. Use the
original NAS saved index in scratch. See [1330](experiments/1330-development-regression.md)
and [session 211](session-211-checklist.md) for seals and commands.

```sh
python3 -B scripts/analysis/development_sweep.py run "$build" "$scale" \
  "$session" "$root" "$peaks" --jobs "$jobs"
# For nas append --other "$other" to both run and audit.
```

Complete small then NAS on the parent before changing detection.
Repeat on the candidate. Inspect the result before each scan batch.
Run the same command with `audit` in place of `run` after inspection
and immediately before scans. It checks the receipts without searching.
Stop on any nonzero exit. Exit zero means eligibility for these five
development scans only. Read the separate sweep verdict.

The check pins both frozen directories and their provenance independently
of either build. It checks store revisions, clusters, labels, panels,
map, index, renders and receipts. The parent must reproduce either
the original sweep or the [corrected sweep](experiments/1340-window-adoption.md)
from session 211 byte for byte at that scale. The original reports
still define the allowed errors and credits. All 720 ordered questions,
including exact starts, speeds and omissions, must match. Recompute
the summaries and require at least 57 of 60 at each speed within ±5%.
Small requires zero errors.
On NAS every confident error must match a frozen error on the same
question and file, at most once. Count each one as wrong. Report lost
errors separately and compare fitted evidence on retained errors.

This check assumes reviewed binaries, exclusive scratch and the
registered settings. A local receipt detects accidental changes but
cannot authenticate a binary. Store revisions cover source metadata,
not peak contents. Unseen positive credits, new schemas and other
snapshots require separate review. The command never scans a set,
changes scoring or grants access to other data.

### Run the development scans

After a passing sweep or the verified exception above, run these
commands to produce the remaining five reports and calibration.

```sh
ev scan stakka-skynet-knowledge
ev scan stakka-skynet-knowledge --leave-out 3 --seed 2026
ev scan stakka-skynet-knowledge --leave-out 11 --seed 2026
ev scan razorjack-2003-03-29
ev scan nocny-trans-vertical-2002-08-23
ev calibrate
```

The seeded leave-outs remove whole clusters. Check for confident wrong
names in those slots. `calibrate` reads sweeps and the chosen set's scans
including leave-outs (Stakka by default). It evaluates the current rule
on stored evidence, with the judgments saved in the reports. Compare the
weakest identifying match with the strongest false candidate and count
false acceptances. Keep unrelated runs out of this directory.

Save a new baseline with `ev baseline "$name"` using the previous build
that made the reports. This **copies** reports into `baselines/<name>/`
and records current provenance. It runs no searches and can overwrite
an existing name. If a valid baseline already exists, compare against
it. A start comparison may be skipped only with byte-identical binaries
to the previous final build and unchanged store revisions. Record the
digests. The final comparisons are still required.

With first-pass window assignment v3, expect the strict comparison
against the December 15 baseline to report the changes in
[1332](experiments/1332-development-small.md) and
[1333](experiments/1333-development-nas.md)–[1334](experiments/1334-development-scans.md).
Check the actual differences. A matching number of changed reports
is insufficient. Once verified, save the parent under a fresh name
in scratch. Compare the candidate against that parent as well as
the original baseline. Keep the original reports intact.

### Compare before committing

At each scale run the candidate build’s sweep, check the result, then
run the five scans only when eligible as described above. Compare
those six reports with the baseline using `ev regress "$name" --no-rerun --strict`.
Keep both flags. Without `--no-rerun` the command starts over and goes
straight from a new sweep to scans. Without `--strict` the command can
exit successfully with differences. Read the output.

- **Incomparable** means the inputs or questions changed. Check counts
  and order, files, starts, speeds, exclusions, set audio, tracks and
  leave-outs. Check `provenance.json` for store revisions, cluster and
  label digests, profile, hash design, matcher and the digest of **all**
  files in the panels directory, even untracked ones (0861). A new
  binary digest alone is informational.
- **Incomplete** means the baseline lacks reports. Strict mode fails
  here too. A legacy baseline without provenance can still compare
  reports but cannot verify inputs. `baseline --provenance-only` records
  a later reproduction after matching reports, never original provenance.
- **Changed** includes any report difference except `wall_seconds`.
  Equal recall is insufficient. Verify equal query counts and account
  for every difference before committing. For an intentional change,
  record gains and losses and all errors. For a refactor require identity.
  After an approved prune even untouched files can move because the cut
  for common hashes moves. Count the moves. One check restoring the
  previous index's set-aside lists is sufficient if it restores them
  (0242, `--set-aside-like`).

## What counts as right

Only confident detections identify tracks or count as wrong. Use one
frozen rule across inputs. Score possible plays separately. The set
scorer accepts a reference or a duplicate in its window, from 90 s
before the listed start to 90 s after the next start, allowing for
blends and approximate times. The last track runs to the end of the
recording. List cluster credits separately. Every unmatched confident
detection is wrong, even alongside a right answer. Require at least 80%
of referenced tracks and zero wrong per set. Suspected errors in truth
go under “To check manually” and still count as wrong.

ADR 0022 also credits a file judged by ear to carry the same title.
A judgment extends to the two clusters but never merges them or makes
credits transitive. Count these credits separately in sweeps, `recall`,
scans, generated mixes, `grid` and calibration. `robust` reports them
without credit. `seconds` and `loss` use the cluster alone. Never infer
a credit from matching tags. The tracklist groups files for display
independently of these rules.

For new work [register the comparison](session-rules.md#experiments-and-decisions).
Pair the same queries and report gains and losses by recording. Count
distinct recording–file and query–file errors. Resample whole families
or mixes when observations share material. Keep exact recordings,
same-title credits, related versions and unresolved names separate.
A missing label cannot establish that two recordings are unrelated.
Distinguish isolated excerpts, generated plays and real mixes.
[The research guide](harness.md) covers further controls.
