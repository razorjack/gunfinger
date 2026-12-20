# Listening by ear

A pair of files can line up perfectly through one passage and be
different records. `gunfinger-eval audition` lets the listener switch
between them at the same instant, then listen past the point where they
part. Answers supply evaluation truth. Nothing in the product reads them
([ADR 0016](adr/0016-listening-tool.md), [ADR 0017](adr/0017-fire-and-forget.md)).

**Only the listener answers.** Agents must never answer, undo an answer
or use real logs for a check. `pair-review` is the older terminal player
for a listening pack. Its S and D keys also write verdicts.

## Checking a change

Read [the module map](../crates/gunfinger-eval/src/audition.rs) and
[page sources and tests](../crates/gunfinger-eval/src/audition/web/).
The page is embedded with `include_str!`. Rebuild after edits. It needs
no Node, build step or new crate. Run the tests from the root in a
session with access to the repository test fixtures.

```sh
cargo test -p gunfinger-eval audition
node --test crates/gunfinger-eval/src/audition/web/tests/*.test.mjs
```

The Rust tests use a real loopback socket and FFmpeg tones. The JS tests
use Node 22.7 or newer and a fake AudioContext, including playback under
held keys. They need no npm packages.

For a manual check use one explicit fixture with local test audio.
In a session allowed to read verdicts, **copy the verdicts first**.
Use a fresh scratch directory for both files and caches.

```sh
d=$(mktemp -d "${scratch:?}/listen.XXXXXX")
cp docs/pair-verdicts.txt "$d/pair-verdicts.txt"
cargo run -p gunfinger-eval -- --work "$d" --verdicts "$d/pair-verdicts.txt" \
  audition --answers "$d/answers.jsonl" --no-open "${fixture:?}"
```

Open the printed loopback address. Focus the page by clicking its title.
Inspect `window.audition.snapshot()` for the queue, position, lanes and
sources, `window.audition.open(id)` for a specific question and
`window.audition.player()` for the player. Keep credentials and absolute
paths out of reports. Check that the real verdicts have no diff and
the real answers are untouched.

## Where the files are

`--work` defaults to `work`. Without explicit files, `audition` loads
every `*.json` in its `audition/questions/` in name order. Under the same
work directory, `audition/envelopes/` caches waveforms and
`audition/answers.jsonl` is the default log. `--answers` follows
`audition`. The independent `--verdicts` option precedes it and defaults
to `docs/pair-verdicts.txt`.

Each `gunfinger-eval questions` producer accepts `--out FILE`. For
`second-library/` names set `--second-library-root` to the actual mount.
The default assumes the Mac's path.

| After `questions` | Output in the questions directory | Evidence for the listener |
|---|---|---|
| `pack` | `01-pack.json` | Pairs in the pack README's order. `--pack` selects a pack, `--plan` adds context and repeated `--pair-report` supplies precise alignments and extra lanes. |
| `folders PLAN.toml` | `02-folders.json` | Adjacent ends and starts in file name order. Distinguish a mixed CD from short crossfades and separate tracks. |
| `detections REPORT.json` | `03-detections-<stem>.json` | A saved CLI JSON report naming the library. One question per play, with up to 30 s of the searched mix on either side. Track segments take priority by strength. |
| `shared PAIRS.json` | `04-shared-<stem>.json` | Two different recordings. Follow every alignment of the strongest audio search in a `pair` report, including weak ones. Stops less than half a second apart merge. |
| `parts REPORT...` | `06-parts-<first stem>.json` | Does the file change records? Hear each part's alignment beyond the shaded interval. Use the strongest file per cluster, up to eight, in file order. `--files LIST` selects and orders candidates. |
| `breaks PICKS.json` | `07-breaks-<stem>.json` | Does the holder contain the queried break, loop or sample? The query has up to ten seconds of context on each side. |

Only pack pairs write verdicts. The user decides whether to exclude
anything from a library.

A pack plan can override the default text for one item and add a lane.

```toml
default_text = "Are these the same recording?"
[[item]]
number = 2
text = "Does B leave out a passage of A?"
extra_lanes = [{ name = "C", file = "another-rip.wav" }]
```

A folder plan names absolute directories. `excerpt_seconds` defaults to
20. The prefix and note are optional.

```toml
excerpt_seconds = 15
[[folder]]
title = "Disc two"
path = "/music/release"
name_prefix = "2"
note = "Listen across the track boundaries."
```

A break pick comes from a `break-search` report. The file is an array.
`playback` accepts `turntable` or `key-locked`. The two aligned spans
determine playback speed. Even for a key-locked match the player changes
pitch with tempo.

```json
[{"query":"intro","file":"a.wav","file_seconds":400,
  "start_seconds":250,"end_seconds":270,"holder":"b.wav","holder_seconds":420,
  "query_start_seconds":251,"query_end_seconds":269,
  "found_start_seconds":316,"found_end_seconds":334.9,
  "hits":74,"playback":"turntable","why":"first by hits"}]
```

## The file

[Schema version 1](../crates/gunfinger-eval/src/audition/schema.rs)
uses a JSON object with integer `schema_version` equal to 1, strings
`title` (queue heading) and `made_by` (producer command), and an ordered
`questions` array. The typed reader rejects unknown fields. Run
`schema::check` in producers and server. The server checks uniqueness
across files too. [Examples](#examples) include one complete file and
individual questions.

## A question

| Field | Contract |
|---|---|
| `id`, `kind` | Strings. The id starts with the kind and a hyphen, followed by 16 hex digits. Kinds use lowercase ASCII letters and hyphens. Current kinds are `pair`, `folder`, `detection`, `shared`, `parts` and `break`. |
| `title`, `text`, `details` | Queue label, question and optional array of evidence lines |
| `files` | Nonempty array of names for the answer log, relative to the corpus library, prefixed with `second-library/` or absolute for other files |
| `timeline`, `lanes` | One clock, one to nine lanes. Indices in JSON start at zero. |
| `markers`, `spans` | Optional arrays of stops and shaded intervals |
| `choices`, `effect` | At least one choice and an explicit destination for the answer |

Use `QuestionId::derive(kind, parts)`. It hashes the kind and sorted
parts, each NUL-terminated, with FNV-1a 64. Validation checks shape and
uniqueness. The producer owns identity. For pairs it uses both names,
for parts the candidate alone, for a detection both names and a start
second, and for a break both names and the query span to two decimals.
Changing the inputs or their formatting can orphan existing answers.

### Timeline and lanes

`timeline.start` and `end` are finite seconds with `start < end`.
An optional `reference` is the index of the lane supplying the clock.
All its pieces have offset 0 and speed 1, with no alternate placement.
A sequence of excerpts can omit the reference.

Each lane has a `name` and a nonempty `pieces` array. Optional `main`
and `from_start` arrays obey the same rules. Pieces run forward in
timeline order, inside the timeline, with no overlap. Gaps are silent.

### A piece: the placement rule

For timeline time `t` in `[start, end)`, use

```text
file time = offset + speed × t
```

A piece names an absolute `file`, numeric `start`, `end`, `offset` and
`speed`, and an optional `label`. All numbers are finite. Speed is
0.5 to 2 file seconds per timeline second. A file start more than
1 ms before zero fails validation. Producers must clip to file length.
For example, to start at file second 361.1 when the timeline reads 40
at speed 1, use offset 321.1. Compute placements in `audition::placement`.
Only `timeline.js` evaluates the rule on the page.

### Other placements: the `O` key

Start with speed matching on and `pieces` selected. Where alignments
overlap, the strongest wins. Between matches the previous placement
continues so the listener can hear the files diverge. In a pack,
`placement::followed` discards alignments below 60 hits. The shared
passage producer deliberately keeps weak alignments.

A repeated section can move playback minutes away. Press O to keep
the main alignment throughout (`main`), then start each file at the
timeline's beginning at its main speed (`from_start`), then return to
`pieces`. Unavailable modes are skipped. Lanes without that placement
keep their pieces. Markers, shading, reference time and answer identity
stay fixed.

Space toggles playback. Digits switch lanes and Tab returns to the
previous one. B plays both, M toggles speed matching and L loops eight
seconds. Left and Right seek five seconds or thirty with Shift.
Up and Down start two seconds before the previous or next stop.
J and K move to the next and previous questions. Press ? for help.

### Markers, spans and choices

- A marker has `at` inside the timeline, a `label` and a `kind`.
  Arrows stop at `listen` and `edge`. Click a `join` to seek to it.
- A span has `start < end` within the timeline, a `label` and `lanes`
  listing the indices to shade.
- A choice has a `label`, a unique nonempty string `value` and a unique
  lowercase ASCII letter `key`. Keep `schema::CONTROL_KEYS` equal to the
  letters in `web/keys.js`. Reserve `b j k l m o z`. Only seeking and
  marker navigation repeat when held.

## The answer log

The effect `{"type":"log"}` writes only to the append-only JSON Lines
log. For `pair_verdict`, name exactly two files and offer `same` and
`different`, optionally `unsure`. The first two append a tab-separated
verdict and the two names. An existing verdict on the pair or any
two-name pair in optional `related`, in either order, takes precedence.
Repeating it logs the answer without duplicating the verdict. A
conflicting answer, including `unsure`, is refused.

Each record has `seq` (from 1), UTC `time`, `action`, `question` (id),
`kind`, `title`, `files` and `choice` (value). An `answer` includes
`verdict_line` only if it appended one. The effect happens first.
If the log then fails, the verdict remains and undo cannot reach it.

Z appends an `undo` record with `undoes` naming the latest active answer's
sequence number. If that question isn't loaded, nothing is written.
The `verdicts` field records `none`, `removed` or `left`. Remove a verdict
only if it is still the whole final line, byte for byte. The latest
answer still in force supplies the displayed state unless a verdict
takes precedence.

A server serialises writes and locks the answer log for its lifetime.
A second server on that log exits immediately. Both the server and
`pair-review` check and write verdicts under the verdict file's lock.

## What the page asks the server

Listen only on `127.0.0.1`. Every route begins with `/<token>/` and
requires the expected Host. POST requires JSON and, if present, an Origin
matching the page. Match file names exactly against the loaded pieces
before serving, decoding, describing or revealing anything. Pass explicit
arguments to FFmpeg without a shell under `decode::watch`.

| Request relative to the token | Result |
|---|---|
| GET the root, `index.html`, CSS or JS | Embedded assets from `web.rs` |
| GET `api/session` | Queue, questions, states, window length and log and verdict paths |
| GET `api/audio?file=PATH&window=K` | Zero-based 30 s window as 16-bit stereo WAV at 44.1 kHz. A 404 signals the end. On 503 the player waits and retries. |
| GET `api/envelope?file=PATH` | Length and minimum, maximum and RMS per 50 ms bucket |
| POST `api/answer` with `question` and `key` | Updated state and message. Bad key 400, contradiction 409, write failure 500. |
| POST `api/undo` with `{}` | Undo result and message |
| POST `api/reveal` with `file` | Finder selects the file on macOS (`open -R`). Linux opens its directory (`xdg-open`). Failure returns 500. |

## Adding a question

Write an `audition/<kind>.rs` producer that knows nothing of HTTP.
Use `names::Libraries`, placement helpers and `Effect::Log`. Test with
fixed lengths or `audio::tests::tone` and call `schema::check`. Add a
`QuestionSource` variant and dispatch in `commands/listening.rs` with
a numbered JSON output, then document the kind and an example here.
The page handles data without branching on kind. Keep it that way.

If a new destination is necessary, add an `Effect` variant and handle
it in `effects.rs`. Follow that module's instructions for the answer
book, record bytes and undo. Never shorten the verdict file to reverse
an effect on another file.

## Examples

Generic file names. A pair (the listening pack's kind):

```json
{
  "schema_version": 1,
  "title": "Listening pack",
  "made_by": "gunfinger-eval questions pack",
  "questions": [{
    "id": "pair-0123456789abcdef",
    "kind": "pair",
    "title": "2. Borderline: Artist - Title ~ 111-artist-title",
    "text": "Is B an edit of A, or another version?",
    "details": ["Clusters' alignment: coverage 79.3% of the shorter file, 3321 hits"],
    "files": ["second-library/album/01-artist-title.mp3", "second-library/compilation/111-artist-title.mp3"],
    "timeline": {"start": 0.0, "end": 420.5, "reference": 0},
    "lanes": [
      {"name": "A", "pieces": [
        {"file": "/Volumes/nas/music/album/01-artist-title.mp3", "start": 0.0, "end": 420.5, "offset": 0.0, "speed": 1.0}]},
      {"name": "B", "pieces": [
        {"file": "/Volumes/nas/music/compilation/111-artist-title.mp3", "start": 9.415, "end": 40.2, "offset": -9.4, "speed": 0.9984, "label": "alignment 3"},
        {"file": "/Volumes/nas/music/compilation/111-artist-title.mp3", "start": 40.2, "end": 334.6, "offset": -21.99, "speed": 0.9984, "label": "alignment 1"},
        {"file": "/Volumes/nas/music/compilation/111-artist-title.mp3", "start": 334.6, "end": 419.47, "offset": -66.6, "speed": 0.9984, "label": "alignment 2"}],
       "main": [
        {"file": "/Volumes/nas/music/compilation/111-artist-title.mp3", "start": 22.03, "end": 374.79, "offset": -21.99, "speed": 0.9984, "label": "alignment 1, throughout"}],
       "from_start": [
        {"file": "/Volumes/nas/music/compilation/111-artist-title.mp3", "start": 0.0, "end": 352.76, "offset": 0.0, "speed": 0.9984, "label": "from the file's start"}]}
    ],
    "markers": [
      {"at": 40.2, "label": "alignment 1 starts", "kind": "edge"},
      {"at": 176.1, "label": "control: inside alignment 1", "kind": "listen"}
    ],
    "spans": [{"start": 40.2, "end": 320.0, "lanes": [0, 1], "label": "alignment 1: 3324 hits"}],
    "choices": [
      {"key": "s", "label": "same recording", "value": "same"},
      {"key": "d", "label": "different recordings", "value": "different"},
      {"key": "u", "label": "unsure", "value": "unsure"}
    ],
    "effect": {"type": "pair_verdict", "related": []}
  }]
}
```

A folder (is it a mixed CD?), one lane of excerpts:

```json
{
  "id": "folder-89abcdef01234567",
  "kind": "folder",
  "title": "Artist - Album",
  "text": "Is this a mixed CD (a DJ mix: each track blended into the next), a continuous CD (a few seconds of crossfade between otherwise separate tracks), or separate tracks?",
  "details": ["/Volumes/nas/music/artist-album/", "3 tracks, 2 boundaries: the last 20 s of each track, then the first 20 s of the next"],
  "files": ["second-library/artist-album/01-intro.mp3", "second-library/artist-album/02-tune.mp3", "second-library/artist-album/03-outro.mp3"],
  "timeline": {"start": 0.0, "end": 80.0},
  "lanes": [{"name": "CD", "pieces": [
    {"file": "/Volumes/nas/music/artist-album/01-intro.mp3", "start": 0.0, "end": 20.0, "offset": 41.3, "speed": 1.0, "label": "track 1, last 20 s"},
    {"file": "/Volumes/nas/music/artist-album/02-tune.mp3", "start": 20.0, "end": 40.0, "offset": -20.0, "speed": 1.0, "label": "track 2, first 20 s"},
    {"file": "/Volumes/nas/music/artist-album/02-tune.mp3", "start": 40.0, "end": 60.0, "offset": 280.0, "speed": 1.0, "label": "track 2, last 20 s"},
    {"file": "/Volumes/nas/music/artist-album/03-outro.mp3", "start": 60.0, "end": 80.0, "offset": -60.0, "speed": 1.0, "label": "track 3, first 20 s"}]}],
  "markers": [
    {"at": 20.0, "label": "track 1 → track 2", "kind": "listen"},
    {"at": 40.0, "label": "track 2: from its start to its end", "kind": "join"},
    {"at": 60.0, "label": "track 2 → track 3", "kind": "listen"}
  ],
  "spans": [],
  "choices": [
    {"key": "y", "label": "mixed CD", "value": "mixed"},
    {"key": "c", "label": "continuous: short crossfades", "value": "continuous"},
    {"key": "n", "label": "separate tracks", "value": "separate"},
    {"key": "u", "label": "unsure", "value": "unsure"}
  ],
  "effect": {"type": "log"}
}
```

A detection (is it right?), the mix as the reference lane:

```json
{
  "id": "detection-fedcba9876543210",
  "kind": "detection",
  "title": "Play 4 at 12:03: Artist - Title (confident)",
  "text": "Is this the track playing in the mix here?",
  "details": ["confident, 1484 hits in 15 windows, turntable at +6.60%", "Mix 12:03–14:30"],
  "files": ["/Users/me/mixes/mix.mp3", "second-library/label/Artist - Title.opus"],
  "timeline": {"start": 693.0, "end": 900.0, "reference": 0},
  "lanes": [
    {"name": "mix", "pieces": [{"file": "/Users/me/mixes/mix.mp3", "start": 693.0, "end": 900.0, "offset": 0.0, "speed": 1.0}]},
    {"name": "track", "pieces": [{"file": "/Volumes/nas/music/label/Artist - Title.opus", "start": 723.0, "end": 900.0, "offset": -770.4, "speed": 1.066, "label": "segment 1"}]}
  ],
  "markers": [
    {"at": 723.0, "label": "the play starts", "kind": "listen"},
    {"at": 870.0, "label": "the play ends", "kind": "edge"}
  ],
  "spans": [{"start": 723.0, "end": 870.0, "lanes": [0, 1], "label": "segment 1: confident, 1484 hits in 15 windows, speed +6.60%"}],
  "choices": [
    {"key": "y", "label": "right", "value": "confirmed"},
    {"key": "n", "label": "wrong", "value": "wrong"},
    {"key": "u", "label": "unsure", "value": "unsure"}
  ],
  "effect": {"type": "log"}
}
```

Shared material (two different recordings), A as the reference lane and
B following each alignment (`questions shared` also writes lane B's
`main` and `from_start`, left out here, see the pair example):

```json
{
  "id": "shared-0123456789abcdef",
  "kind": "shared",
  "title": "1. Artist - Tune ~ Other - Remix",
  "text": "A and B are different recordings that line up where the lanes are shaded. Do they share material there, such as a drum break, a loop or a sample, or is the match chance?",
  "details": ["B follows every alignment of the search \"audio, both ladders\" in the pair report, strongest first, also those below the 60 hits of a possible play:", "alignment 1: A 1:52-2:38 ~ B 0:34-1:18, 62 hits in 5 windows, B played at -4.13% (key-locked: B's tempo differs, not its pitch)"],
  "files": ["Artist - Tune.mp3", "second-library/label/Other - Remix.opus"],
  "timeline": {"start": 0.0, "end": 425.4, "reference": 0},
  "lanes": [
    {"name": "A", "pieces": [{"file": "/Users/me/library/Artist - Tune.mp3", "start": 0.0, "end": 425.4, "offset": 0.0, "speed": 1.0}]},
    {"name": "B", "pieces": [{"file": "/Volumes/nas/music/label/Other - Remix.opus", "start": 76.5, "end": 425.4, "offset": -73.33, "speed": 0.9587, "label": "alignment 1"}]}
  ],
  "markers": [
    {"at": 112.4, "label": "alignment 1 starts: 62 hits", "kind": "listen"},
    {"at": 158.1, "label": "alignment 1 ends", "kind": "edge"}
  ],
  "spans": [{"start": 112.4, "end": 158.1, "lanes": [0, 1], "label": "alignment 1: A 1:52-2:38 ~ B 0:34-1:18, 62 hits in 5 windows, B played at -4.13% (key-locked: B's tempo differs, not its pitch)"}],
  "choices": [
    {"key": "s", "label": "shared material (a break, loop or sample)", "value": "shared"},
    {"key": "c", "label": "chance", "value": "chance"},
    {"key": "u", "label": "unsure", "value": "unsure"}
  ],
  "effect": {"type": "log"}
}
```

A file that may hold two recordings (`questions parts`; lane B's `main`
and `from_start` left out): another record lines up with its first 64 s,
from 2:40 into that record, and lane B plays that record at the part's
alignment until the record ends:

```json
{
  "id": "parts-0123456789abcdef",
  "kind": "parts",
  "title": "1. Artist - Tune [CUT]",
  "text": "Is A one recording throughout, or does it change record, so that it holds more than one recording (a cut from a mix, a mixed CD's track, an upload that opens with another record)?",
  "details": ["A is the file (5:00). Each other lane plays a recording at the alignment of its part of A, before and after it too; the shading shows where it lines up.", "B: Other - Record over A 0:01-1:05 (an edge part at A's start), from B 2:40-3:46, 149 hits, played at +3.00%"],
  "files": ["second-library/uploads/Artist - Tune [CUT].m4a", "second-library/label/Other - Record.mp3"],
  "timeline": {"start": 0.0, "end": 300.0, "reference": 0},
  "lanes": [
    {"name": "A", "pieces": [{"file": "/Volumes/nas/music/uploads/Artist - Tune [CUT].m4a", "start": 0.0, "end": 300.0, "offset": 0.0, "speed": 1.0}]},
    {"name": "B", "pieces": [{"file": "/Volumes/nas/music/label/Other - Record.mp3", "start": 0.0, "end": 253.43, "offset": 158.97, "speed": 1.03, "label": "B's part"}]}
  ],
  "markers": [
    {"at": 1.0, "label": "B starts lining up", "kind": "listen"},
    {"at": 65.0, "label": "B stops lining up", "kind": "edge"}
  ],
  "spans": [{"start": 1.0, "end": 65.0, "lanes": [0, 1], "label": "B: Other - Record over A 0:01-1:05 (an edge part at A's start), from B 2:40-3:46, 149 hits, played at +3.00%"}],
  "choices": [
    {"key": "w", "label": "one recording throughout", "value": "one"},
    {"key": "c", "label": "it changes record: more than one recording", "value": "several"},
    {"key": "u", "label": "unsure", "value": "unsure"}
  ],
  "effect": {"type": "log"}
}
```
