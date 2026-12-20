> Archived at `ecbd78dd`. For current instructions start at [AGENTS.md](../../AGENTS.md).
> See the [live document](../roadmap.md) for later changes.

# Roadmap

Work deliberately left out of the proof of concept, as open items with
their state and next step. Items marked *(larger library)* need more real
tracks. Figures marked as inferences were derived, not measured.

**How sessions update this file.** A session changes an item's state and
next-step lines, its evidence list (experiment, ADR and note numbers) and
the few current numbers a session needs to act on it; when an item is
finished or closed, its line moves to "Done and closed". Results go into
the experiment files, the session notes and `docs/status.md`, not here;
an item does not gain a paragraph per session. Open decisions are in
`docs/decisions-queue.md`. The roadmap's text up to session 75, with each
item's session-by-session history, is in `docs/roadmap-history.md` under
the same headings and item names (taken from commit `009fe55`).

States: *open* (work can start; "done, open points" when an ADR settled
the main question and smaller points stay), *measured and undecided*
(evidence in, the decision is ours and not yet in the decisions queue),
*blocked on the user* (an entry in the decisions queue), *blocked on a
larger library*, *deferred* (revisit on the condition the line names),
*demoted* (until new evidence addresses its recorded failures).

**Research proposals, 2026-10-29.** The
[matching and archive note](../research/2026-10-29-matching-and-archive-proposals.md)
records six ideas with their first experiments and failure cases. All six
have since been measured: stereo power fingerprints (0245-0250, not
adopted; the inverted-channel repair 0262-0263 and its two-record pilot
0288-0289 wait on the user), filtering before
hit grouping (0243-0244, not adopted), correcting the second pass's
initial alignment (0251-0253, not adopted; the short-chain variant
0286, not adopted), quiet tracks under an identified one (0255-0258,
0269-0275; `identify --under`, ADR 0025, Proposed), a harmonic/percussive view
(0259-0261, not adopted) and recurring passages across mixes (0267-0268,
a pilot). Automated counterexample search was piloted in 0264-0266.

## The active queue (2026-11-05)

The order of work agreed after the external review of 2026-11-05
(`docs/research/2026-11-05-external-review.md`). The items below hold
each item's state and next step, and `docs/roadmap-history.md` their
history; open decisions are in `docs/decisions-queue.md`.
Each session takes the first item it can do without a pending decision.

1. **The harness measures what it says.** Generated-mix scoring takes
   the highest confidence among a play's matching detections, and the
   saved reports are rescored offline; `regress` checks query identity
   and counts, records provenance and gains a strict mode; render caches
   are keyed by a recipe fingerprint; harness FFmpeg calls run under the
   core's watchdog (ADR 0018); `regress` covers the 2003 and Nocny scans
   at both scales. One session, with both regressions identical or every
   difference explained.
   *Session 77 (0279):* the scoring and `regress` parts are done: plays
   take the highest level (6 of 54,477 saved plays moved, all in 0250);
   `regress` reports incomparable pairs, compares `provenance.json` and
   has `--strict`.
   *Session 78 (0280):* done. Render receipts hold a recipe (sources'
   path, size and modification time; steps; renderer and FFmpeg's
   version) and refuse any other; every harness FFmpeg run is under the
   core's stall timeout (encodes count advancing `-progress` reports);
   `regress` scans all three development mixes, and an older baseline is
   "incomplete". Both regressions identical; baselines `session-78-linux`
   and `session-78-linux-nas`. Next step, optional: reuse of identical
   recipes across work directories.
2. **`--under` before its default.** Fix the fourth drop rule
   (`named_as_one_track` matches non-overlapping plays within 90 s;
   0274), run the mask's entries in parallel, measure 0275's table
   again, then the decision (queue item 2).
   *Session 79 (0281, 0282):* both fixes made and measured. Both lost
   partners are kept, with no new wrong find; the option takes
   1.85-2.01 times the default at NAS scale (Nocny 0.3 s over twice),
   with about 2.4 GiB more peak memory. *Session 80 (0283, 0284):*
   harder generated cases (broadcast, key lock, rides, three records,
   a mistaken foreground, a left-out partner): no unrelated title
   printed; the registered bar failed in the mistaken-foreground case
   through 2 related versions of a partner that plays, in pair drops
   with both records out of the library. Next: the decision (queue item 2), after one real double
   drop with a known tracklist.
3. **The user's decisions** in `docs/decisions-queue.md`, then one
   session that adopts the accepted ones together and reruns the
   protocol once.
4. **Real mixes with roles.** New development mixes with tracklists
   written by ear, and a new held-out set committed before any search
   (queue item 6). Then a field trial: `identify` over sets outside both
   roles, with about 20 printed entries a week checked by ear through
   `audition`.
5. **The minimum span**, once decided (queue item 1): errors scored per
   passage and as a probability over placement, the rule frozen, one
   confirmation on the shared panels' validation halves, an ADR.
   *Session 81 (0285-0287):* short-chain stability under library
   perturbations measured: no confident answer changed; short plays'
   hits and speeds move far more than long ones'; the bounded fit for
   short chains only is not a candidate (0286).
   *2026-12-20:* decided as `identify --window-rule shifted`, opt-in
   (ADR 0028; session 156); the confirmation on the validation halves
   waits for the user (queue item 1).
6. **Two records for a flagged inverted file**, the user's idea of
   2026-10-31 (queue item 3): a harness pilot that scores the two forms
   apart and never sums or chains their evidence; as-ripped and repaired
   queries, genuine wide stereo, the shared-material negatives.
   *Session 82 (0288, 0289):* done in the harness (`--second-records`);
   the registered bar holds. Next: the decision (queue item 3), then an
   ADR.
7. **The band profile of 0034** under the default matcher at 262 tracks
   (shared panels' development halves, `recall`, `robust`), criteria
   first; a NAS re-extraction only if it passes.
   *Session 83 (0290, 0291):* measured; neither variant passes (no
   gain under combined damage; a loses equal-level blends, b
   strengthens shared material). Next: the decision (queue item 10).
8. **A second-chance search over the gaps**: the costly searches
   (targeted extra rungs first, estimated at under 1% more CPU in
   0226-0230, session 51; then key lock) only over the stretches
   `gaps::uncovered` finds without a confident match.
   *Session 84 (0292, 0293):* built in the harness (`--gap-rungs`,
   `--gap-key-lock`). T1 gives L1's sweep recall, plus the Siren Bass
   query L1 loses, at
   under 0.3% more CPU on the development mixes at NAS scale, but fails
   its registration on generated edge mixes (a confident play of the
   same file covers a returning play's time); T2 brings the Cool Rock
   bootleg back. Key lock over the gaps of the turntable ladder passes
   its registration: 0.56-0.58 times both ladders' CPU on the
   development scans, the same answers, 97 and 94 of 109 key-locked
   plays in generated mixes against 99 (decisions queue item 9).
   *Session 144 (0860-0864, ADR 0029, accepted as an option on
   2026-12-20):* in the product as
   `identify --playback gaps`, off by default, the join ordering
   confident detections first; every bar of 0293 holds with the
   product's code on a fresh seed (110 and 109 of 117 key-locked plays
   against both's 113) and 0293's (98 and 95 against 99), and on the
   development mixes at NAS scale (all confident plays kept, 0.57-0.59
   times both's CPU). Next: a real CDJ set with master tempo, and a
   revised covered time (confident segments only, or a wider padding)
   registered on new mixes; the `--playback` default is the user's
   decision.
9. **Hash-rarity weighting** as a diagnostic score beside the hit count
   (hits weighted by the inverse log of their posting-list length), on
   the shared panels' development halves and 0276's break lists.
   *Session 85 (0294):* measured (`--rarity`); closed: at equal hits the
   mean weight separates played from related on panel 1 at NAS scale
   only (AUC 0.697; not with the second form, nor at 262 tracks + 109
   files, 0.455; panel 2 0.453), adds +0.002 and -0.001 to the overall
   AUC and ranks damaged true plays below shared material (`recall`
   0.395), on a recount within 5% of the second pass for 85% of played
   detections (validity line 90%). The break lists were not rerun (0277
   holds the second form on them).
10. **Break search, measured as retrieval** (queue item 4): judged
    holders as relevant, a listening pack across ranks, both playback
    ladders; a library-wide clustering first, so that a null of random
    passages is not contaminated by unclustered rips.
    *Session 86 (0295, 0296):* measured. The library-wide clustering
    (`clusters --library-wide`, a scratch file) keeps all 811 old
    joins and adds 4,664 clusters of NAS rips; with them the null holds
    (95th percentile 46 hits against 729), recall is 63 of 66 with both
    ladders, and precision over judged holders is undecided: 57% of the
    first 10 holders are unjudged. Next: the pack
    (`work/s86/pack/07-breaks-s86.json`, 32 questions) answered by ear,
    then the scores again with its answers (`break_answers.py`,
    `--judgments`).
11. **Process.** A `gunfinger-eval protocol --variants ...` runner (one
    set of renders, one loaded index, one table against the baseline);
    the roadmap rewritten as open items with state and next step (done
    in session 76); the
    diagnostics cleanup (queue item 8); FFmpeg's version in the record
    header and perhaps an explicit resampler (a profile bump, an ADR); a
    posting-count set-aside threshold stored in the saved index instead
    of the share-based cut (an ADR superseding part of ADR 0014):
    measured in session 88 (0298), in the decisions queue (item 11),
    registered bars met but the gain small; next step: the user's
    decision.
12. **The invariant engine** (ADR 0026, from session 89): a second
    engine with speed-invariant hashes, built from Six & Leman (2014)
    and Six (2021) only and kept beside the ladder, which stays the
    default. Its sessions follow `docs/session-rules.md`, "The invariant
    engine", and run apart from items 1-11.
    *Session 89 (0299-0303):* version 0 is built and measured at 262
    tracks. *Session 91 (0304-0309, 0320):* a provisional rule (40 hits
    in 3 windows, possible 35) registered from 84 recordings and tested
    on every panel beside the ladder, with no confident wrong answer on
    an unrelated recording; it loses brief plays and low-octave damage,
    and names remixes and VIPs confidently more often than the ladder
    when the played file is not indexed (shared panel 2: 46 queries
    against 6).
    *Session 92 (0330-0335):* version 0 at the NAS collection's size
    (40,688 files) answers as the ladder does (540 of 540 indexed
    sweep queries, 40 of 40 tracks) and searches an hour of mix in about the
    ladder's time on 32 jobs, but its weakest right answers (47-54 hits)
    sit just above its strongest other detections (35-43), against the
    ladder's factor of 7 in the sweep; the pitch tied to the speed and
    the fullest buckets set aside both fail their registrations.
    *Session 93 (0340-0345):* a protocol command; five of eight
    variants passed the screening, and under the protocol, each under
    its own derived rule (50 hits), `query-dense` (5,000 right, 0 wrong,
    147 related; version 0 4,950, 0, 149) is recommended as version 1
    by the registered criterion; it needs no new store.
    *Session 94 (0360-0365):* a second pass that counts the reference's
    event points the query confirms at each candidate's alignment,
    against decoys, raised the NAS sweep's margin from 1.09 to 2.68 but
    failed its bar of 3: remixes, VIPs and the same producer's tracks
    confirm their shared passages; the code left the tree (`83645db`).
    *Session 95 (0380-0383):* the pass again, with a share of eligible
    points confirmed of 0.5 and 2 windows, registered and run on fresh
    seeds: it failed three of four bars. At NAS scale it names The
    Nine's Evol Intent VIP (verdict `different`) on 7 queries per seed,
    where the ladder names it on 0 and 1, and the share loses true plays
    at mix edges and under damage (9 mix plays, 224 `robust` queries);
    the 2-window form gained 11 mix plays and 60 of 80 needle skips with
    no wrong answer. The code left the tree again (`7020743`).
    *Session 96 (0390-0393):* `query-dense` is version 1, the default,
    under its 262-track rule (50), reproducing 0343 exactly. At NAS scale
    its strongest detections of other recordings are related by record;
    those without a known relation reach about the weakest right answers,
    mostly in 2 windows; the rule derived against them (67) failed its
    registration on fresh seeds by one lost answer, with no detection of
    no known relation confident; the NAS-scale rule stays open.
    *Session 98 (0410-0413):* a reference quota of 40 (opt-in,
    `query-dense+quota-40`) widens the NAS margin over detections with
    no known relation from 1.00 to 2.10 on the seen seeds and to 3.25 on
    fresh ones under a NAS rule of 128 hits, with no loss at 262 tracks
    (5,018 right, 0 wrong, 87 related), at twice the index; recommended
    (decisions queue item 12).
    *Session 100 (0430-0435):* the hashes keep 0.18 or more of their native hits from 0.80 to 1.30 on a turntable and under key lock
    (0430); an opt-in search over 0.80-1.30 (`--invariant-speeds`,
    the hits' own time factors choose the slopes) met its registration
    for version 1 (fresh seed 2037 past 8%: 450 and 414 of 480 at 262
    tracks, no answer lost inside, the strongest detection without a known relation unchanged, 1.21 times the search at 262 tracks and 1.44 at NAS scale;
    UnmixDB 57 of 208 plays past 8% against Panako's 40-42) and failed
    it for quota 40 at NAS scale by one related detection and 1.90
    times the search (0435).
    *Session 101 (0440-0444):* at quota 40, four choices of partners by
    place failed the screening against the loudest two (three lost 8-26%
    of true hits on clean audio, the halves came close but gained too
    little under damage) and left the tree; event points refined below a
    bin and a step (`refined`, a store of its own) gave 28% more true
    hits at half-bin speeds and 5,100 confident right answers under their
    own rule (85), but 141 of 419 queries named a related version
    against a bar of 92, and left the tree (`21e4a7a`); at the base's
    rule of 100 the saved detections give 5,044 and 92 (an analysis).
    *Session 102 (0450-0453):* one threshold of quota-scaled hits
    (58 in 3 windows: 58 hits for version 1, 116 for quota 40) met its
    registration on fresh seeds at 262 tracks and NAS scale (no
    detection of no known relation confident, no sweep answer lost)
    but costs 61-78 seen 262-track answers and fails on UnmixDB (quota
    40 2,567 whole plays against version 1's 2,734); a candidate
    statement in `docs/calibration.md`. The ratio to the runner-up
    failed on seen data.
    *Session 103 (0460-0462):* the band field `f̃1` read across its
    edges as far as the speed range moves an anchor (`band-reach-L-U`),
    or in every band (`band-any`), recovers every true hit the band cost
    within 0.80-1.30 (1.50 times the base's past 8%) and answers 476 of
    480 fresh turntable queries past 8% at 262 tracks (base 459), 478
    at NAS scale (463), 234 of 240 over 0.75-1.35 (152); both failed
    their registration: answers lost under key lock and inside the old
    range at 262 tracks, and for the reach at NAS scale too (3 windows to 2), 1.9 and 7.4 times the search;
    the null held at NAS scale (strongest without a known relation 54
    against 54), though it rose from 37 to 42 on the turntable run;
    built in `971b29e`, removed in `272c17a`.
    *Session 104 (0470-0473):* `refined` back in the tree (`f994921`,
    opt-in) and registered again under the base's rules fixed before
    the run (100 at 262 tracks, 128 at NAS scale): on fresh panels at
    262 tracks it answers 43 more damaged queries (1,793 of 2,600), 2
    more mix plays and 1 more sweep query than the base, loses 15 (the
    limit), with no wrong answer and no class (iii) detection; the shared
    panels name a related version with the played file left out on 92 queries (the limit); the four
    NAS-scale bars (N1: margin over class iii at least 2.31) wait for
    the refined NAS store (`work/invariant/peaks-nas-refined`, being
    built; session notes "Session 104").
    *Session 105 (0480-0484):* `--chain-windows` writes each
    detection's hits per window beside the reports (detections
    unchanged; reports equal apart from timings). On seen data a rule
    on the windows, T3-38 (at least 3 windows of at least 5 hits x 20 /
    quota, their sum at least 38), kept detections of no known relation
    out at a lower total than A58's and gained 147 and 161 262-track
    answers (137 and 158 damaged `robust` queries). On fresh data it
    failed two bars: one detection of no known relation confident at
    NAS scale for version 1, at exactly 38, and 22 `robust` answers
    lost against A58 for quota 40, the limit 20; its null, sweep and
    mix bars held at 262 tracks. On UnmixDB (seen) it finds more whole
    plays than A58 and each own rule, with no wrong entry. The 2-window
    rules tested (W2 and U) let 12 and 3 detections of no known
    relation through at NAS scale, one with windows of 41 and 36 hits
    over 19 s.
    *Session 107 (0500-0505):* the two engines together. With
    `--ladder-count` (opt-in, harness only) each invariant detection
    is given the ladder's exact pair hashes counted at its alignment
    and fitted speed, by window, with decoys. A joint rule, registered
    before the fresh runs (the ladder alone confident, or an invariant
    detection of 10 hits with 576 ladder pairs in 3 windows of 20), met
    every bar: past 8% it answers 475 of 480 fresh turntable queries at
    262 tracks and 476 at NAS scale (invariant engine 452-460), with no
    confident detection of no known relation and a related recording
    confident only where the ladder alone is (The Nine's Evol Intent
    VIP). On UnmixDB it adds 11 whole plays to the ladder's 2,368
    (invariant engine 2,832): the plays hold too few pairs for 576.
    Kept opt-in; 0505 lists what a product use would need.
    *Session 106 (0490-0493):* the NAS-scale bars of `refined` on its
    store of the collection (40,666 records, 3.8 GB, checked): N1 fails,
    the smallest margin over class (iii) on the seen seeds 1.68 against
    the base's 2.10 and the bar of 2.31 (seed 2031: Bullet Time (Maldini
    VIP) on The Nine at 125 hits in 3 windows, the weakest right answer
    210); N2 and N3 hold on the registered fresh seeds 2067 and 2068
    and on the prompt's 2080 and 2081 (0491). Finer places raise the
    strongest right detection on most queries at NAS scale (1,955 of
    2,700 seen), but on seed 2031 the weakest right answer fell and the
    class (iii) pair rose; `refined` left the tree again (its code in
    `f994921`), the refined stores stay on disk for the user (0493).
    *Session 108 (0485-0487):* "A58 or T3-44", T3's setting fixed
    from seen data at ceil(38 x 38 / 33) (the strongest detection of
    no known relation seen, 38, times the last jump of that maximum),
    met its registration on fresh sweeps 2074 and 2075 at both sizes,
    `robust` 2076 and mixes 2077 for both profiles: no detection of no
    known relation confident, none of A58's answers lost, +83 and +112
    `robust` answers (bar +40); on UnmixDB (seen) +94 and +127 whole
    plays, no wrong entry. It is the candidate statement of the rule in
    `docs/calibration.md`; not built into the harness.
    *Session 109 (0510-0514):* fresh sweep seeds renew excerpts, not
    recordings: 125 of the last fresh sweeps' 131 clusters had served
    in rule development, and 6 had not (the adviser's count,
    reproduced; the query ledger, `scripts/analysis/query_ledger.py`,
    listed 485 exposed clusters before this session and 1,084 after
    it). A registered NAS-scale panel of 540 recordings never
    used as queries (`invariant-nas panel`): on 80 present recordings
    the union gains 30 damaged answers over A58 in 27 clusters and 14
    over the rule of 50, none lost (P1-P4 hold); on 400 absent
    recordings R50, A58 and the union each make another file confident
    for 3 recordings, the ladder (no bar) for 2 (same-titled rips, a
    bootleg, a version, with no qualifying verdict), so A1 fails for
    R50, A58 and the union alike and no zero-event bound follows; the
    union adds no absent-arm detection over A58. The ladder answers
    every 1 kHz high-pass query, the union 44 of 160. Secondary (0514): under
    quota 40 the union gains 70 damaged answers over A58 (51 clusters)
    and adds 3 absent-arm detections over A58, all of two of the same
    pairs; version 1 on 0.80..1.30 changes no confident detection.
    *Session 110 (0520-0523):* the two engines' agreement on file and
    timing (G: a version 1 detection of 50 hits in 3 windows and a
    ladder detection of 60 hits on the same file, 10 s shared, positions
    within 0.100 s at both ends), tested to disprove it after an outside
    review. Its replay on UnmixDB reproduces exactly (2,838 whole plays
    against J's 2,379), but on the controls "J or G" accepts related
    versions J does not: The Nine's Evol Intent VIP on 9 queries of NAS
    sweep 2031 (ends within 0.017 s) and 297 acceptances of related files
    on the shared panels (against clause A there); G ends (0523). None of
    the measured position and speed differences separates related from
    right files (0522); `--positions` (opt-in) and
    `scripts/analysis/agreement.py` stay. On UnmixDB 89% of version 1's
    gains over the ladder lie in the quarter of the audio where the
    ladder holds a detection of 60 hits or more below confidence
    (coverage only).
    *Session 111 (0530-0534):* the search made cheaper with every line,
    chain and detection unchanged. A profile by stage (opt-in probes,
    the cargo feature `search-profile`) put 67-73% of a NAS-scale
    query's search in the line fit and 11-18% in sorting a window's
    hits; two thirds of the hits (default range) agreed with no slope
    and 99% of the clusters scored held fewer than 3 hits (0530). Three
    cuts, each giving the base's reports and chain lines on every seen
    panel, the kept build also on the fresh seed 2120 at NAS scale
    (0532, 0534): a span table, so that no hit is made of a posting no
    slope admits; no scoring of a cluster that cannot win; each slope's
    hits listed once. Version 1 over 0.80..1.30 on one thread: median
    0.99 s per 30 s query against the base's 3.00 s (two A B B A blocks,
    the machine shared); the default range 0.60 s against 2.06 s, quota
    40 1.33 s against 4.67 s; peak memory unchanged (0534). The hash's
    time-order bit is set exactly when the ratio's level is at most 31,
    so a hash holds at most 24 bits (0531). A pitch band chosen by
    support would hold more hits in about 5% of the lines and move one
    detection across the rule at NAS scale, a copy of the right
    recording (0533). Next for the search: nothing the rule work needs;
    two cuts that keep every answer (a radix sort by asset, each hit's
    run of slopes) and the changes that would alter results are listed
    in the design note's section 21.
    *Session 112 (0540-0542):* the union in the harness, opt-in, as
    `--invariant-rule a58-or-t3-44` (the counted windows in the
    evidence, `counted` in the reports under it); the replay of session
    108's fresh runs gives its detections, levels and totals exactly,
    and with the setting off step 1's code wrote reports equal to the
    base build's apart from timings. Invariant reports record how they
    were made (profile, rule, quota, speeds, playback, and the panel: a
    file with its SHA-256, or a set by name), and a design without a rule of its own needs
    `--invariant-rule`. The scoring scripts of sessions 96-108 moved to
    `scripts/analysis/` with key joins, reproducing every earlier
    total. The outside review's count of the union's cost reproduces
    from saved chains: related versions named on 159 and 124 of 419
    shared-panel queries, against 147 and 87 under the own rules and
    120 and 65 under A58, all of the increase T3-44's.
    *Session 113 (0550-0555):* a second search limited to stretches
    chosen from the ladder's report (`--stretches`, opt-in): S1 (the
    ladder's detections of 60 hits or more below confidence) and S2
    (everything its confident detections leave), padded 10 s. No gain
    of the full search lay mostly under a confident ladder play, so S2
    kept all 680 measured (UnmixDB 539, fresh mixes 1, edge speeds 140)
    for 3-86% of the postings by how much the ladder leaves; S1 kept
    479 of 492 UnmixDB gains within 0.92-1.08 (485 of 539 in all, 25%
    of the postings) but 49 of 140 past 8%. The registered bars held on fresh
    seed 2130, F1 on one gain. No schedule accepted a file the full
    search did not.

    *Session 114 (0560-0562):* on 100 recordings never used as queries
    at NAS scale, against a ladder of the same range: the invariant
    engine wins under a 2% pitch ride (+70 points), pink noise at 0 dB
    (+22) and equal-level beatmatched blends (+12.5, the one reversed
    prediction), is level on control, key lock inside 8% and blends at
    -6 dB, and loses every needle skip the ladder answers (-36). Beyond
    8% the ladder with 55 extra rungs (0.70..1.30, 302 rungs) answers
    as many plays as version 1 on 0.80..1.30 (776 against 775 of 800)
    at 2.6 times its search time per query (version 1 timed before
    session 111's cuts, about three times faster), and on the pitch ride,
    noise and blends it answers what the default ladder answers.
    Version 1 makes 20 confident detections of unresolved files inside
    the range against the ladder's 4 (4 shared), in 3 clusters. The
    record supports a second stage for named conditions, untested
    (design note 24).
    2026-12-17: on 30 s excerpts; session 127 repeated them for R,
    and at 60 s only noise met the registered lead (0691, design
    note 43).
    *Session 115 (0570-0574):* refined event points registered again
    on 500 new recordings under the union at quota 40: +97 damaged
    answers (+91 at the half-bin speed), no clean loss, no new related
    version, but 8 new unresolved query-file pairs (bar 0), on
    relations the base also reports (it drops 10; a one-sided bar,
    0574); +83 at quota 20 (0573). The code left the tree again; the
    stores stay for a joint registration with pooled-3 (design note
    25).
    *Session 116 (0580-0583):* pooling two segments of lines across one
    break (`breaks.py` over `--break-lines`, offline) held every
    registered bar on 423 new recordings at quota 40: 95 of 100 midpoint
    needle skips (U 0, the ladder 25), 94 long cue jumps, 77 loops, no
    answer lost, no file U does not name on the recording's control,
    and 37 relatives-arm query-file pairs of files the base names
    there. A grid of windows moved 5 s (`--second-grid`) answers the
    skips near either end but failed its error bar by one relative per
    configuration (design note 26). Session 119 decides whether pooling
    enters the composition under its stricter count. Session 124
    (2026-12-16): with the same pooling for the ladder, the ladder
    answers 145 of 150 seen midpoint skips, and on cuts placed at random
    it leads (364 of 400 against 245; 0662-0663).
    *Session 117 (0590-0591):* at quota 40 the high-pass loses its true
    hits before the quota (half the candidates lose their anchor, a
    quarter the choice of partners; the quota keeps 3.27 of 3.78 that
    hash alike), so an index of every candidate gives only 1.16 times
    the true hits and no re-ranking can add more. An upper zone for
    partners (+7.6% under the high-pass) and a reserve of 8 upper slots
    (+1.1%) failed the registered +15% and left the tree (commit
    `42ee611`); the screening's decomposition, the bass kill and the
    low-pass stay in `event-survival --before-quota`, and four filtered conditions in
    the panel command. Re-ranking the same candidates has about 16% headroom
    under the high-pass; untested directions are more candidates above
    the filter, from steadier top-octave points or a band above 3.5 kHz
    (design note 27).
    *Session 118 (0600-0605):* the invariant engine run first, the
    ladder searching inside its counted runs only the rungs near its
    confident answers, every rung elsewhere and where a named file was
    not confirmed (`--rung-schedule`, opt-in, removed after the run;
    `bb5ae19`). The ladder kept every confident play (806 on the
    development mixes at NAS scale and at 262 tracks and on 64 new
    mixes), at least 99.77% of the seconds and added nothing, but by the
    registered charge the cascade's search cost 75.8% of the ladder's
    at NAS scale (version
    1, quota 20: 61%), failing the registered 75% and the session's 50%
    (design note 28).
    *Session 119 (0610-0616):* pooling (116) and A40 or T3-36 (122),
    the two changes whose bars had passed, composed on quota 40, with
    pooling in the harness as `--pool-breaks` (identical to the script
    on 183,134 decisions; 0612). Registered and run once on 485 new
    recordings at NAS scale beside quota 40 under the union, version 1
    and the ladder: 483 answers gained, none lost, 1,580 of 2,100
    present-arm queries against the ladder's 1,394 (the three midpoint
    breaks give +215; without them C trails by 29, and the panel's
    weights say nothing about ordinary mixes). Every bar held but K4,
    which failed as registered on one new pooled detection, Concord
    Dawn - Morning Light named as its ChaseR Bootleg, with no record of
    shared audio; the base names the same pair on another condition.
    The rule alone made no such pair. Taking the candidate's confident
    answers first and leaving the rest to the ladder would answer 1,813
    of 2,100, for an estimated 31.5-56% of the ladder's search (0615).
    Design note 29. Session 124 (2026-12-16): with the same pooling for
    both engines the ladder leads across breaks (364 of 400 against 245;
    0662-0663), so the +215 is the pooling's.
    2026-12-17: the damaged leads are on 30 s excerpts; at 60 s the
    ladder answers every ride and is level under clipping and the
    blends (0691, design note 43).
    *Session 120 (0620-0623):* a second pass that takes a confident
    detection's stored event points out of the query and forms the
    triplets again: at true places it would raise a blend's quieter
    record by 18-51% in true hits (0620), but on 427 new recordings at
    NAS scale, under the base, it found both records in 4 more of 200
    equal-level blends (bar 8) and 6 of 600 (bar 10), with no
    first-pass change and no wrong or related detection (0622). Failed;
    the code left the tree (`3cb5bbe`). Under version 1, the secondary,
    it passed (14 and 23), and version 1's first pass finds more of
    each blend than the base's. Design note 30.
    *Session 121 (0630-0636):* upper event points are lost to the
    grid's phase: half a step off the reference's grid the top octave
    loses 31% of its points (on the grid 2%), beaten in their tile by
    near-equal peaks. Each step's energy as the largest of three
    analyses (`pooled-3`) gave +45% and +49% true hits under the
    high-pass on two sets of 24 recordings, and under the 262-track
    protocol +53 `robust` answers (union) with nothing wrong, but named
    a related version on 103 shared-panel queries against the base's 87
    (bar 92) and failed. In a fifth of the NAS collection it answered
    64 more damaged queries but failed on one unresolved relative and on
    strangers' hits rising faster than the right answers'. It left the
    tree (commit `9cc08eb`); `event-survival --lost-points` and
    `invariant-nas --collection-files` stay (design note 31). Session
    123's merge keeps the front ends, opt-in, for the NAS store of
    refined places on pooled-3, which is built and read with them.
    *Session 122 (0640-0644):* the rule derived again after the
    listening of 2026-12-15, which made Bullet Time and The Nine (the
    source of T3-44 and of the two-window rejection) group (c). The
    strongest strangers with no record of shared audio: version 1 42
    scaled hits in T3, quota 40 28 (56 hits): strangers do not double
    with the quota. Quota 40 under A40 or T3-36 (80 hits in 3 windows,
    or 3 windows of 10 hits summing to 72) met every registered bar on
    777 recordings, 772 never queried (+61 damaged answers over the union in 50
    clusters, none lost, relatives +10, all on the relatives arm) and
    passes version 1 there (676 against 659 of 1,050). Version 1 keeps
    the union; strangers whose titles name no relation reach 41-42
    against its 44 (design note 32).
    *Session 123 (0650-0655):* refined places on pooled-3's energies
    compose almost multiplicatively in true hits (+43.6% at the half-bin
    speeds, +59.5% under the high-pass against the base; 0.96 and 0.97 of
    the product's gain), but the registered screening failed on the 2 kHz
    low-pass, pooled-3's own loss (0651); at 262 tracks the pair answers
    24 more `robust` queries than pooled-3 with no error added or dropped
    (0652). A store of refined places serves a whole profile with
    identical results (`--invariant-refined-records`, 0653), so the next
    NAS store should hold refined pooled places (decisions queue item
    17); the NAS registration is in 0655. At the base's count of related
    versions named (87, matched at or below), pooled-3's overall gain is
    a lower threshold (`robust` -12, the NAS panel -18) and under the
    high-pass a better separation (+14, +21; 0656), so 0655's
    registration derives each front end's rule from seen data first.
    *Session 124 (0660-0663):* the same pooling across one break given
    to the ladder over its first-pass lines (`--ladder-lines`; lines of
    20 hits, sides of 80, total 240), on cuts placed at random: on 224
    new recordings it met every bar (+57 of 400 breaks, 307 to 364,
    nothing lost, no new file), and the invariant engine with the same
    pooling answers 245. The gain across breaks is the pooling's, not the
    invariant hashes' (design note 34).
    *Session 125 (0670-0674):* the ladder's pooling on the material the
    rules let us search: on the three development mixes at NAS scale
    every qualifying pair overlaps a play the ladder names, and
    pooling adds nothing there; on the shared panels it failed its error
    bar (13 occurrences of other Fire remixes at 242-272 hits, files the
    ladder names on other queries of the same scenarios, 0673);
    on generated mixes one break never cost the ladder a play of 2
    minutes or more (0 of 386). Product code is not recommended; the
    protocol for released sets is in 0674 (design note 35).
    *Session 126 (0680-0683):* refined places on pooled-3, on their NAS
    store, against the research base R under a rule derived at R's count
    of related versions (R's own rule; 175 of 419 against 181): on 200
    new present recordings +150 answers (1,704 to 1,854; +75 under the
    high-pass, +74 other damage; 30 s excerpts), every bar met, no new
    recording-file pair on the absent arm, wall time and memory similar
    on a shared machine; the analysis costs about three times version
    0's in a synthetic probe. The pair is the next research front end
    (decisions queue items 12 and 17; design note 36).
    *Session 127 (0690-0694):* the same 120 new recordings played 30,
    60 and 90 s, every play cut from one render: R's lead over the
    ladder survives at 60 s on noise at 0 dB alone (44 against 9 of 120);
    at a minute the ladder answers every ride and is level or ahead under
    clipping and blends, and on riding mixes both find every play
    (design note 37; decisions queue item 19).
    *Session 128 (0700-0705):* where R and the ladder first lose an
    answer: on broadcast, clipping and blends, linked chains short of the
    rule's total, never lines that fail to link (0701); broadcast's cost
    is its fast compressor, at the anchors, where a lower rule would not be
    safe (0702); short
    plays are lost to the grid's windows, and a second grid
    (`--second-grid`) turns R's deficit of 8 short plays into a lead of 2
    on seen recordings, with no wrong entry (0703, 0704); on UnmixDB's
    open half R finds 2,795 audible whole plays, the ladder 2,368, no
    wrong entry (0705).
    *Session 129 (0710-0713):* the second grid given to both engines
    (the ladder by a 5 s silent lead, `--ladder-second-grid`,
    `--scan-lead`) passed its registration on new recordings for each:
    +141 of 900 brief plays for the ladder, +136 for R, nothing lost, no
    confident group (d) detection on the absent arm, one unresolved pair
    each on seen recordings (0712). Given the same grid the ladder finds
    63 brief plays R misses and R 2: R's lead in 0704 came with the
    grid; short plays with faded edges remain R's weakness (design note
    39).
    *Session 130 (0720-0724):* the three development mixes cut into
    pieces of 10-90 s and searched one at a time at NAS scale
    (`invariant-nas pieces`): at 30 s R answers 185 of 196 one-track
    pieces and the ladder 163 (+11.2 [+5.0, +18.1], registered), 161
    against 160 of 161 at 60 s, none confident at 10-20 s, no confident
    group (d) file. The lead is the rule's (the ladder's misses hold the
    right file at 91-239 hits); R's search costs 0.32 of the ladder's
    (design note 40).
    *Session 131 (0730-0735):* the pair, frozen, on the night's other
    tests beside R and the ladder: at 60 s it leads the ladder under
    heavy noise only (1 of 6, as R); it meets the criterion for closing R's high-pass deficit
    (118 against 120) but not broadcast's (108 against 119); real pieces
    of 30 s +9.7 points over the ladder, level with R; whole mixes level
    (generated short plays 127 against R's 122 and the ladder's 141);
    UnmixDB 2,835 against R's 2,795 and the ladder's 2,368; one unresolved VIP
    pair (as R) and documented relatives named. The front end improves R at short damaged audio and does
    not change what the engine is good for (design note 41).
    *Session 132 (0740-0743):* both engines at an equal count of related
    versions named on the shared panels (the ladder at 131 hits, R
    raised by 21 hits): with the ladder at 131 and R at its own rule,
    R's 30 s lead becomes -2.2 [-5.8, +1.5] on session 127's panel and
    -1.5 on the real-mix pieces; with R raised, +5.1 and +8.7. The ride
    and heavy noise survive both points. On the absent arms the lowered
    ladder names, read post hoc by names, an unrelated recording above
    its rule (design note 42; decisions queue item 20).
    *Session 133:* the night's branches merged; design note 43 says
    where the engine stands: a lead on plays of a minute under heavy
    noise only; most gains on the controlled panels at 30 s, mostly the
    rule's cost in related versions; a gain on UnmixDB's short plays at
    the engines' own rules; short plays with faded edges still a
    weakness; on the NAS-scale pieces a search a third of the ladder's.
    *Session 134 (0760-0763):* the second grid's cost on the shared
    panels is 4 related queries of 419 for the ladder (105 to 109) and
    16 for R; matched under that cost the ladder at 187 hits finds 637 of
    0712's 900 brief plays, the grid 777 (+15.6 [+13.3, +17.8],
    registered: favours the grid). A lower threshold buys 1 short play
    (636-637 from 60 to 280 hits); the grid keeps the stranger margin
    (design note 44; decisions queue items 1 and 20).
    *Session 135 (0770-0773):* 3,000 new recordings left out of the
    index, one 30 s control excerpt each (996 also blended), both
    engines with and without their second grids: group (d2) detections
    on 7 recordings at the ladder's 100 hits, 5 at 131-155, 1 at 240 (2
    with the second grid), R 3 at its rule. Read by name, the strongest
    apparently unrelated file is at 216 hits (230 with the second grid)
    for the ladder and level 79 for R: no room for a second ladder level
    near 131-160, and R's rule is crossed once (design note 45).
    *Session 138 (0800-0805):* risk curves from saved reports of six
    NAS-scale panels (19,406 queries split by family hash; rules chosen
    on development, read on test, retrospective): at the most lenient
    registered budget (4 related, 0.5 other wrong names per hour) the
    ladder leads at 30 s (-9.5 [-12.7, -5.8], mostly break conditions of
    s119 and s124; post hoc +1.7 without them) and the engines tie at 60 s
    (-0.2 [-2.8, +4.7]); by condition R leads under rides (and heavy
    noise at strict budgets). A blind
    pack of 58 strongest wrong names waits for the ear (design note 46).
    Next: the user's decision on the engine's future (decisions queue
    item 19); the user's decisions on quota 40, the wider range and the
    union as a default (decisions queue items 12, 13 and 14; session
    119: quota 40 under A40 or T3-36 as the next research base, opt-in,
    0616); whether pooling joins it (item 16); the Morning Light pair of
    0613 by ear; the
    user's decision on a product use of session 107's joint rule
    (0505) or of a second stage over S2 (0555); a second registration of the union that bounds related
    versions named on unseen panels and tests its margin at NAS scale
    (0487, 0542); the Bullet Time pair by ear (0493); the six pairs of
    0512's five entries by ear, then a second absent panel from the
    ledger's unexposed clusters with those verdicts applied (0513); the three pairs of 0561's
    group (d) by ear (0561); the second pass of session 120 (`3cb5bbe`)
    registered again under version 1 on fresh recordings (0622). For steadier upper points
    (session 121): a rule fixed above the base's for the pooled front
    end, registered on data of its own, and 0636's panel at full size on
    session 123's store of refined places on the pooled analysis
    (`work/invariant/peaks-nas-pooled-3-refined`); the
    ladder's pooling on real mixes before the user's decision on it
    (decisions queue item 18, 0663).

Demoted until new evidence addresses their recorded failures: another
general harmonic or band-dynamics verifier, a global stereo-power front
end, wider fan-out, a large Panako run, and further search-speed work
("Where search time goes": 24 s per hour-long mix at NAS scale is far
inside the brief's bound; reopen only if `--under`'s default needs it).
"A confidence statistic for shared material" waits on queue item 7.

## Library and storage

- **Search memory at scale.** *Open; not in the active queue.* Next:
  16-byte hits and sorting the lines without a half-size copy would take
  off about 1.2 GB at 26,462 assets with identical detections; not done.
  Facts: since session 12 a hit is found as 8 bytes and grouped as 16; at
  33,596 records the 2003 mix peaked at 4.8 GB, the index 3.8 GB of it.
  Evidence: 0029, 0063, 0086.
- **On-disk index.** *Done (ADR 0011; the harness's saved index, ADR
  0014); compression open.* Next: compression needs `u64` byte offsets
  past 4.29 GB (ADR 0011); it would also shrink the two NAS index files
  on the local disk (the CLI's and the harness's). Evidence: 0087.
- **More than 65,536 assets.** *First step done (ADR 0010); the rest
  blocked on a larger library.* A posting holds 16 frame bits and 16
  asset bits: 65,536 assets, tracks up to 17:28 (default limit 17:00).
  At 65,536 assets of the NAS mean length the index would hold about
  1.84 billion postings, 7.4 GB in memory, before the search's own
  memory, so memory may call for loading shards one at a time before
  addressing does. Next: past 65,536 assets, shard by asset range (ADR
  0007, option A); shards do not reduce the work or the chances of a
  false match. Decide collection boundaries from evidence (drum & bass
  alone, hardcore alone, their union: false candidates, missed
  cross-genre matches and cost, with one confidence rule; ADR 0007,
  measurement 3). Searched shard by shard, the fullest 1% of posting
  lists must still be chosen over the whole searched library. Evidence:
  0063; ADR 0007.
- **Library identity and relocation.** *Done (ADR 0012); open points on
  a NAS.* Open: indexing throughput, slow `stat` calls and reconnects on
  a NAS; the two risks of reaching the NAS from Linux (ADR 0020), checked
  with `scripts/analysis/store_identity.py`: names stored decomposed
  (NFD) by the Mac that Linux lists precomposed would be indexed again
  under new names, and verdicts, manifest references and ignore patterns
  naming them would not match (a fix needs an ADR and a way to find the
  existing records); modification times of another precision would make
  up to 32,000 records (84%) look out of date. State unclear here:
  session 32's notes (`docs/history/session-notes-01-39.md`, "Session
  32") record the Linux index run (the same 40,683 records as the Mac's,
  160 equal only after NFC; NFD paths in
  `docs/panels/recall-seed-2026.json` and
  `docs/experiments/data/0129-second-panel-development.json`, so a
  `recall` run on Linux would not find that panel file's record); the
  roadmap's text did not record whether that closes the two risks.
- **Files that vanish while the library is listed.** *Done (ADR 0015);
  one open point.* Open: a share that drops and comes back between a
  vanished entry and the root check gives that run a partial library
  (the warning says so); comparing the root's device before and after
  would catch a root that is itself a mount point left behind empty.
- **A share that hangs.** *Done for FFmpeg and FFprobe (ADR 0018); open
  for the rest.* Open: listing the library, reading a file's size and
  modification time, and opening the recording still block on a hung
  share; with a share that never answers again, every remaining file of
  an `index` run waits two minutes on each worker (stopping a run after
  many stalls in a row would be a separate decision).
- **Library ignore file.** *Done (ADR 0009); open points.* Facts: the NAS
  store holds 40,666 records (revision `0bd3f0c23fabc698`), the NAS-scale
  baseline is `session-75-linux-nas` (0278); DJ sets indexed as tracks
  are left out since 2026-10-31, while uploads cut from DJ sets stay in
  the library by the user's decision. Prunes: sessions 52 (0231), 64
  (0254) and 75 (0278), each with no scored result changed. Open in the
  item's text (not rechecked in session 76): `2002 - CPT003 - Kemal vs.
  Rob F & Impulse - 256` (notes "Mixed-CD tracks in the library") is
  not listed. The clusters' verdict links leave out ignored files since
  session 10 ("More development mixes", step 2, in the history). 0065
  listed 33 folders with at least 75% joined boundaries as a listening
  list (`work/s9/mixed-cd-candidates.tsv`); session 10's notes record
  which of them became ignore patterns.

## Reports and command line

- **Time without a confident match.** *Open, done with open points:
  printing done (ADR 0023, 0024); the recurring-passages pilot open.* `identify` prints gaps of 45 s or
  more as "ID - ID" lines with a range of tracks from the gap matched
  against itself (`gunfinger_core::repeats`); the covered time is
  computed once, in `gaps::uncovered`. What is left belongs elsewhere:
  records sharing material, pitch rides (0166) and a gap holding no
  missed track, which the estimate cannot tell from one that does. The
  pilot of recurring passages across mixes (`gunfinger-eval passages`,
  0267-0268) found 192 of 312 recurring passages (whole mixes: 266) and
  linked no unrelated records; the product's ladder reaches none beyond
  12% relative speed; not a product change; a next step would search
  whole mixes and measure archive-scale cost. Novelty segmentation comes
  only if counting stays out of reach. Evidence: 0159-0166, 0234, 0235;
  `docs/research/2026-10-20-unidentified-gaps.md`,
  `docs/research/2026-10-21-printing-gaps.md`.
- **Possible plays inside a confident play of another recording.**
  *Done (ADR 0019); `identify --under` measured and undecided (ADR 0025,
  Proposed).* Open: whether the tracklist prints a marked play is ours
  to decide, with an ADR (R1, whether the two files share an alignment
  of 60 hits or more by `pair`, printed every record playing under an
  unrelated partner and let in no shared material, 0215-0218). `--under` gains 39 right
  entries and no wrong one on generated double drops and changes nothing
  on the development mixes, at 1.85-2.01 times `identify`'s time at NAS
  scale (about 17 s per hour of mix) and about 2.4 GiB more peak memory
  since session 79's fixes (the fourth drop rule, masks on the workers).
  Caveat: in session 65, with
  another rip as the reference, the residual once made a known related
  version of the masked record confident at NAS scale; a product
  version needed a rule for related versions (session 70). Next:
  decisions queue item 2, after one real double drop with a known
  tracklist. Evidence: 0107, 0215-0218, 0255-0258, 0269-0275,
  0281-0284; notes "Session 72", "Session 73", "Session 79", "Session 80".
  Session 80's harder generated cases printed no unrelated title; the
  bar failed with a mistaken foreground through 2 related versions (0284).

## Matching

- **A minimum span instead of 3 windows.** *Decided 2026-12-20 as an
  option: `identify --window-rule shifted` (ADR 0028, accepted, off by
  default); the default and a two-window clause stay open (decisions
  queue item 1).* No variant meets the fair test's
  F and the grid criterion together. On the grid, B(15) makes 800 of 960
  queries confident with 0 flips, against 693 with 30 today (0136-0142).
  Facts: on session 28's
  brief plays at NAS scale, 15 s plays are confident 504 of 522 times
  under B(15) (200 hits over at least 15 s of supported time), 519 under
  A(10) and B(10), against 228 today. Under library perturbations
  (0285, 0287) no confident answer changes today, because short plays
  near the rule fail on windows; a 10-20 s play's true detection moves
  by 5% or more 6-7 times as often as a longer play's. On the fair
  shared-material test (0146-0148) B(15) fails F1 by 6 of 168 wrong
  answers, all from three 20 s passages placed exactly on a window border, where today's rule
  names the same wrong files at 8-9 of their other positions; A(20) and
  B(20) meet F but name fewer brief plays; A(10) fails F1 by 9. Next:
  active queue item 5 (placement-aware scoring, the rule frozen, one
  confirmation on the shared panels' validation halves, a new ADR); the
  hit threshold stays fixed to isolate the change. Evidence: 0020, 0047,
  0057, 0136-0142, 0146-0148, 0285-0287; the variant worktree `s29-span`
  (never merged). Session 129: a second grid of windows (each query
  searched again with its windows 5 s earlier, the rule unchanged) is a
  third answer: on new recordings it adds 141 of 900 brief plays of
  15-25 s to the ladder with no confident group (d) detection on the
  absent arm and one unresolved pair on seen recordings (0712); B(15)
  read as 240 hits over a 15 s query span accepts 599 against its 777.
  Session 142 (0830-0834): the fair shared-material test on the
  development halves with the product's option (`identify
  --shifted-windows`) at 262 tracks: 169 to 179 wrong result-file pairs
  over 1,120 results, all related versions already named at other
  offsets, no new passage or pair, the played recording in 47 more
  results; no confident answer flips under
  0285's library changes; recommended: merge opt-in. Session 139: the
  product's two grids (`identify --shifted-windows`) share one first
  pass with every report checked unchanged; the option costs 1.11 times
  the search at 262 tracks and 1.80 at NAS scale (2.0 before; one mix
  at 4 jobs, the NAS figure under the lighter of two loads; 0810-0812);
  a further saving would group each window's hits once for both grids
  (ADR 0027, "Cost"). Session 137 (0790-0795):
  on fixed evidence the second grid's gain is almost all its second
  decision (L2r, one search, nearly the same recall at 106 related
  versions); V3 at 200 finds 22 points more fresh plays of 11.0-25 s at
  an equal cost (registered) but names files sharing no artist or title
  with absent recordings; W2 at 240 is the next candidate for the
  shared-passage test (session 148).
  Session 148 (0900-0909, branch
  `s148-window-vote`, ADR 0028 proposed): `identify --window-rule
  shifted` takes the second grid's decision on one search's hits (240
  hits in 3 windows of either grid): 175 wrong pairs on the shared
  panels against the second grid's 179, as many plays (778 and 2,897
  against 776 and 2,894), nothing named beyond today's rule on 3,000
  absent recordings, no
  measurable added search time; `two-windows` and `overlapping` find a
  quarter more of the fresh short plays but fail the shared-material bars; V3 at 200
  names files on 6 of 3,000 absent recordings. Recommended: `shifted`
  in place of `--shifted-windows`, opt-in. Next: the user's decision
  (decisions queue item 1), then ADR 0027's missing steps for the rule
  chosen. Session 151 (0920-0923): registered on 3,000 new absent
  recordings, `shifted` names nothing beyond today's rule (bound
  0.10%), the second search 2, overlapping at 200 3, at 242 1; the
  product's count equals the replay. Session 153 (0940-0942):
  registered plays of 1,400 new recordings with a relative by name, at
  random passages: `shifted` 2,623 of 4,200 plays, the second search
  2,624; no play newly wrong with the recording indexed; a relative
  named on only 6 recordings, so the shared-passage readings were not
  tested. Next for `shifted`: a shared-passage panel of passages known
  to be shared. Session 155 (0960-0962, exploratory replay): "`shifted`
  or 380 hits in 2 windows" meets the shared-panel bars on the seen
  halves and finds 252 of 1,400 plays of 10 s (two windows at 240:
  1,134), but 380 is fitted and the wrong versions' hits overlap true
  10 s plays'; testable only on the validation halves (beside `shifted`) or a new panel of measured shared passages.
  Session 156 (0970-0971): `--shifted-windows` (ADR 0027, superseded),
  the product's values `two-windows` and `overlapping` and the shared
  first pass for two grids left the product (held in `bba93940`); the
  harness keeps its window options for the committed experiments.
  Next: the validation halves for `shifted`, if the user releases them,
  or a real mix with short plays the default misses.
- **Speed that wanders within a play.** *Done for pitch rides (ADR 0021,
  0232); open: wander within one side and rides inside short plays.*
  `SpansAtSpeed(0.006)` (the harness's opt-in was `--apart-in-speed
  0.006`) keeps both sides of a ride (the old rule is
  `--overlap-by-spans`); against shared material it relies on the
  240-hit rule's margin, not on its speed condition (session 45), and
  related versions' second alignments reached at most 55, 44 and 67
  hits in the panels, drops and ridden mixes (session 57). Open: `--speed-per-stretch` (opt-in; Star
  Trails +11% hits, no measurable CPU, 0032) is adopted only if a real
  play near the 240-hit rule needs it; rides inside short plays are a
  question for the window condition (0180: a ride from 2% in the middle
  of a 30 s excerpt costs recall); `--overlap-by-chains` (0178) is not
  adopted and would need an ADR superseding ADR 0008's consequence for
  overlapping parts. The second pass's fits (`--second-pass-fit`,
  0251-0253) were not adopted; the bounded fit for short chains only
  (`--second-pass-fit iterated-short`, 0286) removes most of a short
  chain's speed movement under perturbations but changes no confident
  answer there and lifts calibrate's strongest false at 262 tracks from
  100 to 107: not adopted
  (`docs/research/2026-10-30-second-pass-fit-decision.md`). `pair
  --fine-rungs` follows copies that drift against each other (0219,
  0220). Evidence: 0022, 0024, 0032, 0166, 0175-0180, 0209-0211, 0219,
  0232, 0236-0240, 0251-0253, 0285-0286;
  `docs/research/2026-10-22-pitch-rides-decision.md`.
- **The edge of the ladder.** *Measured and undecided; the targeted
  variant built and measured (session 84), not passed.* Facts: recall
  holds to about 9% of relative speed against the remaining copy; each
  extra rung pair moves the reach by 0.4% for 4.3-5.3% more search CPU
  over the whole query; for a deck at ±5%, copies with no other copy in
  reach fall from 29 to 19, 7, 3 and 1 with 1, 2, 3 and 5 extra rung
  pairs. One rip near -8% (Siren Bass's upload) loses its confident
  answer under every wider ladder (0251, 0252). The same rungs searched
  only over the gaps (`--gap-rungs`, 0292) give the wider ladders'
  sweep recall, plus the Siren Bass answer they lose, and cost
  ×1.000-1.003 on the development mixes at NAS scale (L1
  ×1.045-1.047); T1
  fails G3 at NAS scale (generated edge mixes: 50 of 92 edge plays
  against L1's 56, the losses mostly returning plays whose time a
  confident play of the same file covers), and T2 adds the Cool Rock
  bootleg answer. Next: a covered time from confident segments only (or
  a play's own alignment), registered on new generated mixes; then the
  decision (ours). Evidence: 0033, 0059, 0219, 0226-0230, 0251, 0252,
  0292; `docs/research/2026-10-25-ladder-edge-decision.md`.
- **Peaks across frequency bands.** *Measured and undecided: neither
  variant passed its registration (session 83; decisions queue item
  10).* Under the default matcher at 262 tracks both of 0034's variants
  keep every answer with no wrong confident answer and raise the
  development mixes' true hits (a: 9% fewer postings, Stakka +32%; b: 6%
  more, +39%), but neither gains the registered 2 points on recall's
  damaged sets (a +0.38, b +1.21); a loses `robust`'s equal-level
  blends (31 → 23 and 28 → 21 confident; 1,932 overall against 1,938),
  and b strengthens shared material on the second shared panel. Next: the user's choice between
  closing it and a revised registration (variant b at NAS scale in a
  scratch store); no NAS re-extraction without that. Evidence: 0034,
  0207, 0290, 0291; brief 83.
- **Detection boundaries.** *Open; not in the active queue.* Facts:
  boundaries are the first and last aligned hit; crossfade edges lie a
  median 2.7 s inside the truth (0020); `--trim-ends` cost 2.6 s of true
  play per second removed (0031); at a pitch ride the second pass moves
  both sides' facing ends a median 4 s into the ramp (0175). Per-second
  scoring (`gunfinger-eval seconds`, 0139) measures boundary accuracy.
  Evidence: 0008, 0020, 0030, 0031, 0139, 0175.
- **Where search time goes.** *Demoted (the active queue): 24 s per
  hour-long mix at NAS scale; reopen only if `--under`'s default needs
  it.* Facts (0214): the analysis is 13-15% of the first pass,
  grouping 40-46%. Measured and not kept or not adopted: integer phases
  (0108), narrower hits and grouping straight from the lists
  (0171-0173), the scatter variants (0200, 0202), the sketch before
  grouping (0243, 0244). Open: FFT lengths with small prime factors
  (0109) change peaks and output; part 1 of their retrieval study
  failed two criteria (0119), part 2 needs harness work, then timing,
  and adoption is ours. A first `index` is 86% FFmpeg's decoding and
  resampling (0099), whose options are fixed. Workers: at 16 workers
  NAS-scale scans took about 30% less time than at 32 (0158), but with
  the two `take_part` changes in master 32 workers are faster than 16
  (0167, 0169: 37.9 s against 45.3 s), so the old text concluded the
  default need not change; decisions queue item 9 still cites 0158.
  Evidence: 0028, 0075, 0080-0088, 0093, 0096-0099, 0103, 0108-0109,
  0113, 0117, 0119, 0158, 0167-0173, 0189-0193, 0199-0205, 0212-0214,
  0243-0244; `docs/research/2026-10-14-matching-proposals.md`,
  `docs/research/2026-10-21-low-bandwidth-search.md`.
- **Behaviour at scale.** *Blocked on a larger library.* Facts (session
  57, 0239, at 40,678 records): calibrate over seeds 2026-2029 and the
  Stakka scans gives weakest identifying 675, strongest false 282, 7
  false accepted (all Cool Rock Stuff; decisions queue item 5), 365
  false candidates at 30 hits or more. Next, at each new size:
  recalibrate (`docs/calibration.md`, "After indexing more tracks"),
  repeat the related-recordings census (0015, 0023) and check whether
  two different recordings reach the confident rule. The new tracks must
  include jungle, hardcore, remixes, versions and producer catalogues
  that reuse material. Evidence: 0012, 0049-0052, 0222-0224, 0233, 0239.
- **The filter and famous breaks.** *Open; measured stable under copies.* Facts: copies of records do not move candidates or answers
  (0222-0225); a candidate's evidence depends on the filter through the
  speed and span the second pass starts from (0242, expected under ADR
  0014); a famous break lines up with up to 403 of the NAS library's
  files, and its holders lose more hits to the filter (0276-0277). How
  far a short chain's speed and hits move when the library changes:
  0285 and 0287 (up to a rung for 10-20 s plays, no confident answer
  changed). Open: how often a short chain's speed hinges on one hit
  (not counted); break
  search as a command (decisions queue item 4; active queue
  item 10; with rips clustered its null holds, 0296); a posting-count set-aside threshold (active queue item 11; measured in 0298, decisions queue item 11);
  if candidates go missing, rank hashes by distinct files (weighting
  hits by rarity does not separate shared material at equal hits, 0294;
  as a way to recover candidates it is unmeasured); a real
  collection's duplicates beyond
  exact copies (the 65,536-asset limit capped the padding at NAS scale).
  For `identify` the break's many holders change nothing measured; the
  passage query with every list costs about 8 thread seconds per query
  at NAS scale. Evidence: 0012, 0144, 0222-0225,
  0242, 0276, 0277, 0294, 0296; `docs/research/2026-11-02-break-search.md`.
- **A confidence statistic for shared material.** *Blocked on the user
  (decisions queue item 7; the active queue: it waits on that item).*
  Facts: with the played recording left out at NAS scale a related
  version is wrong confident in 106 of 218 queries of the first panel
  (0111) and 5 of 135 of the second (0128, 0129); no pre-registered candidate
  passes against real true plays (0116, 0118); the containment rule
  (0091) was not adopted, since a new development mix that plays
  versions whole is needed first; reporting the ambiguity
  as a note flagged 13.9% of true plays (0120-0123); the version verifier,
  versions 1 and 2, failed one criterion each (0124-0127, 0133-0135;
  `gunfinger-eval versions`, kept as a diagnostic); the harmonic view
  was not proposed (0259-0261); hash-rarity weighting separates no better
  than hits (0294). An exploratory rule found after session
  21's run (a play the map marks with under 6.276 hits per second
  rejected) is frozen in `docs/brief-21.md` for a test on real mixes not
  used so far. The shared panels' development halves are a required
  check for anything that adds or changes evidence; their validation
  halves stay unsearched. Next: if the user confirms decisions queue
  item 7, the item becomes presentation of shared passages and the
  statistic work stops; a version 3 of the verifier would need new real
  mixes with checked tracklists. Evidence: 0026, 0051, 0053, 0055, 0076,
  0091, 0110-0118, 0120-0129, 0132-0135, 0187, 0215-0218, 0225, 0236,
  0259-0261, 0294; `docs/panels/`;
  `docs/research/2026-10-16-version-verification.md`,
  `docs/research/2026-10-31-harmonic-view-decision.md`.
- **Evidence beyond exact pair hashes.** *Steps 1 and 2 done with no
  rule; step 3 open.* Step 1, the peak verifier (`--verify`, 0054, 0056,
  0058), separates no better than hits; kept as a diagnostic. Step 2,
  tolerant pairs and query fan-out (0149, 0151, 0206-0208): related
  versions gain as much as the played recording; settled, no rule; the
  loss under damage is peaks. Next, step 3: denser query peaks around
  candidate passages, the reference store unchanged, used in the
  verifier first; measure peaks recovered under EQ and blends,
  accidental agreement and CPU. Steps 2 and 3 matter more for recall
  than for separation: the 57 misses within 9% of relative speed in
  0059 are weak copies found at 25-239 hits; measure those copies and
  the shared-material scenarios (0055) together. Wider fan-out is demoted (the active
  queue). Session 107 (0500-0505) counted the ladder's exact pairs at
  the invariant engine's alignments, where the ladder's search has no
  rung (`invariant::ladder_count`, reusing `verifier/pairs.rs`'s
  one-to-one matching): exact pairs, not the peak share or the
  tolerant count, because the ladder's rule is set on them; past 8%
  they separate right answers from detections of no known relation
  as the ladder's hits do inside its range, and a joint rule on them
  met its registration (0505). Evidence: 0004, 0027, 0054-0059, 0149, 0151, 0206-0208,
  0500-0505; `verifier.rs`, `verifier/pairs.rs`.
- **Longer hashes.** *Deferred.* Triplet hashes would scan 25-79 times
  fewer postings but lose about half their evidence under heavy damage
  (0014, offline). Revisit only if profiling on a real large library
  shows lookups still dominate after simpler changes; a one-byte
  companion selector per posting (proposal 4 of
  `docs/research/2026-10-14-matching-proposals.md`) only if grouping
  still dominates. This item is about triplets of the ladder's peaks;
  triplet hashes that a change of speed leaves alike are "The invariant
  engine" below.
- **Evidence summed across a play.** *Deferred.* Summing every segment
  is unsafe (chance sums reach 125 hits, 0011); a looped shared passage
  would become confident (0055). Revisit when several independently
  reviewed missed plays have strong, compatible segments that together
  pass 200; a rule counting only segments that advance through the
  reference is a proposal, not measured.
- **The invariant engine.** *Version 0 measured under the whole
  protocol with a provisional rule (session 91); five variants
  screened, measured under the protocol, and `query-dense` recommended
  as version 1 (session 93); a second pass over the event
  points measured and failed at NAS scale (session 94), and failed
  again as a revised candidate with a share condition (session 95);
  version 1 (`query-dense`) the default under its 262-track rule, and its
  NAS-scale rule registered and failed by one query (session 96); a
  reference quota of 40 measured, confirmed on fresh seeds at NAS scale
  and recommended, opt-in (session 98); the reach past 8% measured and
  a search over 0.80-1.30 registered, met for version 1, opt-in
  (session 100); the ladder's pair hashes counted at its alignments,
  and a joint rule of the two engines registered and met, opt-in
  (session 107); the union "A58 or T3-44" registered and met (session
  108); a panel of new recordings at NAS scale, where the union's
  damaged-audio gain transfers and every invariant rule fails the
  absent arm's null through unresolved same-title pairs (session 109);
  the two engines' agreement on file and timing registered and failed
  on related versions (session 110); the union built as an opt-in
  harness rule, with its cost on related versions reproduced (session
  112); a second search limited to the ladder's unconfident stretches
  measured, its bars met (session 113).* A
  second engine (`--engine invariant` in the harness; ADR 0026, the
  design note `docs/research/2026-12-05-invariant-engine-design.md`):
  a constant-Q transform, event points, hashes of three points that a
  change of speed leaves alike, one lookup per hash instead of one per
  rung. The product does not use it. Its rule, `INVARIANT_RULE` (40
  hits in 3 windows, possible from 35; `docs/calibration.md`), was
  registered in session 91 from 84 recordings (0304): weakest
  identifying 47 hits, strongest false 20, margin 2.35× against the
  ladder's 6.75×, and every false detection has hits in 2 windows only.
  Under it, at 262 tracks, nothing was confidently wrong on an
  unrelated recording in any panel, as for the ladder: sweep seeds
  2027-2029, 1,615 of 1,620 (ladder 1,620; 0305); half-bin speeds 356
  of 360 (360; 0306); key lock 537 of 540 (540, with its second ladder),
  keeping 0.70-0.99 of its turntable hits against the ladder's 0.46-0.58
  at ±8%; `robust` 1,742 of 2,600 (1,937; 0307), better under the pitch
  ride (80 against 24) and loud noise, worse under high-pass, broadcast,
  the telephone band, echo, clipping and needle skips (0 against 31);
  generated mixes 133 confident of 154 plays (146), 87% of seconds
  right (95%; 0308); the three development mixes 27 of 27, the weakest
  a broadcast track at 54 hits (0309). On the shared panels'
  development halves, with the played file left out, it names a related
  version (a remix, VIP or edit) confidently on 149 of 419 queries
  against the ladder's 105 (0320): as often on panel 1, far more often
  on panel 2 (46 against 6), where a remix and a VIP hold 50-106 hits
  above its rule of 40 while the ladder's 113-178 stay below 240. Shared
  material is not weaker under it in general; a relation keeps 0.0-0.47
  of the ladder's hits by family (Pyro 2 and the Clockwork remix are
  weak), and its rule, set from one documented relation, does not
  cover remixes and VIPs. Its losses have two
  causes: the window condition (13 of the 14 lost mix plays, 20-38 s, and most
  sweep misses have hits in 2 windows) and the low octaves (high-pass
  and broadcast remove where 41% of its triplets lie).
  At NAS scale (session 92, 0330-0335) version 0 answers every indexed sweep
  query and development-mix track, as the ladder, with each query's
  own file keeping its hits from 262 tracks, but 93% of the (asset,
  window) pairs in which a query has any hit hold 3 hits or more, and the
  strongest other detections (43 hits in the sweep, 35 in Nocny) come
  within a few hits of the weakest right answers (47, 54); the ladder
  keeps 704 against 100. Tying the pitch to the speed (0332) removes
  four in five chance detections but not the related recordings at the
  top; setting aside the fullest 1% of buckets (0333) makes the search
  five to ten times faster and removes chance hits faster than right
  ones on the whole, but some right answers lose most of their hits and
  3 answers are lost.
  *Session 93 (0340-0345):* one command runs the protocol for a
  profile and derives its rule by 0304's procedure
  (`scripts/invariant-protocol.sh`; it reproduces version 0's 4,950
  right, 0 wrong, 149 related exactly, 0341). `event-survival
  --variants` screened eight variants under speed and three damages
  (0340): five raised true hits per second by 16-24% (the magnitude
  bits dropped or reduced, neighbouring classes and bands looked up, a
  query without its quota); a quota per octave, ranking within an
  octave and a third partner lost hits. Under the protocol each
  variant's own calibration raised the rule from 40 to 50 hits, so the
  gains shrank to 0-77 answers (0343): `query-dense` 5,000 right, 0
  wrong, 147 related; `neighbours-band` 4,981, 0, 141; the magnitude
  variants gained more but named related versions more often (163-166).
  By the criterion registered before the runs, `query-dense` is the
  recommendation for version 1 (0344): it changes no event point,
  posting or index, so a store of version 0's serves it, and it reads
  about twice the postings per second of query. A minimum span of 15 s
  (first to last aligned hit) in place of 3 windows would make 8 of the 14 lost mix plays
  confident, with no new wrong answer and 12 more related versions
  (0342, a count). The losing variants left the tree; `neighbours-band`
  and `query-dense` stay as opt-in values (`--invariant-variant`).
  Next, in this order: (1) adopting `query-dense` as the default after
  session 92's branch is merged, with its rule derived again at NAS
  scale; (2) the window condition at a play's ends, as a minimum span
  or supported time (0342; decisions queue item 1), with the null measured
  at the same time; (3) frequency read finer than a bin (event points
  refined in frequency), and the pair of `neighbours-band` and
  `query-dense` registered and tested on panels it was not chosen on
  (0345 is a labelled check only); (4) chains that tolerate an offset
  jump (needle skips); (5) at NAS scale (session 92 measured version
  0 there): a stricter first filter, a saved index; (6) a second pass
  over the event points, measured by session 94 (below); (7) a
  cheaper transform and a leaner posting; (8) the authors' documented
  configuration beside ours, once session 90's benchmark is in. On
  UnmixDB (session 99, 0421-0422) Panako finds 2,505-2,543 whole plays
  against version 0's 2,796: fewer in every effect and timescale within
  8%, more past 8% (40-42 of 208 against 14; 36-38 of the 78 within its
  factor range 0.8-1.2).
  *Session 94 (0360-0365):* the confirmation pass (the reference's event
  points predicted at each line's alignment and looked for in the query
  within ±2 steps and ±1 bin, less the median of four decoys at ±5.0 and
  ±6.2 s; a detection's evidence the confirmed count) failed its
  registration on one bar, the NAS sweep's margin: 2.68 against 3
  (hits 1.09, ladder 7.0), because related recordings (a VIP, the same
  producer's tracks, a remix) confirm their shared passages. Everything
  else held: its rule from the calibration set (585 points in 3 windows,
  0360) lost no answer of version 0's on the sweeps and the development
  mixes at either size and gained 2 (0361, 0362), named a related
  version on 94 of 419 shared-panel queries against 149 (0364), and
  separated right answers from recordings without a known relation by about 15 times at 262 tracks. Two
  findings outlast the code (`83645db`): the share of eligible points
  confirmed tells plays (median 0.72-0.84, 98% at 0.5 or more) from
  related versions (median 0.33-0.35, 95% below 0.5) where counts
  overlap (0364); and without the 3-window condition the confirmed count
  makes 12 of the 14 brief mix plays and 71 of 80 needle skips confident
  with no wrong answer (0363). Neither was registered.
  *Session 95 (0380-0383):* both findings registered together as a
  candidate (confirmed evidence of 585 in 2 windows, share over the chain
  at least 0.5, no possible tier; 0380) and run on panels no invariant
  run had searched (sweeps 2031 and 2032 at both sizes, mixes and
  `robust` of seed 2031). It failed B1 and B2: at NAS scale Bad Company -
  The Nine (Evol Intent VIP), with a listening verdict `different`,
  confirms 0.62-0.73 of its eligible points on the queries of The Nine
  (761-931 points, 7 queries per seed; the ladder names it on 0 and 1,
  version 0 on 9 and 7; 0381). It failed B3: the share, taken over whole
  10 s windows, falls below 0.5 for true plays at a mix's edges and under
  damage (9 mix plays and 224 `robust` queries of version 0's lost;
  0382). It met B4 (141 mix plays against 139) and kept every sweep
  answer at both sizes. The share is ruled out as a defence against a
  VIP that reuses an excerpt's audio, and as computed here it costs true
  plays; the 2-window form (11 mix plays gained, needle skips 60 of 80
  against 0 and the ladder's 28, no wrong answer) remains the finding
  worth a registration of its own. The code left the tree again; the
  candidate is in `7020743` (0383).
  *Session 96 (0390-0393):* version 1 is the default (50 hits in 3
  windows, possible 45), reproducing 0343 exactly; version 0 runs with
  `--invariant-variant v0` (0390). At NAS scale, with detections of other
  recordings sorted in advance into related by record (a verdict, a
  shared panel, the ladder at 60 hits on the same query) and no known
  relation, the invariant engine's top is related (The Nine's Evol Intent
  VIP, the Cool Rock remix: right over it 0.53-0.67, ladder 2.1-2.7), and
  detections with no known relation reach about the weakest right
  answers, above 40 hits only in 2 windows on the seen data (0391). The rule 0304's procedure gives
  against the latter, 67, failed its registration on seeds 2033 and 2034
  by one query (Bad Company - The Fear at -8%, 62 hits) while no
  detection with no known relation was confident (0393). The hash keeps 15.9 of 25
  bits per lookup (the ladder 17.3 of 21), chance hits match the
  postings' spread, and the margin is set by the right answers' evidence
  (0392).
  *Session 98 (0410-0413):* the reference's quota is a value of the
  design (`quota-N`; the index records it). With version 1's query,
  quota 40 doubles the postings and nearly doubles the true hits; at
  NAS scale the margin over detections with no known relation goes from
  1.00 to 2.10 (smallest of five seen seeds) and 3.25-3.34 on fresh seeds
  2035 and 2036 under a NAS rule of 128 hits (no confident detection
  without a known relation, no answer of version 1 lost); at 262 tracks
  5,018 right, 0 wrong, 87 related named (rule 100). Quota 60 exceeds the
  cost cap (48.67 postings per second). Quota 40 is recommended as the
  next version (decisions queue item 12); The Nine's Evol Intent VIP
  stays confident under every profile.
  *Session 100 (0430-0435):* without a search, 0.18 or more of the native true hits survive from 0.80 to 1.30 for both playbacks and both
  profiles; a turntable's reach is set by the band field `f̃1`, then the
  partner box, key lock's by the event points found again and the box
  (0430). `--invariant-speeds 0.80..1.30` (opt-in) fits lines on the
  ladder's grid over the range at the slopes the hits' own time factors
  admit, the same lines as every slope. Version 1 met every registered
  bar: inside the old range no confident answer lost or added (4,080 queries at 262
  tracks, 1,440 at NAS scale), the strongest class (iii) detection unchanged (77 with and without), past 8% on fresh seed 2037 450 and 414 of 480
  (turntable, key lock) at 262 tracks and 455 and 417 at NAS scale with no
  confident detection without a known relation, 1.21 times the search at 262 tracks and 1.44 at NAS scale;
  the ladder at 0.70-1.30 finds 480 and 386 at 3.8 times its search.
  Quota 40 failed R1(b) at NAS scale by one detection (The Nine's Evol
  Intent VIP at -8%, 128 hits, past the ladder's end) and C1 (1.90
  times the search). On UnmixDB's
  open half (seen) version 1 finds 57 of the 208 plays past 8% (14
  before; Panako 40-42), loses none within 8%, makes no wrong entry
  (0434). The option stays, opt-in (decisions queue item 13).
  Next: the user's decisions on quota 40 and the wider range (decisions
  queue items 12 and 13); then a NAS-scale rule that weighs windows or
  a minimum span, registered on fresh seeds (2038 up); event points
  refined below a bin; for reach past 0.80-1.30, the band field `f̃1`
  (0430).
  *Session 107 (0500-0505):* `--ladder-count` (opt-in,
  `invariant::ladder_count`) counts the ladder's exact pair hashes at
  each invariant detection's alignment and fitted speed, at any speed
  of 0.80-1.30, by window, against four decoys. Right answers hold a
  median of 777-1,030 pairs on fresh sweeps, detections of no known relation a median
  of 0 (top 86 at NAS scale); related recordings keep as many as the
  ladder's own search gives them (The Nine's VIP 83-361), so the
  count repeats the ladder's verdict there (0501). The joint rule
  (the ladder alone confident, or an invariant detection of 10 hits
  whose count is at least 576 in total with 3 windows of 20) met
  J1-J5 on fresh seeds 2090-2093 at 262 tracks and NAS scale (0503):
  475, 475 and 476 of 480 past 8% (invariant engine 452, 454, 460),
  inside the range as the ladder, `robust` 2,131 of 2,600 (ladder
  1,875, invariant engine 1,952), the count 0.2 s per NAS query
  against the search's 7.5-7.9 s. On UnmixDB it adds 11 whole plays
  to the ladder's 2,368 (invariant engine 2,832; 0504).
  *Session 110 (0520-0523):* agreement of the two engines on file
  and timing (G) failed its registered test: the VIP and 297
  acceptances of related files on the shared panels pass it, because
  both engines align a related version as closely as the played
  recording (0521, 0522). A count relative to the query's own pairs is
  closed for UnmixDB's plays (bounded at 109 of the 528 plays I finds
  and J misses, with 3 windows of 20 pairs; 0520).
  *Session 113 (0550-0555):* the second search limited to what the
  ladder does not answer confidently (S2) kept every gain measured (680
  plays) for the unanswered share of the mix (3.4% of the postings on
  the development mixes at NAS scale, 77% on UnmixDB); limited to the
  ladder's unsure detections (S1) it keeps nearly all gains inside the
  ladder's speeds and a third past them. Next: the user's decision on a
  product use of J (0505) or of a second stage over S2 (0555: the
  analysis restricted to the stretches, the rule, an ADR); for titles,
  evidence that differs between versions.
  Evidence: 0299-0309, 0320, 0330-0335, 0340-0345, 0360-0365, 0380-0383,
  0390-0393, 0410-0413, 0500-0505, 0520-0523, 0550-0555; 0001, 0014, 0150.

## Evaluation

- **The verdicts by ear on borderline pairs.** *Open; more judged
  pairs needed (larger library).* Facts: every borderline pair between
  two clusters of session 33's NAS run has a verdict (2026-10-22); China
  Cup's upload counts as right since ADR 0022 (`docs/same-titles.txt`);
  the four pairs heard on 2026-10-30, Cool Rock among them, carry
  different titles, so the 7 Cool Rock detections stay wrong confident
  answers. `clusters` stops on a chain that contradicts a `different`
  verdict; `--cut-sparsest` and `--reuse-pairs` handle it. Open: on the
  14 hardest judged pairs no measure separates (AUC 0.40-0.56, coverage
  0.06; 0187); `drift_0.8_20` is not better by the registered bar, and
  the 10 s variant found after the test needs more judged pairs to
  decide (0220, 0221). Session 40's pack (`work/s40/pack/`) was heard
  on 2026-10-25 (status, "after session 46" and "after session 51");
  two of its items got no verdict, each holding a file that should not
  be in the library. Evidence: 0049, 0057, 0128, 0186-0188, 0220,
  0221, 0233.
- **Clustering precision.** *Open.* A join rule on the near-offset share
  would rest on one pair more than supported time gets right; a change
  is ours, with an ADR (0186, 0187). Coverage, supported time and the
  near-offset share all fail on uploads whose speed drifts and on edits
  that move the rest by more than 10 s. `pair --fine-rungs` lifts drifting
  same pairs and version pairs alike; the registered variant failed
  (0220). Still to do: inspect long sparse alignments and chains through
  mixed-CD tracks (0058), and check a sample of joins by ear. The
  library-wide clustering (0295, `work/s86/clusters/library-wide.json`,
  not the clusters in use) lists 5 sparse joins and 6 cuts against
  verdicts to judge by ear; replacing the clusters in use with it is
  ours to decide. Evidence: 0057, 0058, 0186, 0187, 0220, 0295.
- **The possible tier at NAS scale.** *Blocked on a larger library; the
  value is decided: 60 stays (our decision); measure at each size.* Every strongest match between
  different recordings checked from 40 hits up shares material, by ear;
  no chance match has been heard above 40 hits. The three development
  mixes show 3.2, 2.8, 1.8 and 1.1 possible plays per hour at 60, 80, 100
  and 130 hits, every one a version or shared material (0092, 0094,
  0102); no development true play depends on the tier, and at 262 tracks
  a higher threshold hides only damaged excerpts (48-128 of 278 at
  80-130). Next, at each size: count what a higher tier costs (weak true
  plays lost, possible plays per hour of mix). Shared-material notes
  could keep a lower threshold, but only where the two library files
  match each other in that passage. Evidence: 0040, 0041,
  0051, 0052, 0092, 0094, 0102.
- **Recall beyond the corpus recordings.** *Open; the development half
  measured, the validation half kept for a frozen rule.* Facts (0238, 40,678
  records): other rips only 174/180 confident, brief plays 228/522 (15
  s) and 493/522 (20 s), combined damage 5/522 confident, all three
  together 0/360 confident (107 possible), other rips with brief plays
  171/360 (6 Known Unknown excerpts were found only through the pruned
  track-fix copy); no wrong
  confident answer and no held-out query confident in any condition.
  `recall` needs `--panels work/s33/panels`. Evidence: 0068, 0143-0145,
  0156, 0223, 0238.
- **Stereo faults before the downmix.** *Blocked on the user for the
  inverted-channel repair (decisions queue item 3; active queue item 6,
  piloted in session 82); the rest measured.* Facts: the
  downmix loses every excerpt with one channel's polarity inverted
  (0194-0198); the polarity check flags an estimated 0.08% of the NAS
  store (5 of 6,766 files sampled, about 31 records; 0262); the
  power-sum front end (`--front-end`,
  0245-0247) and power-sum queries alone (0248-0250) were not adopted;
  replacing the flagged records (`variant-store --repair-inverted`,
  0263) recovers the four plainly inverted recordings but loses every
  as-ripped query. Two records per flagged file (`--second-records`,
  0288-0289) keep both kinds of query and name nothing new; the
  registered bar holds. An ADR would decide the
  check at indexing, a second record kind the saved index can tell
  apart, and one entry per file in the output (the stronger record's
  play; `docs/research/2026-10-30-stereo-power-decision.md`, "Session
  82"). Open (ours): a file inverted only in part (We - Polynesian
  Inventor, heard inverted, not flagged; a check per window would need
  its own registration); the larger of the mid's and the side's power
  per bin (unmeasured). Evidence: 0194-0198, 0245-0250, 0262, 0263,
  0288, 0289; `docs/research/2026-10-30-stereo-power-decision.md`.
- **More development mixes.** *Blocked on the user (decisions queue item
  6; active queue item 4).* The three development mixes score 11/11,
  12/12 and 17/17 at NAS scale with 0 wrong and no longer show failures;
  the held-out test mix has one evaluation left (ADR 0004). Agree each
  mix's role before looking at its results. Candidates on the NAS (0065,
  `work/s9/candidate-mixes.tsv`): no `identify` before their roles are
  agreed; `EM_1999_02_07_-_Ed_Rush_Optical.mp3` stays out of
  development use, and `sety/vertical.mp3` was left alone (session 18).
  Each new genre needs its own development and held-out mixes; check
  the speed range those DJs used. A real test of the containment rule needs a mix whose tracks
  have indexed versions sharing much of their audio. Evidence: 0060,
  0065-0067, 0069, 0100-0102.
- **Automated counterexample search.** *Open; a pilot (0264-0266).*
  `gunfinger-eval counterexamples` found 188 failures in 17 classes at
  262 tracks and 72 in 11 at NAS scale; every play lost needs a channel
  fault or a blend. Next: run it with the same seed beside a variant, so
  that classes compare sample for sample; for new classes, axes the
  generator lacks (other EQ, beatmatched and quiet partners, key-locked
  plays, the fault's placement) and fades on the blend. Cost: about
  16-17 minutes per run. It does not replace real positive controls.
- **Public DJ-mix datasets and per-second scoring.** *UnmixDB's open
  half measured (session 97, 0400-0403) and Panako run on it (session
  99, 0420-0422) and with the invariant engine's search over 0.80-1.30
  (session 100, 0434: version 1 2,832 whole plays, 57 of the 208 past
  8%); its kept half waits for the user's decision
  (decisions queue item 9); Mixotic not downloaded.*
  Split by set (brief 97, D1): sets 044, 222, 281 open, 123, 230, 275
  kept unextracted. `gunfinger-eval external-mixes` scores the open
  half's 3,573 whole plays (117 recordings): no confident wrong entry
  for any engine; ladder 2,368 (66%), invariant version 0 2,796 (78%),
  `query-dense` 2,789; per second 64.3%, 70.7%, 71.7% correct. Misses:
  speeds past 8% (208 plays), distortion, and for the ladder hit counts
  short of its rule (800 possible, most of them distorted); 31 plays are silent
  renders (D6). Panako 2.1, untuned (0421): defaults 2,505 (70%),
  session 90's T' 2,543 (71%), no wrong entry at a score of 13.
  Reproduction: `docs/research/2026-12-06-unmixdb-reproduction.md`.
  Next: if the user decides, one registered confirmation on the kept
  half, Panako included.
  *Session 140 (0820-0822):* five real public mixes with open source
  tracks downloaded with a manifest (SHA-256, header facts, licences):
  "Break the Mixter" 1-3 (Archive, ccMixter) and Toucan 2010 and 2017.
  4 of 5 mixes (Toucan 2017's link sends nothing) and 78 of 79 located
  tracks (one ccMixter host gone); nothing decoded or searched. Roles
  (user, 2026-12-20): volume 1 and Toucan 2010 development, the rest
  kept. Next: start and end times by ear (estimate 11-22 h per listener
  for all five), a copy of Toucan 2017, and the rights questions of
  0821 before more than times, decisions and links is published.
  *Session 147 (0880-0883):* figure data for the website from the
  engines' own code on T10 and B1 (a CC BY excerpt under speed and
  damage, two generated plays at 20 phases, 138's risk curves),
  `docs/publication/figures/`. The user approved the audio excerpt
  and data (queue item 22). The site and guide are in place (158–161).
  Next steps for the user are the personal draft and publication.
  See [website maintenance](../website.md) for what remains withheld.
  *Session 141 (0850-0854):* the window effect on 702 plays of 15-25 s
  generated from the open half's excerpts (117 targets, 24 unplayed
  surroundings; `unmixdb_window_plays.py`, regenerated bit for bit;
  recipe `docs/publication/unmixdb-window-test.md`). Registered in
  0850 with 0790's rules: the second grid 559 against 463 of 702
  (+13.7 points [+11.1, +16.2]), placement 69% [59, 80] of today's
  misses, V3 at 200 647 (-12.5 for the grid), nothing named with the
  target held out. 0705 at 0741's points (threshold transfer): the
  ladder at 131 2,809 against R 2,795; the ladder at 240 2,368 against
  R at k +21 2,672. Next: session 143's bundle format for these plays
  (notes "Session 141"); the same test on the kept half only with the
  user's decision.
  *Session 145 (0870-0874):* both engines on the two development mixes
  (B1, T10). At a public index of their 37 source files, L, L+shift,
  L+under, R and P2 all name the same 31 of 33 positions in the
  tracklists' order with no wrong name; B1 #7 and T10 #16 are missed by
  all (whether the pages' files are the versions played is for
  listening).
  With the NAS collection around: nothing lost, gained or named from
  the collection. Detected spans of 46 to 387 s, none under 30 s by the
  ladder; T10 runs 0.9-6.5% fast but for one play, B1 mostly at the
  file's speed (0872). Proposed times
  (unchecked) in `docs/experiments/data/0870-*-proposed-times.tsv`.
  Next: the user's check by ear of the proposals (about 3-5 h, 0874),
  then the kept mixes' registered test.
  *Session 146 (0890-0893):* the ladder's ablation on 120 new
  recordings (14 generated conditions), rules matched at the default's
  count of related versions: without the speed search -53.8 points,
  without key lock -94.7 on key-locked plays, without the second pass
  -2.7 (primary; pitch ride and blend), hits alone at 241 +4.1 (69 of
  120 plays of 15 s that hold 241 hits in 2 windows), nothing wrong
  named on the absent arm by any arm. Next: block 3 and a large absent
  arm for the window condition's protection; the set-aside and
  `--under` need their own material.
  *Session 150:* the paper's first draft (`docs/publication/paper/`):
  claims table (16 ready, 5 need an experiment, 4 dropped), the draft
  for an ISMIR full paper, open questions, every number checked against
  its source and the bundle. Next: a fresh registered test of the
  one-search rules on short shared passages and a large absent panel;
  real mixes with short plays (the user); session 137's fresh panel in
  the bundle.
  *Session 154:* the paper's second draft: 4,067 words of prose (from
  5,451), the engine comparison one paragraph, 0921's registered
  absent panel in Section 5.3 and Table 3 (3 recordings against 2, a
  direction), the bundle's 388 comparisons and the timed hits'
  disclosure in Section 7; Figures 1 and 2 drawn
  (`docs/publication/paper/figures/`); `docs/publication/findings.md`
  for the website. Claims 17 ready, 5 need work, 4 dropped.
  *Sessions 160–161:* third draft for the website only. The random passages of
  0941 produced too few additions to test 0905. Independent shared
  passages, real mixes timed by ear and the release of private evidence
  remain open (`docs/publication/paper/open-questions.md`).
  `seconds` on generated mixes and scans: 94.2% and 86.8-90.7% (0139).
- **The printed tracklist.** *Measured and undecided (ours, with an
  ADR).* Grouping and printing lose nothing the search finds
  confidently, apart from one merge in 512 plays (0182-0185); what leaves
  the tracklist is ADR 0019's cost (a record inside its partner found
  only as possible). Open: whether a marked play may stay in the
  tracklist (by length, or marked as possible with its partner named),
  and whether `same_recording` needs more than a 5 s start and half the
  shorter play when two files' titles differ. The mark is right on
  shared material too (64 of 105 marked plays at 262 tracks) and no
  measure in the report tells the two apart (0183); a length bound of
  40 s would print every drop partner and 19 of 64 shared-material
  lines. Drops of the same rank and
  real double drops are not measured (0217). The T-Minus vocal mix
  upload that 0185 left for listening opens with 56 s of Digital &
  Spirit - Crash and is ignored on the NAS since 2026-10-27 (status,
  "2026-10-27: the T-Minus vocal mix upload ignored on the NAS").
  Evidence: 0182-0185, 0215-0218.

## Engineering

- **Before publishing.** *Open.* Check that the history holds no audio
  from `corpus/` (`git log --all --stat`). We keep the library file
  names in `docs/` as they are (2026-10-06).
  *Session 143 (0840-0843):* the evidence bundle (`docs/publication/`,
  schema `gunfinger-evidence/1`, `evidence_bundle.py`): 241 of 241
  comparisons with the published values of 0712, 0742, 0760-0762 and
  0802-0803 pass from it alone; a three-grid rule, seen, 820 of 900 brief
  plays at the two grids' cost (0842); not released (decisions queue item 21: experiment texts
  name recordings beside exact hit counts). Next: export session 137's
  fresh panel, 0741's tables and UnmixDB's open half in the same format.
  *Session 152 (0930-0934):* the fresh panel (0794), session 135's
  controls searched again (0793, 0906) and UnmixDB's 702 plays (0851) are
  in `work/release/2026-12-20-b/` (237.2 MB); its check recomputes them
  from the rows (388 comparisons pass; 0794's intervals within 0.10
  points, since their resampling order uses private keys) and fails on
  one altered hit or class (0932); the public part checks from an empty
  directory (40 of 40) and the README holds the kit; timed hits of
  private queries are a recording-specific pattern (0933, queue item
  21). Next: 0741's tables and 0802's intervals; the release decision.
- **GitHub Actions.** *Open.* Run `scripts/check.sh` on push. FFmpeg must
  be installed in the runner for the codec tests.

## Done and closed

One line per finished or closed item; the history is in
`docs/roadmap-history.md` under the same name.

- **Results by family and the split audit.** Done in session 87
  (0297): `gunfinger-eval families` and `family_counts.py` count the
  families a result rests on; no family crosses any panel's split. The
  shared-material rules rest on 1-4 relation families, and more come
  only with new judged pairs or real mixes (decisions queue item 6).
- **Hash-rarity weighting.** Closed by 0294 (session 85): no separation
  of shared material at equal hits. `--rarity` is kept as a diagnostic
  for one possible next use, a weight relative to each file's own hashes
  (within the two families with many detections the related files' hits
  are commoner); it goes
  in the diagnostics cleanup (decisions queue item 8) unless that is
  registered first.
- **Database.** Not needed: the peak store is one file per asset and the
  index is rebuilt from it in 0.5 s; revisit only if detections need to
  be stored. Report edits and the Track/AudioAsset model are out of
  scope (ADR 0017).
- **The Track/AudioAsset model.** Out of scope for the product (ADR
  0017, 2026-10-13).
- **Report edits.** Out of scope for the product (ADR 0017,
  2026-10-13); the listening tools stay development tools for
  evaluation ground truth.
- **No record inside the track length range.** Done in session 10.
- **Titles of mislabelled files.** Done (session 11, `other_titles`);
  the product flags disagreeing titles and never chooses one (ADR 0017).
- **A full-screen TUI.** Replaced in session 14 by `questions
  detections` and `audition` (ADR 0016).
- **Panako as an outside benchmark.** Run in session 24b at 262 tracks
  (0130, 0131, 0150) and tuned in session 90 on the Linux machine
  (0310-0313): tuned on one seed it recalls 55-69% of the other seeds'
  queries (defaults 51-65%; Gunfinger 100%); lossless queries add a
  little, and recall falls away from 0% speed. On UnmixDB's open half
  (session 99, 0420-0422) it finds 70-71% of whole plays (ladder 66%,
  invariant engine 78%), with no wrong entry at 13. A large Panako run stays
  demoted. An engine of our own after the same papers is "The invariant
  engine" under "Matching" (ADR 0026).
