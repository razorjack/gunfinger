<!--
Findings for the website's research pages, session 154, 2026-12-20. Plain
language for a reader who knows DJ mixes and audio fingerprints and nothing
about this project. Every number comes from the paper's second draft
(docs/publication/paper/draft.md), whose comments cite the experiment files;
the experiment numbers are given here in comments only. No private recording
is named.
-->

# What we found about identifying tracks in DJ mixes

Gunfinger tells a DJ which tracks of their own collection a mix contains, by audio fingerprinting: it looks up landmarks of the mix's audio in an index of the collection and names a track when enough of them line up. DJ mixes make this hard. Speed changes by a few percent, a track may play for only 15 or 20 seconds, tracks overlap in blends, and electronic music has many remixes and edits of one track that share long stretches of audio, so the most tempting wrong answer is often another version of the right track.

The identifier we studied searches 82 speed settings and names a file when it finds 240 matching landmarks spread over at least 3 windows of 10 seconds. Most results come from a private drum and bass collection of about 40,600 files, and some from UnmixDB, a public dataset anyone can download. The short plays tested are generated (a stretch of a track between two passages of another, with hard cuts or 3-second crossfades), not taken from real mixes.

Each finding has a grade: **registered** (test, material and reading committed before any result was computed, on recordings never used before), **public** (anyone can regenerate the material and rerun the test) or **exploratory** (read from data we had already looked at).

<!-- src: 0790, 0794, 0800, 0850, design -->

## 1. Short plays are lost to where the windows fall, not to missing evidence

When the identifier misses a short play, the matching landmarks are usually there but do not spread over three of its fixed 10-second windows. Of 1,582 plays it missed on new recordings, 1,225 held 240 matching landmarks or more, in fewer than 3 windows. On the public plays, 165 of 239 misses (69%) would have been found had the windows started elsewhere. Whether a 15-second play is found depends on where it starts: with hard cuts, 2 of 54 public plays starting in the first half of a window are found, against 51 of 63 that reach a third window.

**How sure:** registered on 400 new private recordings, and public and registered on 702 plays generated from UnmixDB (117 tracks). **Rerun it:** the public recipe (`docs/publication/unmixdb-window-test.md`) downloads the dataset's open half, generates the same 702 plays and scores them.

<!-- src: 0794, 0851, 0852 -->

## 2. Checking the same evidence a second time, with the windows moved, does almost all the work of a second search

Searching every mix twice, the second time with the windows moved by 5 seconds, raises the plays found from 636 to 777 of 900 without losing any. Nearly all of that gain needs no second search: checking the landmarks already found a second time, with the windows starting 5 seconds later, recovers 469 of the second search's 476 rescues (98.5%, with an interval of 97.4% to 99.6% over recordings). On 4,000 new plays the second check finds 2,897 and the second search 2,894. The second search costs 1.66 to 1.76 times the search time on a 56-minute mix; the second check costs no time we could measure.

**How sure:** registered on new private recordings; public and registered for the gain (559 against 463 of 702 plays, none lost). **Rerun it:** the public recipe.

<!-- src: 0712, 0794, 0908, 0909, 0907, 0851 -->

## 3. Matching two rules on one kind of error does not make them equally safe

Rules that ask for fewer windows find more short plays. To compare them fairly, we set each rule's threshold so that it named as many related versions (remixes and edits of the right track) as the second search on a panel built for that. At that equal count, a rule with overlapping windows every 5 seconds found 3,772 of 4,000 new plays against the second search's 2,894, about 22 points more. That result was registered.

The equal count did not carry over to other errors. On 3,000 new recordings left out of the index, the overlapping-window rule named a file of another recording on 3, the second search on 2; one of the three files shares no artist or title with the played track. Three against two shows a direction, not a size. Separately, at the standard threshold of 240, two relaxed rules wrongly named related versions on two 10-second passages shared between tracks, at positions where the stricter rules named nothing: 204 wrong pairs against 169 over the whole test.

**How sure:** the 22-point gain is registered; the 3 against 2 on absent recordings is registered but small; the shared-passage errors are exploratory. A registered test of the shared-passage errors on new recordings is not reported here yet. **Rerun it:** the public plays rerun the gain (12.5 points on UnmixDB); the errors need the private collection, and their counts can be recomputed offline from the evidence bundle (finding 5).

<!-- src: 0794, 0921, 0905, 0851 -->

## 4. Which of two identifiers wins depends on which risk they are held to

We also built a second identifier from published descriptions of speed-invariant fingerprints [Six and Leman 2014; Six 2021]. At their own thresholds, it found 739 of 1,080 private 30-second excerpts against 621. Held to the same count of related versions, the difference shrank to an inconclusive -2.2 points, and the original identifier then named more unresolved files on absent recordings (6 recording-file pairs against 3). Held to ceilings on both kinds of error per hour of audio, with thresholds chosen on other recordings, the original identifier led at 30 seconds by 9.5 points; at 60 seconds they did not differ.

**How sure:** exploratory; every arm had been scored before, and the result depends on which conditions are pooled. **Rerun it:** the budget readings and their curves can be recomputed from the evidence bundle.

<!-- src: 0741, 0742, 0802, 0803 -->

## 5. The private results can be recomputed without the private audio

The collection's audio and fingerprints would let anyone test whether a recording is in it, so we prepared an evidence bundle instead: opaque identifiers, each candidate's counts, windows and class, and the timed landmark matches behind 28,950 candidates. A program using only the Python standard library recomputes the central private tables from it; all 388 compared values agree with the published ones. The public half is a self-contained kit: from an empty directory its 40 checks pass.

The bundle is not released yet, because the timed matches are specific to a recording: two renders of one passage repeat about 98 to 99% of their match times within one frame, against about 36 to 40% for a different recording. We have not tried it, but someone holding a recording could probably use that pattern to learn whether it is in the collection. Whether to release, coarsen or withhold those times is open.

**How sure:** the check is run and recorded; the disclosure is an inference. **Rerun it:** the public kit (`docs/publication/README.md`, "The public half as a kit").

<!-- src: 0930, 0931, 0933, 0934 -->

## What we do not know yet

- **Real mixes.** Every short play above is generated. In two real public mixes 31 of 33 positions were identified with no wrong name, but neither holds a detected play under 30 seconds. Real mixes with known short plays, marked by ear before the search, are needed.
- **Errors on short shared passages, on new material.** The shared-passage result in finding 3 rests on recordings we had already used.
- **Labels heard by a person.** "Shares no artist or title" is a rule on file names. A blind listening test of the strongest wrong answers (58 questions) is prepared but not answered.
- **Other styles, identifiers and datasets.** The collection is drum and bass, the window effect is measured for one identifier's rule, and half of UnmixDB and further public mixes are kept unsearched for one final test.

<!-- src: 0871, 0872, 0905, 0804, 0850, 0870 -->
