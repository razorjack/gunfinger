# Using Gunfinger

[Install the CLI and try a mix](../README.md#getting-started) first.
The commands here assume a configured library and peak store. Run
`gunfinger COMMAND --help` for the options of a particular command.
Results go to stdout. Progress and warnings go to stderr. Use `-v`
for timings and skipped files, `-q` for results, warnings and errors.

## Installation and troubleshooting

From the checkout root, `cargo install --locked --path crates/gunfinger`
builds the CLI in release mode. Repeat after updating the source.
Use current stable Rust (the workspace declares 1.89 or later).
With the default rustup setup, `command -v gunfinger` should point to
`~/.cargo/bin/gunfinger`. Check for an earlier copy on `PATH` if
`gunfinger --version` looks wrong. For a custom Cargo install root,
put its `bin` on your shell’s path. To try the CLI without installing,
run `cargo build --release --locked -p gunfinger` and use
`./target/release/gunfinger` from the checkout.

- If `index` fails to start the decoder, check `ffmpeg -version`.
  If track names fall back to filenames, check `ffprobe -version`.
  Install [FFmpeg](../README.md#getting-started) and run `index` again
  to fill missing tags. Only playback needs `ffplay`.
- If a new terminal finds no indexed files, run `gunfinger doctor`
  there. Check the configuration path and the absolute peak store
  before indexing again. A shell export lasts only in that shell
  and its children. The saved index alone cannot replace a store.

## Configuration

Gunfinger uses the first value it finds in command-line arguments,
environment variables, the TOML file and built-in defaults, in that
order. Name the file with `--config FILE` or `GUNFINGER_CONFIG`.
Otherwise it looks for `gunfinger/config.toml` under `$XDG_CONFIG_HOME`
or, if unset or empty, `~/.config`. All keys are optional. An unknown
key is an error.

```toml
library = "~/Music/library"
peaks_dir = "~/.local/share/gunfinger/peaks"
jobs = 8
playback = "both"
color = "auto"
min_track = "1:30"
max_track = "15:00"
```

These are example limits. Give lengths as quoted seconds, `M:SS` or
`H:MM:SS`. Use absolute paths or `~/` in the TOML file so that changing
directories won't change which files you search.

| Key | Command line | Environment | Default |
|---|---|---|---|
| `library` | `index PATH`, otherwise `--library PATH` where supported | | unset |
| `peaks_dir` | `--peaks-dir` | `GUNFINGER_PEAKS_DIR` | `work/peaks` relative to the working directory |
| `jobs` | `--jobs` | `GUNFINGER_JOBS` | available parallelism |
| `playback` | `--playback` | | `both` |
| `color` | `--color` | `NO_COLOR` disables automatic colour | `auto`, also `always` or `never` |
| `min_track` | `--min-track` | | no lower limit |
| `max_track` | `--max-track` | | `17:00` |

`gunfinger doctor` shows effective settings and checks the tools,
library, ignore patterns and store. The tracklist always uses plain
text. For shell integration try `gunfinger completions zsh` (also
`bash`, `fish`, `elvish` and `powershell`) or `gunfinger man`.

## The peak store and the saved index

`gunfinger index` walks the library for MP3, M4A, Opus, Ogg, FLAC, WAV
and AIFF files. It stores peak records by relative path, with tags and
source metadata. Keep one store per library. Giving a different library
root to a store that already names one normally fails. For several
collections use separate config files with distinct `peaks_dir` values.
For example, use `gunfinger --config "$HOME/second.toml" index` and
`gunfinger --config "$HOME/second.toml" identify mix.m4a`. Check for
an exported `GUNFINGER_PEAKS_DIR` first. It overrides both files.

If a configuration omits `peaks_dir`, the default still depends on the
directory you run the command from. To keep an existing store, set
`peaks_dir` to its absolute path. Older stores without `library.txt`
adopt the first library indexed there and keep their records. Never
reuse one for another collection. If the same library moved intact,
check its new root, update `library` and follow the instructions in
the store’s `library.txt` to update the absolute path. Then run
`gunfinger doctor` and `gunfinger index`. For an offline copy see
[Without the library](#without-the-library).

Run `index` again after adding or replacing files. It checks size and
modification time and remembers failures and rejected lengths.
`index --retry-skipped` retries skipped files. Narrower length limits
can exclude existing records at search time. After widening them, run
`index` again to pick up newly eligible tracks. Keep the minimum below
the maximum. The index addresses up to 65,536 files and about 17:28
per file. Length limits apply to library tracks, so you can still
search a two-hour mix.

The first search builds a lookup table from the peaks. A posting takes
four bytes, plus a shared table of offsets. `gunfinger stats` reports
sizes. The saved index lives under `$XDG_CACHE_HOME/gunfinger/indexes/`
or `~/.cache/gunfinger/indexes/`. You can remove this cache and keep
the peak store. The default `--saved-index use` rebuilds a missing or
incompatible index. Use `rebuild` to replace it or `off` to build in
memory without reading or writing a saved index.

### Leaving files out

A track cut from a mixed CD may already contain the next record.
To omit such files, put a `.gunfingerignore` at the library root.

```gitignore
# Omit one directory at the root and sample folders at any depth.
/Mixed CDs/
Samples/
```

Patterns are case-sensitive. A leading or internal slash anchors a
path at the root. A trailing slash selects directories. Within a name,
`*` matches any number of characters and `?` one. As a whole path
component `**` matches any number of directories. Brackets are literal.
Negation and backslash escapes are unsupported. Gunfinger never writes
the file. Check pattern counts with `doctor`. To omit files for one
search use `identify --exclude-from FILE` with one library path per line.

`gunfinger prune` lists records and notes for missing or ignored files
and leftovers of interrupted runs. Inspect the list and check the
mount before using `prune --yes`. That deletes store data. It leaves
music files alone.

### Without the library

`identify`, `explain` and `stats` can use just the store. If no root is
given or the root is missing, check the message about which records
are being searched. Changes on disk and current ignore rules cannot
be checked offline. An invalid ignore file in an accessible library
is an error.

To use another computer, copy the store, point `--peaks-dir` at the
copy and leave `library` unset. Explicit `--store-only` skips the library
even when mounted. Listening to a matched file and searching under
it both need the original audio.

## Identifying mixes

```sh
gunfinger identify mix.m4a
gunfinger identify mix.m4a --start 45:00 --duration 10:00 -f json > part.json
gunfinger identify "$HOME"/Mixes/*.m4a --save-dir "$HOME/Mixes/reports"
```

The second command searches ten minutes starting 45 minutes in. Times
in the mix keep the recording's clock. In the last command the shell
expands the glob. Multiple inputs support `tracklist`, `human` and
`timeline` on stdout. Use `--save-dir` for one JSON file per input.
For `mix.m4a` the report is `mix.json`. Give recordings with the same
stem separate destinations.

Repeat a batch to resume it. Gunfinger skips a readable report when
the recording path, size and modification time, requested interval,
playback and search settings including library revision still match.
Use `--again` with `--save-dir` to force a new search. It still refuses to
overwrite another recording's report. A failed decode in a batch leaves
other successful reports available and gives a nonzero exit status.

### Choosing playback

- `both` tries 41 speeds from −8% to +8% in steps of 0.4%, each with
  pitch following tempo and with pitch unchanged.
- `turntable` saves work for vinyl sets. `key-lock` tries tempo changes
  alone for a player using master tempo.
- `gaps` tries turntable speeds throughout, then key lock over intervals
  of at least ten seconds without confident coverage, padded by ten
  seconds each way. A key-locked track under another record can be
  missed. This search uses a shorter minimum than the printed gap list.

### Short plays

The default search sets aside the fullest 1% of posting lists when
finding candidates. It links alignments across ten-second windows,
fits the speed and counts again at that speed using every list.
A confident detection needs at least 240 aligned hits in at least
three windows. A detection that falls short can be possible from
60 hits. A hit is one matching pair of peaks at the expected timing.

A 16-second play can touch two windows or three depending on where
it starts. Try `gunfinger identify mix.m4a --window-rule shifted`.
Gunfinger also counts the same evidence in windows offset by five
seconds. Either arrangement can pass on its own. This helps with
15–25 second plays, but ten seconds can still be too short. Related
versions can benefit too. The older `--single-pass` matcher uses all
lists once and requires 200 hits in three windows. It cannot be combined
with `--window-rule`.

### A quieter track under another

`gunfinger identify mix.m4a --under` masks the strongest file of each
confident entry at its alignment and searches the remainder. This extra
work can reveal a double drop. The search skips the step when running
from the store alone. It uses the default confidence rule on the
remainder even if the first search used shifted windows.

Gunfinger filters out the louder entry's files, files sharing material
with the removed file and nearby tracks already identified. This can
also hide a real partner. A confident result gets a line marked
`(under 1.)` if it lay under the first entry. Weaker finds stay out of
the tracklist.

## Reading a report

```sh
gunfinger identify mix.m4a -f json > mix.json
gunfinger show mix.json -f human
gunfinger listen mix.json --at 20:30
gunfinger review mix.json
gunfinger explain mix.m4a --at 20:30
```

`show` renders the saved report. `listen` plays the mix at that moment
and then the matching files at the corresponding places and speeds.
`review` lets you choose plays to hear. Both need `ffplay` and the
audio. [`explain`](#explaining-a-short-play) shows retained candidates,
including weak ones, and the counts behind their levels.

**Segments, plays and entries.** A jump or change of speed can split a
match into segments. Segments of the same file up to 90 seconds apart
form a play. One confident segment makes the play confident. The speed
comes from the segment with the most hits. The tracklist groups plays
over the same passage if their timing agrees or their normalised artist
and title agree. The strongest play leads the entry.
Confident plays come first, then the most hits.

**Reading the names.** Each entry uses the files’ own tags. Copies that
differ only in case, spacing or the Unicode composition of a letter can
share one spelling. When confident matches line up directly, Gunfinger
also recognises some ordered artist credits (`Alpha & Beta` and
`Alpha and Beta`), explicit guest credits in either field and equivalent
remix descriptions. It prints one observed spelling and keeps the
artist order. Other names stay on the same line.

```text
 1.    0:00  Alpha & Beta - Signal
 2.    4:10  Kraken - Dominion  (also credited as: Kranen - Dominion)
 3.    8:32  Nova - Arc (VIP)  (versions disagree: Nova - Arc (Dub))
 4.   12:05  Echo - Storm  (possible alternative: Echo - Storm (Edit))
```

`titles disagree` flags different titles on confident matches.
`version unspecified on one file` means that one title gives a version
and the other gives only the base. These notes describe the tags.
They cannot tell you which version played. If the artist and title
could run together, look for `artist="..."` and `title="..."`.

Missing titles fall back to file names. With competing names, `file=`
gives the path. On old reports without saved tags, `(live tags)` marks
names read from the library now. Neither fallback produces a title
warning. Use `-f human` for paths, speeds, spans, hits and segments.

### When a name is missing

The tracklist omits a possible match contained within a continuous
passage of a different confident track. A remix can match its original
that way. A genuine short overlap can too. Look for `shares material with`
in the table. Other possible entries appear with `(possible)`.

Here is my 2003 mix with only seven tracks indexed. The four gaps hold
one, two, one and one of the other tracks.

```text
       0:00  ID - ID (2:25 without a confident match; about 1-2 tracks)
 1.    2:25  Future Cut - The Specialist
       6:43  ID - ID (7:57 without a confident match; about 1-3 tracks)
 2.   14:40  Tee Bee - Two Faced
      20:04  ID - ID (4:15 without a confident match; about 1-2 tracks)
 3.   24:20  Carlito & Addiction - Into Music
      29:25  ID - ID (1:39 without a confident match; about 1-2 tracks)
 4.   31:05  Total Science - Yvon Is On
 5.   34:54  Marcus Intalex & S.T.Files - Balderdash
 6.   39:14  Spirit - Out Of Control
 7.   42:15  DJ Hidden - Skektics
```

A gap lasts at least 45 seconds. Only confident plays from the main
search cover time. All their segments count, even possible segments.
A possible play or a find from `--under` leaves the gap intact. A gap can fall inside an identified
track, so the list doesn't say that a new record starts at every gap.

Gunfinger matches the gap against itself to find stretches connected
by repeats. With enough clean intervals between entries it also limits
the estimate by the mix's typical spacing. Shared breaks can join
different tracks and changing speed can hide repeats. Without a long
enough repeat there's no estimate. [ADR 0024](adr/0024-an-estimate-of-a-gaps-tracks.md)
gives the calculation and tests.

### Explaining a short play

`explain` runs a fresh search around `--at`. Use `--asset` with part
of a file path to filter the output. The search still uses the full
selected index. Here are the candidate lines for a synthetic 18-second
play, first with the default rule and then with shifted windows.

```console
$ gunfinger explain mix.wav --playback turntable --at 21.25 --around 10.25
#1  possible  signal.wav
    mix 0:11-0:28   in track 0:06-0:23   +3.02% turntable
    original  547 hits in 2 windows   short by 1 window

$ gunfinger explain mix.wav --playback turntable --at 21.25 --around 10.25 \
    --window-rule shifted
#1  confident  signal.wav
    mix 0:11-0:28   in track 0:06-0:23   +3.02% turntable
    original  547 hits in 2 windows   short by 1 window
    shifted   547 hits in 3 windows   passes
```

The requested interval starts at 11 s. Gunfinger rounds the start down
to 10 s and requests audio through 31.5 s. This clip ends at 29.5 s,
so the header shows `0:10-0:29.5`. The original windows meet at 20 s.
The shifted boundaries at 15 and 25 s divide the play across three
windows. Each placement counts hits near the same fitted alignment.
The hits that count can differ. Either grid must meet both thresholds
on its own. Only original hits count towards possible. The spans, speed
and ranking by hits stay with the original grid.

With `--windows`, the lines below the candidates come from the first
pass on the original grid. The chain number links a line to a candidate.
A hidden number is beyond `--limit`. Listed candidates take priority.
In this example two lines of 202 and 242 hits led to the fit. The
second pass counted again at the fitted speed. A chain with fewer than
ten hits stays weak without a fit or shifted counts. Even when no
candidate survives, `--asset` with `--windows` can show individual
lines. An empty candidate list alone cannot tell you why a file
dropped out.

To compare with `identify`, use the same matcher (including
`--single-pass` if selected), window rule, playback and effective index.
Check the library, peak store, `--store-only`, track-length limits and
exclusions. Match the excerpt too. Here use `--start 10 --duration 21.5`
and compare the [segment counts in JSON](#exporting-results).

Changing the excerpt can change the alignment and which chains
survive. A tracklist groups segments and can omit possible matches.
For `explain --playback gaps`,
compare with `identify --playback both`. Only `identify --playback gaps`
uses turntable coverage to decide where to search with key lock.
`explain` never searches the audio left by `--under`.

### Exporting results

`--format` and `-f` work with both `identify` and `show`.

| Format | Unit | Includes gaps | Includes finds from `--under` |
|---|---|---|---|
| `tracklist` (default) | Entry | Yes, when there are entries | Confident only |
| `human` | Play with segments | Yes | Yes |
| `timeline` | Bar per play | No | No |
| `json` | Full report | Yes | Yes |
| `csv` | Play, with times in seconds | No | Yes, with `play` and `under_play` columns |
| `cue` | Confident entry | No | No |

CUE uses just the strongest file’s name, even when titles disagree.
Check the tracklist for alternatives before exporting. JSON keeps the
stored tags and its original per-play `other_titles` comparison. Tracklist
warnings compare the whole entry and can differ from that field.

JSON readers should check `schema_version` (currently 3) and tolerate
additional fields. The [report types](../crates/gunfinger/src/report.rs)
describe `query`, `library`, `search`, `plays` and optional `under`.
A play sums `hits` and `windows` over segments. With shifted windows,
read `search.confidence`. Each segment's usual counts describe the
first grid. Its `overlapping.shifted_hits` and `shifted_windows` describe
the other. The combined counts do not decide confidence.

Each `gaps` object gives `start_seconds`, `end_seconds`, `possible_plays`
(one-based positions in `plays`) and `tracks` (null or `low`, `high` and
`method`). `show` derives gaps again using the plays and saved
`gap_repeats`. Old reports without repeats have no estimates. Each
find in `under` points back to the louder play by number and asset.
