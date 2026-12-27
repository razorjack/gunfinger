# Can an app check old mixes when files arrive?

For a result equivalent to a fresh search, **search the whole mix
against the updated library and group all the files again**. Searching
saved gaps missed 12 of the 26 additions the full search identified
correctly. Searching only the additions over the whole mix returned
the same confident added files, including eight wrong answers. Its evidence
changed. Restoring the full index's skip decisions recovered the exact
new-file detections, but old detections were already stale.

This is an offline experiment under [decision 24](../decisions-queue.md#24-embedding-gunfinger)
and [ADR 0031](../adr/0031-embedding-gunfinger.md).
See the [registration](../experiments/1430-id-watcher.md), [planted
times and replay](id-watcher/README.md), [gap results](../experiments/1431-watcher-results.md) and
[index control](../experiments/1432-watcher-index.md).
No change to the matcher, public interface, defaults or app state.

## What counted

We made two independent families of broadband noise. Within each family
we reused nine mixes for eleven library updates. Single, copies and
version use identical query samples. The counts below are file keys
within an update, so the same signal can count several times. A second
run checks repeatability only. The table gives **one family**. Both
families had these same counts. Each row represents one update per
family. Both indexes gave the same counts for added files at each
extent. Padding changed evidence but no confident added name.

| Update | Old correct / planted | Added correct / planted, whole | Gaps | Padded | Wrong added names at each extent |
|---|---:|---:|---:|---:|---:|
| Single | 2/2 | 1/1 | 1 | 1 | 0 |
| Covered bursts | 1/1 | 1/1 | 0 | 0 | 0 |
| Simultaneous blend | 1/1 | 1/1 | 0 | 0 | 0 |
| Short gap | 2/2 | 1/1 | 0 | 0 | 0 |
| Across both edges | 2/2 | 3/3 | 2 | 2 | 1 |
| Two gaps | 1/1 | 3/3 | 2 | 2 | 1 |
| Copies | 2/2 | 3/3 | 2 | 2 | 1 |
| Version only with unrelated file | 2/2 | 0/0 | 0 | 0 | 1 |
| Unrelated only | 2/2 | 0/0 | 0 | 0 | 0 |
| Old loop | 0/1 | 0/1 | 0 | 0 | 0 |
| New loop | 0/0 | 0/1 | 0 | 0 | 0 |
| Per family | 15/16 | 13/15 | 7 | 7 | 4 |

The old column is unchanged by the full rebuild on the whole mix.
Each family had 22 old and 25 added file checks. Of the 15 planted
additions, eight were original files and seven were exact copies.
Whole searches found seven originals and six copies. Gaps found four
originals and three copies. The old loop and its copy and the new loop
went unidentified. We retained all failures. There were no confident
timing errors, including at offsets separated by a loop period.

In each family, all four presentations of the unplayed version were
wrong, including when the played source was still missing. It shared
38 seconds with that source. This affected three of nine distinct
mixes per family. No unrelated addition was named. The two searches
can agree on a shared passage without establishing which file played.
These counts give no estimate of the error rate on music.

## What the gaps leave out

The normal combined ladder ran with fitted grading at 240 hits in three
windows. We varied its input, independently of playback. The old
confident plays covered the entire planted passage in both the
alternating bursts and the simultaneous blend. The 36 s gap fell below
the 45 s reporting minimum. Neither padding nor a different index could
help in these six updates because there was no interval to search.

The other six losses were exact copies of a file already covering
part of the mix. In each family the whole search found both the new
source and its copy in each of the three batches, plus the copy of the
old file. Gap searches with either index kept both new-source files.
With padding the old-file copies reached possible only. All twelve
lost discoveries occurred on distinct mixes. No other discovery or
wrong name appeared in their place.

For previously indexed files, searching the rebuilt library only on
gaps found 0 of 32 planted files without padding and 10 with padding.
Compared with the whole search that loses 30 and 20 respectively,
each across 18 updates on 14 mixes. No old name was gained or wrong.
A gap search by itself cannot replace the earlier report.

The two simultaneous blends yielded 477 and 433 hits over six windows
for the new source on the whole query. In the short cases the uncovered
intervals lasted 36.19 and 36.15 s. For the edge cases the plant spanned
32–112 s, corresponding to 4–84 s in the source. The old gaps started
12.85 and 12.78 s into the plant and ended about 14 s before its end.
On the first family the gap search reported 44.96–97.75 s in the mix,
16.96–69.75 s in the file. With 15 s padding it reported 33.01–111.81 s
and 5.01–83.81 s. This still missed the 1 s start tolerance by about
8 ms. Both calls identified the file by the registered alignment rule.

Counting the second appearance in the two-gap cases separately gives
34 planted occurrences of added files. With either index the whole
search identified 30, of which 22 had all four endpoints within 1 s.
Gap searches identified 18 with 14 complete, or 16 complete after
padding. The
six old-file copies reached only two windows when padded. The split
cases contributed two possible segments per copy. The other four
copies contributed one each.

## Separating two changes

Each of the following comparisons uses the same 50 added file checks
over all 22 updates. A change includes any difference in the ordered
detections of a file before grouping. The last column counts correct
files lost by the second search. No comparison gained a correct file
or gained or lost a wrong name.

| First and second search | Changed files, family 1 / 2 | Correct files lost, both families |
|---|---:|---:|
| Full to additions, whole | 18 / 18 | 0 |
| Full to additions, gaps | 12 / 12 | 0 |
| Full to additions, padded | 13 / 12 | 0 |
| Whole to gaps, either index held fixed | 17 / 17 | 12 |
| Whole to padded, either index held fixed | 17 / 17 | 12 |
| Gaps to padded, either index held fixed | 14 / 14 | 0 |

For exact parity against the full whole search, the unpadded and padded
full searches each changed 34 files over 16 updates. With additions
alone each changed 36 over 18 updates. Searching the additions alone
on whole mixes also changed 36 over 18 updates. These include files
with no confident detection. The boundaries, frame phase, available
context and window placement can all change when cutting the query.
The comparisons isolate excerpt selection from index choice, without
isolating any one mechanism within a cut.

## What an index update would have to preserve

The fitted matcher skips common hashes when finding candidates and
keeps their postings for refinement. The cutoff depends on the number
of nonempty lists and their lengths over **all** files. Knowing just
the additions or the old set of skipped hashes is insufficient. A
rebuild supplies these counts. An incremental design could keep exact
per-hash counts, update them with every new posting, recompute the
rank with all boundary ties retained and install the new scan decisions
without discarding postings. Stable file keys must survive renumbering.
Local IDs changed in all 22 updates, affecting 40 old and 12 added
file assignments against their respective smaller indexes.

Ties crossed the nominal rank in all 66 normal indexes. Across the
22 updates the scan decisions changed on 38–306 hashes present on
the additions and 265–454 present on the old side. The [loop example](../experiments/1432-watcher-index.md)
shows why taking precisely the first 1% of lists would be wrong.

We applied the full skip list once to a raw additions index. All 40
detections for added files matched the full search restricted to those
files, in order within each file, with identical evidence and times.
All were confident. No possible or weak detections occurred on either
side of this comparison. The normal additions-only whole search had
40 confident and two possible detections. No weak detection occurred
in the study. Tests exercise evidence and order differences separately.

The stronger control does not validate retaining the old results.
Of 44 old file checks, 30 changed in 18 updates on 14 mixes. Each
changed in fitted speed and source end, by less than 0.000003 in
speed ratio and 12 microseconds in source time. Only one hit count
changed, by 12. The mix endpoints were identical. Combining
the retained detections with the controlled additions and regrouping
gave the full ordered groups in only four updates, all empty results
on the loop cases. Only six of the twelve whole-query copy groups
remained. The exact segment comparison in `merge_same_audio` no longer
joined the stale original to the newly searched copy.

The split copy groups matter most for index design. Old detections
kept the same confident names but no longer matched the evidence
for their copies. The skip decisions changed on old hashes too. We
controlled them only for additions, so we cannot tell how much of
the change in old evidence came from the cutoff. Check any future
incremental index against a clean rebuild after additions, removals
and replacements. Include old files, weak evidence and copy groups. Until a narrower rule is verified,
rerun the whole search and regroup. A future study could test whether
files touched by changed skip decisions suffice. This study establishes
neither that bound nor general parity for the additions control. It
does not exercise decoding, a real collection, drift, different playback
modes, cancellation, concurrent updates or the cost of retaining
an index. Keep app policy and storage outside the matcher.

## Work and checks

Each run searched 2,624 seconds per whole-query condition. The 18
unpadded intervals per index totalled 8,932,812 samples (1,116.60 s).
Padding raised that to 11,812,812 (1,476.60 s). The old, full and
additions indexes together accounted for 138 normal calls. We ran
each through both the shared and diagnostic routes. The control added
22 diagnostic calls. That makes 298 searches and 229,926,496 samples
including the checks. The first run took 452.26 s with one worker
and 99,188 KiB peak RSS. The repeat took 478.63 s and 98,964 KiB. These
figures include building indexes, repeated searches, checks and writing
the capture. They cannot establish a speedup.

Every shared result agreed with the diagnostic route, including the
ordered copy lists. The independent recount expanded the merged groups
and recovered each possible and confident segment. Both raw captures
and both scores were byte-identical across runs. Recompute the tables
with the [standalone package](id-watcher/README.md).
