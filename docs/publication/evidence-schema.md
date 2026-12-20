# The evidence bundle: schema `gunfinger-evidence/1`

The bundle holds the evidence that published tables rest on, without the
audio, peaks or hashes of the private collection: for each query, what was
played, which candidate files each search found, with how many hits in how
many windows, and where a run saved them, the timed hits behind each
candidate. A reader can recompute the published tables from it, apply
another rule, and check the arithmetic. It is written by
`scripts/analysis/evidence_bundle.py export` and read by
`evidence_bundle.py check` and `rule`, which need only Python 3's standard
library and the bundle (session 143, experiments 0840-0843).

## Files

| File | Rows | Content |
|---|---|---|
| `manifest.json` | – | the schema version; each table's file, row count, bytes and SHA-256; each engine configuration's meaning; each run's configurations; each run's and configuration's floor (`floors[run][config]`, raw hits); the digests (first 8 hex digits) of the frozen snapshot the classes come from |
| `material.jsonl` | one per query (or per mix and per play) | what was played |
| `opportunity.jsonl.gz` | one per query and search | every saved candidate of one search at or above the floor |
| `evidence.jsonl.gz` | one per candidate with timed hits | the hits behind a candidate |

Every row carries `schema: "gunfinger-evidence/1"`. JSON Lines, UTF-8; the
`.gz` files are gzip (Python's `gzip` module). A reader refuses a table
whose SHA-256 or row count differs from the manifest's, a row of another
schema, two rows of one key (a query in `material`; a query, run and
configuration in `opportunity`; a candidate in `evidence`), an evidence row
whose candidate does not announce it, and a candidate that announces
evidence without a row.

## Opaque identifiers

`id:<k>` fields hold `<k>_` and 16 hexadecimal digits: the first 64 bits of
HMAC-SHA256(key, kind + NUL + value), where the kind is `file`, `cluster`,
`family`, `query` or `scenario` and the value is the private path or name.
The key is 32 random bytes kept in `work/s143/bundle-key.txt` (mode 0600,
untracked, never committed or released). The same key gives the same
identifiers in every export, so two releases can be joined; without it, a
reader who guesses a path cannot compute its identifier, so identifiers
cannot be tested against guesses. Kinds: `f` a file (recording), `c` a
duplicate cluster (the NAS clusters, or the 262-track library's), `m` a
family (risk curves: the connected set of clusters over same-title links,
verdicts and measured passages, 0801; shared panels: the scenario family
of 0740), `q` a query, `s` a shared-panel scenario.

## The privacy rule

No title, artist, path, file name, peak, hash, fingerprint, decoded sample
or other value from which a recording of the private collection could be
recognised goes into the bundle. Every string in a row is either an
identifier of its field's kind or a value of the field's fixed vocabulary
(below); `validate` refuses anything else, and also any string that looks
like a path, a file name or an "Artist - Title". The one exception is
`public_name`, allowed only in the public collections (`unmixdb-open`,
`public-mixes`), where it holds the public name of a public file; it is
null in private material. UnmixDB's public name is `<set>:<file name>`
(`set044:pntg001-02-charles_tone-she_had_an_idea.excerpt40.mp3`): the
colon stands for the directory separator, which a public name may not
hold, and keeps the order of the dataset's paths (session 152). `test_evidence_bundle.py` checks that a path or
a title in any field fails the export.

## `material.jsonl`

| Field | Type | Meaning |
|---|---|---|
| `query` | id:q | the query (an excerpt, a generated play, a mix, or a play within a mix) |
| `kind` | `excerpt`, `mix`, `play` | `excerpt`: one recording per query (every row of version 1's first export). `mix`: a query holding several plays, named by the `play` rows that point to it; it names no recording. `play`: one play of a mix, with `mix` and `play_onset_seconds` |
| `mix` | id:q or null | for a `play`, the mix's query |
| `collection` | `nas`, `shared-262`, `unmixdb-open`, `public-mixes` | the indexed collection: the private NAS collection (about 40,600 files), the private 262-track library, or public data |
| `panel`, `seed` | vocabulary, integer | the panel file the query was drawn from and its seed |
| `arm` | `present`, `absent`, `relatives`, `left-out` | present: the played recording indexed; absent: its whole cluster left out of the index; relatives: the played recording left out, a documented or measured relative indexed; left-out: a shared-panel query with the played file left out (0740) |
| `recording`, `cluster`, `family` | id:f, id:c, id:m | the played file, its duplicate cluster, its family |
| `play_onset_seconds` | seconds or null | where the play starts in the query; null when the saved report does not hold it (every NAS panel so far; a request to the harness) |
| `side` | `development`, `test`, `excluded` or null | the risk curves' split (0801): a hash of the family's private key with a fixed salt, so readers cannot recompute it; `excluded` when an audible partner falls on the other side |
| `scenario` | id:s or null | the shared-panel scenario |
| `partner_recording`, `partner_cluster` | id:f, id:c or null | the second recording audibly in the query: a blend's partner, or the recording around a brief play (`amid` conditions) |
| `condition` | vocabulary | the damage or construction recipe (`control`, `amid15s-cut`, `pitch-ride-2pct`, ...; `shared` for the shared panels) |
| `play_seconds` | seconds or null | the length of the played excerpt or play (30, 60, 90; 15, 20, 25 for brief plays) |
| `join` | `intact`, `cut`, `fade` or null | how a brief play meets its surroundings (3 s crossfades for `fade`) |
| `speed_percent` | percent or null | the rendered speed change (-3 for 0712's plays) |
| `audio_seconds` | seconds or null | the query audio counted in risks per hour (0801: a brief play counts its play plus 15 s) |
| `length_class` | `30`, `60`, `90`, `brief` or null | the risk curves' length slices |
| `eligible_related` | boolean or null | an opportunity for a related-version substitution (0801): a relative of the played recording or partner has an indexed file |
| `public_name` | text or null | public material only |

## `opportunity.jsonl.gz`

| Field | Type | Meaning |
|---|---|---|
| `query` | id:q | the query |
| `run` | vocabulary | the saved search: a session's panel run (`s109` ... `s135-c6-blend`), `s91` and `s105` (the shared panels at 262 tracks), `s134` (their second grids), `s137-seen` (session 137's search of 0712's panel with timed hits), `s137-shared` (its search of the 419 shared queries with timed hits), `s137-fresh` (its registered fresh panel, 0794), `s137-s135` (its search of session 135's 3,000 absent controls, 0793), `s141-present` and `s141-held-out` (session 141's UnmixDB plays with the targets indexed and with the play's fold left out, 0851) |
| `config` | vocabulary | `ladder/g0` (the default matcher, 10 s windows from the query's start); `ladder/lead5` (session 129's second grid: the same search after 5 s of silence put in front); `ladder/shift5` (the product's shifted windows, `Grid::Second`, windows 5 s earlier); `invariant/g0` (quota 40, dense query); `invariant/shift5` (its second grid, `--second-grid`) |
| `engine`, `grid_offset_seconds` | vocabulary, seconds | from the configuration |
| `floor_hits` | integer | candidates with fewer raw hits are not in the row: the run's saved floor or the export's (`manifest.floors`). The ladder's NAS runs are exported from 20 hits (the lowest rule any published table reads). `check` refuses a rule below the floor of any configuration it reads: the ladder's H, or R's level t (a candidate at level t holds t counted hits or t + 8 raw hits) |
| `search_seconds` | seconds or null | the run's search time for the query, where saved (shared machine; indicative) |
| `candidates` | list | every saved candidate (below) |
| `strongest` | {class or role: index} | per class (or role), the candidate of greatest strength (the engine's level below, then hits) |

A candidate:

| Field | Type | Meaning |
|---|---|---|
| `file`, `cluster` | id:f, id:c | the candidate file and its cluster |
| `class` | `a`, `b`, `partner`, `c`, `f`, `d1`, `d2` or null | its class against the played recording (NAS material; below) |
| `role` | `played`, `related`, `partner`, `other` or null | its role in a shared-panel scenario (0740) |
| `hits`, `windows` | integers | the search's counted hits and windows (the ladder: hits in the windows that count; R: raw hits and windows of its chain) |
| `counted_windows`, `counted_hits` | integers or null | R only: windows of 10 hits or more and their sum (the T3 clause) |
| `window_hits` | list of integers or null | R only, where saved: hits per window |
| `start_seconds`, `end_seconds` | seconds or null | query time of the first and last counted hit, where saved (the ladder's grid lines and session 137's evidence) |
| `speed_percent` | percent or null | the fitted speed |
| `confident` | boolean or null | the run's own decision at its own rule, as saved |
| `evidence` | boolean | timed hits for this candidate are in `evidence.jsonl.gz` |
| `untimed` | `under-floor`, `clamped`, `not-saved` or null | why a candidate has no timed hits: fewer than 40 hits collected within the reach; a clamped alignment (a chain starting before the file); or a run that saves no timed hits |
| `play_classes` | {id:q: class} or null | for a candidate of a `mix` query, its class against each play it overlaps (a detection can be (a) for one play and (c) for another); null for excerpts |
| `reference_seconds` | seconds or null | the candidate's alignment in the reference file; public collections only (the reader refuses it for private material, where it would place the query inside a private recording) |

**Levels.** The ladder's rule family is H hits in at least 3 windows; a
candidate's level is its `hits` when `windows >= 3`, else none. R's family
is A80+k hits in 3 windows or 3 counted windows of 10 hits or more summing
to 72+k; its level is 72 + the largest such k (none when neither clause has
3 windows). A system with two grids passes a query when a candidate of
either grid passes; the grids' hits are never added.

## `evidence.jsonl.gz`

| Field | Type | Meaning |
|---|---|---|
| `query`, `run`, `config`, `candidate` | | the candidate (its index in the opportunity row) |
| `frames_per_second`, `window_frames`, `reach_frames` | numbers | 62.5 frames per second; a window of 625 frames (10 s); hits within 24 frames of the alignment count |
| `hit_frames`, `hit_deviations` | lists of numbers | each hit's query frame and its deviation from the fitted alignment in reference frames, unrounded, as the harness wrote them (`ladder_evidence.rs`) |

The harness also saves each candidate's fitted alignment (a query and a
reference frame); the bundle does not carry it, since the reference frame
places the query inside the recording.

**Replay** (`evidence_bundle.replay`, as session 137's `window_rules.py`):
for windows that start at g s, each hit within the reach goes to window
floor((frame + shift) / 625), shift = (10 - g) mod 10 s of frames; a window
counts its densest run of deviations within 2 frames when the run holds 3
hits or more; the candidate's hits are the counted runs' sum, its windows
their number, its span the first to the last counted hit. Replayed at its
own grid (0 for `g0`, 5 for `shift5`), every timed candidate gives its
search's hits, windows and span; `check` verifies this for every row. Only
candidates with 40 hits or more collected are timed; a clamped alignment
(a chain starting before the file) has none.

## Error groups

The classes come from the frozen snapshot at export (`pair-verdicts.txt`
`100bc83d...`, `same-titles.txt` `b5e49fe1...`, NAS clusters
`4c2c8d4f...`) and cannot be re-derived from the bundle, since that needs
names. They are, against the played recording (or, on a query with an
audible partner, that partner):

- (a) `a`: the played recording's cluster;
- (b) `b`: a same-title credit (ADR 0022);
- `partner`: the audible partner or its same-title files, neither right nor wrong;
- (c) `c`: a verified relation (a `different` verdict by ear);
- (f) `f`: unresolved, related by session 86's measured shared passage;
- (d1) `d1`: unresolved, sharing an artist or title key (session 135's name rule; a heuristic);
- (d2) `d2`: unresolved, none of these.

One historical difference: 0742 took clusters from the panel files, the
bundle from the frozen cluster map by file (0800). One s109 absent
recording keeps a file the map puts in its own cluster, so its detection is
class (a) in the bundle and was group (d) in 0742. To regenerate 0742,
`check` counts an (a) detection on an absent arm as (d), and requires that
exactly that one recording-file pair is affected.

The groups of the experiments: right = (a) or (b); group (d) of 0712 and
0762 (unresolved) = `f`, `d1` and `d2`; 0801's related-version
substitution = `c`, `f` or `d1`, its other false name = `d2`, and its bound
with the unresolved counted the other way = `c` alone against `f`, `d1`
and `d2`. The shared panels carry `role` instead: a related-version
named at a rule is a candidate of role `related` passing it (0740).

**Published zeros** are compared exactly: a recomputed rate passes a
published 0 only when it is 0, not when it rounds to 0.

## Versions

Within version 1, vocabularies may gain values (a new condition, panel,
run or configuration) and readers treat unknown values as opaque; fields
keep their meaning and no field is added or removed. A change of a field's
meaning or a new field makes version 2. The fields `kind`, `mix` and
`play_onset_seconds` exist for material not yet exported: UnmixDB's open
half and the public mixes (one `mix` row per mix, one `play` row per play
with its onset, the candidate spans matched to plays by overlap) and
session 137's fresh panel (plays at a drawn onset). Session 152 exported the fresh panel
(`play_onset_seconds` set for its plays) and UnmixDB's 702 plays as
`excerpt` rows, each play twice (present and held out, so that one query
is one arm), and added only vocabulary values (runs, a panel, conditions
of 11.0, 22.1, 30 and 44.1 s).
