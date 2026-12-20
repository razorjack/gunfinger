<!--
Findings for the website's research pages, session 154, 2026-12-20. Plain
language for a reader who knows DJ mixes and audio fingerprints and nothing
about this project. Every number comes from the paper's second draft
(docs/publication/paper/draft.md), whose comments cite the experiment files;
the experiment numbers are given here in comments only. No private recording
is named.
-->

# What we found about identifying tracks in DJ mixes

Gunfinger tells a DJ which tracks of their own collection a mix contains, by audio fingerprinting: it looks up landmarks of the mix's audio in an index of the collection and names a track when enough of them line up. In a mix, speed changes by a few percent, a track may play for only 15 or 20 seconds, tracks overlap, and remixes and edits of one track share long stretches of audio, so the most tempting wrong answer is often another version of the right track.

The identifier studied searches 82 speed settings and names a file at 240 matching landmarks spread over at least 3 windows of 10 seconds. Most results come from a private drum and bass collection of about 40,600 files, some from UnmixDB, a public dataset. The short plays tested are generated (a stretch of a track between passages of another, cut or crossfaded), not taken from real mixes.

Each finding has a grade. **Registered**: the material, the comparison, how it would be read and the scoring program were committed before the search, on recordings never used as queries before. **Public**: anyone can regenerate the material and rerun the test. **Exploratory**: read from data we had already used, or analysed after the registered comparison.

<!-- src: 0790, 0794, 0800, 0850, design -->

## 1. Short plays are lost to where the windows fall, not to missing evidence

When the identifier misses a short play, the matching landmarks are usually there but do not spread over three fixed 10-second windows. Of 1,582 plays missed on new recordings, 1,225 held 240 matching landmarks or more, in fewer than 3 windows. On the public plays, 165 of 239 misses (69%) would have been found had the windows started elsewhere. Whether a 15-second play is found depends on where it starts: with hard cuts, 2 of 54 public plays starting in the first half of a window are found, against 51 of 63 that reach a third window.

**How sure:** registered on 400 new private recordings, and public and registered on 702 plays generated from UnmixDB (117 tracks). **Rerun it:** the public recipe, `docs/publication/unmixdb-window-test.md`.

<!-- src: 0794, 0851, 0852 -->

## 2. Checking the same evidence a second time, with the windows moved, does almost all the work of a second search

Searching twice, the second time with the windows moved by 5 seconds, raised the plays found from 636 to 777 of 900 on 150 new recordings, losing none. On a second panel of 400 new recordings, checking the landmarks already found a second time, with the windows moved, accounted for 469 of the second search's 476 rescues (98.5%, with an interval of 97.4% to 99.6% over recordings); 7 needed the second search's landmarks. Analysed afterwards, the second check found 2,897 short plays and the second search 2,894. The second search took 1.66 to 1.76 times as long on a 56-minute mix; the second check added no measurable time (a shared machine, so indicative).

**How sure:** the gain and the 98.5% share are registered on new private recordings; the 2,897 against 2,894 and the timing are exploratory. On the public plays the second search's gain is registered (559 against 463 of 702 plays, none lost). **Rerun it:** the public recipe.

<!-- src: 0712, 0794, 0908, 0909, 0907, 0851 -->

## 3. Matching two rules on one kind of error does not make them equally safe

Rules that ask for fewer windows find more short plays. We set each rule's threshold so that it named as many related versions (remixes and edits of the right track) as the second search on a panel built for that. At that equal count, a rule with overlapping windows every 5 seconds found 3,772 of 4,000 new plays of 11 to 25 seconds against 2,894, about 22 points more (10.0 points over 15 to 25 seconds).

The equal count did not establish equal risk elsewhere. On 30-second excerpts of 3,000 new recordings left out of the index, the overlapping-window rule named a file of another recording, beyond what the standard rule already named, on 3 recordings; the second search did so on 2. By file name, one of the three files shares no artist or title with the played track. Three against two shows a direction, not a size. Separately, on previously used passages shared between tracks, two relaxed rules near the standard threshold wrongly named related versions on two 10-second passages where the standard rule and the second search named nothing: 204 wrong result-file pairs against 169 and 179.

**How sure:** the gain is registered; the 3 against 2 is registered but small; the shared-passage errors are exploratory. A registered test on random passages of 1,400 new recordings that have a related version in the collection did not reach them: a related version was named on only 6 recordings, too few to compare the rules, and no rule made a play newly wrong while the played track was in the index. **Rerun it:** the public plays rerun the gain (12.5 points, with thresholds carried over from the private collection, since UnmixDB has almost no related versions). The two error counts need the private collection and are not among the tables the evidence bundle recomputes.

<!-- src: 0794, 0921, 0905, 0851, 0941 -->

## 4. Comparing two identifiers fairly needs the same ceilings on every kind of error

We also built a second identifier from published descriptions of speed-invariant fingerprints [Six and Leman 2014; Six 2021]. At their own thresholds it found 739 of 1,080 private 30-second excerpts against 621. Matched on related versions alone, the difference became an inconclusive -2.2 points, and the original identifier named more unresolved files on absent recordings (6 against 3). With thresholds chosen on development recordings under the same ceilings on both kinds of error, and read on another pool of excerpts, the original identifier led at 30 seconds by 9.5 points and the two were within five points at 60 seconds.

**How sure:** exploratory; every arm had been scored before. **Rerun it:** the ceiling readings can be recomputed from the evidence bundle.

<!-- src: 0741, 0742, 0802, 0803 -->

## 5. The private results can be recomputed without the private audio

The collection's audio and fingerprints would let anyone test whether a recording is in it, so we prepared an evidence bundle instead: opaque identifiers, each candidate's counts, windows and class, and the timed matches behind 28,950 candidates. A program using only the Python standard library recomputes selected tables from it; all 388 comparisons with published values pass, one panel's intervals within a stated tolerance. The public half is a self-contained kit: from an empty directory its 40 checks pass.

The bundle is not released yet: the timed matches are specific to a recording (two renders of one passage repeat about 98 to 99% of their match times within one frame, a different recording about 36 to 40%), so, untested, they may reveal to someone holding a recording that it is among the saved matches. Whether to release, coarsen or withhold them is open.

**How sure:** the check is run and recorded; the disclosure is an inference. **Rerun it:** the public kit (`docs/publication/README.md`, "The public half as a kit").

<!-- src: 0930, 0931, 0933, 0934 -->

## What we do not know yet

- **Real mixes.** Every short play above is generated. In two real public mixes 31 of 33 positions were identified with no wrong name, but the identifier detected no play shorter than 30 seconds in them. Real mixes with short plays marked by ear before the search are needed.
- **Labels heard by a person.** "Shares no artist or title" is a rule on file names; a blind listening test of the strongest wrong answers is prepared but not answered.
- **Other styles, identifiers and datasets.** The collection is drum and bass, the window effect is measured for one identifier's rule, and half of UnmixDB and further public mixes are kept unsearched for one final test.

<!-- src: 0871, 0872, 0905, 0804, 0850, 0870 -->
