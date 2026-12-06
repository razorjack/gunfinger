# 0400: UnmixDB, the dataset and its split

**Question** (brief 97, steps 1 and 2). What does UnmixDB hold, by its own files, and which half is open?
**Source.** Zenodo record 1422385 (DOI 10.5281/zenodo.1422385), each file from `https://zenodo.org/api/records/1422385/files/<name>/content`, downloaded on 2026-12-05 with size and MD5 equal to the record's (session 90). Licence of the record CC BY-NC-ND 4.0; the tracks under Creative Commons NC licences (by-nc-nd 2.0/3.0, by-nc-sa 2.5/3.0, by each set's `reftrack_attributions.txt`). The paper: Schwarz & Fourer, ISMIR 2018 late-breaking.

| Archive | Bytes | SHA-256 | Mixes with audio | Labels without audio | Excerpts | Half |
|---|--:|---|--:|--:|--:|---|
| `mixotic-set044-excerpts.zip` | 889,938,864 | `a07a5a381ae4bc70...` | 528 (44 playlists) | 0 | 44 | open |
| `mixotic-set123-excerpts.zip` | 752,511,978 | `5400e3dbd2079514...` | 444 (37) | 0 | 37 | kept |
| `mixotic-set222-excerpts.zip` | 85,106,114 | `d82183a9b5c8cc08...` | 48 (4) | 60 | 13 | open |
| `mixotic-set230-excerpts.zip` | 838,033,879 | `1400073892a275f5...` | 492 (41) | 0 | 66 | kept |
| `mixotic-set275-excerpts.zip` | 550,234,665 | `687b1c5e925a8c37...` | 312 (26) | 24 | 58 | kept |
| `mixotic-set281-excerpts.zip` | 1,113,151,140 | `735109f45e9eab57...` | 636 (53) | 168 | 84 | open |

Full digests in the session notes ("Session 97"). `README.txt` `ab32c676...`, the paper `b25b5399...`.

- **Layout.** Per archive `mixes/` (each mix an MP3 and `.labels.txt`, named `setNNNmix3-<timescale>-<effect>-<playlist>`) and `refsongs/` (each track an excerpt MP3 of about 20 s of its start and 20 s of its end spliced on a bar, its table of bpm and cue points, and the full track's beat-tracking XML), plus a `__MACOSX/` folder. Each playlist plays 3 consecutive excerpts of the set's list and is rendered 12 times: timescale `none` (native speed, beats drift), `resample` (sox `speed`: pitch and tempo together) or `stretch` (sox `tempo`, WSOLA: tempo only), by effect `none`, `bass` (+6 dB below 100 Hz), `compressor` (3:1 above -60 dB) or `distortion` (+20 dB saturation). The first track's bpm is the seed tempo.
- **Labels.** Tab-separated start, end, track (1-3), kind, value. `start` places the excerpt's time 0, `speed` gives excerpt seconds per mix second, `fadein` and `fadeout` the linear fades, `cutpoint` the splice, `stop` the excerpt's end, `bpm` the seed tempo. Every play's (stop - start) x speed equals its excerpt's table length within 0.05 s, and every complete mix ends 0.03-0.06 s after its last fade-out, so a play is audible from its fade-in's start to its fade-out's end.
- **Inconsistencies.** 252 labels files have no MP3 (playlists 00, 01 and 10-12 of set 222, 32-33 of set 275, 48-52, 56-61, 68-70 of set 281: whole playlists). In 41 mixes, all `resample-compressor` (044: 18 of 44, 222: 3 of 4, 281: 20 of 53), the MP3 ends before the labels' last fade-out, clipping 63 plays (brief 97, D3); in 22 of them the audio is silent after the first track, and 31 more mixes of that variant are silent for most of track 2's span (D6, found after the scored runs: 0402). In the open half 24 of 141 excerpts play in no mix with audio. The clustering of ADR 0004 joins four pairs of different excerpts on 6-8 hits, because its 80% coverage rule is met by sparse alignments across 45 s files; scoring uses one cluster per file (D2).
- **The split** (D1, from the listings only, before extraction): the partition of the sets whose mix counts differ least, the open half holding the lowest set number. **Open: 044, 222, 281** (1,212 mixes, 141 excerpts, 35.1 hours of mixes); **kept: 123, 230, 275** (1,248 mixes, 161 excerpts), unextracted and unsearched. No excerpt file name occurs in two sets; whether a recording occurs in both halves under two names is unknown.

| Open half | Excerpts (length, s) | Excerpt bpm | Mixes (length, s) | Plays: whole, clipped | Speeds: native, otherwise within 8%, past 8% |
|---|---|---|---|---|---|
| all three sets | 141 (42-68, median 46) | 58-159, median 125 | 1,212 (51-198, median 104) | 3,573, 63 | 2,020; 1,345; 208 (whole plays) |

Plays last 0.1-87 s (whole plays 26-87 s, median 40), with fades of 5-17 s (median 7.5); speeds 0.45-2.10 under time scaling (excerpts at 58-63 bpm against a seed near 125: tempo doubled). Within each timescale with time scaling, 145 of 303 plays per effect are within 0.5% of native (the first track of each mix is at 1.0 exactly) and 27 past 8%; whole plays past 8%: 100 resample, 108 stretch.

**Conclusion.** The open half rests on 117 distinct recordings played in 1,212 mixes, each playlist (101 in all) rendered 12 ways, so the variants repeat the same plays; counts of plays are not independent beyond the 303 playlist positions. The kept half is described from its listing alone.
