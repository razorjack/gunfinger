# Figure data for the website (sessions 147 and 158)

Data behind the website's interactive figures, exported once from real
runs so that a page can draw what the code computes without running an
engine. The data are JSON except for the plain-text tracklist. Sizes, commands and
builds are listed at the end. What each figure shows and must not be read
as is in experiments 0880-0883 (figures 1 to 3), 0980 (figure 1's renders
exported again, limited) and 0981 (figure 4). The website that draws them
is `website/` (`docs/website.md`); it reads these files where they are.

## Material and licences

Figures 1 and 2 use public recordings. The licences below describe the
source music. The Figure 2 downloads contain measurements and credits,
without the test audio. Keep `credits.json` with the examples. It expands
the abbreviated sample names in the exports and distinguishes the two
Redmann files. We checked the source pages on 24 December 2026.

- **Figures 1 and 2.** Psychadelik Pedestrian, “World of Fantasy (Beat
  Doctor remix)”, from [2010 Remixes : Part 3](https://www.toucanmusic.com/releases/tou272),
  track 1 (5:16), [Toucan Music](https://www.toucanmusic.com/).
  The release credits Psychadelik Pedestrian under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Figure 1 uses 140–160 s of this remix. See `made.credit` in
  `fig1-speed/reference.json` for the file digest. Figure 2 uses
  another passage in `true-play.json`.
- **Figure 2, shared passage.** We played Redmann’s “You Make Me (Beat
  Doctor remix)” from [2010 Remixes : Part 1](https://www.toucanmusic.com/releases/tou268),
  track 1 (7:02), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
  The file credits composer Andrew Amery and names Toucan Music as
  publisher and copyright holder. We also indexed the 6:05 version
  on [Best Bytes Volume 2](https://www.toucanmusic.com/albums/toulp6),
  track 17. Both that album and [Toucan Music presents 2010](https://www.toucanmusic.com/mixes/tou2010)
  link to the shorter file under [CC BY-NC 3.0 Unported](https://creativecommons.org/licenses/by-nc/3.0/).
  In `shared-passage.json` its `page_licence` records this notice.
  The original `table_licence` and its URL refer to the EP.
- **Before each play.** [Day & Night](https://ccmixter.org/files/qpec/16673)
  by Olenergy (file credit © 2008 Charlie Bit Me, qpec). The upload credits
  [Transgenic (Acappella)](https://ccmixter.org/files/trifonic/14569) by
  Trifonic and [Anji Bee – Crossing The Pond – vocals](https://ccmixter.org/files/CC_Asia_Band/15953)
  by CC_Asia_Band featuring Anji Bee.
- **After each play.** [Water is Bad (bill berry mix)](https://ccmixter.org/files/williamberry/11743)
  by William Berry (© 2007 William Berry). The upload credits
  [Water Is Bad (A Capella)](https://ccmixter.org/files/clayne/11685)
  by c.layne. All five ccMixter music pages state
  [CC BY-NC 3.0 Unported](https://creativecommons.org/licenses/by-nc/3.0/).
  These are sample credits for the recordings. We did not check which
  samples occur in the passages.
- **Figure 2 method.** We placed each 20 s play at 0.97 speed between
  passages from the two unindexed tracks on *Break the Mixter* volume 1,
  with hard cuts. We searched 18 Toucan 2010 tracks plus second files
  for positions 2, 13 and 15.
- **Figure 3.** We calculated rates and counts from saved searches
  of the private collection in session 138. The file contains no names.
- **Figure 4.** We searched Stakka & Skynet’s *Knowledge Magazine*
  mix (April 2001) against 265 files. The permission of 20 December 2026
  covers this mix’s title, tracklist and search output on the site.
  We use tags for files that matched and numbers for the rest. We
  supply no audio from the set or the records in it.

## The audio excerpt

`audio/fig1-excerpt.opus`: 140.0-160.0 s of the file above, decoded from
the file's start (as the index decodes it), both channels, Opus at 64
kbit/s, 50 ms fades at both ends against clicks (the analysed renders have
none), 180 KB. Credit as above; `audio/ATTRIBUTION.txt` holds it beside the
file. The Opus file carries artist, title with cut times and CC BY 4.0 tags.
The following command describes the audio processing only. It omits those tags.

    ffmpeg -i "World_Of_Fantasy_(Beat_Doctor_remix).mp3" \
      -af "atrim=start=140:end=160,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=19.95:d=0.05" \
      -c:a libopus -b:a 64k -map_metadata -1 fig1-excerpt.opus

Session 158 added two files for playback and analysis:

- `audio/fig1-excerpt.m4a`: the same cut and fades as AAC at 96 kbit/s,
  for browsers that do not play Opus (247 KB):

      ffmpeg -i "World_Of_Fantasy_(Beat_Doctor_remix).mp3" \
        -af "atrim=start=140:end=160,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=19.95:d=0.05" \
        -c:a aac -b:a 96k -map_metadata -1 -movflags +faststart fig1-excerpt.m4a

- `audio/fig1-excerpt-8k.s16le`: the samples that the pages analyse, so
  that a browser computes the spectrogram, the peaks and the pairs from
  what the engine decoded and not from a lossy copy. Mono, 8 kHz, signed
  16-bit little-endian, no header, no fades: samples 1,116,928 to
  1,283,967 of the file's 8 kHz decode (167,040 samples, 334 KB). That is
  the STFT frames 8,750 to 9,999 (140.0-160.0 s) with 24 frames before
  and after, so that a peak near either end has the neighbours it has in
  the whole file. The samples start 0.384 s before the excerpt and end
  0.496 s after it. The final window extends seven hops beyond its
  first hop. The values are at half scale (sample / 16384): the
  decode peaks at 1.498 and full scale would clip it. Recipe:

      ffmpeg -nostdin -v error -threads 1 -i "World_Of_Fantasy_(Beat_Doctor_remix).mp3" \
        -map 0:a:0 -vn -sn -dn -ac 1 -ar 8000 -f f32le decoded.f32
      python3 -I scripts/analysis/figure_excerpt_pcm.py decoded.f32 fig1-excerpt-8k.s16le

  The website's unit test (`website/tests/unit/engine.test.ts`) runs its
  own TypeScript copy of the STFT, the peak picker and the pair hashes on
  these samples and compares the result with `reference.json`: all 775
  peaks found, 767 equal in every digit and the rest within 1/64 of a
  frame or bin and 0.5 dB (the 16-bit rounding), and all 1,534 pairs with
  the same hash.

## Figure 1: how each engine survives a speed change

`data/fig1-speed/`: `reference.json`, `conditions.json` (the list of
renders) and one file per render under `conditions/`.

Written by `gunfinger-eval figure-data speed` (`crates/gunfinger-eval/src/figure_data.rs`).
The file alone is the library: the ladder indexes its peaks (default
profile `Profile::CURRENT`, default matcher `Matcher::Fitted`, which sets
aside the fullest 1% of posting lists) and the invariant engine its event
points under the research base R (`query-dense+quota-40`). The excerpt is
rendered by the harness's renderer (`render_samples_as_indexed`, FFmpeg's
`asetrate` for a turntable, `atempo` for key lock), always the same 20 s of
the source (a render at speed `s` lasts `20 / s` s), written as 16-bit WAV
and decoded at 8 kHz, then analysed and searched by the engines' own
functions. What is computed only for display is marked *display* below.

Exported again on 2026-12-20 (session 158, experiment 0980): every
render is now limited before it is written. Until then the 46 speed-only
renders were written unlimited and clipped, because this excerpt passes
full scale; the six damaged renders were limited from the start and are
unchanged byte for byte.

### Units

- Ladder: frames of the STFT, 128 samples at 8 kHz (16 ms); bins of a
  1024-point FFT, 7.8125 Hz (bin `b` is `b x 7.8125` Hz). Peak positions are
  refined to 1/64.
- Invariant engine: steps of 64 samples (8 ms); bins of the constant-Q
  transform, 72 per octave from 110 Hz (bin `k` is `110 x 2^(k/72)` Hz),
  360 bins.
- Levels in dB as the engines store them: the ladder's against its own
  power scale, the invariant engine's against a full-scale sinusoid.

### `reference.json`

- `made`: `command` (the command line), `source_file`, `ladder_profile`,
  `ladder_hash_design`, `ladder_search_design`, `invariant_variant`,
  `invariant_profile`, `invariant_design` (the identifiers reports carry),
  `credit` (licence and attribution).
- `reference.span`: `start_seconds`, `seconds`, `first_frame`, `frames`,
  `first_step`, `steps`: the excerpt in file coordinates. All excerpt
  coordinates below are counted from `first_frame` or `first_step`.
- `reference.stft`: a picture of the STFT the peak picker reads
  (`for_each_power_frame`, the profile's Hann window and hop), as a
  `Picture` (below), pooled over 2 frames and 4 bins, bins 0-511 (0-4 kHz),
  levels -30 to 50 dB. *Display* (the pooling).
- `reference.peaks`: `[frame, bin, dB]` of every peak of the file in the
  excerpt (`extract_peaks`).
- `reference.pairs`: `[anchor, target, hash]`: positions in `peaks` and the
  packed 21-bit pair hash (`hash::pair_hash`; anchor level 8 bits, bin
  difference 7, frame difference 6) of every pair the index holds whose
  anchor and target both lie in the excerpt (`hash::targets`, fan-out 2).
- `reference.cqt`: a `Picture` of the constant-Q energies
  (`Transform::for_each_step`), pooled over 4 steps and 3 bins, -90 to -10
  dB. The event-point picker reads these energies after its own 3 x 3
  smoothing, which is not shown. *Display* (the pooling).
- `reference.events`: `[step, bin, dB]` of every event point of the file
  in the excerpt (`FrontEnd::events`).
- `reference.triplets`: `[anchor, partner, partner, hash]`: positions in
  `events` and the packed triplet hash (`Triplet::hash`), for every triplet
  the index holds (`reference_triplets`, quota 40 a second) whose three
  points lie in the excerpt.
- `file_peaks`, `file_events`, `file_triplets`: counts over the whole file.

A `Picture` is `columns` x `rows` bytes, row-major from the lowest bin,
base64 (standard alphabet, padded): byte `v` stands for the level
`db_low + v / 255 x (db_high - db_low)`, clipped at both ends; 0 for
silence. `pool_times` and `pool_bins` say how many frames (steps) and bins
each value is the largest of.

### `conditions.json` and `conditions/<name>.json`

`conditions.json` lists `{name, playback, speed, damage, file}` in render
order: turntable at 23 speeds (0.85, 0.88, 0.90, 0.92-1.08 in steps of
0.01, 1.10, 1.12, 1.15), key lock at the same 23 tempos, and six damages
at turntable 1.03: pink noise at 6, 0 and -6 dB signal to noise (seed 147,
`robust`'s generator), low-pass at 2 kHz, high-pass at 1 kHz and a bass
cut of 26 dB (`robust`'s filters). Each condition file holds:

- `name`, `playback` (`turntable` or `key-locked`), `speed` (speed or
  tempo), `damage` (`none` or the damage's name).
- `ladder.query_peaks`: the number of the render's peaks at the best rung.
- `ladder.rungs`: one entry for each of the 82 rungs in the ladder's order
  (41 turntable speeds 0.92-1.08 a step of 0.004 apart, then 41 key-locked
  tempos): `playback`, `speed`; `pairs` (query pairs at the rung,
  `Rung::points` and `for_each_pair`); `hash_hits` (of those, pairs whose
  hash the file's index holds anywhere, `Index::postings`, including the
  fullest 1% of lists that the default matcher sets aside when it looks
  for candidates); `aligned`
  (*display*: of those, pairs whose reference anchor lies within 2 frames
  of the render's alignment); `line_hits_by_window` and `line_hits` (the
  hits of the strongest line in each 10 s window when
  `search::trace_with` searches this rung alone, and their sum).
- `ladder.best_rung`: the position of the rung with the most `line_hits`.
- `ladder.offset_frames`, `ladder.offset_measured`: *display*: the render's
  timeline against the file's, the mode of the hashes' anchor differences
  at the best rung, measured only when the full search finds a detection
  (0 otherwise).
- `ladder.pairs_kept_best_rung`, `ladder.pairs_kept_native_rung`:
  *display*: one character per entry of `reference.pairs`, `1` when a
  query pair of that hash lies at the alignment (within 2 frames) on the
  best rung or on the turntable rung at 1.000.
- `ladder.peaks_kept`: *display*: one character per reference peak, `1`
  when a query peak of the best rung lands within 1 frame and 1 bin of it.
- `ladder.detection`: the full ladder (82 rungs, default matcher, second
  pass on) searched by `search::trace_with`: `playback`, `speed`, `hits`,
  `windows`, query and file times in seconds, `chain` (`[window, hits]` of
  each first-pass line of the detection's chain). `null` when nothing is
  found. The excerpt is 20 s of source, so a render at speed `s` lasts
  `20 / s` s: most fill two windows, slowed ones reach a third, and some
  of those meet the confident rule of 3 windows (0881).
- `invariant.query_events`, `invariant.fingerprints` (`fingerprints`, all
  triplets of the query under `query-dense`), `fingerprints_with_hits`.
- `invariant.hits`: every hit of a fingerprint on a posting of the file
  (`Index::near`): `[query step, reference step, query span, reference
  span, shift in bins, mark]`; query steps from the render's start,
  reference steps from the excerpt's first step (negative before it). The
  hit's own time factor is `reference span / query span` and its pitch
  shift `shift / 72` octaves: no rung is needed to read either. `mark` is
  an approximation of which hits the lines hold, because the engine does
  not report membership: 0 when the fingerprint is on none of the
  search's lines (removing it leaves the window's line hits unchanged);
  when removing it lowers them by `d`, it holds `n = min(d, its hits)`,
  and its `n` hits nearest a line of its window in reference time are
  marked 1 and its other hits 2. The choice of posting ignores the span
  and pitch tests the engine applies, so a mark 1 can fall on a posting
  the engine did not count. The per-render counts of the lines are exact;
  the marks are *display*.
- `invariant.lines`: the search's lines (`search_traced_on_grid`, first
  grid, the default slopes 0.92-1.08): `window`, `speed` (slope), and the
  line reference seconds = `speed x query seconds + offset_seconds`,
  `hits`, `first_seconds`, `last_seconds` (query time). A window can hold up
  to three lines (repeated sections); the detection's chain takes one
  line per window, not always the strongest.
- `invariant.line_hits`, `invariant.attributed_hits`: the lines' hits, and
  the sum over fingerprints with hits of the fall in their window's line
  hits when the window is searched again without them, each capped at the
  fingerprint's own hits. The two differ, in either direction, when taking
  one fingerprint out moves or removes a line (1.04: 345 and 347).
- `credit`: the licence and attribution of the source, as in
  `reference.json`.
- `invariant.events_kept`: *display*: one character per reference event
  point, `1` when a query event point lands within 2 steps and 1 bin of it
  under `invariant.mapping`.
- `invariant.triplets_on_line`: *display*, as approximate as the marks:
  one character per reference triplet, `1` when a hit marked 1 met that
  triplet's posting (its anchor step, anchor bin and span).
- `invariant.mapping`: `first_step`, `speed`, `shift_bins`: the playback's
  own mapping (reference step = `first_step + speed x query step`,
  reference bin = query bin - `shift_bins`). The renders are decoded on
  the file's own timeline, so no offset is added (the ladder's measured
  offset is 0 at turntable 1.00).
- `invariant.detection`: the search's strongest detection (`hits`,
  `windows`, `chain` of `[window, hits]`), `null` when none.
- `invariant.wide_lines`, `invariant.wide_detection`: the same
  fingerprints searched with the opt-in wider range of slopes 0.80-1.25
  (brief 100, `--invariant-speeds`), which R's default does not use.

## Figure 2: the window grid over a short play

`data/fig2-grid/`, written by `scripts/analysis/figure_grid.py` from
the evidence of `gunfinger-eval figure-data grid`. Each of two plays of 20
s at turntable 0.97 starts `5 + phase` s into a 40 s query (phases 0-9.5 s,
0.5 s apart), hard cuts at both ends; the query is searched by the ladder
(82 rungs, default matcher) on the first grid of 10 s windows and on the
second (`Grid::Second`, 5 s earlier), and session 137's
`ladder_evidence::write` records every detection of both searches with
the timed hits of each candidate of 40 hits or more. The rules are
replayed by `scripts/analysis/window_rules.py` (session 137; its header
defines them). Every saved candidate is first replayed on its own grid and
must give its search's hits, windows and span (`replay_check`).

`index.json` holds the settings, the rules, the population and the list of
play files; each play is in its own file (`true-play.json`,
`shared-passage.json`).

- `index.json`: `frames_per_second` (62.5), `window_seconds` (10), `reach_frames` (24),
  `query_seconds` (40), `replay_check` `{candidates, differing}`,
  `plays` (`{name, file}`), `rules`, `rules_shown`, `population`.
- `rules`: `{name, rule, threshold}`: `L@240` (today's rule: 240 counted
  hits in 3 windows), `L+S@240` (either grid's search names it at 240 in 3
  windows: the former two-search option), `W2@240` and `W2@187` (2 windows, at
  today's threshold and at the threshold 0790 matched it at), `V3@200`
  (windows every 5 s on the first search's evidence: at least 3 counted
  windows of both grids and 200 distinct hits in them; 0790's choice).
- each play file: `name` (`true-play`, `shared-passage`), `true_asset`,
  `related_asset` (the shared passage's second file), `play_start_seconds`
  (in the file), `play_seconds`, `speed`, `before`, `after`, `credits`
  (for each of those files: `page_licence`, `table_licence`,
  `table_licence_url`, `attribution`, `page_url`, from the manifest), and `phases[]`:
  - `phase`, `play_from_seconds`, `play_to_seconds` (query time).
  - `true_file`, `related_file`: `first` and `second` (the strongest
    detection of that file on each grid's search: `hits`, `windows`,
    `confident` at 240 in 3 windows, `speed`; `null` when none);
    `first_evidence` (the first grid's strongest candidate with saved hits,
    `null` when none): `hit_seconds` (0.01 s) and `hit_deviations` (0.1
    frame; every saved hit: query seconds and deviation from the search's
    fitted alignment in reference frames, rounded for display after the
    replay) and `counted` (`{window, hits, hits_index}`: each counted
    window's densest run, positions in the hit lists); `second_evidence`
    (the same for the second grid's own search, counts only: `counted` as
    `{window, hits}`); `first_evidence` also has `counted_replayed_at_5`, the first search's hits replayed with windows
    5 s earlier (the rule `L2r`, evidence held fixed). The second grid's
    own search fits its own alignment, so its counts can differ from the
    replay; `L+S@240` reads the searches, not the replay.
  - `onset_in_first_window`: the play's onset within its first-grid window
    in seconds (`(5 + phase) mod 10`), the origin of the population's
    `onset_second`.
  - `named`: for each rule, the files it names at its threshold.
  - `strengths`: for each file with any, its value under each rule (it
    passes when the value reaches the threshold).
- `population`: session 137's seen panel (0791: 0712's 900 plays of 15, 20
  and 25 s on 150 recordings, rendered again; seen): `series[]` of `{rule,
  label, seconds, edge, points[]}`, each point `{onset_second, plays, found,
  share}` for the play's onset in whole seconds within the 10 s window.
  `L@240` pools today's rule replayed at all ten integer grid starts (about
  150 plays a point); the other rules are read at each play's own onset
  (about 15 a point). Points with fewer than 10 plays are left out.

## Figure 3: thresholds and risk

`data/fig3-risk.json`, written by `scripts/analysis/figure_risk.py` from
session 138's material and classes (`risk_curves.py`'s `load_all`,
`assign`, `Side`, `Recall`; 0801-0803), test side only (9,777 queries,
2,379 families, 97.9 hours).

- `units`, `rules` (0803's), `classes` (`related`: c, f, d1; `other`: d2;
  `verified`: c; `unresolved`: f, d1, d2), `test_side`, `min_families`
  (20), `budgets` (0801's registered budgets with the rules calibrated on
  the development side).
- `engines.L`, `engines.R`: `thresholds` (the ladder's hits in 3 windows;
  R's level 72 + k), `own_rule` (240 and 72, the defaults), `risk.<kind>`
  with `per_hour`, `events` (queries with a detection of that class at or
  above the threshold, at most one per query and kind) and `interval` at
  each threshold, always pooled over the whole test side (every arm,
  length and condition: the operating point a threshold sets), and `recall.<slice>` for
  `present 30`, `present 60` and each condition within them: `queries`,
  `families`, `share` (percent found, the played recording's cluster or a
  same-title credit) and `interval` at each threshold, or `points: null`
  with `left_out` when the slice holds fewer than 20 families.
- Intervals: 2.5th-97.5th percentiles over 500 draws resampling the test
  side's families (seed 1470), every threshold read on the same draws.
  Values are read at each listed threshold; nothing is interpolated.

## Figure 4: one mix searched in full

`data/fig4-mix/`, written by `gunfinger-eval figure-data mix` (session
158; `figure_data.rs`). The mix is decoded and searched by
`search::trace_with` on the whole ladder (82 rungs) with the default
matcher, against an index of the library's peak store. For each window
named with `--windows`, the query pairs of every turntable rung are
looked up as the first pass looks them up: the rung's analysis of the
whole mix (`Rung::points_in`, so the STFT frames are the search's),
every posting list but the fullest 1%, and hits of one file whose
offsets lie within 2 frames of each other counted as `lines.rs` counts
them. The second pass's count of each detection is made again window by
window from the trace (the chain's span with 10 s either side analysed
at the detection's speed, hits within 24 frames of the alignment through
the chain's strongest line, the densest run of each window from 3 hits).
The export fails unless every detection's windows and hits come out as
the search's own, and unless the hits counted in a window agree with the
search's lines of that window. Times are seconds, speeds are ratios, a
window is 10 s and window `w` starts at `10 w` s.

Session 163 refreshed the artist and title fields for the 18 files
behind the eleven entries. We tagged separate copies, checked their
audio against the originals and used the same credits in the saved
report and the `tracks` array. The detections, times, counts and
unplayed remix are unchanged. The original command records a filename
with the wrong year. [Knowledge dates the cover CD to April 2001](https://kmag.co.uk/kmag-issue-37-stakka-skynet-cover-cd/).

- `tracklist.txt`: `gunfinger show` on the saved report with those tags.
  It uses the same tracklist renderer as `identify`.
- `mix.json`:
  - `made`: `command`, the ladder's `ladder_profile`,
    `ladder_hash_design` and `ladder_search_design`, `library_files`
    (265), `library_postings` (7,927,686).
  - `seconds` (3,369.68), `window_seconds` (10), `line_span_frames` (2).
  - `tracks`: `{artist, title}` from the tags of each library file with a
    detection that is at least possible: 19 files. Two files of the
    library hold the same track for seven of the eleven tracks.
  - `detections`: `track` (a position in `tracks`), `level` (`confident`
    or `possible`), `start_seconds`, `end_seconds`, `track_start_seconds`,
    `track_end_seconds`, `speed`, `playback`, `hits`, `windows`,
    `chain` (`[window, hits]` of each first-pass line of its chain) and
    `second_pass` (`[window, hits]` of each window the second pass
    counted; their sum is `hits`).
  - `weaker`: the search's detections below possible: `detections` (72),
    `files` (45), and the `strongest_hits` and `strongest_windows` of the
    one with the most hits (35 in 3).
  - `lines`: `[track, window, hits, speed, key lock]`: the strongest
    first-pass line of each file of `tracks` in each window that has one,
    with its rung.
  - `other_lines`: for each window, the strongest first-pass line of any
    file that is not in `tracks` (0 when none has one). A file whose
    detection is only possible is in `tracks`, so it is not among them:
    the remix of this mix has a line of 44 hits in window 123.
  - `windows`: for each window asked for (200 and 189):
    - `rungs`: the 41 turntable rungs: `speed`, `pairs` (query pairs whose
      anchor lies in the window), `hits` (their hits on the scanned
      lists), `named` (`[track, line hits]` for each file of `tracks`
      with a line, 3 hits or more) and `strongest_other` (the strongest
      line of any other file, 0 when none has one).
    - `shown`: the rung with the strongest line of a file of `tracks`,
      and the rung at 1.000: `speed`; `hits` as `[mix seconds, file, file
      seconds, agrees]`, where `file` is a position in `tracks` or, from
      `tracks.length` up, another file numbered by its first appearance,
      and `agrees` is 1 for the hits of the file's largest group of
      agreeing hits; `files` as `[file, hits, agreeing hits, offset
      seconds]` for each file with a hit (the most hits whose offsets lie
      within 2 frames of each other, a line of the search from 3, and
      their mean offset: file seconds minus speed times mix seconds).

The first export of this file (commit `207d518d`) analysed each window
from a piece of the mix starting 3 s before it, whose STFT frames do not
fall where the search's do, and counted the second pass's hits anywhere
in the file. Session 158's review found both; the counts differed by one
or two hits and by one rung (0981).

The numbers of other files carry no meaning beyond this file and name
nothing. The recorded command uses the name of the link we used for
the export. The README calls the same recording `mix.m4a`.

## Sizes, commands, builds

For the selection criteria see `docs/brief-147.md`, D1. The source list
for figures 1 and 2 is the manifest from experiment 0820.

| Path | Files | Bytes |
|---|--:|--:|
| `data/fig1-speed/reference.json` | 1 | 293,605 |
| `data/fig1-speed/conditions.json` and `conditions/` | 53 | 1,880,228 (renders 18-49 KB each, the list 6 KB) |
| `data/fig2-grid/` (`index.json`, `true-play.json`, `shared-passage.json`) | 3 | 791,738 (17, 269 and 506 KB) |
| `data/fig2-grid/credits.json` (maintained separately from the exports) | 1 | 2,776 |
| `data/fig3-risk.json` | 1 | 80,947 |
| `audio/fig1-excerpt.opus` | 1 | 180,180 |
| `audio/fig1-excerpt.m4a` | 1 | 247,458 |
| `audio/fig1-excerpt-8k.s16le` | 1 | 334,080 |
| `data/fig4-mix/` (`mix.json`, `tracklist.txt`) | 2 | 1,898,299 |

A page loads one render or one play at a time. Build: `gunfinger-eval` of
commit `df594fca` (`work/bin/s147-final/`, SHA-256 `9540bab6...`), run by
`work/s147/run-final.sh` (main checkout, not tracked), 4 jobs:

    gunfinger-eval --jobs 4 figure-data speed --source <T10/tracks/4/...mp3> \
      --start 140 --seconds 20 --credit credit-fig1.json --output data/fig1-speed
    gunfinger-eval --jobs 4 figure-data grid --root <public-mixes> \
      --library grid/library.txt --plays grid/plays.json --phase-step 0.5 \
      --evidence final-grid.jsonl
    python3 -I scripts/analysis/figure_grid.py final-grid.jsonl grid/plays.json \
      work/s137/seen-score.json data/fig2-grid
    python3 -I scripts/analysis/figure_risk.py data/fig3-risk.json
    python3 -I scripts/analysis/figure_preview.py data work/s147/preview

`grid/library.txt` lists the 21 T10 files of the manifest (tracks 1-18,
the second files of 2, 13 and 15); `grid/plays.json` is:

    [{"name": "true-play", "play": "T10/tracks/4/World_Of_Fantasy_(Beat_Doctor_remix).mp3",
      "starts": [60], "seconds": 20, "speed": 0.97,
      "before": "B1/tracks/5/qpec_-_Day_Night.mp3", "before_start": 60,
      "after": "B1/tracks/9/williamberry_-_Water_is_Bad_(bill_berry_mix).mp3", "after_start": 60},
     {"name": "shared-passage", "play": "T10/tracks/2/You_Make_Me_(Beat_Doctor_remix).mp3",
      "related": "T10/tracks/2-mixpage/You_Make_Me_(BD_remix_-_BB2).mp3", ... the same otherwise}]

Session 158's exports (figure 1 again, figure 4): `gunfinger-eval` of
commit `9f507e1d` for figure 1 and of `fc38bb18` for figure 4, 8 jobs,
from `work/s158/` in the main checkout:

    gunfinger-eval --jobs 8 figure-data speed --source <T10/tracks/4/...mp3> \
      --start 140 --seconds 20 --credit credit-fig1.json --output fig1-speed
    gunfinger-eval --jobs 8 figure-data mix --audio <the mix> \
      --library corpus/library --peaks-dir work/peaks --windows 200,189 \
      --output fig4-mix
    gunfinger identify <the mix> --library corpus/library --peaks-dir work/peaks \
      --saved-index off > tracklist.txt

Figure 4 needs the private corpus (the mix and the library's peak
store) and cannot be exported without it. Before limiting, all 52 renders
matched session 147. Limiting changed the 46 speed-only renders.
The six damaged renders were unchanged (0980).

The previews (`work/s147/preview/`, not tracked) are one HTML file per
figure with the data inlined and plain canvas drawing, opened from disk
with no network request. They check that the files carry each figure;
they are not the website's design.
