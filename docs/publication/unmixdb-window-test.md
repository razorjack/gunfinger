# Repeat the short-play test on UnmixDB

The [window study](/research/short-plays-and-window-placement/) <span class="draft-mark">Draft</span>
compares two searches with a recount on the first search’s hits.
Choose one route. The [original command](#run-it-with-one-command)
uses local archives and runs 34 checks on 702 plays. The
[extended command](#repeat-both-studies-offline) includes that run
and 5,616 more plays of the same recordings. Keep the extended output
to [check the paper](#check-the-paper-against-the-results) and
[check paired starts](#check-paired-starts-from-one-run). Keep the
original command’s output directory for the [later check](#can-the-original-entries-suffice).
The [kit](/material/#kit) runs a separate 40 checks on the original scores.

## Which matcher produced the numbers?

The original study tables and kit use `lines-chains-v2`. To repeat those results
use the original sources at local revision `fdc117ce` and the same
commands below. For the corrected first-pass window assignment use
`35ba5311` or a checkout with the same `lines-chains-v3` recipe.
Use one checkout throughout each run. The corrected runner writes `matching`
and `revision` to `versions.json`. The historical runner recorded
only the revision to identify the code. These are local revisions.
For a reduced checkout follow the [local package procedure](#run-from-a-local-source-package)
or [run without Git](#run-without-git).
Check any eventual public distribution separately.

The input digests, confidence rule and scoring definitions stay the same.
A pair now goes into the window containing its own anchor, even
when interpolation puts the previous anchor later in time. That can
change a fitted alignment and which hits pass on recount.

| Check | Original v2 | Corrected v3 |
|---|---:|---:|
| Recount on 702 plays | 563 | 562 |
| Both / search only / recount only / neither on 239 misses | 94 / 2 / 6 / 137 | 94 / 2 / 5 / 138 |
| Strict retention on 96 rescues | 48 | 49 |
| Earlier winners alone suffice, allowing losses on those 96 | 94 | 94 |
| Of those 94 successes, plays that lost earlier winners | 46 | 45 |
| Unrestricted selection equals the frozen set on those 96 | 33 | 33 |
| Strict retention on 691 extension rescues | 366 | 365 |
| Unrestricted selection equals the frozen set on those 691 | 272 | 271 |

In the tables below, v2 is the historical matcher. The capitalised
rule name V3 means pooling, independent of the matcher version.
The corrected runner checks v3 separately. Mixing the old checks with the new
search can stop at `paired margins differ`. Keep that output and
check the revision before retrying.

## Run from a local source package

This route requires a trusted local checkout with the selected source
commits and `scripts/analysis/window_package.py`. The revisions have
no public mapping yet. The packages are local research fixtures.
Keep them private. With a full checkout skip to [the control](#run-it-with-one-command)
or [both studies](#repeat-both-studies-offline).

| Package | Local source | Matcher | Can check Table 3 |
|---|---|---|---|
| `v2` | `fdc117ce` | `lines-chains-v2` | No |
| `v3` | `35ba5311` | `lines-chains-v3` | No |
| `current` | Pinned after the shared identification change | `lines-chains-v3` | Yes, for either matcher |

Use the [tools and cached dependencies](#run-it-with-one-command)
and [space for both studies](#repeat-both-studies-offline). Start
at the checkout root in a clean shell without Git overrides. Set
`scratch` to an existing, empty directory outside any repository and
`archives` to the directory containing the [three local ZIPs](#data).
Use absolute paths. Choose one package for the whole run. The example
uses `current`. Change it to `v2` or `v3` for the historical sources.
Run each step only if the previous one succeeded.

```sh
umask 077
tool="$PWD/scripts/analysis/window_package.py"
scratch=/absolute/path/to/scratch
archives=/absolute/path/to/archives
package=current
src="$scratch/$package"
run="$scratch/$package-run"
python3 -IB "$tool" export "$package" "$src"
python3 -IB "$tool" verify "$package" "$src"
```

Stop on any error. The exporter reads only selected Git objects.
It substitutes two unused paths and replaces a private test assertion
with a failure. The verifier checks the file list, executable bits and
SHA-256 values against a pinned manifest. Save the printed source ID
and manifest digest. In `source.json`, `source` is the full local
revision. The package name `current` selects a fixed snapshot even
if the branch moves. A match checks these bytes against this tool’s
pins. It cannot authenticate the tool or establish distribution rights.

The runners ask Git for HEAD. An unpacked directory can fail that
lookup or silently record a surrounding repository. Create a new Git
fixture from the verified files. Use `attach` once on a fresh export
and `check` only on the local fixture you created. Never accept Git
metadata supplied with an archive.

```sh
python3 -IB "$tool" attach "$package" "$src"
python3 -IB "$tool" check "$package" "$src"
cd "$src"
export CARGO_NET_OFFLINE=true
python3 -IB scripts/analysis/reproduce_mixing.py --archives-dir "$archives" --out "$run" --jobs 8
python3 -IB scripts/analysis/hit_sufficiency.py public "$run/control" > "$scratch/$package-sufficiency.json"
python3 -IB "$tool" check "$package" "$src"
```

Compare `revision` in `$run/control/versions.json` with the printed
**fixture** commit. The fixture has no remote and its commit can
differ on every export. Keep the source ID separately. For v3 require
`matching` to be `lines-chains-v3`. The original v2 runner omits
that field. Check the [extended results](#repeat-both-studies-offline)
and [control digest](#can-the-original-entries-suffice) for that version.

Keep the output outside the source directory. Use a fresh export if
verification fails. Preserve partial runs and choose a new output
directory before retrying. For [paired starts](#check-paired-starts-from-one-run)
keep `run` set as above. If you used `v2` or `v3`, switch to a fresh copy
of the current checker with these commands.

```sh
python3 -IB "$tool" export current "$scratch/current"
python3 -IB "$tool" verify current "$scratch/current"
cd "$scratch/current"
```

The checker needs no Git metadata or audio. These packages omit the
kit, the site and the separate threshold transfer test.

## Run without Git

This separate local rehearsal uses `research_package.py`. No public
revision or download is available. The **v2** runner reproduces the
original paper. **v3** selects the first corrected reference.
**current** selects a later corrected snapshot, fixed when the
packages were prepared. The older [Git fixture procedure](#run-from-a-local-source-package)
has its own pin for `current`. Use the **reader** from the same
rehearsal for either matcher. It contains the paper checks and the
version table. Article links refer to the site.

Keep a trusted copy of `scripts/analysis/research_package.py` and
`window_package.py` together outside the exports. Export requires
the local source history. Verification needs only those two tools
and Python. A future release needs an authenticated mapping from
each role to the public source and the SHA-256 of `contents.json`.
If history changes, use that mapping and verify the actual contents.
Stop if either is missing or differs. A branch name, old local commit
or disposable fixture revision cannot identify a public package.

Start at the checkout root with the [cached tools](#run-it-with-one-command),
[space and local archives](#repeat-both-studies-offline) described below.
Set `scratch` and `archives` to separate absolute directories outside
the checkout. Use a fresh scratch directory per run. Stop on failure.
For either corrected runner set `matcher=v3`.

```sh
umask 077
tool="$PWD/scripts/analysis/research_package.py"
runner=v2
matcher=v2
src="$scratch/$runner"
reader="$scratch/reader"
run="$scratch/repeat"
python3 -IB "$tool" export "$runner" "$src"
python3 -IB "$tool" export reader "$reader"
python3 -IB "$tool" verify "$runner" "$src"
python3 -IB "$tool" verify reader "$reader"
cd "$src"
export CARGO_NET_OFFLINE=true
export CARGO_TARGET_DIR="$scratch/target"
python3 -IB scripts/analysis/reproduce_mixing.py --archives-dir "$archives" --out "$run" --jobs 8
python3 -IB scripts/analysis/hit_sufficiency.py public "$run/control" > "$scratch/sufficiency.json"
python3 -IB "$tool" verify "$runner" "$src"
cd "$reader"
python3 -IB scripts/analysis/check_paired_starts.py --matcher "$matcher" "$run"
python3 -IB docs/publication/paper/check_results.py "--$matcher" "$run"
```

With unpacked packages, skip both export commands and set `tool`
to the trusted verifier. Keep build files outside the packages.
For the fixture suite use a separate verified copy of the current
runner. The tests create files under `work/tests`, so allow writes
there. Run `scripts/check-public.sh` from that copy with the target
directory set as above. Use a fresh verified export for the study.
The suite also needs Node 22.7 or later and the Rust components below.

The runner records `sha256:` followed by its manifest digest in
`control/versions.json` under `revision`. Compare it with the verifier's
output. Check the [result and statistics digests](#repeat-both-studies-offline)
even if the command succeeds. From the reader use the [two-run
comparison](#check-the-paper-against-the-results) to check agreement
by play. Keep both runs local.

The reader also contains the [engine comparison](/research/comparing-fingerprints/) <span class="draft-mark">Draft</span>
and its arithmetic checks. They require a separate historical aggregate,
absent from the packages. Only with authorised local access, supply
that file at `docs/experiments/data/0803-risk-curves.json` in a separate
reader copy. From that copy run

```sh
python3 -IB "$tool" verify reader "$PWD" --with-aggregate
python3 -B docs/publication/paper/check_engines.py
python3 -B scripts/analysis/engine_weights.py counts > "$scratch/counts.csv"
python3 -B scripts/analysis/engine_weights.py scenarios > "$scratch/weights.csv"
cmp "$scratch/counts.csv" docs/research/2026-12-27-engine-counts.csv
cmp "$scratch/weights.csv" docs/research/2026-12-27-engine-weights.csv
python3 -B scripts/analysis/check_engine_weights.py "$scratch/counts.csv" "$scratch/weights.csv"
```

This checks the reported arithmetic and the weighting example. It
does not repeat retrieval, establish the underlying judgments or
estimate the accuracy of the current matcher.

## What the test asks

Gunfinger searches 82 speed settings. Its default rule requires 240
hits in at least three ten-second windows, starting the first window at
the beginning of the query. A short play may fit inside two windows.
We vary where it starts. When at least 40 hits fall within 25 frames
of the fitted line, we save their times so we can apply the rules
of experiment 0790 without searching again.

## Run it with one command

Start at the root of a clean Git checkout containing
`scripts/analysis/reproduce_public.py`. Use Linux or macOS with Git,
Python 3.11 or later (standard library only), current stable Rust with
Cargo and a linker, and FFmpeg with FFprobe on your PATH. Allow 10 GB
free on a filesystem that supports hard links. The output directory
must be new. It holds a fresh locked release build and all intermediate
files. The stages run in order with two workers by default.
Use `--jobs 1` through `--jobs 8` to change the worker limit.

Put the three original ZIPs listed under Data in one directory, here
`work/archives`. Keep their names. From the checkout run

```sh
python3 -I scripts/analysis/reproduce_public.py --archives-dir work/archives --out work/repeat --jobs 4
```

We tested the local-archive command offline on x86-64 Linux at
`1ac543198ef0ff9f8cbca2de1158e7aa8ca2802a` with Rust 1.99.1,
Python 3.15.3 and FFmpeg 9.0.3. Revision
`40539314cd1ad8ebfd4edcaa38b4edc402f6c590` added the Python 3.11
minimum check. These identify local revisions. We still need to verify
a complete public checkout, including the locked workspace, embedded
resources and analysis scripts. We have not tested the
whole run on macOS or with the runner’s download option.

With local ZIPs the script never contacts Zenodo. Cargo may need to
download locked dependencies. Before disconnecting, install the tools.
If you use rustup, run `rustup component add --toolchain stable rustfmt clippy`
to install the two components declared in `rust-toolchain.toml`.
From the selected source root, run
`cargo fetch --locked --target "$(rustc --print host-tuple)"` while
online. Then set `export CARGO_NET_OFFLINE=true` before the study.
This tells Cargo to use its local cache. Rustup can still try to
install missing toolchain components.
Alternatively, to download just the three development ZIPs from Zenodo
record 1422385 into the new output directory, run

```sh
python3 -I scripts/analysis/reproduce_public.py --fetch --out work/repeat
```

Both commands check archive sizes and SHA-256 before extraction and stop
before indexing if any of the 843 audio digests or the design differs.
The runner reads unmarked ZIP filenames as UTF-8 to preserve the names
in set 222. It builds six indexes, searches the generated queries, scores
both overlap rules and runs both paired analyses below. It prints the
counts and 95% intervals. On success, `work/repeat/summary.json` records
observed and expected aggregates. Look for 463, 559 and 562 of 702 with v3,
zero names on 702 omitted controls, and 165 possible placements among
239 misses. Of the 96 second-search rescues, 94 pass the in-label
test with either matcher. See the [version table](#which-matcher-produced-the-numbers)
for the strict test and the split of the misses.

A standalone success confirms the aggregate checks, including intervals
at the printed precision. For an exact check of the `score.json` bytes,
run the [sufficiency command](#can-the-original-entries-suffice) on that
output. The [extended command](#repeat-both-studies-offline) also
checks this digest before generating its batches.

On failure, check the named stage, `versions.json` and, from the build
onward, `run.log`. Replace a damaged ZIP from Zenodo. For an audio
mismatch check the FFmpeg build
under “The 702 queries”. Keep the original digests. Retry with a new
`--out` path. A partial directory does not establish a match.

Keep the outputs local. This repeats the same generated plays. It skips
the separate threshold transfer test on UnmixDB mixes. The optional
kit checks the original v2 results only. For that version, set
`root=$PWD` at the checkout root, change to `work/repeat` and follow
step 3 in `docs/publication/README.md`. The two paired analyses need
the checkout and saved evidence, and require no kit or key.

## Repeat both studies offline

Use the same [three development ZIPs](#data), tools and cached Cargo
dependencies as above. Start at the root of a clean Git checkout
containing `scripts/analysis/reproduce_mixing.py` and its dependencies.
Use a new output directory on a filesystem with hard links. Allow
at least **80 GiB free** at launch. Each of the three batches requires
45 GiB still free when it starts. Allow extra room for the build
and previous batches if the launch minimum leaves too little.
The runner sets `CARGO_NET_OFFLINE=true` and takes one to eight jobs
(two by default). Keep generated audio, detailed results and names local.

```sh
python3 -IB scripts/analysis/reproduce_mixing.py --archives-dir work/archives --out work/repeat --jobs 5
```

1. Check `control/summary.json` for the 34 comparisons.
   The command verifies the score digest for its matcher, then checks the
   extension scorer on those same 702 plays. For the later standalone
   check of the control, use `work/repeat/control` in place of
   `work/repeat`.
2. The extension generates three batches of 39 targets under `study`.
   It checks the three designs including render hashes and reuses the
   same six indexes. The original, second-search and recount totals
   should be 2,402, 3,093 and 3,062 of 5,616. Check `result.json`
   against SHA-256
   `0c7b26c76728bcf02ee3c1eb12f37ad6e5142446b8619819ebf90a820b5a887d`
   for v3. The original v2 digest is
   `84b7dae1a36e0708ffad644ba59ef832881825ab923875852ae0a1c250d454ec`.
3. Look for `Both studies and the retrospective checks passed.` and
   `statistics.json`. Of 691 plays gained by searching again, the
   recount recovered 631 and missed 60. It added 29 others. Compare
   the v2 hit selections with Table 2 of the
   [paper](/research/short-plays-and-window-placement/) <span class="draft-mark">Draft</span>.

On a nonzero exit inspect `control/versions.json`, `control/run.log`
and the last batch log if available. Check space, cached dependencies,
archives and decoder versions. Arithmetic or encoding differences can
change digests even when totals agree. Preserve the failed output and
expected digests. Retry in a new directory.

We tested this run offline on x86-64 Linux with Python 3.15.3, Rust
1.99.1 and FFmpeg and FFprobe 9.0.3, using a reduced checkout from
local revision `fdc117ce`. It reproduced both scores on the same
recordings without the original inventory. We also tested the corrected runner
with eight jobs on a fresh reduced checkout from `35ba5311`.
The v3 command checks the resulting `statistics.json` against SHA-256
`c7d034ff4b3f1597fcc085c9dda42233a2515ced1e248d6f6227da836dca28c4`.
The v2 runner writes the statistics without checking their digest.
For v2 compare that file with SHA-256
`90f70b189bc4e6afaa8845fc5ad651eca5c2e896d1156e985a91fae81cd34b91`.
From the output directory run `sha256sum statistics.json` on Linux
or `shasum -a 256 statistics.json` on macOS.

In the local packages we repeated v2 and `current` end to end with
eight workers. We built the historical v3 package and reproduced its
statistics from saved evidence. The two corrected packages share the
study code and locked dependencies. Their CLI and core differ outside
the operations used here. The complete distribution still needs
verification. Neither command runs the later audits of paired starts or frame support, or the separate
tests of borderline matches, the causes of blend failures or the two engines.

## Check the paper against the results

Use a **successful extended run**. Keep the saved reports and hit
records, including the control and omissions. Set `run` to the
absolute path of its output directory as for [paired starts](#check-paired-starts-from-one-run).
For outputs from the [Git-free rehearsal](#run-without-git), use its
reader. For earlier packages switch to a full checkout containing
`docs/publication/paper/check_results.py`, its companion
`window_results.py`, the articles, this recipe and `scripts/analysis`.
The three earlier Git fixture packages omit this paper check.
Use Python 3.11 or later. No audio, build or Git metadata is needed.

For the original v2 tables and headline run

```sh
python3 -IB docs/publication/paper/check_results.py --v2 "$run"
```

For the corrected figures use the v3 output instead and run

```sh
python3 -IB docs/publication/paper/check_results.py --v3 "$run"
```

Both commands check the matcher, design and result digests, including
the statistics digest. They replay the saved decisions and hit
selections, check the control plays against the score file and repeat
the extension test on all plays and on both long fades together.
Compare the signed differences in percentage points with the
[paper](/research/short-plays-and-window-placement/) <span class="draft-mark">Draft</span>.
Both retention intervals include 90%. Expect an unresolved test.
Only v2 checks the original tables. Each command checks its own
column above and the corresponding correction figures.

Equal totals can hide a lost play and a new one. With both runs,
set `v2` and `v3` to their respective absolute output directories.
To check the changed windows, strict recoveries and agreement on
individual extension plays, run

```sh
python3 -IB docs/publication/paper/check_results.py --v2 "$v2" --v3 "$v3"
```

The digests cover the designs and summaries. They do not authenticate
every report or hit. The comparison pairs the supplied records by
query. It cannot verify the original search or tell which fingerprint
first changed an alignment. Keep detailed records local. On failure
check the selected version, the complete run and the article revision
before interpreting any difference. Use the [paired-start check](#check-paired-starts-from-one-run)
separately for Table 3.

## Check paired starts from one run

Use the output of one **successful extended command** above. The
702-play run alone lacks the paired starts. Keep the whole directory,
including the per-query reports and hit records. From the checkout
where you ran the extension, save the absolute path to its `--out`
directory. For the full checkout example, run

```sh
run="$PWD/work/repeat"
```

For the [Git-free rehearsal](#run-without-git), use its reader.
For the earlier route use the **current package or checkout** containing
`scripts/analysis/check_paired_starts.py` and its sibling modules.
The two earlier revisions above predate this checker. In the same
shell, for corrected v3 run

```sh
python3 -IB scripts/analysis/check_paired_starts.py --matcher v3 "$run"
```

For a historical v2 run, use

```sh
python3 -IB scripts/analysis/check_paired_starts.py --matcher v2 "$run"
```

The command checks the recorded matcher and fit counts against the
selected version. It verifies the digests of the designs, scores and
summaries. It replays the saved hits against the reports
for each start, including the library with the target’s fold omitted.
It pairs the 5,616 placements by target, duration, context slot and
join, with the earlier start first. It reads no audio and prints
only aggregate results. Keep the underlying files local.

Compare the rows with [Table 3](/research/short-plays-and-window-placement/#table-3) <span class="draft-mark">Draft</span>.
Each row divides 2,808 blends into both starts, earlier only, later
only and neither. Changed is the sum of the two one-start counts.
The checker compares every transition between methods. Of 660 extra
Recount credits, 611 complete a pair and 49 reach a double miss once.
No double miss gains both starts. A wrong file, a false event or a
name on omission fails the check. On failure check the matcher and
that every file comes from the same completed run.

One run checks that version’s table. Equal totals from two runs
cannot show that the same placements passed. Comparing individual
decisions or changed fits between versions needs both runs and the
separate paired analysis. Neither that comparison nor the resampling
and deletion checks run here.

## Manual route

Use a fresh checkout, stable Rust, Python 3.11 or later, FFmpeg (including
`ffprobe`) and `unzip`. Start at the repository root and keep the
same shell throughout. The checkout includes the Rust source, the Python
scripts in `scripts/analysis` and the reference checksums. The commands
below build both binaries and switch to a new working directory. Allow about
9 GB there for the archives, extracted audio and results, plus space
for the build. Keep the extracted audio in the working directory.
The library builder makes hard links, so the audio and libraries need
to be on the same filesystem.

```sh
cargo build --release --locked --workspace
root=$PWD
tools="$root/scripts/analysis"
bin="$root/target/release"
mkdir -p work
mkdir work/window-test && cd work/window-test
```

If the last command fails, choose another empty directory before
continuing. The recipe needs no private collection or listening labels.

## Data

1. Download these three archives from [Zenodo record 1422385](https://zenodo.org/records/1422385) into the working directory. Check their SHA-256 digests with `shasum -a 256` on macOS or `sha256sum` on Linux.

   | Archive | Bytes | SHA-256 |
   |---|--:|---|
   | `mixotic-set044-excerpts.zip` | 889,938,864 | `a07a5a381ae4bc705c9d04a8583440332368ef9824b5cc9ac1dcb87cd725cf0f` |
   | `mixotic-set222-excerpts.zip` | 85,106,114 | `d82183a9b5c8cc0894a662f5132f2666335086f01362bde90937b5ecff13802c` |
   | `mixotic-set281-excerpts.zip` | 1,113,151,140 | `735109f45e9eab578af569d34c0d651197507c7e5af519f32517c815e83b808b` |

   Leave sets 123, 230 and 275 untouched. We reserved them for a single
   registered confirmation. The generator rejects them.
2. Extract each set and keep its directory name. Set the three directory
   arguments for the generator and library builder.

```sh
for setno in 044 222 281; do
  unzip -q "mixotic-set$setno-excerpts.zip" -x '__MACOSX/*' '*/.DS_Store'
done
set -- --set mixotic-set044-excerpts --set mixotic-set222-excerpts --set mixotic-set281-excerpts
```

## The 702 queries

```sh
python3 -I "$tools/unmixdb_window_plays.py" generate "$@" --seed 2410 --out Q --jobs 6
```

The generator needs a new or empty `Q`. The mixes with audio use
117 of 141 reference excerpts. Each of those 117 targets gives six
plays, at 15, 20 and 25 seconds with either hard cuts or three-second
linear crossfades inside the play. The remaining 24 excerpts supply
the surrounding music. We leave them out of every index.

FFmpeg slows the music by 3% as on a turntable
(`aresample=44100,asetrate=42777,aresample=44100`). For each target
in sorted order the generator draws a source position, a start within
a ten-second window, a surrounding excerpt and a position in it. The
window position, or phase, is uniform from 0 to 10 seconds at sample
resolution. The play starts at `5 + ((phase + 5) mod 10)` seconds.
Five seconds of other music follow. A second generator with seed 2411
assigns targets to five groups called folds.

You should now have the mono 44.1 kHz, 32-bit float files in
`Q/queries/*.wav`, the draws, splices and digests in `Q/plays.json`,
the harness truth files and a local digest list. Verify both files before indexing.

```sh
python3 -I "$tools/reproduce_public.py" --verify-generated Q
```

Expect `843 audio digests and design match.` The SHA-256 of the entire
`Q/digests.txt` file is
`e5d415694c7b49e39e8c3c21fb4a9f1c68796fd41dc8352e29990231a08b1d3b`.
Keep the list local. Each line contains a lowercase SHA-256, two spaces,
a relative path in UTF-8 and LF. Include duplicate digests. Sort the
702 complete query WAVs by query name first, then the 141 decoded
sample streams by excerpt path, both in Python string order.
The SHA-256 of `Q/plays.json` is
`32a59ce829a076e3c7ae03c8574cf251c06ca11a9a099b86947104d0a9eae4fb`.
We used FFmpeg 9.0.3 on x86-64 Linux. The list includes each query
and each excerpt decoded at −3% as little-endian 32-bit floats. If a
query differs, check its source excerpts first. Another FFmpeg build
can change the last bits of the decoded samples and occasionally a
count near a threshold.

## The libraries, stores and searches

```sh
python3 -I "$tools/unmixdb_window_plays.py" libraries "$@" --plays Q/plays.json --out L
touch L/empty.toml L/verdicts.txt L/titles.txt
for name in present fold-0 fold-1 fold-2 fold-3 fold-4; do
  "$bin/gunfinger" --config L/empty.toml index L/$name/library --peaks-dir L/$name/ladder
done
for name in present fold-0 fold-1 fold-2 fold-3 fold-4; do
  case $name in present) T=Q/truth-present.json ;; *) T=Q/truth-$name.json ;; esac
  mkdir -p R/$name/reports
  echo '{"criterion": "every file its own cluster", "duplicates": [], "pairs": []}' \
    > R/$name/reports/duplicate-clusters.json
  "$bin/gunfinger-eval" --corpus L/$name --peaks-dir L/$name/ladder \
    --verdicts L/verdicts.txt --same-titles L/titles.txt --work R/$name \
    --ladder-evidence R/$name/evidence.jsonl external-mixes --truth $T
done
```

The first index contains all 117 targets. Each remaining index omits one
fold. For that search the truth file lists just the queries from the
omitted fold, with no indexed play. Any confident name in this control
is wrong. The empty configuration, labels and singleton clusters keep
the searches independent of your library.

Keep `Q` and `R` for scoring and the public export. The generator dates
from commit `7eea7db`. Record your own revision and FFmpeg version
if the counts differ.

## The scores

```sh
python3 -I "$tools/unmixdb_window_score.py" score.json --plays Q/plays.json \
  --present R/present/evidence.jsonl \
  --present-report R/present/reports/external-mixes-truth-present.json \
  --held-out R/fold-0/evidence.jsonl R/fold-1/evidence.jsonl R/fold-2/evidence.jsonl \
    R/fold-3/evidence.jsonl R/fold-4/evidence.jsonl
```

For the index containing all targets, the scorer checks each first-grid
detection against the report, including
the order, file, hits and windows. It checks the confident plays and
requires every replayed detection to reproduce the original count.

We scored each play twice. First we counted any overlap with a detection
of the right track. Then we required the overlap to cover at least 30%
of the union of the two intervals. Both methods gave the same totals
(experiments 0851 and 0852).

The number after each rule is its minimum hit count. The second column
shows how many of the 702 plays it found. On a phone, scroll across for
the breakdown by duration. Each pair gives hard cuts first, then fades,
each out of 117.

| Rule | Found | 15 s | 20 s | 25 s |
|---|---:|---:|---:|---:|
| Three windows (L), 240 | 463 | 53 / 20 | 103 / 67 | 114 / 106 |
| Search twice (L+S), 240 | 559 | 90 / 36 | 107 / 103 | 114 / 109 |
| Shifted (L2r), 240 | 563 | 91 / 37 | 108 / 104 | 114 / 109 |
| Two windows (W2), 240 | 629 | 102 / 90 | 108 / 106 | 114 / 109 |
| Overlap (V3), 240 | 630 | 102 / 90 | 109 / 106 | 114 / 109 |
| Overlap (V3), 200 | 647 | 106 / 97 | 109 / 107 | 115 / 113 |
| Two windows (W2), 187 | 650 | 106 / 99 | 109 / 107 | 116 / 113 |
| Gridless (Z20), 114 | 672 | 112 / 107 | 112 / 112 | 116 / 113 |

With v3 only the shifted row in this table changes. The 15 s fade
count falls from 37 to 36. At 198 hits the separate shifted total
in the score file falls from 575 to 574.

For the two differences in recall, we resampled all 117 recordings
with six plays each to get 95% intervals. L+S gained 13.68 percentage
points over L [+11.11, +16.24]. L+S minus V3 was −12.54 points
[−14.39, −10.54].

Of L’s 239 misses, 165 passed at some other window placement using
the target’s saved first-grid hits within the labelled play. The share
was 0.690 [0.589, 0.796]. For this interval we resampled the 97 recordings
with misses and counted only their missed plays. No rule named a file
in the omitted-fold control.

This completes the 702-query test. To export v2 results and check
them independently, continue at step 3 of the public kit in
`docs/publication/README.md`.

## Which missed plays did both methods recover?

These retrospective checks are separate from the kit. The clean repeat
of the searches used `f2cc8d38` with FFmpeg `9.0.3`. For the historical
results use a checkout with both replay scripts, such as `1cd2acac`.
For v3 stay in the corrected checkout.
For the later check below use the runner instead of the manual route.
The scripts require the exact design and digest list. Keep the outputs
local. In the directory containing `Q`, `R` and `score.json`, run

```sh
python3 -IB "$tools/public_rescues.py" Q R > rescues.json
python3 -IB "$tools/fixed_hit_replay.py" . rescues.json > aggregate.json
```

For a manual v3 run add `--matching lines-chains-v3` after
`rescues.json` in the second command, before the redirection.
A complete runner directory supplies the version automatically.

The first command pairs the rescues. Of the 239 v2 misses, 94 passed
both ways, two only with a second search, six only on recount and
137 with neither. The second command takes the 96 second-search
rescues as its denominator. On the same first-search fit, 94 pass
with new bands selected inside the label. Requiring every previously
counted in-label entry to survive leaves 48 in v2 and 49 in v3. Both overlap scores agree.
To compare runs, sort each evidence file by line before comparing it.
New kit keys change anonymised identifiers even when the scores agree.

## Can the original entries suffice?

We ran this additional retrospective check at
`ddaed4f2a942b016940b858a233436bec289f4d8` on the saved local-archive
run. Start at the root of the checkout used for your run.
Use the complete runner directory, including `summary.json` and
`versions.json`. The manual steps alone do not produce those files.

```sh
python3 -IB scripts/analysis/hit_sufficiency.py public work/repeat > work/sufficiency.json
```

Use the script from the matching checkout. The v3 check requires
`score.json` SHA-256
`a3b3c93c2ae12ee91445d0be1556d8dd5b3f0010788b1ab83e0eb684bce9bce0`.
The v2 check requires
`4ea469580ee6fa51c1bb62ea9c04dd59eac5f4e2fc74004cf90ba4fd74d52c56`.
It checks both scores through merged events on the original in-play
entries, now allowing losses. Expect 94 successes, including 46 with
losses in v2 and 45 in v3. It also checks the paired two-window and
pooled decisions.
At 240 hits both find 629 plays and pooling alone finds one more.
The original scorer’s `score.json` includes further diagnostics, among
them four pooled windows, whole-second starts and the continuous
placement fractions. Keep these outputs local.

## Threshold transfer on UnmixDB's own mixes

The [engine comparison](/research/comparing-fingerprints/) <span class="draft-mark">Draft</span>
uses a separate test. This is a rescoring command for readers with its inputs. The 702 queries above do
not produce them. Experiment 0853 used the saved reports for 1,212
open mixes from experiment 0705 (`docs/research/2026-12-06-unmixdb-reproduction.md`).
Set `tools` to the absolute path of `scripts/analysis`. Here `W` stands for that run directory and `SILENT` for its silence
input. Replace both placeholders with the actual paths. The thresholds came from experiment 0741.

```sh
python3 -I "$tools/unmixdb_transfer.py" W/truth/truth.json transfer.json \
  --ladder W/ladder128/reports/external-mixes-truth.json \
  --report W/q40/reports/engine-invariant/variant-query-dense+quota-40/external-mixes-truth.json \
  --chains W/q40/chains.jsonl --silent SILENT
```

The script first checks experiment 0705’s counts on 3,542 audible
whole plays. With each engine’s usual settings, the pair-hash engine
found 2,368 plays and the triplet engine (R) found 2,795.

We then changed one engine at a time. Lowering the pair-hash threshold
from 240 to 131 hits brought its count up to 2,809. Keeping it at 240
and raising the triplet thresholds by 21 hits brought the triplet
engine’s count down to 2,672. We matched these settings on the number
of related versions each engine named in a different collection.
UnmixDB has too few related versions to tell us whether the error
rates match here.
