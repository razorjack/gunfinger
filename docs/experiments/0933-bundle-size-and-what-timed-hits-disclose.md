# 0933: the bundle's size, and what timed hits of private queries disclose

**Question** (brief 152, step 3). How large is the bundle of 0930, and what does its new content disclose beyond 0843: in particular, can anything about a recording be learned from the times and deviations of its hits on 9,000 private queries?

**Size** (`work/release/2026-12-20-b/`, measured on its files; 0843's bundle beside):

| Table | Rows | On disk | Uncompressed | 0843 on disk |
|---|--:|--:|--:|--:|
| `material.jsonl` | 33,153 | 18.3 MB | 18.3 MB | 12.5 MB |
| `opportunity.jsonl.gz` | 82,382 searches, 1,634,549 candidates | 51.4 MB | 574 MB | 16.1 MB |
| `evidence.jsonl.gz` | 28,950 timed candidates, 15.5 million hits | 167.5 MB | 573 MB | 27.6 MB |
| **All** (with the manifest) | | **237.2 MB** | | 56.1 MB |

The fresh panel's evidence is most of the growth (11.9 million hits, about 130 MB compressed); its candidates from 3 hits (727,206) are most of the opportunities' growth. The public part alone is 9.7 MB.

**What was checked.**
- **No position inside a private recording.** The harness saves each measured candidate's fitted alignment (query and reference frame); the exporter keeps only the hits' query frames and their deviations from the alignment, and `reference_seconds` stays null for private material (the reader refuses it). The deviations are relative (median per-candidate interquartile range 0.56 frames on the fresh panel); they place no hit in the reference file. `play_onset_seconds` is a time in a generated query, from the panel's seed.
- **Is the hit pattern a property of the recording?** On the fresh panel's present arm, the cut and the faded play of one recording at one length hold the same passage at the same onset, rendered twice (`evidence_bundle.py disclosure`, `work/s152/disclosure.json`). Of the cut play's hit times within the reach (after the onset, the first and last 3 s left out), the share the faded play repeats within 1 frame (16 ms), median over 400 recordings: 0.977 at 20 s, 0.976 at 22.1 s, 0.984 at 25 s, 0.990 at 30 s, 0.991 at 44.1 s (median 503-1,709 hits). Against the faded play of another recording at the same length, the same share is 0.36-0.40 (hits are dense: the medians give 36-45 a second), and above 0.5 for 35-74 recordings of 400 against all 400 for the same recording.

**What a reader can learn, beyond 0843.**
- **The timed hits are a reproducible, recording-specific pattern.** The times at which a query's peak pairs match its recording repeat between renders to within a frame for 98-99% of hits (the per-length medians over 400 recordings). 0843 said a reader "cannot test a recording of their own against" timed hits because they hold no hash values. That holds for the hashes, but not for the pattern: a reader who holds a recording and this repository's engine (open source) could render a passage of it, search it against the recording itself, and look for the resulting pattern of hit times among the bundle's timed candidates. A match would tell them that the recording, or a duplicate, is in the collection and which identifier is its cluster; and from there its behaviour on every query of the bundle. **This is an inference; no such test was run.** It applies to the 6,650 timed candidates 0843 already held (4,525 of 0712's panel, 2,125 of the shared panels) and to the 18,485 + 2,425 new ones (queries of 425 fresh recordings, 400 present and 25 absent, and of 260 of session 135's controls, and the stranger files they matched).
- The fresh panel adds 600 played recordings and their clusters to the identifiers (the ledger's new clusters), and 727,206 candidates from 3 hits, which widen 0843's lower bound on the collection's size (the distinct candidate files) and its view of duplicate clusters.
- Nothing in the public part is private: its candidate files are UnmixDB's, its names public.

**For the decision** (queue item 21). The options, by what each keeps checkable: release timed hits only for public material (0851 stays exact; 0794's replayed rules, 0906 and the D4 split could no longer be recomputed, only the searches' own decisions); release private timed hits with times rounded to a coarser step (the replay's windows and densest runs change, so the check would no longer be exact); or accept the disclosure above for every recording with timed hits (0712's, the shared panels', 425 of the fresh panel's, 260 of session 135's, and the files they matched). The check needs the timed hits as they are.

**Limits.** The share measures repetition between two renders of one passage; it is not an attack, and whether a reader's own render (another decoder, another speed) would repeat the pattern as closely was not measured.
