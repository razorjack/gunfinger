> Archived at `ecbd78dd`. For current instructions start at [AGENTS.md](../../AGENTS.md).
> See the [live document](../session-notes.md) for later changes.

> The original index includes earlier archives. Session 118 is here too.

# Session notes

The handoff of each session (baselines, store revision, builds, data
paths, open questions) and findings that no experiment holds, newest
last. This file keeps the newest sessions (from session 70 on); the
older sections are in `docs/history/` verbatim, under the same
headings. A session reads the newest section at its start and adds
its own at the end, with a line in this index.

## Index

One line per section heading: the session, its date and headline
(from its `docs/status.md` entry, where one names it) and the file
that holds it.

- "Session 7 summary" (2026-10-08): diagnostics that need no listening. `docs/history/session-notes-01-39.md`
- "Session 6 summary" (2026-10-08): started. `docs/history/session-notes-01-39.md`
- "Session 5 summary" (2026-10-07): started. `docs/history/session-notes-01-39.md`
- "Session 4 summary" (2026-10-07): started. `docs/history/session-notes-01-39.md`
- "Session 3 summary" (2026-10-06): memory and reports. `docs/history/session-notes-01-39.md`
- "Session 2 summary" (2026-10-06): command line, test infrastructure, transformed copies. `docs/history/session-notes-01-39.md`
- "Findings". `docs/history/session-notes-01-39.md`
- "Session 3 findings" (2026-10-06): memory and reports. `docs/history/session-notes-01-39.md`
- "The case for adopting the second pass with common hashes skipped". `docs/history/session-notes-01-39.md`
- "Session 4 findings" (2026-10-07): started. `docs/history/session-notes-01-39.md`
- "After session 4". `docs/history/session-notes-01-39.md`
- "Session 5 findings" (2026-10-07): started. `docs/history/session-notes-01-39.md`
- "Session 6 findings" (2026-10-08): started. `docs/history/session-notes-01-39.md`
- "After session 6". `docs/history/session-notes-01-39.md`
- "Session 7 findings" (2026-10-08): diagnostics that need no listening. `docs/history/session-notes-01-39.md`
- "After session 7". `docs/history/session-notes-01-39.md`
- "Session 8" (2026-10-09): a library ignore file. `docs/history/session-notes-01-39.md`
- "Session 9" (2026-10-09): past 32,768 assets, the NAS over Ethernet. `docs/history/session-notes-01-39.md`
- "After session 9". `docs/history/session-notes-01-39.md`
- "Session 10" (2026-10-10): the verdicts by ear at NAS scale. `docs/history/session-notes-01-39.md`
- "Session 11" (2026-10-10): a saved index and test evaluation 4. `docs/history/session-notes-01-39.md`
- "After session 11: the pre-release fixes, merged". `docs/history/session-notes-01-39.md`
- "Session 12" (2026-10-11): a faster search and the saved index in the harness and `doctor`. `docs/history/session-notes-01-39.md`
- "Session 13" (2026-10-11): files that vanish while the library is listed. `docs/history/session-notes-01-39.md`
- "Session 14" (2026-10-11): the listening tool. `docs/history/session-notes-01-39.md`
- "Session 15" (2026-10-12): the verdicts by ear applied, the containment rule and the possible tier measured. `docs/history/session-notes-01-39.md`
- "Session 16" (2026-10-13): the tracklist by default, one entry per track, a stall timeout on FFmpeg. `docs/history/session-notes-01-39.md`
- "Session 17" (2026-10-13): speed: identify at NAS scale and a first index. `docs/history/session-notes-01-39.md`
- "Session 18" (2026-10-14): a third development set; the containment rule and the possible tier on it. `docs/history/session-notes-01-39.md`
- "Session 19" (2026-10-14): search speed: proposals 1 and 2 of the external review. `docs/history/session-notes-01-39.md`
- "macOS and Linux (2026-10-14, not a numbered session)". `docs/history/session-notes-01-39.md`
- "Session 20" (2026-10-15): the shared-material panel and proposal 5's diagnostic. `docs/history/session-notes-01-39.md`
- "Session 21" (2026-10-15): candidate statistics for shared material in rendered mixes. `docs/history/session-notes-01-39.md`
- "Session 22" (2026-10-15): part 1 of the FFT lengths' retrieval study. `docs/history/session-notes-01-39.md`
- "Session 23" (2026-10-16): the NAS clusters rebuilt; shared material re-scored; the ambiguity note measured. `docs/history/session-notes-01-39.md`
- "Session 24" (2026-10-16): a diagnostic version verifier for shared material. `docs/history/session-notes-01-39.md`
- "Session 24b" (2026-10-16): Panako as an outside benchmark (run on 2026-10-17 with Java 11 and LMDB built from source; experiment 0150). `docs/history/session-notes-01-39.md`
- "Session 25" (2026-10-16): three harness fixes, the NAS clusters at 40,126 records, the second shared panel's development half. `docs/history/session-notes-01-39.md`
- "Session 26" (2026-10-16): session 24b merged; the version verifier's version 2. `docs/history/session-notes-01-39.md`
- "Session 27" (2026-10-17): a minimum span or supported time instead of 3 windows; per-second scoring. `docs/history/session-notes-01-39.md`
- "Session 28" (2026-10-17): the held-arrow bug, the page's look, recall under the hardest conditions. `docs/history/session-notes-01-39.md`
- "Session 29" (2026-10-17): the minimum span's fair test, brief passages at every offset of the window grid. `docs/history/session-notes-01-39.md`
- "Session 30" (2026-10-17): what exact hash quantisation loses after fitting. `docs/history/session-notes-01-39.md`
- "Session 32" (2026-10-18): Gunfinger on the Linux machine. `docs/history/session-notes-01-39.md`
- "Session 33" (2026-10-21): the NAS-scale harness on the Linux machine. `docs/history/session-notes-01-39.md`
- "Session 34" (2026-10-21): unidentified time in tracklists, measured. `docs/history/session-notes-01-39.md`
- "Session 35" (2026-10-21): unidentified time in tracklists, continued. `docs/history/session-notes-01-39.md`
- "Session 36" (2026-10-22): a faster search on the Linux machine, exactly. `docs/history/session-notes-01-39.md`
- "Session 37" (2026-10-22): lost sides of a pitch ride. `docs/history/session-notes-01-39.md`
- "Session 38" (2026-10-22): a narrower variant for pitch rides. `docs/history/session-notes-01-39.md`
- "Session 39" (2026-10-23): the printed tracklist on double drops. `docs/history/session-notes-01-39.md`
- "Session 40" (2026-10-23): where two recordings stop lining up, measured on every judged pair. `docs/history/session-notes-40-69.md`
- "Session 41" (2026-10-23): a cheaper pre-filter, exactly. `docs/history/session-notes-40-69.md`
- "Session 42" (2026-10-23): stereo faults before the downmix, measured. `docs/history/session-notes-40-69.md`
- "Session 43" (2026-10-23): a cheaper grouping step, exact. `docs/history/session-notes-40-69.md`
- "Session 44" (2026-10-23): why reference pairs are lost under damage. `docs/history/session-notes-40-69.md`
- "Session 45" (2026-10-24): the pitch-ride variant on data its threshold has not seen. `docs/history/session-notes-40-69.md`
- "Session 46" (2026-10-25): cheaper query analysis, exact. `docs/history/session-notes-40-69.md`
- "Session 47" (2026-10-25): lane alignment that can be turned off. `docs/history/session-notes-40-69.md`
- "Session 48" (2026-10-25): telling a record playing from shared material. `docs/history/session-notes-40-69.md`
- "Session 49" (2026-10-25): copies of one recording that drift. `docs/history/session-notes-40-69.md`
- "Session 50" (2026-10-25): the fullest-list filter under copies of records. `docs/history/session-notes-40-69.md`
- "Session 51" (2026-10-25): the edge of the ladder, measured for a decision. `docs/history/session-notes-40-69.md`
- "Session 52" (2026-10-27): the five ignored NAS files pruned; new NAS-scale baseline. `docs/history/session-notes-40-69.md`
- "Session 53" (2026-10-27): the second suppression keeps a detection at another speed (ADR 0021). `docs/history/session-notes-40-69.md`
- "Session 54" (2026-10-27): a confident detection of a near-identical version is right (ADR 0022). `docs/history/session-notes-40-69.md`
- "Session 55" (2026-10-27): the time without a confident match, printed (ADR 0023, part 1). `docs/history/session-notes-40-69.md`
- "Session 56" (2026-10-27): each gap line estimates the tracks it holds (ADR 0024, part 2). `docs/history/session-notes-40-69.md`
- "Session 57" (2026-10-27): the evaluation protocol again under tonight's changes. `docs/history/session-notes-40-69.md`
- "Session 58" (2026-10-27): library files that may hold more than one recording. `docs/history/session-notes-40-69.md`
- "Session 59" (2026-10-27): why the prune moved detections of files it did not touch. `docs/history/session-notes-40-69.md`
- "Session 60" (2026-10-30): a sketch before grouping, measured and rejected. `docs/history/session-notes-40-69.md`
- "Session 61" (2026-10-30): stereo channels combined by power, measured and not adopted. `docs/history/session-notes-40-69.md`
- "Session 62" (2026-10-30): power-sum queries alone at NAS scale, measured and not proposed. `docs/history/session-notes-40-69.md`
- "Session 63" (2026-10-30): the second pass's speed estimate, measured and not proposed. `docs/history/session-notes-40-69.md`
- "Session 64" (2026-10-30): the four ignored NAS uploads pruned, and the evening's answers carried. `docs/history/session-notes-40-69.md`
- "Session 65" (2026-10-30): proposal 4's oracle: a quiet track under an identified one. `docs/history/session-notes-40-69.md`
- "Session 66" (2026-10-31): proposal 5's harmonic view, measured and not proposed. `docs/history/session-notes-40-69.md`
- "Session 67" (2026-10-31): a polarity check of the records at indexing, measured and not proposed. `docs/history/session-notes-40-69.md`
- "Session 68" (2026-10-31): a pilot of automated counterexample search. `docs/history/session-notes-40-69.md`
- "Session 69" (2026-10-31): a pilot of recurring unidentified passages across a batch of mixes. `docs/history/session-notes-40-69.md`
- "Session 70" (2026-10-31): proposal 4: the other-rip residue, detected timing and an evidence rule. `this file`
- "Session 72" (2026-11-02): `identify --under`, a quiet track under an identified one, off by default. `this file`
- "Session 73" (2026-11-02): the cost and the effect of `identify --under`, measured. `this file`
- "Session 74" (2026-11-02): which tracks use this break? A passage query, measured. `this file`
- "Session 75" (2026-11-02): the records of DJ sets and a mixed CD's track fix pruned from the NAS store, new NAS-scale baseline. `this file`
- "Session 76" (2026-11-07): the documents every session reads, made small and current. `this file`
- "Session 77" (2026-11-07): generated-mix scoring and `regress` measure what they say. `this file`
- "Session 78" (2026-11-07): render receipts, the harness's FFmpeg watchdog and `regress` over all three development mixes. `this file`
- "Session 79" (2026-11-07): the fourth drop rule of `identify --under` and its masks on the workers. `this file`
- "Session 80" (2026-11-07): the precision of `identify --under` on harder generated cases. `this file`
- "Session 81" (2026-11-07): short chains under library perturbations, and a bounded fit for short chains only. `this file`
- "Session 82" (2026-11-07): two records for a file with an inverted channel, a harness pilot. `this file`
- "Session 83" (2026-11-08): the band profile of 0034 under the default matcher. `this file`
- "Session 84" (2026-11-08): a second-chance search over the gaps. `this file`
- "Session 85" (2026-11-08): hash-rarity weighting as a diagnostic score. `this file`
- "Session 86" (2026-11-08): a library-wide clustering in a scratch file, and break search as retrieval. `this file`
- "Session 87" (2026-11-08): results by recording family, and the split audit. `this file`
- "Session 88" (2026-11-08): a set-aside threshold by posting count. `this file`
- "Session 89" (2026-12-05): the invariant engine, version 0, beside the ladder at 262 tracks. `this file`
- "Session 90" (2026-12-05): Panako tuned on one seed as an outside benchmark, on the Linux machine. `this file`
- "Session 91" (2026-12-05): the invariant engine under the whole protocol, with a registered rule. `this file`
- "Session 92" (2026-12-05): the invariant engine at the NAS collection's size. `this file`
- "Session 93" (2026-12-05): the invariant engine's first registered variants, and `query-dense` recommended as version 1. `this file`
- "Session 94" (2026-12-05): a confirmation pass for the invariant engine, measured, failed at NAS scale and removed. `this file`
- "Session 95" (2026-12-05): the confirmation pass as a revised candidate with a share condition and 2 windows, failed on fresh panels and removed. `this file`
- "Session 96" (2026-12-06): the invariant engine's version 1, and what sets its bar at NAS scale. `this file`
- "Session 97" (2026-12-06): UnmixDB's open half, the first scores a reader can reproduce. `this file`
- "Session 98" (2026-12-06): a denser reference for the invariant engine; quota 40 confirmed at NAS scale and recommended, opt-in. `this file`
- "Session 99" (2026-12-06): Panako 2.1 on UnmixDB's open half, beside the two engines. `this file`
- "Session 100" (2026-12-06): the invariant engine past 8% of speed; a search over 0.80-1.30, met for version 1, opt-in. `this file`
- "Session 101" (2026-12-06): the invariant engine's partners by place and event points refined below a bin, both failed and removed. `this file`
- "Session 102" (2026-12-06): one statement of the invariant engine's rule; quota-scaled hits at 58 met on fresh drum and bass at both sizes, not on UnmixDB. `this file`
- "Session 103" (2026-12-06): the invariant engine's band field read across its edges or in every band; both failed and removed. `this file`
- "Session 104" (2026-12-14): refined event points back, registered under the base's fixed rules; every 262-track bar met, the NAS-scale bars wait for the refined NAS store. `this file`
- "Session 105" (2026-12-14): the invariant engine's hits per window beside the reports; a rule on 3 counted windows (T3-38) beat A58 on seen data and failed its registration on two bars. `this file`
- "Session 106" (2026-12-14): the NAS-scale bars of refined event points; N1 failed (1.68 against 2.31), N2-N3 held, `refined` left the tree again. `this file`
- "Session 107" (2026-12-14): the two engines together; the ladder's pair hashes counted at the invariant engine's alignments and a joint rule, met at both sizes, opt-in. `this file`
- "Session 108" (2026-12-14): the union "A58 or T3-44", its setting fixed from seen data, met its registration on fresh seeds at both sizes and is the candidate statement of the invariant engine's rule. `this file`
- "Session 109" (2026-12-15): a NAS-scale panel of 540 recordings never used as queries, present damaged, absent and with relatives kept; the union's gain held (P1-P4), the absent arm's null failed for every invariant rule through three unresolved same-title pairs; the query ledger. `this file`
- "Session 110" (2026-12-15): the two engines' agreement on file and timing, tested to disprove it, fails on related versions; `--positions`, opt-in. `this file`
- "Session 111" (2026-12-15): the invariant engine's search made cheaper with every line, chain and detection unchanged; a third of the base's time over 0.80..1.30 at NAS scale. `this file`
- "Session 112" (2026-12-15): the union as `--invariant-rule a58-or-t3-44`, reproducing session 108 exactly; what invariant reports record of their configuration; the scoring scripts in `scripts/analysis/`; the union's cost on related versions reproduced. `this file`
- "Session 113" (2026-12-15): a second search limited to the ladder's unconfident stretches keeps every gain measured, at the unanswered share of the mix; `--stretches`, opt-in. `this file`
- "Session 114" (2026-12-15): where each engine wins on 100 new recordings against a ladder of the same range, with the costs: the invariant engine under a pitch ride, loud noise and equal-level blends; level beyond 8% with a ladder of 302 rungs at 2.6 times its search time. `this file`
- "Session 115" (2026-12-16): refined event points registered again on 500 new recordings under the union: +97 damaged answers, +91 of them at the half-bin speed, and A1 failed on 8 new unresolved pairs; the code left the tree. `this file`
- "Session 116" (2026-12-16): evidence across a break in a play: pooling two segments of lines answers 95 of 100 midpoint needle skips on new recordings with every registered bar held; a grid of windows moved 5 s failed its error bar. `this file`
- "Session 117" (2026-12-16): which triplets the reference keeps, under equalisers and filters: the high-pass hits are lost before the quota (1.16 times with every candidate); an upper zone and an upper reserve fail the screening. `this file`
- "Session 118" (2026-12-16): the invariant engine first and the ladder on the rungs it names. `docs/session-notes.md`
- "Session 119" (2026-12-16): the night's merges and the composed candidate (quota 40, A40 or T3-36, pooling) on 485 new recordings beside the ladder: every gain held, K4 failed as registered on one pooled detection; pooling in the harness (`--pool-breaks`). `this file`
- "Session 120" (2026-12-16): the second record under a blend: a second pass without the first record's event points fails its gain under the base and passes under version 1, with no first-pass change and no new error; the code left the tree. `this file`
- "Session 121" (2026-12-16): steadier event points in the upper octaves: upper points are lost to the grid's phase; pooling three analyses per step gains under the high-pass but fails the protocol on related versions and the NAS panel on strangers. `this file`
- "Session 122" (2026-12-16): the invariant engine's rule derived again after the listening; quota 40 under A40 or T3-36 met its registration on 777 recordings (772 never queried), version 1 keeps the union at its strangers. `this file`
- "Session 123" (2026-12-16): refined places with pooled steps, and one store for both readings: nearly multiplicative in true hits, the registered screening failed on the 2 kHz low-pass (pooled-3's own loss); +24 `robust` answers over pooled-3 at 262 tracks; the next NAS store should hold refined pooled places. `this file`
- "Session 124" (2026-12-16): the same pooling across a break for the ladder, cuts placed at random; it met every bar (+57 of 400 breaks, nothing lost, no new file), and the gain across breaks is the pooling's, not the invariant engine's. `this file`
- "Session 125" (2026-12-17): the ladder's pooling on the real material we may search: nothing to add and nothing wrong on the development mixes, related versions named on the shared panels (B3 failed); one break never cost the ladder a play of 2 minutes or more; product code not recommended, a protocol for released sets. `this file`
- "Session 126" (2026-12-17): refined pooled event points against the research base at the collection's size; every bar met (+150 present answers, the absent arm unchanged), recommended as the next research front end. `this file`
- "Session 127" (2026-12-17): does the invariant engine's lead survive a longer play? At 60 s on one of four conditions (noise at 0 dB); the ride, clipping and the blends are the ladder's or level, and on mixes the ladder finds every play R finds but one. `this file`
- "Session 128" (2026-12-17): where short plays, broadcast sound and blends are first lost; a second grid as a candidate for short plays; R on UnmixDB's open half. `this file`
- "Session 129" (2026-12-17): a second grid of windows for both engines, registered on new recordings; both pass; the ladder leads on short plays once both have it. `this file`
- "Session 130" (2026-12-17): seconds of a real mix each engine needs: on pieces of the development mixes R is the more sensitive at 30 s (+11 points) by its rule, 161 against 160 of 161 at 60 s, neither confident at 10-20 s, at a third of the ladder's search. `this file`
- "Session 131" (2026-12-17): the pair, frozen, on every test of the night beside R and the ladder; at 60 s it leads the ladder under noise only, meets the criterion for closing the high-pass deficit, and does not change what the engine is good for. `this file`
- "Session 132" (2026-12-17): both engines at an equal cost in related versions named: R's aggregate 30 s lead is mostly the lower threshold (the ride and heavy noise survive), and the lowered ladder names, by a post hoc reading of names, an unrelated recording on the absent arms. `this file`
- "Session 133" (2026-12-17): the night's merges (sessions 125-132), the full checks, the query ledger extended (5,488 exposed clusters), and design note 43, where the invariant engine stands. `this file`
- "Session 134" (2026-12-17): the second grid's cost in related versions named is small (ladder 105 to 109 of 419), and matched under that cost a lower threshold (187 hits) finds 1 more of 900 brief plays where the grid finds 141 (registered, favours the grid); no lower level buys more. `this file`
- "Session 135" (2026-12-17): the strongest stranger on 3,000 new absent recordings for both engines and their second grids: no room for a second ladder level near 131-160; the ladder's strongest apparently unrelated file at 216-230 hits, R's rule crossed once. `this file`
- "Session 136" (2026-12-17): `identify --shifted-windows`, the ladder's second grid in the product, opt-in and inert while off; on 0712's brief plays it finds 776 of 900 (the harness's grid 777, the ladder alone 636) at about twice the search time; on an unmerged branch. `this file`
- "Session 138" (2026-12-19): risk curves for both engines, rules chosen on development recordings and read on others; at the most lenient budget the ladder leads at 30 s and the engines tie at 60 s; by condition R leads under rides (and heavy noise at strict budgets); a blind 58-question pack of strongest wrong names. `this file`
- "Session 140" (2026-12-20): five public mixes and their source tracks downloaded with a manifest (4 of 5 mixes, 78 of 79 located tracks); nothing decoded or searched; licences, rights questions and the decided roles. `this file`
- "Session 143" (2026-12-20): one evidence format for publication and an offline check; 241 of 241 comparisons with the published values of 0712, 0742, 0760-0762 and 0802-0803 pass on a bundle without audio, names or paths; release left to the user. `this file`
- "Session 142" (2026-12-20): the shifted windows on the shared passages at every grid offset (169 to 179 wrong answers of 1,120 results, all related versions already named at other offsets, no new passage or pair) and under 0285's library changes (no flip); recommended: merge opt-in. `this file`
- "Session 139" (2026-12-19): `--shifted-windows` with one first pass for both grids, every report checked unchanged; the option costs 1.11 times the search at 262 tracks and 1.80 at NAS scale (2.0 before). `this file`
- "Session 147" (2026-12-20): figure data for the website from the engines' own code on public audio (a CC BY excerpt under 52 renders, two generated plays at 20 phases, the risk curves with intervals), formats, sizes and previews. `this file`
- "Session 141" (2026-12-20): the window effect on 702 plays generated from UnmixDB's open half, regenerated bit for bit; the second grid +13.7 points, placement 69% of today's misses in the replay, V3 at 200 ahead by 12.5, nothing named with the target held out; 0705 at 0741's points. `this file`
- "Session 145" (2026-12-20): both engines on the two development public mixes: 31 of 33 positions found in order by every system at a public index, none lost and no collection file named with the NAS collection around; what the mixes contain; proposed times, unchecked. `this file`
- "Session 137" (2026-12-20): window rules replayed on fixed evidence (both grids' timed hits): the second grid's gain is its second decision, which one search gives (L2r); at an equal cost V3 at 200 finds 22 points more fresh short plays (registered) but names unrelated files on absent recordings. `this file`
- "Session 148" (2026-12-20): rules of one search for short plays (`identify --window-rule`): `shifted`, the second grid's decision without its second search, passes the shared-material bars (175 wrong pairs against 179) with as many plays and no added search time; `two-windows` and `overlapping` find a quarter more of the fresh short plays but fail them; V3 at 200 names strangers on 6 of 3,000 absent recordings; recommended: `shifted` in place of `--shifted-windows`. `this file`
- "Session 146" (2026-12-20): the ladder's ablation on 120 new recordings: speed search and key lock each lose whole conditions, the second pass 2.7 points (pitch ride, blend) at no measurable CPU, the 3-window condition costs 69 of 120 plays of 15 s and shows no protection on this panel at an equal count of related versions. `this file`
- "Session 150" (2026-12-20): the paper's first draft (`docs/publication/paper/`): a claims table with each claim's kind of support, the draft for ISMIR, open questions ranked, every number checked against its source and the bundle. `this file`
- "Session 144" (2026-12-20): key lock searched only over the turntable ladder's gaps as `identify --playback gaps` (ADR 0029, proposed): off byte-identical; every bar of 0293 holds on a fresh seed; 0.57-0.59 times both ladders' CPU on the development mixes; recommended: keep `both` as the default. `this file`
- "Session 152" (2026-12-20): the night's registered results in the evidence bundle: 0794, 0793's column, 0906 and 0851 recomputed offline from `work/release/2026-12-20-b/` (388 comparisons pass), a public kit checked from an empty directory, and timed hits found to be a recording-specific pattern (a release question). `this file`
- "Session 151" (2026-12-20): the one-search window rules on 3,000 new absent recordings, registered: `shifted` names nothing beyond today's rule (0 of 3,000, bound 0.10%; the second search 2), overlapping windows at 200 name 3, at 242 one; the product's count equals the replay; the shared-material arm was dropped before registration. `this file`
- "Session 154" (2026-12-20): the paper's second draft cut to 4,067 words of prose with 0921 and the bundle's 388 comparisons folded in, Figures 1 and 2 drawn, session 153's result marked as pending, and the findings for the website (`docs/publication/findings.md`). `this file`
- "Session 153" (2026-12-20): wrong versions by window placement on random passages of 1,400 new recordings with an indexed relative by name, registered: no rule makes a play newly wrong with the recording indexed, `shifted` finds as many plays as the second search (2,623 and 2,624 of 4,200), and the shared-passage readings were not tested (a relative named on 6 recordings). `this file`
- "The night of 2026-12-19" (2026-12-20): the orchestrating thread's handoff: what is merged where, what was checked, what waits for the user.
- "Session 155" (2026-12-20): two windows at a higher threshold, replayed from the night's saved evidence (exploratory): "`shifted` or H in 2 windows" meets the shared-panel bars from H = 380, a value fitted on seen passages, and keeps 252 of the 1,134 plays of 10 s that two windows at 240 found; the wrong versions' hits overlap true 10 s plays'. `this file`
- "Session 156" (2026-12-20): the decision on the window rule carried out: `--shifted-windows` and the product's values `two-windows` and `overlapping` removed, `--window-rule shifted` kept, the two-grid search and the shared first pass out of the tree (held in `bba93940`); `identify`'s standard output (JSON, tracklist, table) and both harness product checks unchanged. `this file`
- "Session 158" (2026-12-20): the website's first complete version (`website/`, Astro with Svelte figures, for `gunfinger.razorjack.net`): "How it works" on real data with twelve figures, the research articles marked as drafts, the public material; `figure-data mix` (0981); figure 1's speed-only renders had been clipped and were exported again limited (0980); nothing published. `this file`
- "Session 159" (2026-12-20): website design approved, CLI output first, smaller headings, "How it works" opens on Kontempt, keyboard inspection of the spectrogram, visual checks on desktop and phone. `this file`
- "Session 160" (2026-12-20): website paper, third draft, original sources and numerical audit, findings and open questions. `this file`
- "Session 161" (2026-12-20): one project guide, CLI and harness documentation, website copy. `this file`

## Session 70

### What changed

The product did not change: the `gunfinger` binary is byte-identical to
`s69-final`'s. The harness's residual pilot (`mixes --kind drops
--residual`, session 65) gained, opt-in and tested:

- `--residual-timing` and `--residual-fix` take lists, so one run
  searches each case's plain and denser excerpts once and the masked
  residual (M, and MH without the partners' recordings) for every
  timing and fix. The report's `residual` nests the masked arms per
  timing (`maskings`) and fix (`fits`); its name adds `-fix-<fixes>`
  unless the only fix is `off`, so session 65's names hold.
- A measure of how far A's reference is off in time in the excerpt
  (`residual::lags`): per block of 8.2 s, the lag within 400 ms at which
  the reference's band levels (cube root of third-octave power) best
  correlate with the mixture's; a Theil-Sen line through those; each
  block refined within 3 frames of the line in 2 ms steps. The fix
  *Align* shifts the reference by that map before the gains are
  fitted; *Align, fine* also fits gains per 0.5 s instead of 1 s.
- Per case: the rip's line with the file the time map is on (hits,
  windows, speed), the seek offsets of the reference and played files
  (a render by seek against the decoded samples, 0127), and the gain
  fit's spread per band.
- Per masked detection at possible or above, the evidence the plain
  excerpt holds of it: the hits of the strongest agreeing detection
  when the excerpt over its span and 5 s either way is searched against
  its file alone on the rungs within 0.6% of its speed.
- Detected timing now takes its reference by 0257's rule (another rip
  where the store holds one, placed through the detected file's line);
  `ReferenceKind::Detected` is gone.

`scripts/analysis/residual_residue.py` summarises the new reports
(`--diagnose --probe` for step 1's measures). Both regressions stay
identical.

In short: another rip leaves A in the residual when it is another
transfer, 0.1-0.2% off in speed, which its stored peaks' line places
off in time in the excerpt (a median 12-28 ms); aligning the reference on the
mixture (*Align*) removes most of that residue. With *Align*, A's time
map from the whole-mix detection does as well as the generator's. On
fresh test seeds at NAS scale the residual then confirms 61 of 64 quiet
and brief partners (plain 41), 46 confidently (plain 15), with no wrong
confident answer. Needing evidence in the original mixture (step 3's
rule) removed no wrong answer and dropped 10 of those partners.

### Experiments 0269-0271

| Run | Quiet and brief Bs confirmed / confident (plain) | A confident after masking | Wrong confident in M (MH) |
|---|---|---|---|
| 0269, development, NAS scale, truth: no fix; *Align*; *Align, fine* | 50 / 32; 61 / 38; 61 / 36 (40 / 8) | 115; 31; 32 of 403 other-rip cases | 0 (0) |
| 0269, development, 262 tracks, the same | 62 / 47; 63 / 45; 63 / 43 (41 / 8) | 20; 0; 0 of 132 | 0 (0) |
| 0270, development, detected timing: no fix; *Align* | NAS 49 / 32; 61 / 38. 262 tracks 62 / 47; 63 / 45 | NAS 116; 31. 262 tracks 26; 0 | 0 (0) |
| 0271, test seeds 2040 and 2041, NAS scale: truth, no fix; detected, no fix; detected, *Align*; with the rule (`H` 20) | 55 / 39; 55 / 39; 61 / 46; 51 / 42 (41 / 15) | other rips 125; 124; 33 of 420 | 2 (1); 2 (1); 0 (0); 0 (0) |
| 0271, the same at 262 tracks | 63 / 53; 62 / 53; 64 / 53; 52 / 47 (41 / 17) | corpus rips 26; 26; 0 of 145 | 0 (0) |

- The residue's cause (0269, NAS scale, true time map): 250 of 403
  other rips line up with the played file at speed 1 with about 26,400
  hits (A stays in 4); the 153 others run 0.1-0.2% off (median 1,673
  and 1,987 ppm where A stays), their line has fewer hits (median 7,510
  and 4,888 where A stays), the reference lands a median 12 ms (corpus)
  and 28 ms (NAS; 62 ms where A stays) off in the excerpt, and A stays
  in 111 of them. The gain fit's spread there is
  2.8 and 7.6 dB (0.3-0.9 where A goes) and falls to about 2 dB once
  aligned. The seek agrees with the decoded samples within 5 ms in 90 of
  95 and 20 of 20 cases; the reference is lossy under 256 kb/s in nearly
  every case either way, so encoding probably does not decide it (an
  inference). After *Align*, the 31 left are the rips off most
  (median 112 ms before the fix).
- Frozen on the development seeds: *Align* (73% fewer cases with A
  left, the bar half); `H` = 20 (the fallback: no bar kept three
  quarters of the 21 newly confirmed partners; 20 kept 6).
- The Cool Rock pair (0271, seed 2040): the plain search names the
  Mobb Deep Vs Urban Takover - Cool Rock upload confidently twice (385
  and 637 hits); the unaligned mask keeps both (A's residue in mix-07;
  in mix-15 a passage the plain excerpt holds), *Align* removes both
  from the confident answers (mix-07 keeps another detection of the
  upload as possible, 135 hits, as without a fix). Their
  plain evidence (385 and 638) is far above any bar.
- Wrong possible in M: 4-8 against plain's 181-349.

### Times on the Linux machine (32 workers)

| Run | Time | Peak memory |
|---|--:|--:|
| `regress session-54-linux`; `regress session-64-linux-nas` (start build) | 0:51; 4:00 | 0.4; 5.6 GB |
| Smoke: one mix, both timings, three fixes, 262 tracks | 3:55 | 0.9 GB |
| Development, 16 mixes, two timings, three fixes; four runs side by side: 262 tracks; NAS scale | 28:17-28:30; 56:24-57:28 | 4.6; 14.6 GB |
| Test seeds with renders, two timings, two fixes; four side by side: 262 tracks; NAS scale | 21:58-22:24; 45:59-46:52 | 7.1; 14.8 GB |
| `scripts/check.sh` (beside the development runs) | 22:37 | |
| `regress session-54-linux` (run build, beside the test runs) | 3:36 | 0.4 GB |
| Final: both regressions; smoke mix; `scripts/check.sh` | 0:51, 4:00; 3:54; 7:26 | 0.4, 5.7; 0.9 GB |

The runs' times are with four processes sharing 32 threads (load up to
about 150), so they do not give a product's cost; session 65's NAS-scale
run alone, with one timing and no fix, took 11-12 min.

### Final checks

`work/s70/final.sh` with `work/bin/s70-final/` (master after the
review's fixes, `b4c8bc9`): its `gunfinger` byte-identical to
`s69-final`'s; `regress session-54-linux` (0:51) and `regress
session-64-linux-nas` (4:00) identical, every report equal to its
baseline's apart from `wall_seconds`; the smoke mix run again gives the
run build's report exactly; `scripts/check.sh` green (7:26, 707 tests);
`docs/pair-verdicts.txt`, the NAS clusters file (`c4d3da2e7e37...`) and
the answer log at their start digests
(`work/s70/listening-digests-end.txt`).

### Decided this session, open to change

- Steps 1 and 2 shared their runs: each run searched the plain and
  denser excerpts once and the masked residual for both timings and all
  fixes; both pre-registrations were committed before the runs
  (`c3217e8`). Without a fix the runs reproduce 0255 and 0257 exactly.
- Before any run, the unit tests changed the lag measure: band levels
  are the cube root of power (the logarithm pulled a known 125 ms lag
  to 130 ms), and the refinement steps through eighths of a hop instead
  of fitting a parabola (4.5 ms off).
- *Align* was frozen (step 1's bar met); *Align, fine* did no better.
  Detected timing takes the same reference rule as the oracle, so where
  the store holds another rip the two timings render the same file.
- The evidence rule's bar fell back to 20 (no bar kept three quarters
  of the newly confirmed partners). The rule's evidence is a search of
  the plain excerpt against the detection's file alone, on the rungs
  within 0.6% of its speed; a check before freezing found its hits
  close to the plain arm's where both find B.
- The test seeds ran at both scales (time allowed), with true and
  detected timing, no fix and *Align*.
- The review (a separate agent, read-only) found no product change and
  no error in the code's arithmetic; it corrected several numbers and
  claims in the documents, and session 65's reports load again (brief
  70, 09:04).
- No product change, no ADR, nothing proposed for adoption.

### Questions this leaves for us

- Whether the 31-33 NAS rips that *Align* leaves behind need a finer
  time map (median 112 ms off before the fix; vinyl wow, or blocks
  under the 0.3 correlation), or a reference other than the first rip
  of the cluster.
- How a rule keeps out related versions that the original mixture
  holds (Cool Rock): evidence in the mixture does not separate them;
  *Align* removed the two seen here by taking them out with A.
- What the masked search costs in a product (one more search of each
  confident play's span per timing, plus the reference's decode and
  render), and where A's audio would come from with `--store-only`.
- Whether a partner found under a confident play should be printed
  (ADR 0019 marks it today), which needs an ADR.

### Questions for listening (none answered by agents)

None new: nothing in this session needs listening. Pending from
before: the pitch rides (Star Trails, Into Music), the Planet Dust (DC
Breaks Remix) cut, the Paragliders file against Konflict - Pendulum
(session 65), the 65 candidates in `work/s58/different-name-files.txt`.

### Handoff for the next session

1. Baselines unchanged: `session-54-linux` (262 tracks) and
   `session-64-linux-nas` (NAS scale). The NAS store: 40,674 records,
   revision `7210fc479da58376`; the NAS clusters file
   `c4d3da2e7e3720cbf4e79e4f7cf86d71493fc6349af639b323d814656a8b9e4f`,
   unchanged.
2. Builds: `work/bin/s70-start/` (= `s69-final`), `s70-run/` (every
   run), `s70-final/` (master; the final checks). The `gunfinger`
   binary is the same in all.
3. Data: `work/s70/` (logs in `logs/`; scripts `run.sh`, `start.sh`,
   `smoke.sh`, `dev.sh`, `test.sh`, `regress-run.sh`, `final.sh`,
   `same.py`); reports in `work/s70/w-<corpus|nas>-<2026|2028>/` and
   `work/s70/t-<corpus|nas>-<2040|2041>/` (under
   `reports/[library-nas-dnb-peaks/]ladder-turntable/`); summaries
   `work/s70/summary-{dev,test}-{nas,corpus}.{txt,json}`. The test seeds'
   renders are kept once, in `work/s70/t-nas-<seed>/mixes/` (about 1
   GB); the copies of session 39's renders and the second copies were
   deleted.
4. To run it again:
   ```sh
   E="work/bin/s70-final/gunfinger-eval --work W --panels work/s65/panels --ladder turntable --other-peaks-dir ~/.local/share/gunfinger/nas-dnb-peaks"
   $E mixes --kind drops --seed 2026 --count 16 --other-root /mnt/atlas/Music/dnb --tagged work/s39/tags-262.json --residual --residual-timing truth,detected --residual-fix off,align
   python3 -I scripts/analysis/residual_residue.py REPORT... --diagnose [--probe]
   ```
   Each run needs its own work directory (the residual's scratch
   directory is removed at the end of a run).
5. Proposal 4's state: with *Align* and detected timing the residual
   keeps the oracle's gain in generated double drops. Seeds 2036, 2039,
   2040 and 2041 are used as test seeds now. A next step would be real
   mixes' double drops (no truth beyond listening) or a product design
   note with an ADR; the evidence rule as built is not worth keeping.

### What else to know

- The held-out test set was not touched: no command named it, and no
  manifest or report of it was opened. Only generated mixes were
  searched (and Stakka through `regress`). The NAS was only read;
  `work/peaks` only read. `docs/pair-verdicts.txt` and the answer log
  unchanged.

## Session 72

### What changed

`gunfinger identify --under` (ADR 0025, status Proposed), off by
default: a quieter track under a confident one, proposal 4 of
`docs/research/2026-10-29-matching-and-archive-proposals.md` built into
the product after the user's answers of 2026-11-02. Without the option
nothing changes: every output of `identify` and `show` and both
regressions are byte-identical.

- The core gains `residual` (moved from the harness, unchanged in
  arithmetic: the mask, the lags, *Align*, the gain fit; `Mask::UNDER` is
  session 70's frozen setting, *Align* and `over` 2) and
  `decode::Decoder::render` (a stretch of a file as a mix played it:
  FFmpeg's seek, then the harness's speed filters, to the profile's
  rate). The harness's residual maps its `Fix` onto the core's `Mask`
  and reproduces session 70's smoke report exactly.
- The CLI's `under` runs the step after the report is built, once per
  confident tracklist entry: the entry's strongest play's file (the
  best-aligned rip) is decoded from the library at each segment's line,
  aligned and masked; the residual is searched with the same index,
  ladder and rule. Dropped: finds of the entry's files; of files that
  share material with the file taken out by their stored peaks
  (possible tier or above, `search_peaks` against that file alone); of
  files confident within 90 s; and found plays that are one track with a
  confident play within 90 s (ADR 0017's tests: lining up or tagged
  alike).
- The printing: a confident find is a tracklist entry at its start,
  marked `(under N.)` with the louder track's entry number; finds are
  grouped into entries as plays are; possible finds stay out of the
  tracklist. The table marks finds `under <file> (play N)` in time
  order; CSV gains a row per find and the columns `play` and
  `under_play` only when the step ran; JSON holds `under` (each find with `under: {play, asset}`) and
  `search.under`, so `--save-dir` searches again when the setting
  changes. Cue sheet and timeline leave finds out.
- `--store-only`, no library, or an unreadable library: the step does
  not run, with one line on stderr.

In short: the option finds the quiet partner the measured residual
finds, prints it as its own tracklist entry under the louder one, and
adds nothing to the Stakka mix's output at either scale. It costs about
1-3 s per confident entry (experiment 0272); session 73 decides whether
that is acceptable by default.

### Tests

- Core: the residual's tests moved with it (A over B: the mask removes
  A's peaks and keeps B's; the lags find a reference placed 125 ms
  early; *Align* takes out a record whose reference is off in time; the
  gain, the Theil-Sen line, the bands); `Decoder::render` at +5% on a
  turntable (pitch up) and with key lock (pitch kept), and past the end
  of a file (no audio).
- Harness: each `Fix` is the core `Mask` it was measured as.
- CLI (`under.rs`): the file taken out is the entry's strongest confident
  play; each drop rule; shared material by stored peaks (a remix holding
  half of A shares, an unrelated track does not); finds kept once across
  entries; finds that are one track grouped into one entry; the printing
  in every format (tracklist, table, CSV with and without the step, cue
  sheet and timeline unchanged, JSON saved and read back by `show`);
  validation of misplaced `under` marks.
- End to end (`a_quiet_track_under_a_confident_one_is_found_once_the_louder_is_taken_out`):
  a synthetic double drop, the quiet track 12 dB down and never alone;
  without the option the tracklist lists only the loud track, with it
  `2. 0:20 b (under 1.)`; `show` of the saved report; `--store-only`
  says the step does not run.
- With the option off: `identify --format json` and `show` in all six
  formats by `s70-final` and by this session's builds give the same bytes
  on the three development mixes at both scales (42 of 42); both
  regressions identical; the harness's residual smoke report equal to
  session 70's.

### First look (experiment 0272)

| Mix, scale | Confident entries | `identify` without; with `--under` | Found |
|---|--:|--:|---|
| Stakka, 262 tracks | 11 | 5.8 s; 29.3 s | nothing |
| Stakka, NAS scale | 11 | 18.4 s; 51.4 s | nothing |
| generated mix-00 (seed 2026), 262 tracks | 16 | 2.9 s; 18.8 s | `6. 11:08 Muffler - Nutcracker (Original Mix) (under 5.)`, right |
| the same, NAS scale | 17 | 13.8 s; 33.3 s | the same entry, with an `Extended Mix` upload under `titles disagree:` |

Peak memory at 262 tracks rose from 0.15-0.19 GB to 0.37-0.54 GB; at
NAS scale from 4.9-5.0 to 5.0-5.2 GB. The plain search had the partner
only as possible (207 hits), left out of the tracklist by ADR 0019.

### Decided this session, open to change

- The option's name `--under`; no configuration key yet.
- The reference is the strongest confident play of each confident
  tracklist entry (the product has no duplicate clusters); each segment
  places it by its own line, and the excerpt is the play's span.
- The product renders the reference straight to the profile's rate
  (`Decoder::render`); the harness renders at 44.1 kHz through a WAV.
  The gains are fitted from the mixture, so levels do not matter; the
  two renders were not compared sample by sample.
- Four drop rules (the entry's files; shared material by stored peaks;
  the same file confident within 90 s; one track with a confident play
  within 90 s), the second being the product's reading of the user's
  answer that related versions are not printed at first.
- The printing as in ADR 0025, item 10; the timeline and the cue sheet
  leave finds out.
- The step does not run whenever the catalog lists the store's own
  records (not only with `--store-only`).
- AGENTS.md's module map is not updated (it names neither the core's
  `residual` nor the CLI's `under`); left for the user.

### Questions this leaves for us

- Whether the cost (1-3 s per confident entry; the lag measure's eight
  phases and a search per entry) is acceptable by default, or needs
  work first (session 73).
- Whether the printing reads well in use: an entry `(under N.)` among
  the others, and the table's two rows when the plain search had the
  same track as possible.
- Whether the shared-material rule holds back played tracks that share
  only a sampled break with the louder one (not measured).

### Questions for listening (none answered by agents)

None new. Pending from before: the Planet Dust (DC Breaks Remix) cut
(unsure).

### Times on the Linux machine (32 workers)

| Run | Time | Peak memory |
|---|--:|--:|
| `regress session-54-linux`; `regress session-64-linux-nas` (start build) | 0:51; 4:10 | 0.4; 5.6 GB |
| Harness residual smoke (seed 2026, one mix, two timings, three fixes, 262 tracks) | 3:57 | 0.9 GB |
| `identify` of a development mix, `--under` off: 262 tracks; NAS scale | 4-6 s; 36-41 s (first NAS run 77 s, building the CLI's saved index) | 0.2; 5.0 GB |
| End-to-end test of `--under` (debug build) | 38 s | |
| `scripts/check.sh` (mid-session; final) | 7:59; 7:38 | |

### Final checks

`work/s72/final.sh` with `work/bin/s72-final/` (master at `8a372e4`):
with `--under` off, `identify --format json` and `show` in all six
formats on the three development mixes at both scales are
byte-identical to `s70-final`'s (42 of 42); `regress session-54-linux`
(0:51) and `regress session-64-linux-nas` (3:54) identical, every report
equal to its baseline's; the harness's residual smoke report equal to
session 70's; the first look run again gives the same tracklists (the
CSVs with `--under` differ only by the added `play` column);
`scripts/check.sh` green (7:38, 723 tests); `docs/pair-verdicts.txt`,
the NAS clusters file (`c4d3da2e7e37...`) and the answer log at their
start digests (`work/s72/listening-digests-end.txt`).

### Handoff for session 73

1. The option: `gunfinger [--config ~/.config/gunfinger/nas-dnb.toml]
   identify MIX --under [--verbose]`. `--verbose` prints "searched under
   N confident tracks in X s" beside the search's own time; `/usr/bin/time
   -v` gives the total and peak memory. Builds: `work/bin/s72-final/`
   (master); `s72-run2/` was the first look's.
2. The code: `crates/gunfinger/src/under.rs` (the step: `find`,
   `under_entry`, `placed`, the drop rules `Dropped`, `SharedMaterial`,
   `named_as_one_track`, `once_each`); `crates/gunfinger-core/src/residual.rs`
   (`Mask::UNDER`, `residual`, `lags`); `decode::Decoder::render`. Where
   the time goes is not yet measured apart: per entry, the FFmpeg decode
   of each segment from the library (the NAS over Ethernet at NAS
   scale), the mask (STFTs, `lags` on eight phases), the search of the
   residual (`jobs` threads) and a `search_peaks` per remaining file.
3. The first look (experiment 0272, `work/s72/look2/`,
   `work/s72/look-final/`): Stakka 5.8 s to 29.3 s at 262 tracks, 18.4 s
   to 51.4 s at NAS scale, nothing found; generated mix-00 2.9 s to
   18.8 s and 13.8 s to 33.3 s, the quiet partner found, right.
4. ADR 0025 is Proposed: the default and the cost are decided after
   session 73; the printing is to be judged in use. Measuring the
   recall of the product's step on generated mixes needs the truth
   beside `identify`'s reports (the harness's `mixes --residual` runs
   the same mask but chooses its reference and drops nothing).
5. Baselines unchanged: `session-54-linux` and `session-64-linux-nas`.
   The NAS store: 40,674 records, revision `7210fc479da58376`; the
   clusters file unchanged.
6. Data: `work/s72/` (scripts `run.sh`, `start.sh`, `smoke-harness.sh`,
   `off.sh`, `regress-run.sh`, `look.sh`, `check.sh`, `final.sh`,
   `same.py`; logs in `logs/`; option-off outputs in `off/` and
   `off-final/`). No renders were made.

### What else to know

- The held-out test set was not touched: no command named it, and no
  manifest or report of it was opened. Searched: the three development
  mixes and generated `drops-seed-2026/mix-00` (and Stakka through
  `regress`). The NAS and `work/peaks` were only read; the CLI wrote its
  saved NAS index to `$XDG_CACHE_HOME` on its first NAS run.
- `docs/pair-verdicts.txt` and the answer log unchanged; no question
  was asked or answered.

## Session 73

### What changed

The product did not change: `work/bin/s73-start/` is `s72-final`, and
`identify --under` stays off by default (ADR 0025, Proposed). This
session measured the option as shipped against the default on the same
inputs, under criteria registered in `docs/brief-73.md` before the
first run (J1 precision, J2 benefit, J3 cost at most twice the
default's time at NAS scale, J4 reliability). The harness's analysis
scripts gained, tested:

- `tracklist_score.py` reads plays found under others: it rebuilds their
  entries, checks each `(under N.)` line against the report, and scores
  the outcome with them (`under-summary`); `under-fates` judges the
  timing variant's dropped detections against the generator's truth.
- `under_score.py`: exclusion lists for manifest slots (`exclude`), the
  two tracklists compared (`diff`), finds against a manifest
  (`manifest`), the timing variant's lines (`fates`), A B B A timings
  (`cost`) and budget variants (`budget`).

A timing variant (`work/s73/wt-timing/`, a worktree, never merged;
diff in `work/s73/timing-variant.diff`) prints each entry's phases and
each detection's fate; its JSON equals the product's on all six
development runs.

In short: the option prints nothing new and nothing wrong on the
development mixes and Stakka's leave-outs, and 37 right partners on 32
generated double-drop mixes that the default leaves out; at NAS scale
it makes `identify` 2.8-2.9 times as slow (about 35 s more per hour of
mix), most of it the mask on one thread. J1, J2 and J4 are met; J3 is
not, and no budget meets it.

### Experiments 0273-0275

| Run | Result |
|---|---|
| 0273, D: three development mixes, 262 tracks and NAS scale | no entry gained or lost, no gap line changed; one possible find (razorjack, NAS: Into Music under Kinetic, 75 s before its own entry), out of the tracklist |
| 0273, L: Stakka's 14 leave-out patterns, both scales | nothing found under a confident play; tracklists unchanged |
| 0274, G: drops seeds 2050 and 2053 (32 mixes), NAS scale | 38 entries gained, all right; quiet partners printed 18 of 32 (default 2), brief 18 of 32 (6), unrelated inside 29 of 32 (20); 0 of 56 confident finds wrong; start a median 1.6 s late |
| 0274, G: long seed 2052 (4 mixes, 72-84 min) | nothing found; tracklists unchanged |
| 0275, cost, A B B A | NAS scale 2.8-2.9 times (+29-40 s a mix, about 35 s per hour of mix, +0.1-0.2 GB); 262 tracks 3.2-5.1 times (+12-25 s per hour, +0.3 GB) |
| 0275, budgets | span of at least 120 s: 82% of the time, 33 of 38 entries; the 8 longest per mix: 68%, 22 of 38; none halves the step at 90% of the gains |

- Where the step's time goes: the mask (one thread: STFTs and the lag
  measure's eight phases) 40-70%, the residual's search 14-42%, the
  decode 12-23%, the shared-material check under 1%.
- The shared-material rule held back only the pair drops' related
  versions (22 confident detections of 11 partners; the default leaves 9
  of them out and prints 2 as possible), as decided.
- One gained entry repeats a track already printed (another upload of
  Jo-S - Afterburner, 6.7 s apart in line and tagged differently, so ADR
  0017's rule keeps it apart).
- The fourth drop rule (one track with a confident play) dropped two
  right partners that no other play names: Chris SU & SKC - Black Out
  (seed 2050, 333 hits, confident), whose line puts its file's start
  0.5 s from where the line of Tee Bee - Two Faced's confident play
  (ending 36 s before the find) puts that file's start; and a quiet
  partner of seed 2053 found only as possible (111 hits), 3.5 s from
  Into Music's, ending 33 s before. Without the overlap condition the
  start test matches different tracks; in the generator's truth 7 second
  records of the 32 drops mixes have a file start within 5 s of a nearby
  play's, so this is not rare there.

### What the tracklist looks like

The development mixes print the same tracklist with and without the
option. The razorjack mix at NAS scale, both ways:

```text
 1.    0:01  Kemal and Rob Data - Konspiracy  (also: A-Konspiracy-Kemal_and_Rob_Data-sour, Kemal + Rob Data - Konspiracy)
 2.    2:10  Future Cut - Sex Drive  (titles disagree: Future Cut - The Specialist)
 3.    6:12  Narcosis - Escape Route  (also: AA-Escape_Route-Narcosis-sour)
 4.   10:48  Digital and Spirit - Phantom Force  (also: Digital & Spirit - Phantom Force)
 5.   14:40  Tee Bee - Two Faced (Drum&BassArena, React REACTCD201 disc 2 track 7) 2001  (titles disagree: Tee Bee - Two Faced)
 6.   17:23  Omni Trio - Kinetic
 7.   24:07  Carlito & DJ Addiction - Into Music (Drum&BassArena, React REACTCD201 disc 2 track 8) 2001  (titles disagree: Carlito & Addiction - Into Music)
 8.   29:13  Omni Trio - Artificial Life (Harp Tune)
 9.   31:04  Total Science - Yvon Is On  (titles disagree: Total Science - Yvon Is On (Drum&BassArena, React REACTCD201 disc 2 track 4) 2001)
10.   34:50  Marcus Intalex & ST Files - Balderdash (Drum&BassArena, React REACTCD201 disc 2 track 5) 2001  (titles disagree: Marcus Intalex & ST Files - Balderdash, Marcus Intalex & S.T.Files - Balderdash)
11.   39:06  Spirit - Out Of Control (Drum&BassArena, React REACTCD201 disc 2 track 3) 2001  (titles disagree: Spirit - Out Of Control)
12.   42:13  Dj Hidden - Skektics
```

With the option, the table (`-f human`) gains one row, the possible
find, in time order before Into Music's own row:

```text
22:14-22:52         0:45-1:25      +4.12%  possible       88  va-drum_n_bass_arena_lp-reactlp201-2001-sour/h-carlito_and_addiction-into_music-sour.mp3  under Omni_Trio-Even_Angels_Cast_Shadows-ASHADOW26CD-2001-XTC/10-Omni_Trio-Kinetic-XTC.mp3 (play 17)
```

Where the option changes a tracklist, generated mix-00 of seed 2050 at
NAS scale: three entries are added, marked with the louder track's
number, and the entries after them are numbered on.

```text
 6.    9:15  Noisia & Phace - Outsource (Misanthrop Remix)  (titles disagree: MINDSCAPE - new deal)
 7.    9:46  Aphrodite - Acid Life  (also: Aphrodite - Acid Life (Aphrodite Recordings APH37 B) 2001) (under 6.)
 8.   11:31  Stakka & Skynet - Decoy  (titles disagree: Stakka & Skynet - Decoy (Remastered))
 9.   14:38  Stakka And Skynet - Clockwork (Stakka Rmx)
10.   16:54  Kemal - Animation
11.   18:52  Gridlok - Struggle (under 10.)
      19:51  ID - ID (2:16 without a confident match; about 1-2 tracks)
12.   22:07  Gridlok - Dilusion
13.   22:34  Bassrk - My Failure (under 12.)
```

Without the option the same stretch reads `6. 9:15 Noisia & Phace`,
`7. 11:31 Stakka & Skynet - Decoy`, `8. 14:38`, `9. 16:54`, the gap
line, `10. 22:07 Gridlok - Dilusion`: Acid Life (quiet, 9 dB down),
Gridlok - Struggle (brief) and Bassrk - My Failure (the second record
of an unrelated double drop) are missing.

### A proposal for our decision on the default

By the registered criteria the step stays off by default until it is
faster: J3 fails (2.8-2.9 times at NAS scale), and no budget by the
louder play's length or a cap per mix meets it while keeping 90% of the
gains. The step's precision and benefit pass (J1, J2), so the default is
a choice of cost: about 35 s per hour of mix at NAS scale on the Linux
machine for the partners in 0274. Since the mask on one thread is 40-70%
of the step, a mask that uses the workers (each entry's mask in
parallel, or the lag measure's phases) would probably bring the step
near J3 (an inference: with the mask at a tenth of its time the NAS
ratio would be about 2.0-2.2); that would be a product change with its
own measurement. Speed comes last in the product's order (AGENTS.md),
so turning the step on as it is would also be consistent with the
user's decision to have it on by default subject to its cost, if we
judge 35 s per hour acceptable.

### Decided this session, open to change

- Seed 2051 replaced by 2053 (2051's held-out recordings leave no
  playable pair for the drops kind).
- The option's runs on G and L used the timing variant, whose JSON
  equals the product's on all six development runs; the NAS leave-outs
  ran with the option only, the default being the same report without
  `under` (the plays were identical in all 42 paired runs of D and G).
- Scoring of D and L against manifests counts a find right only inside
  a slot's span (its start to the next start); razorjack's starts are
  Gunfinger's, so the one possible find there is "not right" by rule,
  not by ear.
- No budget variant was built; the budgets in 0275 are computed from the
  timing variant's per-entry times and the gained entries.
- The rule "one track with a confident play" and the repeated Afterburner
  entry are recorded as open points, not changed.

### Questions this leaves for us

- The default (ADR 0025): off until the mask is faster, or on now at
  about 35 s per hour of mix at NAS scale.
- Whether the fourth drop rule should keep the overlap condition, or
  ask for tags alike, so that a chance alignment with a nearby track
  cannot drop a partner (two right partners dropped here, one of which
  would have been printed).
- Whether a find that repeats a track printed over the same passage
  through another upload should join that entry (ADR 0017's 5 s line
  test kept the Afterburner uploads apart).

### Questions for listening (none answered by agents)

- New, optional: razorjack mix, 22:14-22:52 (NAS scale): is Carlito &
  Addiction - Into Music already audible under Omni Trio - Kinetic there,
  two minutes before the manifest's slot 7? Not needed for any decision.
- Pending from before: the Planet Dust (DC Breaks Remix) cut (unsure).

### Times on the Linux machine (32 workers)

| Run | Time | Peak memory |
|---|--:|--:|
| `regress session-54-linux`; `regress session-64-linux-nas` (start build; the second beside the first render) | 0:50; 4:35 | 0.4; 5.6 GB |
| Renders (`mixes`, 262 tracks): drops 2050; drops 2053; long 2052 | 2:11; 1:12; 1:58 | 7.3; 7.3; 4.0 GB |
| A B B A, development mixes (24 runs and two warm-ups) | 10 min | |
| `identify`, 16 drops mixes, NAS scale, `--exclude-from`: default; `--under` (seed 2050) | 2:29; 6:44 | 5.4; 5.5 GB |
| The same, seed 2053; long mixes 2052 | 2:25; 6:28; 1:35; 2:53 | 5.5-5.6 GB |
| Stakka leave-out, NAS scale, `--under` (index built each time) | 0:45-1:00 | 5.2 GB |

Peak memory in this table is `/usr/bin/time`'s kilobytes over 10^6;
0275 gives GiB (5.4 GB here is 5.2 GiB there). Seed 2053's default run
(06:22-06:25) shared the machine with the scoring of seed 2050
(`tracklist_score.py`, reading the NAS store's tags), and the timing
variant's NAS run of the Nocny mix (06:12-06:13) took 1:31 against the
product's 1:01 with a step of the same length (42.0 s against 40.3 s),
so something else probably ran then; neither enters 0275, whose times
are the A B B A runs and seed 2050.

### Final checks

`work/s73/final.sh` with `work/bin/s73-final/` (master at `ea6f739`;
cargo had nothing to rebuild, so it is byte-identical to `s72-final`):
`regress session-54-linux` (0:51) and `regress session-64-linux-nas`
(3:55) identical, every report equal to its baseline's;
`scripts/check.sh` green (7:37, 723 Rust tests, 66 analysis tests); the
analysis tests run again after the review's fixes to the scripts (68,
OK); `docs/pair-verdicts.txt`, the NAS clusters file
(`c4d3da2e7e37...`) and the answer log at their start digests
(`work/s73/listening-digests-end.txt`).

### Handoff for the next session

1. ADR 0025 stays Proposed; its "Open points, measured in session 73"
   hold the numbers for the default. Nothing in the product changed.
2. Builds: `work/bin/s73-start/` (= `s72-final`), `s73-timing/` (the
   timing variant, worktree `work/s73/wt-timing/`, never merged),
   `s73-final/` (master).
3. Data: `work/s73/` (scripts `run.sh`, `start.sh`, `gen.sh`,
   `cost.sh`, `effect.sh`, `leave-nas.sh`, `queue.sh`, `after.sh`,
   `final.sh`; logs in `logs/`). D's reports `dev/<scale>-<mix>-<a1|b1|b2|a2|t>.json`
   and `fates-*.json`; G's renders `gen/mixes/` (1.3 GB) and
   reports `g/<set>/<default|under>/mix-NN.{json,txt}`, scores
   `scores-<seed>-<default|under>.json`, `fates-<seed>.json`; L's
   exclusion lists and reports `leave/`; `cost.json`.
4. To run it again:
   ```sh
   G=work/bin/s73-final/gunfinger
   $G --config ~/.config/gunfinger/nas-dnb.toml identify MIX --under --verbose -f json
   python3 -I scripts/analysis/under_score.py cost work/s73/logs work/s73/dev nas-stakka
   python3 -I scripts/analysis/tracklist_score.py under-summary work/s73/scores-2050-under.json
   ```
5. If the step is to be made faster: the mask (`residual::residual`,
   `lags`) runs on one thread once per confident entry; the residual's
   search already uses the workers.
6. Baselines unchanged: `session-54-linux` and `session-64-linux-nas`.
   The NAS store: 40,674 records, revision `7210fc479da58376`; the
   clusters file unchanged.

### What else to know

- The held-out test set was not touched: no command named it, and no
  manifest or report of it was opened. Searched: the three development
  mixes (and Stakka's leave-outs), generated drops seeds 2050 and 2053
  and long seed 2052, and Stakka through `regress`. The NAS and
  `work/peaks` were only read.
- `docs/pair-verdicts.txt` and the answer log unchanged; no question
  was asked or answered.

## Session 74

### What changed

The product did not change: the `gunfinger` binary of the run build is
byte-identical to `s73-final`'s. The harness gained `gunfinger-eval
break-search` (`break_search.rs`, wired in `commands/shared.rs`),
opt-in and tested, a pilot of the user's question "I like this break
and have heard it before: which tracks use it?" (docs/status.md,
2026-10-31). A query names a file and a span of 20 s; the span's stored
peaks are searched against the whole index the harness builds, on the
turntable ladder (±8%), once with every posting list and once with the
fullest 1% set aside as the first pass sets them aside (ADR 0014). Each
file is listed once at its strongest detection of 20 hits or more,
strongest first, with its relative speed and where the passage lies in
it; the query's own duplicate cluster is listed apart; for the 20
strongest other files the whole query is measured against that file
alone (the *reach*: a rip or version goes on matching beyond the
passage). `scripts/analysis/break_search.py` scores the reports
(tested). Pre-registered in `56a2ec0` (brief 74), the cases committed
in `46e441c` (`docs/experiments/data/0276-cases.json`) before any
scored run.

In short: the passage query finds the judged shared material and the
user's Special Branch partners (59 of 64 positives at NAS scale, 51 in
the first five), but ranks the expected file first only 25 times. A
famous break's passage lines up with hundreds of files at similar
strength (up to 403, 1% of the index), and the files above an expected
one are mostly other rips, other versions and other holders of the same
break, not chance. The filter hides most of a famous break's holders
(Special Branch: 124 other files with every list, 25 with it); searching
every list costs a median 5.5 thread seconds per query alone at NAS
scale. By the registered bar it is not yet worth a design note and an
ADR.

### Experiments 0276-0277

| Run | Result |
|---|---|
| 0276, NAS scale (40,696 files), every list | positives found 59 of 64 (A panel 18/20, B drum loops 5/7, C Special Branch 6/6, D `parts` edges 30/31), first 25, first five 51; missed: Watermelon both ways (key-locked passage, turntable ladder searched), drum loops 5 and 7, Omni Trio - Nu Birth |
| 0276, noise | random passages and intros: a median 0 other files at 20 hits; 13 of 40 random passages list another file reaching 60 s of the query, by title mostly another rip outside the NAS clusters, so the registered null *T* (726 hits) exceeds the expected files' median (72); passages of famous breaks list 120-403 files (Kill A Sound, Raid, Your Sound (Remix), License, Special Branch, and the random Double-J and Renegade - Terrorist) |
| 0276, exploratory | with files reaching 60 s of the query set apart (rips and versions by audio): 39 first, 53 in the first five; on random passages the strongest passage-only file has 29 hits at the 90th percentile |
| 0276, 262 tracks | 4 of 5 positives found, all first; random passages list at most 2 other files |
| 0277, the lists set aside | found 59 with every list, 56 filtered (three `parts` edges need every list); expected files keep a median 49% (C) and 64% (D) of their hits under the filter, the query's own file 75-81%; passage hashes set aside 15-21% for every group |
| 0277, cost | thread seconds per query, 32 at once: 7.96 (every list) and 1.55 (filtered) median; ten queries alone: 5.53 and 0.91; index load 2.6 s; 147 queries in both modes 55 s, 6.2 GiB |
| Registered bar | (1) fails on first (39%, bar 50%; group D 4 of 31), found 92% and first five 80% hold; (2) fails on *T*; (3) holds |

### Times on the Linux machine (32 workers)

| Run | Time | Peak memory |
|---|--:|--:|
| `regress session-54-linux`; `regress session-64-linux-nas` (start build) | 0:51; 3:57 | 0.4; 5.3 GiB |
| `pair`, the seven drum-loop pairs (NAS scale) | 0:21 | 0.2 GiB |
| `break-search`, 85 queries at 262 tracks, both modes | 0:01.2 | 0.27 GiB |
| `break-search`, 147 queries at NAS scale, both modes | 0:55 | 6.2 GiB |
| `break-search --jobs 1`, ten NAS-scale queries | 1:15 | 4.5 GiB |
| `regress session-54-linux`; `regress session-64-linux-nas` (run build) | 0:51; 3:48 | 0.4; 5.4 GiB |
| `scripts/check.sh` (before the review's fixes) | 7:55 | 1.5 GiB |
| `regress session-54-linux`; `regress session-64-linux-nas` (final build) | 0:51; 3:47 | 0.4; 5.3 GiB |
| `break-search`, the 147 NAS-scale queries again (final build) | 0:55 | 6.2 GiB |
| `scripts/check.sh` (final build) | 7:43 | 1.0 GiB |

### Final checks

`work/s74/final.sh` with `work/bin/s74-final/` (master at `e80cc26`):
its `gunfinger` byte-identical to `s73-final`'s; `regress
session-54-linux` (0:51) and `regress session-64-linux-nas` (3:47)
identical, every report equal to its baseline's apart from
`wall_seconds`; the 147 NAS-scale queries give the run build's report
again apart from timings (the review's code changes moved nothing);
`scripts/check.sh` green (7:43, 726 Rust tests and the analysis tests);
`docs/pair-verdicts.txt`, the NAS clusters file (`c4d3da2e7e37...`)
and the answer log at their start digests
(`work/s74/listening-digests-end.txt`).

### Decided this session, open to change

- The passage is 20 s, the upper end of the prompt's 10-20 s, so that a
  break holds enough hits; files are listed from 20 hits (below
  `holders`' 30) for the same reason.
- Only the turntable ladder was searched (a break sampled at another
  pitch is a resampling); the Watermelon pair's passage plays key-locked
  and was missed.
- Group D's cases were chosen by reading titles: `parts` candidates
  answered `one` whose edge part is another title and not another
  version of the same tune (32, one per recording). They come from the
  filtered stored-peak search, so they favour the filtered mode.
- The registered null (the 95th percentile of random passages'
  strongest other file) counts other rips outside the NAS clusters; the
  reach-based reading that sets them apart is exploratory.
- A cost run of ten queries alone (`--jobs 1`) was added after the main
  run, to measure thread seconds without 31 other queries running.

### Questions this leaves for us

- Whether a command is wanted at all, and in what form: it would search
  every list, mark files that match beyond the passage as rips or
  versions, and print holders with their speeds, never a title claim.
- How to order hundreds of holders of one famous break; hits do not
  order them for a listener.
- Whether to search the key-locked ladder as well (Watermelon), and a
  range wider than ±8% (breaks sampled at other pitches).
- Whether the reach should replace the clusters file for listing rips
  apart: the NAS clusters hold only the corpus recordings' rips, so
  another rip of any other recording is listed as an "other" file.

### Questions for listening (none answered by agents)

For each passage, do these files play the same break as the query's
span? From 0276's lists with every list, the strongest files that do not
match beyond the passage:

1. Special Branch (UFOLP001 rip) at 4:10-4:30: Ray Keith - Dark
   Soldier (VIP Mix) at 5:16, Cyba Space - I Bless The Day (Ray Keith
   Remix) at 5:45, Ray Keith - I Bless The Day at 5:40, Ray Keith -
   Dark Soldier (Back In The Day Mix) at 5:48, The Pressure Crew - Ready
   On The Left at 2:19, Dom & Roland - Analysis at 3:45 (204 files in
   all).
2. Krome & Time - License (Jungle Massive 2) at 5:00-5:20: Ray Keith -
   I Bless The Day at 5:43, Kratos - Options at 5:11, Brainkillers -
   Press The Buzzer at 1:45, Native Minds - Soulfire at 0:18, Ned Ryder
   - U As 1 (VIP Remix) at 0:54 (347 files).
3. Bigger Star - Raid at 6:00-6:20: Swift & Zinc - Rockin' With The
   Best at 5:28, DJ Tamsin & Monk - A Better Place (DJ Trace Remix) at
   4:33, Terry Tee - Kill A Sound at 4:49, Vorte-x - Self Destruct at
   1:18 (390 files).
4. A random passage, John B vs MC Justiyc - Double-J (Club Mix) at
   5:08-5:28: is it a break, and do Ray Keith - I Bless The Day at 5:41
   and Undercover Business - Opera at 3:02 hold it (207 files)?

Ray Keith - I Bless The Day's passage near 5:40 is among the strongest
holders for three of these four queries.

### Handoff

1. State: master clean after the final commit; builds
   `work/bin/s74-final/` (master), `s74-run` (the reported runs) and
   `s74-start`.
2. Data: `work/s74/out/` (the reports: `break-262.json`,
   `break-nas.json`, `break-nas-cost.json`, `break-nas-final.json`),
   the summaries `work/s74/summary-*.json` and `posthoc-nas.json`, the
   query files, `cases.py` (writes the cases file) and `posthoc.py`
   (the exploratory readings), logs in `work/s74/logs/`; about 13 MB. No
   renders were made.
3. To run it again:
   ```sh
   E=work/bin/s74-final/gunfinger-eval
   $E --other-peaks-dir ~/.local/share/gunfinger/nas-dnb-peaks break-search QUERIES.json --out OUT.json
   python3 -I scripts/analysis/break_search.py docs/experiments/data/0276-cases.json OUT.json SUMMARY.json
   ```
   A query is `{"name", "file", "start_seconds", "end_seconds"}` with an
   optional `expected` list; `file` is a corpus path or
   `second-library/<path>`.

### What else to know

- The held-out test set was not touched: no command named it, and no
  manifest or report of it was opened. No mix was searched apart from
  Stakka through `regress`; the queries were library files' passages.
  The NAS and `work/peaks` were only read; `pair` wrote its report to
  `work/reports/library-nas-dnb-peaks/pairs-s74-drum-loops.json`, a new
  name that `regress` does not read.
- A read-only review by a separate agent (08:04-08:17) found no product
  change and confirmed most figures; it found group D's expected files
  wider than registered (not rescored; the bar's outcome is the same),
  overstated hit ranges, an unheard claim, the reach's gaps, unreported
  registered figures, and wording and style points; all fixed or stated
  (brief 74, 08:17).
- `docs/pair-verdicts.txt` and the answer log unchanged; no question
  was asked or answered.

## Session 75

### What changed

The product did not change: no code changed, and the `gunfinger` and
`gunfinger-eval` binaries are byte-identical to `s74-final`'s. With the
user's approval of 2026-10-31, the NAS store lost the 8 peak records, 99
skip notes and 8 tag notes (107 files) that the three ignore entries of
2026-10-31 leave out: `/sety/` (every file there is a DJ set), the folder
of the Virus on Kiss FM show of 3 May 2000 and the folder of the Lowdown
Vol 6 track fix. The 8 records were both Lowdown Vol 6 fix tracks
(Plastic, Outa Orbit), part 1 of the Kiss FM show and five sets in
`sety/`; the other files were too long for a record and had skip notes
only, among them experiment 0065's `sety/vertical.mp3`. Store-only runs
and the harness's `--other-peaks-dir` no longer search them.

In short: the prune changed nothing that is scored. Nine weak
candidates of two pruned files (6-8 hits) are gone; no cluster, pair
entry, panel or verdict named any of the 8, and the clusters file is
byte-identical. 25 other sweep queries changed in weak candidates or in
a confident detection's fitted speed (by at most 4e-4 percentage
points; one detection 14 hits stronger), because lists crossed the
set-aside cut (0242's mechanism): under the old index's lists all 720
sweep queries equal the old baseline less the pruned files' candidates.
The leave-out-3 Stakka scan's three Clockwork detections moved in speed
by less than 1e-5 percentage points, by inference for the same reason.
`session-75-linux-nas` is the NAS-scale baseline from now on.

### Experiment 0278

| | Before (session 64's baseline) | After |
|---|--:|--:|
| NAS store records, revision; skip notes | 40,674, `7210fc479da58376`; 1,926 | 40,666, `0bd3f0c23fabc698`; 1,827 |
| Sweep 2026: indexed assets; queries with identical detections | 40,571 | 40,563; 689 of 720 |
| Stakka scan; leave-outs 3, 11 | 11/11; 8/11; 0/11, 0 wrong | the same; 1 weak detection fewer each |
| Calibrate: weakest identifying, strongest false, false accepted; at 30+ hits | 704, 282, 7; 95 | the same |
| Clusters; pair entries; file | 284; 2,875; `c4d3da2e7e37...` | the same, byte for byte |

- Of the pruned files: SKC - Recharger (Black Sun Empire Remix) at -1%,
  0% and +1% each lose a candidate of the Lowdown Vol 6 fix's Plastic;
  Ed Rush & Optical - Sicknote at -3%, -1% and +1% one of
  `sety/Weekenders_1_-_Nocny_Trans.mp3`; each Stakka scan loses the
  Plastic at 51:33-51:44 (6 hits).
- Through the lists set aside (traced for the sweep): refits of
  confident right detections in 21 queries (Abduction, The Time The
  Place, Come Closer, The Pulse, Dominion; Dominion's dfect-dnb upload
  at -5% gains 14 hits, 303 to 317); Decoy at +3% and Magnetics at -5%
  and +5% lose a weak candidate, and in Konflict - RoadBlock at +1% a
  weak one gains a hit. In the sweep's index four lists lost 3-15
  postings of the 8 files and left the set aside, and one entered.
- By inference, the leave-out-3 scan's Clockwork speeds: hash 1141698,
  which holds 11-14 postings of each Clockwork file, lost 6 postings of
  the pruned files (9,938 to 9,932) and fell below the leave-out index's
  own cut, as it left the whole index's set aside in session 64. The
  three detections now have the full scan's speeds.

### Times on the Linux machine (32 workers)

| Run | Time | Peak memory |
|---|--:|--:|
| `regress session-54-linux` (start; step 4) | 0:51; 0:52 | 0.4 GiB |
| `regress session-64-linux-nas` (start) | 3:47 | 5.3 GiB |
| `doctor` with the NAS configuration (before, beside the corpus regression; after) | 0:06; 0:04 | |
| `prune`; `prune --yes` | 0:04; 0:04 | |
| `clusters --from-peaks --reuse-pairs` | 0.2 s | |
| `regress session-64-linux-nas` on the pruned store (the saved index built again) | 5:41 | 5.3 GiB |
| `sweep --set-aside-like` (both indexes in memory) | 2:31 | 8.6 GiB |
| `regress session-64-linux-nas`, final build, the saved index loaded | 3:49 | 5.3 GiB |
| `scripts/check.sh` (final) | 7:34 | 0.5 GiB |
| `regress session-54-linux`; `regress session-75-linux-nas` (final) | 0:51; 3:48 | 0.4; 5.4 GiB |

### Decided this session, open to change

- `doctor` and `prune` without `--yes` ran beside the start regressions
  (all only read), as in sessions 52 and 64.
- `prune` prints 20 paths per group, so the 107 files were checked by a
  separate count of the store's records and notes under the three
  entries (`work/s75/ignored_in_store.py`), equal to `prune`'s only
  group (115 items).
- The leave-out-3 scan's change is explained by inference, as session
  64's full-scan change was: `scan` has no `--set-aside-like`, and adding
  one was not needed to trace a speed move of less than 1e-5 percentage
  points with hits unchanged.
- `baseline session-75-linux-nas` copies the reports of the final
  build's `regress session-64-linux-nas`, identical to step 3's.

### Questions this leaves for us

- None new from the prune. The Clockwork detections' fitted speed
  moved from 1.0140502625 to 1.0140503276 in the full scan after session
  64's prune and in the leave-out-3 scan after this one, by inference
  each time because hash 1141698 left that index's set aside; harmless
  (hits unchanged, both right), and 0242 covers the mechanism.

### Questions for listening (none answered by agents)

- None new. Pending: the Planet Dust (DC Breaks Remix) cut (`unsure`);
  session 74's four break lists.

### Handoff for the next session

1. Baselines: `session-54-linux` (262 tracks, unchanged) and
   `session-75-linux-nas` (NAS scale, the pruned store); compare
   NAS-scale runs with `session-75-linux-nas`, not
   `session-64-linux-nas`.
2. The NAS store: 40,666 records, revision `0bd3f0c23fabc698`; 1,827
   skip notes; no records or notes of ignored files. The harness's saved
   index `work/indexes/library-nas-dnb-peaks.index` is current for it;
   the CLI's in `~/.cache/gunfinger/indexes/` is built again by the next
   `identify` with the NAS configuration. The pre-prune index (40,674
   records) survives as a hard link, `work/s75/indexes/pre-prune.index`,
   for `--set-aside-like`.
3. The NAS clusters file `work/reports/library-nas-dnb-peaks/duplicate-clusters.json`:
   SHA-256 `c4d3da2e7e3720cbf4e79e4f7cf86d71493fc6349af639b323d814656a8b9e4f`
   (unchanged), 284 clusters, 2,875 pair entries.
4. Builds: `work/bin/s75-start/` and `s75-final/` (master), both equal to
   `s74-final`.
5. Data: `work/s75/` (listings and logs in `logs/`,
   `ignored-in-store-before.tsv`, `where-before.tsv`, `diff-pruned.txt`,
   `pruned-reports/`, `cut-moved-whole.txt`, the clusters file before and
   after, the store's revisions, the sweep under the old lists in
   `wlike/`, `like-check.txt`); scripts `run.sh`, `start.sh`,
   `step1-list.sh`, `step2.sh`, `step3.sh`, `step23.sh`, `like.sh`,
   `step4.sh`, `final.sh`, `ignored_in_store.py`, `where.py`, `diff.py`,
   `same.py`, `cut_moved.py`, `list_holders.py`, `like_check.py`,
   `data.py`.
6. Reports outside the baseline that predate this prune may name the 8
   files; they change when run again.

### What else to know

- The held-out test set was not touched: no command named it, and no
  manifest or report of it was opened. The only mix searched was the
  Stakka development mix, through `regress`. Nothing ran on the
  candidate mixes of 0065 or on the NAS root's broadcast file; the
  prune deleted `sety/vertical.mp3`'s skip note and nothing else touched
  it. The NAS was only read; `prune --yes` ran once with the NAS
  configuration, after the listing of exactly the 107 files;
  `work/peaks` was only read.
- `docs/pair-verdicts.txt` and the answer log are at their start digests
  (`work/s75/listening-digests-start.txt`); no answer log was written; no
  manifest, committed panel or `docs/same-titles.txt` changed.
- A read-only review by a separate agent (08:57-09:06) confirmed every
  number and the rules; it found `CLAUDE.md`'s "unless brief 74", an
  ambiguous list of refits in 0278, the Clockwork cause stated as fact
  in these notes, a wrong time stamp, the Kiss FM show named two ways
  and the brief's account of which script searched what. All were fixed
  (brief 75, 09:06).
- Final checks with `work/bin/s75-final/` (08:56-09:08):
  `scripts/check.sh` green (7:34, 726 Rust tests); `regress
  session-54-linux` (0:51) and `regress session-75-linux-nas` (3:48)
  identical, every report equal to its baseline's apart from
  `wall_seconds`; `docs/pair-verdicts.txt`, the answer log and the NAS
  clusters file (`c4d3da2e7e37...`) at their start digests
  (`work/s75/listening-digests-end.txt`).

## Session 76

Brief `docs/brief-76.md`, checklist `docs/session-76-checklist.md`. A
documents session: no code, test, configuration or measurement changed,
so `regress` was not run and no experiment was written (the next number
stays 0279).

### What moved where

- `docs/roadmap.md` is 33,003 bytes (was 118,978): a preface that says
  how sessions update it, "The active queue" (item 11 marks the rewrite
  done), 32 items with a state, one next step, evidence numbers and the
  current facts, and "Done and closed" with 7 items. All 39 bold item
  names are kept, so quoted names still find their item. The old text
  is in `docs/roadmap-history.md` verbatim, from commit `009fe55`.
- `docs/session-notes.md` keeps sessions 70-76 and an index with one
  line per section heading (session, date, headline, file). Sessions
  2-39 are in `docs/history/session-notes-01-39.md`, sessions 40-69 in
  `docs/history/session-notes-40-69.md`, with their headings.
- `docs/status.md` keeps the entries from 2026-11-02 on, with an index
  naming the two history files and the 20 older entries that hold the
  user's answers, verdicts and decisions:
  `docs/history/status-2026-10-05-to-10-23.md` (to session 39) and
  `docs/history/status-2026-10-23-to-10-31.md` (sessions 40-70). The
  user's decisions of 2026-10-31 are in the second file.
- `docs/calibration.md` is 15,044 bytes (was 25,941): "Measured at NAS
  scale (session 5)" with its session 6-11 paragraphs, and "Changes
  since `poc-freeze-1`", are in `docs/history/calibration-history.md`;
  both headings stay with a pointer.
- `CLAUDE.md` items 3 and 4 name the notes' index and newest section and
  the newest status entries; `AGENTS.md`'s module map gained the core's
  `residual` and `decode::Decoder::render`, the CLI's `under` and eight
  harness modules (no rule changed); `docs/session-rules.md` gained the
  roadmap rule and the index lines; `README.md`'s list of documents
  names the history files.

### How to read and update the documents now

- At a start: `CLAUDE.md`'s list, which now means the roadmap's active
  queue and item lines, the newest notes section, the newest status
  entries and the decisions queue. Go to `docs/roadmap-history.md` or
  `docs/history/` only when an item line or a prompt points there;
  `grep -rn '"Session 52"' docs/session-notes.md` finds the file of an
  old section, and `grep -rn '^## Session 52$' docs/` the section.
- When a session touches a roadmap item, it changes the item's state,
  next step, evidence and current numbers in place and keeps its bold
  name; results go into the experiment file, the notes and status. A
  finished item becomes one line in "Done and closed".
- A session adds its notes section at the end with an index line, and
  one short status entry. When the kept notes grow past about ten
  sessions, a later documents session can move the oldest to
  `docs/history/` the same way (`work/s76/split.py` is the procedure;
  not a rule).

### Checks and findings

- `work/s76/verify.py` (not committed): every non-blank line of the old
  roadmap (1,766), notes (13,117), status (5,778) and calibration (187)
  is in the new files as a multiset, apart from one status line whose
  link became `../research/...` in its history file; 18 relative links,
  none broken; all 374 notes headings and 134 status headings kept,
  every `##` heading of the notes indexed. No tracked file held a
  path-and-line reference apart from the prompt's examples.
- A read-only review of the new roadmap against the old found one
  contradiction (the worker count, now corrected from 0167 and 0169) and
  dropped caveats, all restored (brief 76, 13:02).
- Added to `docs/decisions-queue.md`, item 9: `AGENTS.md` names two
  development sets, not three; `AGENTS.md` describes `docs/status.md` as
  holding exact commands and numbers. Item 9's worker-count question
  gained the later evidence.
- Unclear item states written as such rather than guessed: "Library
  identity and relocation" (whether session 32's Linux run closes the
  two risks) and the CPT003 mixed-CD point of "Library ignore file".
- Nothing needs listening. Baselines, builds and the NAS store are as
  session 75 left them: `session-54-linux`, `session-75-linux-nas`,
  `work/bin/s75-final/`, 40,666 records at `0bd3f0c23fabc698`, clusters
  `c4d3da2e7e37...`.
- Final checks (13:06): `scripts/check.sh` green (7:33);
  `docs/pair-verdicts.txt`, the answer log and the NAS clusters file at
  their start digests (`work/s76/listening-digests-end.txt`); no file
  under `crates/`, `scripts/`, `docs/panels/` or `corpus/` changed since
  `009fe55`; `git status` clean.

## Session 77

Brief `docs/brief-77.md`, checklist `docs/session-77-checklist.md`,
experiment 0279. The product did not change (the `gunfinger` binary is
byte-identical to `s75-final`'s); the harness and two analysis scripts
did.

### What changed

- `mixes::score_play` gives a generated mix's play the highest level
  among its matching detections (ADR 0013's rule); `best` (most hits)
  still places it, and `at_level` names the detection that gives the
  level when it is another. `grid`, the residual pilot,
  `counterexamples` (its override removed) and
  `scripts/analysis/span_rule.py`, `span_recall.py` follow.
- `gunfinger-eval rescore REPORT...` scores saved `mixes` and `grid`
  reports again from their detections and writes `<stem>-rescored.json`
  beside each, with the level moves, the rule's own effect and any drift.
- `regress` checks the sweep's queries (count; asset, start, speed and
  held-out status, in order) and each scan's set, audio, leave-outs and
  manifest tracks first, prints "incomparable" for a mismatch, compares
  whole reports apart from `wall_seconds`, and ends with one verdict
  line. `--strict` exits 1 on any difference; the default still returns
  success.
- `baseline NAME` writes `provenance.json` (the build's SHA-256, both
  stores' revisions, digests of the clusters, pair verdicts, same titles
  and panels, the profile, hash design, ladder and matcher's settings),
  which `regress` compares; `baseline --provenance-only NAME` adds it to
  a baseline whose reports today's build reproduces.

### Experiment 0279: what the scoring fix changed in saved reports

`rescore` over every saved `mixes` report under `work/` (202) and the
three `grid` reports: 6 of 54,477 plays moved, all possible to
confident, all in 0250's NAS-scale stereo-fault mixes of seed 2028 (Bad
Company - Oxygen in four reports, Balderdash in one; the sixth in an
uncited check). 0250's first halves go from 91/99 to 92/99 and the
variant's inverted second halves from 93/100 to 94/100; its bars and
conclusion stand, and it has an amendment. The other 37 citing
experiments move in no figure, and no play drifted for another reason.
The residual pilots' arms cannot be rescored without a search (an
upper bound of 463 of 60,337 arm plays, `work/s77/arm-bound.txt`).

### Times on the Linux machine (32 workers)

| Run | Time | Peak memory |
|---|--:|--:|
| `rescore`, 205 reports (541 MB) | 4 s | 0.16 GiB |
| `scripts/check.sh` (final) | 7:42 | |
| `regress session-54-linux`; with `--strict` | 0:51; 0:51 | 0.4 GiB |
| `regress session-75-linux-nas`; with `--strict` | 3:47; 3:48 | 5.3 GiB |
| `baseline --provenance-only`, corpus; NAS | 0.2 s; 0.5 s | |

### Decided this session, open to change

- The build is not a provenance input: `regress` prints another build
  on its own line and `--strict` does not fail on it (refactors change
  the build). `pair_verdicts` and the whole panels directory are inputs,
  as the prompt listed them, although the standard evaluation reads the
  verdicts only through the clusters file; the matcher's settings are
  stored in their `Debug` form, so a new `Matching` field makes the
  next `--strict` run fail on the provenance until a new baseline.
- A reordered sweep is incomparable: the comparison stays positional.
- Provenance was written beside the old baselines (`after_the_fact`)
  instead of saving new ones, because the final build reproduced their
  reports exactly.
- Rescored reports stay beside their saved ones, as asked; scripts of
  earlier sessions that glob a report directory
  (`query_side_bar.py`'s `mixes-stereo-*-seed-*.json`) now also match
  the `-rescored` copies. `work/s77/rescored-files.txt` lists all 205.

### Questions this leaves for us

- None that block. Whether `pair_verdicts` and every panel should stay
  provenance inputs (they make `regress` incomparable on changes no
  report can show).

### Questions for listening (none answered by agents)

- None new. Pending: the Planet Dust (DC Breaks Remix) cut (`unsure`);
  session 74's four break lists.

### Handoff for the next session

1. Baselines: `session-54-linux` (262 tracks) and `session-75-linux-nas`
   (NAS scale), unchanged reports, each now with a `provenance.json`
   (written by the final build, `after_the_fact`). Use them as before.
2. How to run: `gunfinger-eval regress session-54-linux` and
   `gunfinger-eval --other-peaks-dir ~/.local/share/gunfinger/nas-dnb-peaks
   regress session-75-linux-nas`; the last line says "every report
   equal to its baseline's apart from timing" or names the changed and
   incomparable reports. Add `--strict` for a change meant to keep every
   result (a refactor): it exits 1 on any difference. A session that
   saves a new baseline with `baseline NAME` gets the provenance with
   it; run it with the build that wrote the reports, right after
   `regress`.
3. The rescored reports: `<stem>-rescored.json` beside each report listed
   in `work/s77/rescored-files.txt` (per report and experiment:
   `docs/experiments/data/0279-rescored-generated-mixes.json`; the map
   `work/s77/report-map.tsv`; 0250's recomputation
   `work/s77/q0250/{before,after}.json`).
4. The NAS store: 40,666 records, revision `0bd3f0c23fabc698`; corpus 265
   records, `526a3b978eb3e411`. The NAS clusters file
   `c4d3da2e7e37...` (unchanged), 284 clusters.
5. Builds: `work/bin/s77-final/` (master at `82dc9c6`; its `gunfinger` is
   byte-identical to `s75-final`'s). `s77-start` and `s77-run` were
   deleted; `s75-final` is the other kept final build.
6. Left for session 78 (the active queue's item 1): the render cache's
   recipe fingerprint, the harness's FFmpeg calls under the core's
   watchdog, and `regress` coverage of the 2003 and Nocny scans. To
   rescore the residual pilots' arms, the pilots would have to be run
   again.
7. Scripts and data: `work/s77/` (`run.sh`, `start.sh`, `rescore.sh`,
   `final.sh`, `final2.sh`, `find_reports.py`, `summary.py`,
   `changed_plays.py`, `arm_bound.py`, `same.py`; logs in `logs/`, the
   first final queue's with the pre-review build in `logs/first-final/`).

### What else to know

- The held-out test set was not touched: no command named it, and no
  manifest or report of it was opened (the report inventory holds no
  path of it). The only mix searched was the Stakka development mix,
  through `regress`; `rescore` searches nothing. Nothing ran on the
  candidate mixes of 0065 or on the NAS root's broadcast file. The NAS
  and `work/peaks` were only read.
- `docs/pair-verdicts.txt`, the answer log and the NAS clusters file are
  at their start digests (`work/s77/listening-digests-end.txt`); no
  manifest, committed panel or `docs/same-titles.txt` changed.
- A read-only review by a subagent found no bug in the shipped Rust
  code and four points that were fixed before the final queue (the span
  scripts' old rule, `rescore`'s drift check on new reports,
  `--provenance-only` on stale reports, the panels walk), with wrong
  clock times in the brief (brief 77, step 7).

## Session 78

Brief `docs/brief-78.md`, checklist `docs/session-78-checklist.md`,
experiment 0280. The harness changed; the product's behaviour did not.
The `gunfinger` binary is no longer byte-identical to `s77-final`'s,
because the core's watcher gained `run_reporting` (its reader holds the
beat mode); `watch::run` behaves as before.

### What changed

- `render::Recipe` and `render::once`: a cached render is reused only
  when its receipt (`<name>.<ext>.complete`, now JSON with `bytes` and
  `recipe`) holds the same recipe: each source's path, size and
  modification time (no content digest), the caller's steps in `{:?}`
  form, and the renderer (`render::RENDERER`, "gunfinger-eval renders
  1", with the first and the `lib...` lines of `ffmpeg -version`; LAME's
  and Opus's versions are not among them). Anything else, older receipts
  included, renders afresh. All six caches use it: the sweep (and
  `recall`'s clean renders), `loss`, `recall`'s damaged renders,
  `shared`, `robust` and generated mixes (whose recipe now includes the
  stereo fault and every played file).
- Bump `render::RENDERER` by hand whenever a harness change alters what
  the same recipe renders (a constant in `robust`, a filter in `mixes`):
  the build's digest is deliberately not part of the recipe.
- FFmpeg in the harness runs under `gunfinger_core::decode::watch` with
  the core's 120 s: pipes (`render_samples*`, `render_stereo_samples`,
  `stereo::decode_stereo`, `ffmpeg -version`) under `watch::run`;
  encodes to a file with `-nostats -progress pipe:1` under
  `watch::run_reporting`, beating only when `out_time_us` or
  `total_size` changes. FFmpeg 8.1.3 repeats its last report every
  period while its input stalls (measured on a FIFO; the command is in
  brief 78), so a beat on any output would never stop a stalled
  encode. A source's metadata and first bytes are read under
  `watch::within`. `pair-review`'s `ffplay` stays outside (playback).
- `regress` runs and compares `scan-razorjack-2003-03-29.json` and
  `scan-nocny-trans-vertical-2002-08-23.json` (whole sets, no
  leave-outs) after Stakka's reports. A baseline without a report is
  "incomplete": printed, compared for what it holds, named in the last
  line; success without `--strict`, failure with it. Calibration still
  reads only the `--set`'s reports.

### Runs (0280)

| Run | Result | Wall | Peak memory |
|---|---|--:|--:|
| Corpus regress `session-54-linux`, `s78-run` (720 renders refused) | 4 held reports identical, 2 incomplete | 1:23 | 0.4 GiB |
| NAS regress `session-75-linux-nas`, first `s78-final` | the same | 4:49 | 5.5 GiB |
| Corpus regress `session-78-linux`, final build (720 refused again, see below); `--strict` | identical; identical | 1:24; 1:05 | 0.4 GiB |
| NAS regress `session-78-linux-nas`, final build; `--strict` | identical; identical | 4:59; 5:00 | 5.5 GiB |
| `scripts/check.sh`, final | green on the rerun (the first hit the "Text file busy" test race) | 7:37 | |

- The 720 sweep renders of seed 2026 were refused (size-only receipts,
  made before FFmpeg 8.1.3) and rendered again in about 18 s; results
  identical. 40,514 older receipts elsewhere under `work/` are refused on
  their next use (`work/sweep/seed-2027` and `seed-2028`, `work/recall/`,
  `work/robust/`, `work/shared/`, earlier sessions' scratch).
- The new scans: 2003 mix 7/7 (262 tracks) and 12/12 (NAS), Nocny 9/9
  and 17/17, 0 wrong; equal to 0238 and 0232.

### Decided this session, open to change

- No content digest of the sources (they would be read in full on each
  check, from the NAS for references); a same-size replacement with its
  modification time kept is not detected.
- No reuse across work directories: a store keyed by the recipe's digest
  is the next step, if wanted.
- `--strict` fails on an incomplete baseline.
- No leave-outs for the 2003 and Nocny scans in `regress`.

### Questions for listening (none answered by agents)

- None new. Pending: the Planet Dust (DC Breaks Remix) cut (`unsure`);
  session 74's four break lists.

### Handoff for the next session

1. Baselines: `session-78-linux` (262 tracks) and `session-78-linux-nas`
   (NAS scale), each with six reports (the sweep, the three
   development scans, Stakka's two leave-outs) and `provenance.json`.
   Use them from now on; `session-54-linux` and `session-75-linux-nas`
   now read as incomplete.
2. How to run: `gunfinger-eval regress session-78-linux` and
   `gunfinger-eval --other-peaks-dir ~/.local/share/gunfinger/nas-dnb-peaks
   regress session-78-linux-nas`, `--strict` for refactors. A NAS regress
   takes about 5:00 on the Linux machine (32 workers; session 77:
   3:47), a corpus regress about 1:05.
3. The NAS store: 40,666 records, revision `0bd3f0c23fabc698`; corpus 265
   records, `526a3b978eb3e411`. The NAS clusters file `c4d3da2e7e37...`
   (unchanged), 284 clusters.
4. Builds: `work/bin/s78-final/` (master at `9b0ac59`); `s77-final` is the
   other kept final build. `s78-start` and `s78-run` were deleted.
5. A session whose runs reuse old renders (generated mixes, `robust`,
   `recall`, `shared`) pays one re-render of each the first time; budget
   for it (a 30-80 minute generated mix renders in seconds to a minute).
6. Scripts and data: `work/s78/` (`regress.sh`, `scans.py`, logs in
   `logs/`, the NAS scan reports of 2026-10-21 in `old-reports/nas/`).

### What else to know

- The held-out test set was not touched: no command named it and no
  manifest or report of it was opened. The mixes searched were the three
  development mixes, through `regress`. Nothing ran on the candidate
  mixes of 0065 or on the NAS root's broadcast file. The NAS and
  `work/peaks` were only read.
- `docs/pair-verdicts.txt`, the answer log and the NAS clusters file are
  at their start digests (`work/s78/listening-digests-end.txt`); no
  manifest, committed panel or `docs/same-titles.txt` changed.
- A read-only review by a subagent found one bug, fixed before the final
  queue: `harmonic::reference` removed a receipt `encode` no longer
  writes, so `shared --harmonic` would have failed every measurement
  (nothing ran it this session). Also fixed: report counts in the
  documents, `--strict`'s message for an incomplete baseline, `robust`'s
  recipe listing files a condition does not read, and the renderer now
  holding FFmpeg's library versions, which refused the sweep's 720
  renders a second time in the final queue (about 18 s; brief 78,
  14:55).
- The first final `scripts/check.sh` failed on ADR 0020's "Text file
  busy" race in `decode::watch`'s stand-in tests (ETXTBSY on executing a
  script another test thread's fork held open); the rerun was green. The
  session's new stand-in tests make the race a little more likely; a
  retry on `ExecutableFileBusy` in the tests' spawns would remove it.

## Session 79

Brief `docs/brief-79.md`, checklist `docs/session-79-checklist.md`,
experiments 0281-0282. `identify --under` changed (still off by
default, ADR 0025 still Proposed); without the option every output is
byte-identical and both regressions are identical.

### What changed

- The fourth drop rule (`under::named_as_one_track`): a play found
  under an entry is dropped for lining up with a confident play only
  when the two are one passage of the mix (they overlap, or at most
  `PASSAGE_GAP_SECONDS`, 10 s, lie between them); the tag test keeps
  `MAX_GAP_SECONDS` (90 s). Rules 1-3 are unchanged.
- The step's two phases (`under::find`): each confident entry's
  reference is decoded and masked on its own worker
  (`parallel::map_in_order`, `Left::of`); then the residuals are
  searched in entry order, each search on the workers, with the drop
  rules and the shared-material check as before. No nested parallelism.
- Tests: the two saved failures of 0274 rebuilt from their geometry
  (kept), a repeated upload, an aligned unrelated drop inside the same
  passage and an upload tagged alike 60 s away (still dropped), and an
  end-to-end test of two double drops with `--jobs 1` and `--jobs 4`
  (identical JSON; 5-6 minutes in a debug build, with
  `--playback turntable`).

### Results

| Run | Result |
|---|---|
| 0281, A B C C B A, development mixes | NAS scale 1.85-2.01 times the default (before 2.85-2.94); +16-19 s per hour of mix; +2.0-2.8 GiB peak memory; J3 fails on Nocny by 0.3 s |
| 0281, identity | after = before byte for byte on all six runs; `--jobs 1` = 32 on Stakka at 262 tracks |
| 0282, G (2050, 2053) | the fix releases 5 plays, all Blackout and Splinter uploads; 39 entries gained, all right (38 before); 58 confident finds, 0 wrong |
| 0282, confirmation (2091, 2092) | the fix releases 4 plays, all right partners (Firewire, Spectre printed; Blindside possible); 45 entries gained, all right (43 before); 73 confident finds, 0 wrong |

### Decided this session, open to change

- The fix's window for lining up is `PASSAGE_GAP_SECONDS` (10 s), the
  gap that already joins a play's segments into one passage; the tag
  test keeps 90 s, since tags alike are evidence of one track at any
  distance within the neighbourhood.
- An aligned unrelated drop inside the same passage, lining up within
  5 s, is still dropped: the line test cannot tell it from an upload,
  as ADR 0017's entry rule cannot.
- ADR 0025's decision items 2 and 8 were edited in place to describe the
  option as it now is (the ADR is Proposed, so no superseding ADR).
- No cap on masks in flight: the memory is reported, not bounded.
- Experiment numbers follow the order the runs finished (0281 the
  cost, 0282 the drop rule).

### Questions this leaves for us

- The default (decisions queue item 2): about 17 s per hour of mix and
  about 2.4 GiB more peak memory at NAS scale on the Linux machine, with
  Nocny 0.3 s over the bar of twice.
- Whether a cap on masks in flight is wanted (memory against time).

### Questions for listening (none answered by agents)

- None new. Pending: the Planet Dust (DC Breaks Remix) cut (`unsure`);
  session 74's four break lists; session 73's optional razorjack
  question (Into Music under Kinetic at 22:14-22:52, NAS scale), still
  the one possible find on the development mixes.

### Times on the Linux machine (32 workers)

| Run | Time | Peak memory |
|---|--:|--:|
| A B C C B A, development mixes, both scales (36 runs, 2 warm-ups) | 22 min | |
| `identify`, 16 drops mixes at NAS scale, seed 2050: default; before; after | 2:29; 6:39; 4:05 | 5.2; 5.2; 6.8 GiB |
| The same, seed 2053 | 2:25; 6:19; 3:56 | 5.1; 5.2; 7.0 GiB |
| The same, seed 2091; seed 2092 | 2:29, 6:30, 4:00; 2:30, 6:37, 4:06 | 5.1, 5.2, 6.7; 5.1, 5.2, 6.7 GiB |
| Renders (`mixes`, 262 tracks): drops 2091; 2092 | 1:15; 1:17 | 7.5; 7.7 GiB |

### Handoff for the next session

1. ADR 0025 stays Proposed; "Open points, measured in session 79" and
   decisions queue item 2 hold the evidence for the default.
2. Builds: `work/bin/s79-final/` (master, `gunfinger` `5829ad77...`,
   `gunfinger-eval` `8e01bb7a...`). The runs used `s79-run` (from
   `5a988da`, `gunfinger` `6807f46e...`); the review's fixes changed only
   comments and test code in `under.rs`, which changes the binary through
   the source checksums in its line tables. `s78-final` is the other kept
   final build.
   `s79-start` (= `s78-final`), `s79-run` and `s77-final` were deleted.
   The fresh renders (`work/s79/gen/mixes/`) are kept for the decision
   session.
3. Baselines unchanged: `session-78-linux` and `session-78-linux-nas`.
   `regress` runs `gunfinger-eval`, which this session did not change
   (`8e01bb7a...` throughout); the CLI's option-off output was checked
   by the development runs (plays and gaps equal to the default's).
4. Data: `work/s79/` (scripts `run.sh`, `build.sh`, `cost.sh`,
   `cost.py`, `g.sh`, `gen.sh`, `score.sh`, `compare.py`, `queue.sh`,
   `queue2.sh`, `final.sh`, `regress.sh`; logs in `logs/`); D's reports
   `dev/<scale>-<mix>-<a|b|c><n>.json`; G's reports
   `g/drops-seed-<seed>/<default|before|after>/`, scores
   `scores-<seed>-<kind>.json`; the fresh renders `gen/mixes/` and
   exclusion lists `nas-exclude-209[12].txt`; `cost.json`.
5. To score again:
   ```sh
   sh work/s79/score.sh 2050
   python3 -I scripts/analysis/tracklist_score.py under-summary work/s79/scores-2050-after.json work/s79/scores-2053-after.json
   python3 -I work/s79/compare.py work/s79/g/drops-seed-2050/before work/s79/g/drops-seed-2050/after
   python3 -I work/s79/cost.py work/s79/logs work/s79/dev
   ```
6. The NAS store: 40,666 records, revision `0bd3f0c23fabc698`; corpus
   265, `526a3b978eb3e411`; the clusters file unchanged.

### Final checks

`work/s79/final.sh` (tmux `s79final`): `scripts/check.sh` green (12:20;
the end-to-end tests take 8:16 of it in a debug build, the new test of
the workers about 5.7 minutes alone); `regress session-78-linux --strict` (1:05) and `regress
session-78-linux-nas --strict` (4:57) identical, every report equal to
its baseline's. After the review's fixes (comments and test code in
`under.rs`, documents), `scripts/check.sh` green again (12:19) on the
final tree, and the final `gunfinger` gives the run build's bytes on
the Stakka mix at 262 tracks with and without `--under`.
`docs/pair-verdicts.txt`, the NAS clusters file and the answer log are
at their start digests (`work/s79/listening-digests-end.txt`).

### What else to know

- The held-out test set was not touched: no command named it and no
  manifest or report of it was opened. The mixes searched were the three
  development mixes and generated mixes (seeds 2050, 2053, 2091, 2092).
  Nothing ran on the candidate mixes of 0065 or on the NAS root's
  broadcast file. The NAS and `work/peaks` were only read.
- A read-only review by a subagent found no bug in the Rust change. It
  corrected figures: the memory rise stated against both the default
  and the option before, 16-19 s per hour (not 17-19), "up to one mask
  per worker" (a long mix on 32 workers could add about 6 GiB), and the
  saved failures' offsets (0.9 s and 1.5 s in the reports; 0274 gave
  0.5 s and 3.5 s). It also noted that the registration's phase
  breakdown was not measured; brief 79 records that as a deviation.
- The first queue's render of the fresh seeds failed for want of the
  corpus clusters file in the scratch work directory; it was copied and
  the render run again (brief 79, 16:45).

## Session 80

Brief `docs/brief-80.md` (the registration and every decision),
checklist `docs/session-80-checklist.md`, experiments 0283-0284. A
measurement session: `identify --under` and every product output are
unchanged (`gunfinger` `5829ad77...` throughout, = `s79-final`); ADR
0025 stays Proposed and the option off by default.

### What changed

- Harness: `mixes --kind drops --case <case>` (`mixes::drops::Case`):
  `key-locked-under`, `key-locked-over` (`PlannedPlay::key_locked`,
  rendered with `atempo`), `ride-over` (a ride of 1-3% over 5-15 s of the
  louder record, starting while the other plays at full level), `three`
  (`Scenario::Third`, a loud record over the quiet one's span),
  `mistaken-over` and `related-under` (a pair's played record as the
  louder or quieter record, marked `PlannedPlay::left_out`; its pairs
  come from `drops::with_played_record_indexed`). Without `--case`
  nothing changes (the seed tests); report and renders are named
  `drops-<case>-seed-<seed>`.
- `tracklist_score.py exclude-left-out`: adds the NAS files of every
  left-out recording to an exclusion list; `inside_of` reads `third`
  as inside the quiet block's first record.

### Results

| Case | Gained (right) | Confident finds under others (wrong) |
|---|--:|--:|
| plain, broadcast, key-locked-under, key-locked-over, ride-over, three (0283) | 86 (86) | 145 (0) |
| controls, 4 long mixes (0283) | 0 | 0 |
| mistaken-over (0284) | 11 (8) | 22 (3) |
| related-under (0284) | 3 (3) | 8 (0) |

The 3 of mistaken-over (by the script) are in the pair drops of mixes
01, 04 and 05, all of The Nine and China Cup, both out of the library
because other mixes of the case leave them out. One prints `ƆƐI3C -
China Cup` while China Cup plays (the same title by our judgment); two
print `The Nine (Evol Intent VIP)` while The Nine plays. By the
registration P1 failed in that case through those 2.

### Decided this session, open to change

- 12 mixes per case, one unused seed per case, chosen by probing seeds
  8001-8020 for a playable pair (only Clockwork's pair has both files
  tagged); the left-out cases without `--tagged`, drawing pairs whose
  related record may be NAS-only; key lock searched with `--playback
  both`; broadcast as a post-process of plain's renders; one exclusion
  list per case for all its mixes; no 262-track runs.
- "Dropped by rule" was not counted: the CLI's report holds only kept
  plays, and an output change was out of scope.

### Questions this leaves for us

- Decisions queue item 2: whether a related version (a VIP) of a
  partner that plays, printed when both records of a pair drop are out
  of the library, counts against the default.
- The scoring script reads no same-title judgments, and its `related`
  test needs the played record indexed, so a left-out record's family
  never counts; 0284's "unrelated" counts are read by hand.
- Why the shared-material drop kept The Nine VIP under the China Cup
  upload (`gunfinger-eval pair` on the two files would show it).
- The left-out cases' generator limits: left-out records are not
  beatmatched (their beat periods are not measured), and two left-out
  pairs may share a family (mistaken-over `mix-11` leaves out two
  Clockwork records); the exclusion follows clusters, not same-title
  judgments.

### Questions for listening (none answered by agents)

- Optional, generated: `work/s80/gen/mixes/drops-mistaken-over-seed-8008/`
  `mix-04.mp3` at 14:08-15:35 (The Nine VIP printed under a China Cup
  upload while The Nine plays) and `mix-01.mp3` at 15:31-16:27 (China
  Cup printed under The Nine VIP); `drops-key-locked-under-seed-8003/`
  `mix-01.mp3` at 21:14-22:49 (the default's Share Of Bitterness (Konflict
  Remix) over Konflict - Pendulum). These renders are kept; the others
  were deleted.
- Pending as before: the Planet Dust (DC Breaks Remix) cut, session 74's
  break lists, session 73's optional razorjack question.

### Times on the Linux machine (32 workers, renders running alongside)

| Run (12 mixes, NAS scale) | Default | `--under` |
|---|--:|--:|
| plain; broadcast | 1:59; 2:37 | 3:58; 4:12 |
| key-locked-under; -over (`--playback both`) | 3:51; 3:01 | 5:53; 4:41 |
| ride-over; three | 1:55; 1:55 | 3:07; 3:05 |
| mistaken-over; related-under | 1:51; 1:55 | 2:48; 3:05 |
| controls (4 long mixes) | 1:30 | 1:58 |

Renders (`mixes`, 262 tracks): 1:07-2:22 per case of 12 mixes; the
controls' 4 long mixes 3:49.

### Handoff for the next session

1. ADR 0025 Proposed; "Open points, measured in session 80" and
   decisions queue item 2 hold the evidence.
2. Builds: `work/bin/s80-final/` (master; `gunfinger` `5829ad77...`,
   `gunfinger-eval` `27fdbf19...`) and `s79-final`. The runs used
   `s80-run` (renders of the first six cases, `gunfinger-eval`
   `41bf0d3d...`) and `s80-run2` (the rest); `s80-start`, `s80-run` and
   `s80-run2` deleted.
3. Baselines unchanged: `session-78-linux` and `session-78-linux-nas`.
4. Data: `work/s80/` (scripts `gen.sh`, `broadcast.sh`, `id.sh`,
   `score.sh`, `analyse.py`, `possible.py`, `cases.txt`; logs `logs/`;
   reports `id/<case>/<default|under>/`; scores `scores/`; exclusion
   lists `excl/`; truth `gen/reports/`; `summary.json`).
5. To score again: `sh work/s80/score.sh <case>`, then
   `python3 -I work/s80/analyse.py <case>...`.
6. The NAS store: 40,666 records, revision `0bd3f0c23fabc698`; corpus
   265 records; the clusters file unchanged.

### Final checks

`work/s80/final.sh` (tmux `s80final`) with `s80-final`, built from
`69dd9f5` (the last code commit; later commits change documents only):
`scripts/check.sh` green (12:41); `regress session-78-linux --strict`
(720 of 720 sweep queries, every report equal to its baseline's) and
`regress session-78-linux-nas --strict` (4:51) identical.
`docs/pair-verdicts.txt`, the NAS clusters file and the answer log are
at their start digests (`work/s80/listening-digests-end.txt`). A
read-only review by a subagent found no change to the default draws,
renders or reports and corrected several readings in the documents
(brief 80, 19:15).

### What else to know

- The held-out test set was not touched; the mixes searched were
  generated ones only (seeds 8002-8011). Nothing ran on the candidate
  mixes of 0065 or the NAS root's broadcast file. The NAS and
  `work/peaks` were only read.
- The first render queue failed on seed 8001 (no playable pair) and
  then on mistaken-over (too few pairs); brief 80 records both.

## Session 81

Brief `docs/brief-81.md` (the registration and every decision),
checklist `docs/session-81-checklist.md`, experiments 0285-0287. A
measurement session: the product's behaviour and every default are
unchanged.

### What changed

- Core, opt-in: `SecondPassFit::IteratedShortChains` (the bounded fit
  only where `chain_speed` gives the mean of the rungs:
  `chains::speed_estimate` returns `SpeedEstimate::MeanOfRungs` for a
  chain of fewer than 3 lines or under 16 s between centres).
- Harness: `--second-pass-fit iterated-short`; `--set-aside-share
  SHARE` (the first pass sets aside another share of the fullest lists,
  so that only the cut moves; reports in `variant-set-aside-<share>/`);
  `grid` takes `--other-peaks-dir` and `--other-sample`.
- `Matching` has its own `Debug`, which prints `set_aside_share` only
  when given: provenance's "matching" string is what the derived form
  printed before, so `regress --strict` still compares with the
  session-78 baselines (the first strict run failed on that string
  alone, every report identical).
- `scripts/analysis/perturbation.py` (`compare`, `fits`): the registered
  measures for sweep and grid reports.

### Results

- Default (0285, 0287): no confident answer changed under any
  perturbation. A 10-20 s play's true detection moves by 5% or more
  6-7 times as often as a 25-40 s play's when files are added or
  removed at 262 tracks (the grid's plays: 8 recordings), and its speed
  by up to a rung; at NAS scale
  1-4 of 582 short detections move by 5% or more, by 16-32%; 30 s
  excerpts move by at most 3 hits. Short plays near the rule fail on
  windows, not hits, so the moves decide nothing today.
- The short-chain bounded fit (0286): most of the speed movement goes,
  short plays gain about a fifth of their hits, no confident change
  under perturbation either; at the base one 20 s play becomes
  confident and calibrate's strongest false rises from 100 to 107 at
  262 tracks (the Clockwork remix passage, 0252's B4 case). A1 and A3
  fail; not a candidate for an ADR proposal.

### Decided this session, open to change

- Recall's brief plays and the shared panels' development halves were
  not run (NAS scale only, 24-85 minutes per run in session 63); the
  NAS-scale grid was added instead (decided at 20:11, before its runs).
- Chain length is measured by the query's length: the reports hold no
  first-pass chain.
- The perturbation sizes: 400 NAS records added to 262 tracks, 100
  removed again, the cut at 0.99% and 1.01%, 2 copies of 50 drawn files;
  at NAS scale 420 records fewer and the cut at 1.01%. In both
  commands' 262-track indexes the 1.01% cut moved nothing (by
  inference, ties at the cut).

### Questions this leaves for us

- Decisions queue item 1: B(15) makes hits decide 15-20 s plays; 0285's
  panel on recall's brief plays near 200 hits is the missing check
  before the rule is frozen. Whether the short-chain fit should be
  considered together with the minimum span is ours (it lifts shared
  material).
- The fits (`grid`, `cross`, `iterated`, `iterated-short`) stay opt-in;
  the note says they are deleted once the minimum span is decided or
  dropped.
- Nothing needs listening.

### Handoff for the next session

1. Builds: `work/bin/s81-final/` (master, `94d1daf`; `gunfinger`
   `f3ad0628...`, `gunfinger-eval` `7db22b90...`) and `s80-final`. The runs
   used `s81-run` (the default's bases, the variant's `regress`),
   `s81-run3` (the rest; the same search code); `s81-start`,
   `s81-run`, `s81-run2` and `s81-run3` are deleted.
2. Baselines unchanged: `session-78-linux` and `session-78-linux-nas`.
3. Data: `work/s81/` (queues `q262.sh`, `q262b.sh`, `qnas.sh`,
   `qgridnas.sh`, `qoff.sh`; logs `logs/`; reports in `w/reports/`
   (262 tracks), `wnas/reports/` (NAS scale), `wreg/reports/` (the
   variant's `regress`); `summarise.py`, `summary.json`, `movers.py`,
   `windows.py`, `copied.txt`). The renders in the scratch directories
   are deleted (the grid's 960 renders with them; `grid` renders them
   again in about a minute).
4. To compare again: `python3 -I scripts/analysis/perturbation.py
   compare grid|sweep BASE.json PERTURBED.json`.
5. The NAS store: 40,666 records, revision `0bd3f0c23fabc698`; corpus
   store revision `526a3b978eb3e411`; the clusters file unchanged.

### Final checks

`work/s81/final.sh` and `final2.sh` (tmux) with `s81-final`, built from
`94d1daf` (the last code commit; later commits change documents only):
`scripts/check.sh` green on its fourth run (12:20). The first three
failed on `decode::watch`'s "Text file busy" race (session 78's note):
a fork on another test thread held the stand-in script open for
writing. `94d1daf` makes the tests' `stand_in` return the script only
once a probe run of it starts (test code only). `regress
session-78-linux --strict` (720 of 720 sweep queries, every report
equal) and `regress session-78-linux-nas --strict` identical, as they
were with the two earlier final builds. `docs/pair-verdicts.txt`, the
NAS clusters file and the answer log are at their start digests
(`work/s81/listening-digests-end.txt`). A read-only review by a
subagent found no code error and corrected several readings in the
documents (brief 81, 21:00; commits `ae03fb8`, `8f177b0`).

### What else to know

- The held-out test set was not touched; the only mixes searched were
  the three development mixes (by `regress`); the grid and the sweep
  search excerpts. Nothing ran on the candidate mixes of 0065 or the NAS
  root's broadcast file. The NAS and `work/peaks` were only read.

## Session 82

Brief `docs/brief-82.md` (the registration and every decision),
checklist `docs/session-82-checklist.md`, experiments 0288-0289. A
measurement session: the product's behaviour and every default are
unchanged.

### What changed

- Harness, opt-in: `--second-records DIR` (with `--other-peaks-dir`;
  `sweep`, `shared` and `second-records` only): every current record of
  the store DIR is a second record of the other library's file at the
  same path, indexed as its own asset `second-record/second-library/<path>`
  after every other record and scored as its file (`padding::original_path`).
  Leaving a file out leaves out both records. A saved index with second
  records is `indexes/library-<store>-second-records-<DIR name>.index`
  (its provenance holds sources, not peaks: rebuild after DIR changes);
  reports go to `second-records/` below the usual directory.
- `second_records::strongest`: of a file's two records' overlapping plays,
  only the stronger (level, then hits, then the first record) is kept,
  taken strongest first; hits are never added (tested).
- `variant-store --repair-inverted --repaired-only` writes only the
  records the polarity check repairs.
- `second-records QUERIES... --name N [--records both|second]
  [--set-aside-like INDEX]`: each query's plays per record and at the
  file (`second-records-<name>-<arm>.json`).

### Results

- 0288: with both records, the four plainly inverted recordings are
  confident in 48 of 48 excerpts and 4 of 4 mixes of each kind (correct
  polarity and as ripped); today's index finds only the second kind, the
  replaced records (R) only the first. No new file is named; no second
  record is named on another file's query. We - Polynesian Inventor
  (heard inverted in 2 of 7 windows, not flagged) loses its inverted
  windows' correct-polarity queries in every arm.
- 0289: every NAS-scale difference is the set-aside cut's (one check:
  `--set-aside-like`); at 262 tracks all but 2 sub-threshold candidates
  of a second record. The panels' confident and possible counts are
  unchanged. The second records add 0.011% of the NAS index's postings
  and no search time beyond noise (A B B A).
- The registered bar holds (A1-A6): worth an ADR proposal; the decision
  is the user's (decisions queue item 3, rewritten with what an ADR
  would decide).

### Decided this session, open to change

- The flag runs over a scratch library of 18 NAS files (the five 0262
  flagged, Polynesian Inventor, 12 wide unflagged census files), not
  over the whole NAS store (about 66 minutes).
- At 262 tracks the scratch store is the other library, with the NAS map
  and clusters files standing in for its own.
- `shared` scores a second record by its own name, so a confident one
  would count against the arm (`scan` refuses the option).
- `second-records --set-aside-like` was added during the session to
  attribute the plan queries' moves (not registered; no bar item rests
  on it).

### Questions this leaves for us

- Decisions queue item 3: adopt two records per flagged file by an ADR?
- Whether a check per window (for files inverted in part, such as
  Polynesian Inventor) is worth a registration.

### Questions for listening (none answered by agents)

- None new. We - Hello World stays unsure (the repair costs nothing
  either way under two records). The Planet Dust (DC Breaks Remix) cut
  stays unsure.

### Handoff for the next session

1. Builds: `work/bin/s82-final/` (master, `4abc92d`, the last code
   commit; `gunfinger` `f3ad06283ce8...`, unchanged since `s81-final`,
   `gunfinger-eval` `f4e86de4b796...`) and `s81-final`. The runs used
   `s82-run2` (the arms, the sweeps, the panels' B) and `s82-run3`
   (`--set-aside-like`, the timing), built before the review's code
   corrections; `s82-start` (= `s81-final`) ran the panels' T arm. All
   three are deleted.
2. Baselines unchanged: `session-78-linux` and `session-78-linux-nas`.
   NAS store 40,666 records, revision `0bd3f0c23fabc698`; corpus store
   `526a3b978eb3e411`; the clusters file unchanged.
3. Data in `work/s82/`: queues `qnas.sh`, `q262.sh`, `qattr.sh`,
   `qpanels-off.sh`, `qtime.sh`, `setup-stores.sh`; logs `logs/`
   (`queue.log` has every exit line); the scratch library `c/library`
   (byte copies of 18 NAS files), its records `c/today`, the second
   records `stores/second`; the queries `q/` and `q/plan.json`; reports
   in `woff/` (T), `won/` (B, R; with B's saved index, 4.6 GB, named
   before `4abc92d`'s naming) and
   `w262/`; scores `score-nas.json`, `score-262.json`; scripts
   `queries.py`, `picks.py`, `score.py`, `samefirst.py`, `moves.py`,
   `sweepcmp.py`, `panelcmp.py`, `compare.py`. The panels' renders are
   deleted; all of `work/s82/` is safe to delete.
4. Commands:

   ```sh
   E=work/bin/s82-final/gunfinger-eval; N=~/.local/share/gunfinger/nas-dnb-peaks
   $E --corpus work/s82/c --peaks-dir work/s82/c/today variant-store --out STORE --repair-inverted --repaired-only
   $E --work W --other-peaks-dir $N --second-records STORE second-records --name NAME QUERIES...
   $E --work W --other-peaks-dir $N --second-records STORE sweep --set-aside-like work/indexes/library-nas-dnb-peaks.index
   python3 -I work/s82/score.py work/s82/q/plan.json CLUSTERS OUT.json T=REPORT B=REPORT
   ```

### Final checks

`work/s82/final.sh` (tmux) with `s82-final`: `scripts/check.sh` green
(12:33, on its first run); `regress session-78-linux --strict` (1:04)
and `regress session-78-linux-nas --strict` (4:42) identical, 720 of
720 sweep queries and every report equal apart from timing.
`docs/pair-verdicts.txt`, the NAS clusters file and the answer log are
at their start digests (`work/s82/listening-digests-end.txt`). A
read-only review by a subagent found 24 points: one code error in
`strongest` (a chain of three overlapping plays could drop both of the
first two; it occurs in none of this session's reports) and smaller
code and document points; all fixed (brief 82, 22:55; `4abc92d`,
`8a3bb51`).

### What else to know

- The held-out test set was not touched; no mix was searched (the
  development mixes only by the final `regress`); the queries are
  excerpts and generated mixes. Nothing ran on the candidate mixes of
  0065 or the NAS root's broadcast file. The NAS was only read (18 files
  copied with `cp -p`); `work/peaks` only read.
- Slips, in brief 82: 0289's sweeps started before 0288 was committed;
  0288 was first committed over 40 lines.

## Session 83

Brief `docs/brief-83.md` (the registration and every decision),
checklist `docs/session-83-checklist.md`, experiments 0290-0291. A
measurement session: the product, its profile and every default are
unchanged, and master's code is unchanged (`git diff 50433c0 -- crates`
is empty).

### What changed

- Nothing in the code. The variants ran as builds of `50433c0` with
  `spread` set in `Profile::CURRENT` (`work/s83/variant-a.patch`,
  `variant-b.patch`), never merged, as session 29's `s29-span`: every
  harness command then runs on the variant's records, which carry their
  own profile identifier. Rebuild one with `git archive 50433c0 | tar -x
  -C DIR`, `patch DIR/crates/gunfinger-core/src/profile.rs < PATCH`
  and `cargo build --release` with its own `CARGO_TARGET_DIR`.
- `docs/decisions-queue.md` item 10 (the band profile: close it, or a
  revised registration); the roadmap's "Peaks across frequency bands"
  and active queue item 7.

### Results

- 0290: under the default matcher at 262 tracks both variants keep
  every answer of the sweeps (4 seeds), the development scans and
  leave-outs, `recall` (+109 NAS files), `grid` and `robust`, with no
  wrong confident answer; true hits of the development mixes rise 16-32%
  (a) and 24-39% (b); `loss` reproduces 0034 (Stakka's true hits on the
  rung 38,770 → 52,069 for a). B5 fails for both: recall's damaged sets
  gain +0.38 (a) and +1.21 (b) points against the registered +2; a loses
  `robust`'s equal-level blends (31 → 23 and 28 → 21 confident; 1,932
  overall against 1,938), b gains (1,969).
- 0291: on the shared panels' development halves a flags fewer queries
  on every panel and index (B2 holds); b flags more on panel 2 (8 → 16
  with everything indexed) and fails B2. B4's figures hold for both
  (margins 6.94× and 6.76× against 6.75×; audio not in the index 51 and
  52 hits, China Cup on The Nine), but its "unrelated" was read after the
  calibrate runs and one pair is unheard, so B4 is not shown.
- Neither variant passes its registration.

### Decided this session, open to change

- Variant builds instead of a harness option (no change in master).
- The other library at 262 tracks is byte copies of the 109 NAS files
  the development halves name, not the NAS store; the NAS map and
  clusters files stand in for its own. Two mixed-CD tracks the NAS's
  `.gunfingerignore` leaves out were removed (both recall sources, so 78
  of 80 searched).
- Arm b ran (the time allowed), in parallel with T's and a's last runs.

### Questions this leaves for us

- Decisions queue item 10: close the band profile, or register a
  revised test (variant b at NAS scale in a scratch store, with a
  precision bar on the shared panels).

### Questions for listening (none answered by agents)

- Aphrodite's APH33 EP: do Clean Decibel and From the East share
  material? The band profiles raise the pair from 38 to 83 hits
  (calibrate's false candidates, 0291). It matters only if the profile
  is taken further.
- The Planet Dust (DC Breaks Remix) cut stays unsure.

### Handoff for the next session

1. Builds: `work/bin/s83-final/` (master; `gunfinger` `f3ad06283ce8...`,
   `gunfinger-eval` `f4e86de4b796...`, byte-identical to `s82-final`)
   and `s82-final`. The variant builds and `s83-start` are deleted.
2. Baselines unchanged: `session-78-linux` and `session-78-linux-nas`.
   NAS store 40,666 records, revision `0bd3f0c23fabc698`; corpus store
   `526a3b978eb3e411`; the clusters file unchanged.
3. Data in `work/s83/`: the reports of every arm (`w-{T,a,b}/reports`,
   recall and shared under `library-other/`), logs (`logs/`,
   `queue.log` has every exit line), stats (`stats/`), the summaries
   (`protocol.json`, `panels.json`, `robustgrid.json`) and their
   scripts, the queues (`arm.sh`, `setup.sh`, `setup-b.sh`, `final.sh`),
   the file lists and the patches. Renders, stores, the scratch library
   and the variant builds are deleted; all of `work/s83/` is safe to
   delete.

### Final checks

`work/s83/final.sh` (tmux) with `s83-final`: `scripts/check.sh` green
(12:14, on its first run); `regress session-78-linux --strict` (1:04)
and `regress session-78-linux-nas --strict` (4:42) identical, 720 of
720 sweep queries and every report equal apart from timing.
`docs/pair-verdicts.txt`, the NAS clusters file and the answer log are
at their start digests (`work/s83/listening-digests-end.txt`). A
read-only review by a subagent recomputed the figures and found no
error in the tables; it corrected descriptions (panel 1's scenarios,
Phantom 2018's relation, a robust figure, the decomposed recall source)
and B4's verdict, now "not shown" (brief 83, 00:58; `4e8e3b7`).

### What else to know

- The held-out test set was not touched; only the three development
  mixes were searched, and generated excerpts. Nothing ran on the
  candidate mixes of 0065 or the NAS root's broadcast file. The NAS was
  only read (111 files copied with `cp -p`); `work/peaks` only read.
- Slips, in brief 83: the shared panels' searches started before 0290
  was written (one queue for every registered run); 0290 and 0291 were
  first committed over 40 lines; B4's reading of "unrelated" was written
  after the calibrate runs.

## Session 84

Brief `docs/brief-84.md` (the prompt, the registration and every
decision), checklist `docs/session-84-checklist.md`, experiments
0292-0293. A measurement session: no default, threshold or output of
the product changed; the CLI binary differs only because the core's
second suppression gained a public form (`search::joined`), and both
regressions are identical with the options off.

### What changed

- Harness: `--gap-rungs K` and `--gap-key-lock` (`gap_search.rs`,
  options of `Matching`; `bd7d2a4`): after the search, every stretch of
  10 s or more that no segment of a confident play covers is padded by
  10 s, searched on the 4K extra rungs or on the 41 key-locked rungs
  alone, and joined to the first search by the search's last
  suppression. Reports go to `variant-gap-rungs-K/` and
  `ladder-turntable/variant-gap-key-lock/`; only `sweep`, `scan`,
  `robust`, `mixes`, `recall`, `calibrate`, `baseline` and `regress`
  take them, and `--gap-key-lock` needs `--ladder turntable`.
- Harness: `mixes --playing edge-speeds|key-locked` (short mixes; every
  second play 8-10% from native speed, or key-locked), with the label in
  the report (`8d20d58`).
- Core: `search::joined` (the second suppression over detections of
  several searches), the existing `strongest_per_moment` behind it.
- Documents: the ladder-edge note's section "The targeted variant,
  measured", the roadmap's "The edge of the ladder" and active queue
  item 8 (the citation corrected to 0226-0230), decisions queue item 9.

### Results

- 0292: T1 and T2 recall what L1 and L2 recall in every sweep (edge
  speeds at both scales, other copies), plus the Siren Bass query that
  both lose, with fewer wrong possible answers; at NAS scale T1
  costs ×1.000-1.003 of the default's CPU on the development scans (L1
  ×1.045-1.047), since the default leaves no stretch of 10 s uncovered
  in Stakka or 2003 and 6.1% of Nocny. T2 adds the Cool Rock bootleg
  answer. In generated edge mixes T1 recovers 50 of 92 plays past 8.4%
  at NAS scale against L1's 56 (G3 fails; at 262 tracks 44 and 44):
  6 of its 8 losses are the returning play, whose possible detection joins the
  confident play of its first appearance (`plays::group`, 90 s) and so
  counts as covered. Neither T1 nor T2 passes.
- 0293: key lock over the gaps of the turntable ladder (G) passes: 97
  and 94 of 109 key-locked plays in generated mixes against both
  ladders' 99, every turntable play, robust identical (1,938), no new
  wrong answer, 0.56-0.58 times both ladders' CPU on the development
  scans at NAS scale.

### Decided this session, open to change

- Covered time follows `gaps::uncovered` with the segments of confident
  plays (ADR 0023), at 10 s and padded by 10 s; the join orders by hits
  (the second suppression as it is). Both choices cost plays in 0292
  and 0293; a revision is the next step.
- Extra rungs extend both ladders, as session 51's T_k.
- Key-lock runs were held back until 0292 was written (a wrapper in
  `work/bin/s84-run/`); C5's key-lock part ran after all (brief 84).

### Questions this leaves for us

- Whether to register a revised covered time: confident segments only
  (or a play's segments at its own alignment), and an ordering of the
  join that never drops a confident detection for a possible one; on
  new generated mixes (another seed) and with the returning play at a
  normal speed as a control.
- Decisions queue item 9: key lock over the gaps instead of both
  ladders over the whole mix (an ADR if adopted).

### Questions for listening (none answered by agents)

- None new. The Planet Dust (DC Breaks Remix) cut stays unsure.

### Handoff for the next session

1. Builds: `work/bin/s84-final/` (master) and `s83-final`. `s84-start`
   and `s84-run` are deleted.
2. Baselines unchanged: `session-78-linux` and `session-78-linux-nas`.
   NAS store 40,666 records, revision `0bd3f0c23fabc698`; corpus store
   `526a3b978eb3e411`; the clusters file unchanged.
3. Data in `work/s84/`: the scored reports (`w/reports/`, NAS scale
   under `library-nas-dnb-peaks/`, one directory per arm), the timing
   scans (`cpu/reports/`, `logs/cpu-*.json`, `logs/kcpu-*.json`), every
   log (`logs/`, `queue.log` has every exit line; status 3 marks the
   runs the wrapper held back or moved), the summaries (`summary/`), the
   scripts (`py/`; the queues `queue-*.sh`, `arms.sh`,
   `run.sh`); the scripts are committed as
   `scripts/analysis/gap_search_*.py`. The renders are deleted; all of
   `work/s84/` is safe to delete.

### Final checks

With `work/bin/s84-final/` (master; `gunfinger` `cf8393e36bad...`,
`gunfinger-eval` `40922689951c...`): `scripts/check.sh` green (04:14,
after the review's test fix); `regress session-78-linux --strict`
(1:04) and `regress session-78-linux-nas --strict` (4:50) identical,
720 of 720 sweep queries and every report equal apart from timing.
`docs/pair-verdicts.txt`, the NAS clusters file and the answer log are at
their start digests (`work/s84/listening-digests-end.txt`). A read-only
review by a subagent found no code or figure error; its corrections to
the descriptions (the returning plays among the losses, a reach figure,
times in brief 84), a merge case in `gap_search.rs`'s test, the scripts
and `AGENTS.md`'s module map were all taken (brief 84, 04:00).

### What else to know

- The held-out test set was not touched; only the three development
  mixes and generated audio were searched. Nothing ran on the candidate
  mixes of 0065 or the NAS root's broadcast file. The NAS was only
  read; `work/peaks` only read.
- Slips, in brief 84: the first queues interleaved 0293's runs with
  0292's (held back by the wrapper); the mixes report's name lacked the
  label (fixed, rerun); 0292 was first committed over 40 lines.

## Session 85

Brief `docs/brief-85.md` (the prompt, the registration and every
decision), checklist `docs/session-85-checklist.md`, experiment 0294. A
measurement session: no default, threshold or output of the product
changed, and the `gunfinger` binary is byte-identical to session 84's.

### What changed

- Harness: `--rarity` (`rarity.rs`, `38dce7d`), taken by `shared` and
  `recall` only, with the default matching only (since the review);
  reports go to `reports/rarity/`. Each second-pass
  detection of 30 hits or more is counted again at its alignment (the
  query analysed at its fitted speed, the asset's postings within 48
  frames of the line through its first hit, per 10 s window the densest
  run within 2 frames of 3 hits or more, only hits within its span), and
  each hit is weighted by `1 / ln(e + L)`, `L` its hash's postings in the
  index searched, set-aside lists included. The detection's `rarity`
  holds the hits found again, their weights' sum, the hits outside the
  set-aside lists and the median list length.
- `scripts/analysis/rarity.py` (tested in `test_rarity.py`): the
  registration's scores S1-S5, and an exploratory per-search comparison.
- Documents: the roadmap's active queue item 9 closed (one line under
  "Done and closed"), "The filter and famous breaks" and "A confidence
  statistic for shared material"; decisions queue items 7 and 8;
  `AGENTS.md`'s module map.

### Results

- 0294: at NAS scale, at equal hits, the mean weight `m` separates
  played from related detections on panel 1 (AUC 0.697, from the bands
  of 120-959 hits; the second form `k` gives 0.362) and not on panel 2
  (0.453); the overall AUC of the weighted score is that of raw hits
  (gains +0.002 and -0.001). Within the two families with many
  detections (fire, phantom-force) the related files' hits are commoner
  (0.69, 0.639); four other families above 0.5 rest on 2-14 played
  detections. Pooled, the mean weight most likely differs more between
  recordings than between own and shared material, and `recall`'s
  damaged true plays have commoner hits than shared material (0.395). At the rule's
  operating point a weighted cut accepting the same 930 related
  detections as 240 hits accepts 38 more of `recall`'s 4,436 right
  detections. The recount matches the second pass within 5% for 85.2%
  of played detections (registered validity line 90%).

### Decided this session, open to change

- The score is a recount in the harness, not a field of the core's
  `Evidence`, so the core and the CLI did not change; the recount's
  STFT starts at another sample than the second pass's, hence S5.
- Session 74's break lists were not rerun: `break-search` counts
  first-pass hits from stored peaks, another code path, and 0277
  measured the second form on them.
- Session 83's +109 store had been deleted; it was rebuilt by copying
  the NAS store's records of the same 109 files (`work/s85/stores/other`).
- A recount with the second pass's reach of 24 frames improved the
  match on +109's panel 2 (89.4% of played detections) without moving
  S2 (0.523 against 0.526); by the rule written before it ran, the
  scored runs were not repeated (brief 85, 05:01 and 05:07).

### Questions this leaves for us

- Whether a weight relative to each file's own hashes (the file's mean
  weight over its whole record) would keep the within-family separation
  across families; it would be a new registration on data these runs
  did not use. Otherwise `--rarity` goes in the diagnostics cleanup
  (decisions queue item 8).
- Decisions queue item 7: no candidate statistic for shared material is
  left in the active queue.

### Questions for listening (none answered by agents)

- None new. The Planet Dust (DC Breaks Remix) cut stays unsure.

### Handoff for the next session

1. Builds: `work/bin/s85-final/` (master) and `s84-final`. `s85-start`,
   `s85-run` and `s85-run2` are deleted.
2. Baselines unchanged: `session-78-linux` and `session-78-linux-nas`.
   NAS store 40,666 records, revision `0bd3f0c23fabc698`; corpus store
   `526a3b978eb3e411`; the clusters file unchanged.
3. Data in `work/s85/`: the scored reports (`w109/reports/library-other/rarity/`,
   `wnas/reports/library-nas-dnb-peaks/rarity/`; the 24-frame recount in
   `w109b/`), the summaries (`summary-*.json`), the +109 store
   (`stores/other`), the logs (`logs/`, `queue.log` has every exit
   line), the scripts (`run.sh`, `setup.sh`, `queue.sh`,
   `copy_records.py`, `show.py`). The renders are deleted; all of
   `work/s85/` is safe to delete.
4. To run it again:
   ```sh
   E=work/bin/s85-final/gunfinger-eval
   $E --work W --panels work/s33/panels --other-peaks-dir ~/.local/share/gunfinger/nas-dnb-peaks --rarity shared docs/panels/shared-material-seed-2026-development.json
   $E --work W --panels work/s33/panels --other-peaks-dir ~/.local/share/gunfinger/nas-dnb-peaks --rarity recall --queries clean,damaged,brief,brief-damaged
   python3 -I scripts/analysis/rarity.py OUT.json --shared REPORT docs/panels/shared-material-seed-2026.json --shared REPORT2 docs/panels/shared-material-2-seed-2026-development.json --recall RECALL... --clusters work/reports/library-nas-dnb-peaks/duplicate-clusters.json
   ```
   (`W` holds copies of the clusters and the map, and the saved index
   linked, as `work/s85/setup.sh` makes them.)

### Final checks

With `work/bin/s85-final/` (master at `9389458`; `gunfinger`
`cf8393e36bad...`, byte-identical to `s84-final`'s, `gunfinger-eval`
`c20a5f9cd80f...`): `scripts/check.sh` green (12:20); `regress
session-78-linux --strict` (1:04) and `regress session-78-linux-nas
--strict` (4:57) identical, 720 of 720 sweep queries and every report
equal apart from timing. `docs/pair-verdicts.txt`, the NAS clusters
file and the answer log are at their start digests
(`work/s85/listening-digests-end.txt`). A read-only review by a
subagent found every figure of 0294 equal to its data; its corrections
(overstated family results, the validity failure in the roadmap and the
queue, `recall`'s weak wrong detections, `--rarity` with matching
variants, comments, wording) were all taken (brief 85, 05:45). No test
runs a search with and without `--rarity`: `rarity::measure` takes the
detection by shared reference after the search, and the regressions
cover the option off.

### What else to know

- The held-out test set was not touched; no mix was searched apart from
  the three development mixes through `regress`; the queries were the
  panels' rendered passages and `recall`'s excerpts. Nothing ran on the
  candidate mixes of 0065 or the NAS root's broadcast file. The NAS and
  `work/peaks` were only read. No search named a validation half; for
  panel 1's families and versions `rarity.py` reads the whole panel's
  definitions (`docs/panels/shared-material-seed-2026.json`) and uses
  only the development scenarios' families.
- Times on the Linux machine, four runs at once (10, 8, 10 and 8 jobs):
  NAS panel 1 49:12 (6.3 GB peak), panel 2 37:01 (5.5 GB), `recall`
  49:08 (5.1 GB); +109 13:24, 7:30, 21:41. Not product timings.

## Session 86

Brief `docs/brief-86.md` (the prompt, the registration R1-R3, every
decision), checklist `docs/session-86-checklist.md`, experiments 0295
and 0296. A measurement session: the product did not change (the
`gunfinger` binary of `s86-final` is byte-identical to `s85-final`'s),
nor the stores, the NAS clusters file or the answer log.

### What changed

- Harness, opt-in and tested: `clusters --from-peaks --library-wide
  OUT` (`clusters::library_wide`): every file of the index a query, its
  candidates from its middle 20 s of stored peaks, each measured with
  the clusters' criterion unchanged; it writes OUT and OUT's
  `pairs.json`, refuses any file named `duplicate-clusters.json`, takes
  `--reuse-pairs PAIRS`, and names a verdict on a copy a corpus file
  stands for by the corpus file. `break-search --passage-ladder
  turntable|key-lock|both` (the global `--ladder` does not apply); each
  holder names its `playback`, which its reach follows. `questions
  breaks PICKS.json` (`audition/breaks.rs`): the same passage or chance.
- Scripts: `library_clusters.py`, `break_retrieval.py` (`--judgments`),
  `break_answers.py` (the answer log to judgments), with tests.
- Documents: the break-search note's "Session 86"; the roadmap's
  active queue item 10, "The filter and famous breaks", "Clustering
  precision"; decisions queue item 4; `docs/audition-questions.md`;
  `AGENTS.md`'s module map.

### Results

- 0295: 40,688 files in 35:41 (66,425 s CPU, 5.5 GiB); 4,880 clusters,
  4,664 of them (10,527 files) without a corpus file; all 811 old joins
  kept (one through a verdict alone), no old clusters merged, 5 sparse
  joins, 6 joins cut against verdicts. The conditions for labels hold.
- 0296: with them the null holds (95th percentile 46 hits, 729 with
  the clusters in use; expected median 72); both ladders find 63 of 66
  expected holders (Watermelon now) at a median 17.6 thread seconds;
  57% of the first 10 holders are unjudged, so the precision bar is
  undecided. Three of four conditions hold.

### Decided this session, open to change

- Session 74's group A had searched panel 1's validation half; this
  session left those 10 cases out (`data/0296-cases.json` is the set to
  rerun). Candidates from an excerpt, not whole files; chains against a
  verdict cut, not stopped. 0296's runs started under a minute before
  0295 was committed (brief 86, 07:00).

### Questions for listening (none answered by agents)

1. The pack `work/s86/pack/07-breaks-s86.json` (32 questions):
   unjudged holders at the top, middle and bottom of Special Branch
   250-270 s, License and Raid, and the null's five strongest finds.
2. 0295's 5 sparse joins and 3 cut chains (China Cup's `ƆƐI3C`
   upload, Mind Overload's Molten Beats rip, We Enter's v.3.0
   instrumental) and DJ Slip - Man Of Steal joined with Breaker 1; not
   yet made into questions.

### Handoff for the next session

1. Builds `work/bin/s86-final/` (master) and `s85-final`; the session's
   other builds are deleted. Baselines `session-78-linux` and
   `session-78-linux-nas`; stores and the NAS clusters file unchanged
   (NAS `0bd3f0c23fabc698`, corpus `526a3b978eb3e411`, `c4d3da2e7e37...`).
2. The scratch clusters `work/s86/clusters/library-wide.json` (the
   clusters file's format and names) and `library-wide.pairs.json`. As
   labels for negatives: copy the file into a scratch work directory as
   `reports/library-nas-dnb-peaks/duplicate-clusters.json` (as
   `work/s86/break.sh` does) or read it in a script, so that another rip
   of a query's recording is its own cluster. Replacing the clusters in
   use is a rebuild that needs the user's approval (queue item 4).
3. Again: `E --work W --panels work/s33/panels --other-peaks-dir N
   clusters --from-peaks --library-wide OUT --cut-sparsest`; `E ...
   break-search work/s86/queries-nas.json --out OUT --passage-ladder
   both`; `python3 -I scripts/analysis/break_retrieval.py
   docs/experiments/data/0296-cases.json CLUSTERS SUMMARY both=OUT
   --same-titles docs/same-titles.txt [--judgments TSV]` (`W` as
   `work/s86/setup.sh` and `break.sh` make it).
4. The pack: `gunfinger-eval audition work/s86/pack/07-breaks-s86.json`
   on the Linux machine (it names `/mnt/atlas/Music/dnb`); on the Mac,
   `gunfinger-eval questions breaks work/s86/pack/picks.json --out ...`
   first, with the default `--second-library-root`. Then
   `python3 -I scripts/analysis/break_answers.py QUESTIONS.json
   work/audition/answers.jsonl JUDGMENTS.tsv` and the scores with
   `--judgments JUDGMENTS.tsv`.
5. `work/s86/` (38 MB, plus hard links to the saved NAS index in `w/`
   and `wb/`): clusters, both break-search reports (`out/`), summaries,
   pack, logs, scripts. No renders.

### Final checks

With `work/bin/s86-final/` (master at `5d29677`; `gunfinger`
`cf8393e36bad...`, byte-identical to `s85-final`'s, `gunfinger-eval`
`58c1be41b896...`; `work/s86/final.sh`, log `work/s86/logs/final.log`):
`scripts/check.sh` green (12:32, the analysis tests 82); `regress
session-78-linux --strict` (1:04) and `regress session-78-linux-nas
--strict` (4:49) identical, 720 of 720 sweep queries and every report
equal apart from timing. `docs/pair-verdicts.txt`, the NAS clusters
file and the answer log are at their start digests
(`work/s86/listening-digests-end.txt`). A read-only review by a
subagent recomputed every figure; its corrections were taken (brief 86,
07:10).

## Session 87

Brief `docs/brief-87.md` (the prompt, the design, every decision),
checklist `docs/session-87-checklist.md`, experiment 0297. A
measurement session: the product did not change (the `gunfinger`
binary of `s87-final` is byte-identical to `s86-final`'s), nor the
stores, the NAS clusters file, the panels or the answer log.

### What changed

- Harness, tested: `gunfinger-eval families` (`families.rs`) builds a
  family key from stored relations and scores saved `sweep`, `recall`
  and `mixes` reports by family. Sources: the clusters in use (corpus
  and, with `--other-peaks-dir`, the NAS file), the library map, the
  verdicts, `docs/same-titles.txt`, the two frozen shared panels'
  families, and with `--scratch-clusters` a scratch clusters file.
  Tiers: `recording` (clusters, library map, `same` verdicts), `title`
  (plus same-title judgments), `relation` (plus every verdict pair, the
  panels' families, and stored clusters pairs covering 20% of the
  shorter file with 30 hits or more). No existing report changed.
- Scripts: `family_audit.py` (the split audit), `family_counts.py`
  (families of the library files any saved JSON names, looked up by
  file name when the data holds file names only), `family_reread.py`
  (0297's table), with tests.
- Documents: `AGENTS.md`'s module map; `docs/session-rules.md`'s rule
  on families points at the tools.

### Results (0297)

- No recording or relation family has files on both sides of any
  panel's split (recall, both shared panels, panel 1 against panel 2,
  the sweep and shared-mixes panels' held-out recordings), with or
  without the scratch clusters. `recall`'s tag key has not let a
  recording into both halves; 50 of its 80 development sources and 43
  of its 80 validation sources are in no stored relation at all.
- Outside the halves, the development mixes play two validation
  families (Clockwork of panel 1, Stab 2 Def of panel 2), so those
  recordings are development data already.
- The decisions rest on few families: ADR 0022 on 1 (China Cup; 0188's
  25 false confident detections are China Cup and Cool Rock), ADR 0019
  on the development mixes' 9 possible lines in 6 families and 0107
  (its recall part 1 family), the version verifier's and 0116-0118's
  wrong related plays on 4 (Fire 77-80%), the marked-play rules' shared
  plays (0215, 0216) on 1 (Clockwork) in every run. ADR 0021's rides
  (0175) and the residual oracle rows rest on tens of families.

### How to read the family figures

- `families` prints, per report, the items and their distinct
  families at each tier, then each rate twice: by item (the report's
  own figure) and by family (each family's rate, averaged with one vote
  per family), each with a 95% interval from 2,000 resamples of whole
  families (whole mixes for `mixes` reports; seed 87).
- The interval is the spread that the families give; with one family,
  or a rate of 0 or 1, it collapses to a point and says nothing. For
  zero events, read the family count instead: 0 wrong over K families
  bounds the per-family rate at about 3/K (95%). Under mix resampling
  a family played in two mixes stays one family.
- Family-weighted and item-weighted rates differ when families hold
  unequal numbers of items: 0124's rejections are 50% by negative and
  35% by family; the harness's scoring of 0274's drops renders recalls
  85% of plays and 80% of families. State the relation-tier count beside a query count.

### Decided this session, open to change

- The relation tier needs 30 hits as well as 20% coverage: coverage
  alone chained 679 files into one family (brief 87, 07:42).
- The key reads the shared panels' families, because four relations
  are recorded only there (brief 87, 07:50).
- Family figures are computed offline from saved reports, so `regress`
  compares the same reports as before.
- The relation tier leaves out 488 stored pairs of 30 hits or more
  under 20% coverage; with them 5,014 families instead of 5,074 and no
  conclusion changes (brief 87, 08:00).
- A read-only review by a subagent corrected 0297's 0188 and 0091 rows,
  the mix-resampling interval and the 0274 labels (brief 87, 08:00).

### Questions for listening (none answered by agents)

None new. The pack of session 86 (`work/s86/pack/07-breaks-s86.json`)
still waits.

### Handoff for the next session

1. Builds `work/bin/s87-final/` (master) and `s86-final`. Baselines
   `session-78-linux` and `session-78-linux-nas`; stores and the NAS
   clusters file unchanged (NAS `0bd3f0c23fabc698`, corpus
   `526a3b978eb3e411`, `c4d3da2e7e37...`).
2. The keys: `work/s87/key/in-use.json` and `with-scratch.json` (with
   session 86's `work/s86/clusters/library-wide.json`). Again: `E
   --panels work/s33/panels --other-peaks-dir N families
   [--scratch-clusters work/s86/clusters/library-wide.json] --out KEY
   [REPORTS...] [--summary OUT]`; `python3 -I
   scripts/analysis/family_audit.py docs/panels IN_USE WITH_SCRATCH
   OUT`; `python3 -I scripts/analysis/family_counts.py KEY DATA...`.
3. New relation families come only from new relations: new judged
   pairs or new real mixes (decisions queue item 6). A rule tested on
   shared material should name the families its negatives come from.

### Final checks

With `work/bin/s87-final/` (master at `91bbf83`; `gunfinger`
`cf8393e36bad...`, byte-identical to `s86-final`'s, `gunfinger-eval`
`8577f809d8a1...`; `work/s87/final.sh`, log `work/s87/logs/final.log`):
`scripts/check.sh` green (12:43, the analysis tests 92); `regress
session-78-linux --strict` (1:05) and `regress session-78-linux-nas
--strict` (4:42) identical, 720 of 720 sweep queries and every report
equal apart from timing. `docs/pair-verdicts.txt`, the NAS clusters
file and the answer log are at their start digests
(`work/s87/listening-digests-end.txt`). The session's other builds
(`s87-start`, `s87-run`) are deleted; `s85-final` and older finals are
left as they were. A read-only review by a subagent recomputed every
figure; its corrections were taken (brief 87, 08:00).

## Session 88

Brief `docs/brief-88.md` (the prompt, the registration, every decision),
checklist `docs/session-88-checklist.md`, experiment 0298. A measurement
session: the product did not change (`gunfinger` of `s88-run` is
byte-identical to `s87-final`'s), nor the stores, the NAS clusters file,
the panels or the answer log. ADR 0014's rule stays the default.

### What changed

- Harness, tested: `set_aside.rs` (`FixedCut`: a number of postings per
  list, derived by reading it off `Index::skipping_fullest`, written as
  JSON beside the saved index; `after_growth`, the rule that keeps it
  until the whole index's postings have grown past 10%, stated in the
  brief). `gunfinger-eval set-aside-threshold [--after FILE]` derives or
  decides, and prints the share set aside and a digest of the files and
  list lengths. `--set-aside-from FILE` applies it through
  `Index::skipping_hashes` (reports `variant-set-aside-above-<postings>`).
  `--replay-index FILE --replay-leave-out LIST` search a saved index by
  its own provenance and leave named files out of the index searched, so a
  prune is re-created in memory with no store written (the core is
  unchanged). Off: `regress --strict` identical at both scales.
- Documents: `AGENTS.md` (module map), roadmap (active queue item 11 and
  the fullest-lists bullet), decisions queue item 11, experiment 0298.

### Results (0298)

- The threshold: T = 9,932 postings from today's whole NAS index, 10,865
  of 1,086,456 lists (`work/indexes/library-nas-dnb-peaks.set-aside.json`).
  The replay is exact: the index before session 64's prune less its 12
  pruned files has today's lists; less the first 4 it has the lists of the
  index before session 75's prune (digests).
- Prune replays at NAS scale: under today's rule 7 and 25 of 720 sweep
  queries move (0254 and 0278 agree after their 6 pruned files' own
  candidates), under T 13 and 0; no confident file changes under either.
  The scans' confident fits move 8 detections under today's rule and 15
  under T (by at most 6.5e-6 and 3.5e-5 points), hits unchanged.
- T does not stop a prune: a list holding pruned postings shortens and
  crosses T (3 lists per prune in the whole index, 2 under the moving
  cut). At the first prune T moved more sweep queries than today's rule.
- Growth by exact copies, sweep only: 5%, T kept: 1.082% set aside; 20%,
  re-derived T = 11,904: 1.000% set aside; 20% with T unchanged: 1.350%.
  Against today's rule at the same grown index no confident file differs;
  642 (5%), 684 (20% T unchanged) and 178 (20% re-derived) of 720 queries
  move, mostly fits; against its own ungrown arm today's rule moves 323
  (5%) and 412 (20%) of 720, T kept 648 and 684, T re-derived 399; one
  low-hit confident detection moved by 36% of hits at 5% with T kept.
  Copies add postings, no hashes.
- 262 tracks: T = 118; a prune of 12 drawn files (4.5% of the library):
  sweep queries identical after it, 229 under today's rule, 191 under T.
- All four registered conditions hold (decisions queue item 11, with the
  caveats; condition 2's tracing was run for the sweep, 720 of 720 with
  state A's lists, and is an inference for the scans). Recommendation: keep ADR 0014's rule unless prunes or their
  checks become a routine cost.

### Decided this session, open to change

- The threshold is a sidecar beside the saved index, so that ADR 0011's
  format stays; an adoption would move it into the header (format 2).
- The growth limit is 10% (brief 88), simulated at 5% and 20%.
- The replay's states are read from one file (A, the index before
  session 64's prune) and its two prunes applied by leaving files out, so
  all three states come from the same read (digests check them).
- The review's corrections are noted in the brief.

### Questions for listening (none answered by agents)

None new. The pack of session 86 (`work/s86/pack/07-breaks-s86.json`)
still waits.

### Handoff for the next session

1. Builds `work/bin/s88-final/` (master) and `s87-final`; baselines
   `session-78-linux` and `session-78-linux-nas`; stores and the NAS
   clusters file unchanged (NAS `0bd3f0c23fabc698`, corpus
   `526a3b978eb3e411`, `c4d3da2e7e37...`).
2. The scratch: `work/s88/queue.sh`, `queue2.sh`, `trace.sh`,
   `compare.sh`, `refits.py`, `diff_arms.py`, `lists_cross.py`; reports
   in `work/s88/w/`, `work/s88/wg/`, `work/s88/w262/`.
   `work/s88/cut-g20-keep.json` has `postings` set by hand to 2e9 to
   force the "kept" branch of `after_growth`, for the 1.350% figure.
3. Again: `gunfinger-eval --other-peaks-dir NAS set-aside-threshold --out
   FILE [--after FILE]`; `--set-aside-from FILE` on the commands that
   search through `Matching::index` (sweep, scan, regress; `clusters`,
   `parts` and `break-search` call `skipping_fullest` directly and ignore it);
   a prune replayed with `--replay-index OLD.index --replay-leave-out
   LIST`, in a scratch `--work` directory.

### Times on the Linux machine (two lanes of 16 workers side by side)

| Run | Time | Peak memory |
|---|--:|--:|
| `regress session-78-linux --strict` (off) | 1:54 | 0.3 GiB |
| `regress session-78-linux-nas --strict` (off) | 9:04 | 5.2 GiB |
| one replay arm (NAS regress, loaded index) | 7:53-9:15 | 5.2 GiB |
| one growth sweep (build + 720 queries) | 5:07-7:48 | 4.9-5.8 GiB |

The times are not product timings: two runs shared the machine.

### Final checks

With `work/bin/s88-final/` (master at `3c9c788`; `gunfinger`
`cf8393e36bad...`, byte-identical to `s87-final`'s, `gunfinger-eval`
`bb520581bc09...`; `work/s88/final.sh`, logs `work/s88/logs/final*.log`):
`scripts/check.sh` green (12:40; the harness's 483 tests pass); `regress
session-78-linux --strict` (1:04) and `regress session-78-linux-nas
--strict` (4:42) identical, every report equal to its baseline's apart
from timing. `docs/pair-verdicts.txt`, the NAS clusters file and the
answer log are at their start digests
(`work/s88/listening-digests-end.txt`). The session's other builds
(`s88-start`, `s88-run`, `s88-trace`) and the scratch copies of the
sweep renders are deleted; `s87-final` and older finals are left as
they were. A read-only review by a subagent recomputed the figures;
its corrections were taken (brief 88, 09:55).

## Session 89

Brief `docs/brief-89.md` (the prompt, the orchestrating thread's message
on the design note, every decision and registration, both reviews),
checklist `docs/session-89-checklist.md`, ADR 0026, the design note
`docs/research/2026-12-05-invariant-engine-design.md`, experiments
0299-0303. The first session of the invariant engine: version 0 of a
second engine, written from Six & Leman (2014) and Six (2021) only, and
its first measurements beside the ladder at 262 tracks. The ladder engine
did not change: `regress --strict` is identical at both scales, and the
product's JSON report of the Stakka mix is byte-identical to
`s88-final`'s. The product binary itself is not byte-identical (the core
gained the engine's code, which no product command calls). The ladder's
stores, the NAS clusters file, the panels and the answer log are
unchanged.

### What changed

- Core, tested, `crates/gunfinger-core/src/invariant/`: the profile
  (`Profile::VERSION_0`), a constant-Q transform after Brown and Puckette
  on the FFT crate the core already uses, event points (strict maxima of
  a tile, refined over a 3x3 neighbourhood), hashes of three event
  points (25 bits; the fields are in the design note), an index of
  2^19 buckets with postings ordered by the time ratio, and the search:
  hits per asset and 10 s window, the ladder's 41 speeds tried as slopes,
  a cluster of offsets, a pitch shift within one bin, then the ladder's
  chains and `Detection`s (`Pass::Invariant`). Event points are stored in
  the peak store's record format under a profile id that starts with
  `events-`, in a directory of their own. No new crate, no SIMD, no
  `unsafe`.
- Harness, tested: the global `--engine <ladder|invariant>` (default
  ladder) on `sweep`, `scan` and `query-cost`, with reports under
  `reports/engine-invariant/`; `--invariant-peaks-dir` (default
  `work/invariant/peaks-262`); the commands `invariant-store`,
  `invariant-stats`, `event-density`, `event-survival` and `query-cost`.
  Under `--engine invariant` the harness refuses every ladder option and
  the other library.
- Documents: the design note, `AGENTS.md` (module map, the "No dead
  code" exception), `docs/references.md` (Brown 1991, Brown & Puckette
  1992), the roadmap ("The invariant engine" under "Matching", active
  queue item 12, pointers from "Longer hashes" and "Panako as an outside
  benchmark"), experiments 0299-0303.

### Version 0, as measured

8 kHz, a step of 64 samples (8 ms), 110 Hz to 3.5 kHz in 360 bins (72 per
octave), atoms with Brown's Q for 36 bins per octave (51.4: 0.47 s at
110 Hz, 15 ms at the top), a tile of ±11 steps and ±12 bins, a floor of
-60 dB. Profile id: `events-v0 rate=8000 step=64 cq=72/oct from=110Hz
bins=360 q=brown/36 tile=11x12 floor=-60 blur=3x3`. A triplet is an
anchor and the 2 loudest of the later event points within 128 steps and
±63 bins, at least 16 steps long, 20 triplets per second kept by summed
energy. A lookup reads the hash's bucket for time ratios within ±2 of 64.
Acceptance, provisional and not registered: confident at 12 hits in 3
windows, possible from 6 hits.

### Results

- **0299, event points and hashes under a change of speed** (24
  recordings, lossless, 15 turntable speeds and 9 key-locked tempos). Q
  was decided here by the rule registered before the run: the share of a
  query's hashes that meet the reference's, averaged over the turntable
  speeds, is 43.3% with Q 51.4 and 36.4% with Q 103.4 (Brown's for 72
  bins). With Q 51.4, 84.5-91.1% of event points are found again; 66% of
  hashes meet at the unchanged speed, 52-54% where the speed moves the
  spectrum by whole bins, 28-35% at half-bin shifts; key lock 43.3%. The
  stages for the reference's triplets under turntable speeds: all three
  points found 82%, in order 81%, formed 67%, kept by both quotas 60%,
  kept and alike 42%. Of formed twins that differ, the magnitude order
  differs most often (10.6% of twins, 13.4% under key lock), then the
  band and the lower interval (8.1% each), the frequency order (7.7%),
  the upper interval (5.1%); the ratio moves beyond the lookup's window
  in 0.7%. The two lowest octaves hold 43% of the triplets and 53% of the
  hashes that meet, from 31% of the points: more than their share, not
  most. The top octave is the weakest (73% of points found, 23% of its
  hashes meet).
- **0300, the store and index of the library** (265 files, 106,496 s).
  5,266,788 event points (49.5/s), 26.4 MB (the ladder's store: 19.9 MB),
  built in 48 s on 32 threads, about 82 times real time per thread with
  decoding. 2,114,792 postings (19.9/s; the ladder's index: 7,927,686),
  19.0 MB in memory, built in 4.8 s. 15.5% of the buckets are in use; the
  fullest 1% hold 49% of the postings; a lookup of one of the index's own
  hashes reads 56 postings.
- **0301, the sweep, seed 2026** (212 files indexed, 48 clusters held
  out). Invariant: 540 of 540 right, 0 wrong, 0 of 180 held-out queries
  confident, speed error at most 0.033 points (ladder 0.016). The weakest
  right answer has 47 hits (at +8%), the median 249; the strongest other
  detection has 16 hits in 2 windows, so the margin in hits is 2.9
  times. The ladder: 540 of 540, weakest right 690, strongest other 100
  (a remix that shares material; 25 among unrelated files): 6.9 and 28
  times.
- **0302, the three development mixes** (all 265 files indexed). Stakka
  11 of 11, 2003-03-29 7 of 7, Nocny 9 of 9, no wrong entry, as the
  ladder. Weakest right 619, 359 and 54 hits; strongest detection of a
  file that does not play 20, 10 and 11 hits in 2 windows. The invariant
  engine's detections span fewer windows than the ladder's on 23 of 27
  tracks, and hold 0.41, 0.29 and 0.23 times the ladder's hits (medians).
- **0303, cost** (rough: the machine was shared). A 30 s query on one
  thread: 0.119 s of analysis and 0.013 s of search, 0.13 s against the
  ladder's 0.48-0.52 s. Search time grows with the library; at NAS size
  about 1.9 s for a 30 s query is an inference, not a measurement.

### Decided this session, open to change

- Every choice the papers leave open is in the design note with its
  reason (O1-O26). The ones that shaped the numbers: 72 bins per
  octave on a grid from 110 Hz; Q by 0299's rule; the tile's steps set to
  come nearest 50 event points per second on 12 files before any matching
  result; 2 partners; the magnitude bits, the band field and the
  symmetric quota kept in version 0 and counted apart in 0299.
- The engine reuses the ladder's windows, speeds and chains, so a
  detection needs 2 windows of 3 hits each. This is a choice of ours, not
  the papers'.
- The acceptance rule is provisional. The harness's invariant scans do
  not score the possible tier.
- The end-to-end tests on synthetic tone bursts use a test-only profile
  with the longer atoms; one test runs the search on `VERSION_0` itself.

### What the papers leave open

The design note lists 26 points (O1-O26) with version 0's value and
reason for each. In short: the 2014 paper gives the method and a few
numbers (a constant-Q transform with 36 bins per octave, 24 to 60 event
points and 8 to 20 fingerprints per second, the hash's fields in 32
bits, a threshold of three or four matches per identifier, alignment by
a constant offset and a constant frequency difference). It leaves open
the sample rate, the frequency range, Q and the time step, the tile's
size, what "nearby" means for a triplet and how many partners a point
gets, every field's width and the ratio's scaling, the tolerances for
"constant", and what count accepts a match at a given library size. The
2021 paper names the hash's fields in order (with the magnitude
comparisons and the ratio last, so that a range of ratios can be read)
and an acceptance by a line through the matches, and gives no width,
band count, lookup range, margin or minimum count; it describes the
authors' software at one commit, which this initiative does not read.
Neither paper uses the fact that a change of speed ties the pitch factor
to the time factor (O25), and version 0 does not use it either: it is a
filter a later variant can add. Neither treats a long query with several
tracks (O22), which version 0 takes from the ladder's windows and
chains.

### Questions for listening (none answered by agents)

None new. The pack of session 86 (`work/s86/pack/07-breaks-s86.json`)
still waits.

### Handoff for the next session

1. Build `work/bin/s89-final/` (master; `gunfinger` `9c799f864648...`,
   `gunfinger-eval` `19548fb87200...`), FFmpeg 9.0.2. Baselines
   `session-78-linux` and `session-78-linux-nas`. The ladder's stores and
   the NAS clusters file are unchanged.
2. The invariant store: `work/invariant/peaks-262/` (265 records, the
   profile id above, FFmpeg 9.0.2; "262" is the library's historical
   name). It is rebuilt with `gunfinger-eval invariant-store` (48 s); the
   command refuses a directory that holds ladder records. No invariant
   store of the NAS collection exists.
3. Again, in a scratch work directory that holds a copy of
   `work/reports/duplicate-clusters.json` under `reports/`:
   `gunfinger-eval --work W event-survival --seed 2026 --files 24`
   (0299); `invariant-stats` (0300); `--engine invariant sweep --seed
   2026` (0301); `--engine invariant scan SET` with the set named (0302);
   `--engine ENGINE query-cost --seed 2026 --queries 10` (0303);
   `event-density --tile-steps a,b` for a tile. Reports go to
   `W/reports/engine-invariant/`. This session's are in `work/s89/w/`,
   with `work/s89/table-4a.py` and `table-sweep.py` for the tables.
4. The next variants, in order, one registration each, read against
   0299's stage table before any sweep: (1) the three magnitude bits,
   removed or fewer; (2) frequency finer than a bin, or neighbouring
   values of the frequency fields looked up, for the half-bin loss;
   (3) more partners and the quota; (4) the top octave; (5) ranking by
   level relative to the band, or a quota per band; (6) a registered
   acceptance rule, tested on other seeds, key lock, the shared panels'
   development halves and damaged queries; (7) NAS scale; (8) a second
   pass at the fitted speed, or the ladder's verifier; (9) a cheaper
   transform and a leaner posting; (10) the authors' documented
   configuration beside ours. The ranking by level relative to the band
   is not first, because the lowest octaves do not hold most triplets
   (0299, 0300).
5. At NAS scale "at least 3 hits for an asset in a window" will not
   filter chance hits. At 262 tracks a lookup reads 56 postings; at the
   NAS collection's size about 8,600 (an inference from 0300), so a 30 s
   query would spread several million chance hits over the assets'
   windows. The first filter needs to be stricter, or to act on the
   offset, before a NAS-scale store is worth building.
6. Not measured: seeds other than 2026, key-locked queries in the sweep
   (0299 has them at the level of hashes only), damaged queries, the
   shared-material panels, NAS scale, memory under load.
7. Both code commits were reviewed before they were made by Codex
   `gpt-6.2-astra` at high reasoning effort (`dc75176`: ten findings,
   all taken; `1ab9596`: two findings, both taken); no usage limit, so
   the fallback model was not used. The later commits change documents
   and data only.
8. Two slips, both in the brief: a smoke build and smoke runs were made
   before the code's review (their numbers are in no experiment), and a
   listing command printed the head of the test-set ledger (nothing of it
   was used).

### Times on the Linux machine (32 workers; rough, the machine was shared)

| Run | Time | Peak memory |
|---|--:|--:|
| `event-survival`, 24 recordings (0299) | 0:42 | 0.7 GiB |
| `invariant-store`, 265 files (0300) | 0:48 | 0.7 GiB |
| `invariant-stats` (0300) | 0:05 | 0.1 GiB |
| sweep, invariant / ladder (0301) | 0:43 / 0:36 | 0.1 / 0.2 GiB |
| scan of one mix, invariant / ladder (0302) | 0:09-0:11 / 0:06-0:08 | 0.3 / 0.2 GiB |
| `query-cost`, invariant / ladder (0303) | 0:27 / 0:55-1:00 | 0.1 GiB |
| `regress session-78-linux --strict` | 1:32 | 0.4 GiB |
| `regress session-78-linux-nas --strict` | 5:18 | 5.3 GiB |
| `scripts/check.sh` | 13:03 | |

### Final checks

With `work/bin/s89-final/` (the code of `1ab9596`, master at `f9421f0`
when built; `gunfinger` `9c799f864648...`, `gunfinger-eval`
`19548fb87200...`; `work/s89/final.sh`, logs `work/s89/logs/final*.log`):
`regress session-78-linux --strict` and `regress session-78-linux-nas
--strict` identical, every report equal to its baseline's apart from
timing; `scripts/check.sh` green (13:06; 888 tests, the core's 256 and
the harness's 494 among them). `gunfinger identify` on the Stakka mix
gives the same bytes as `s88-final`'s, on standard output and in the
saved report (`work/s89/cli/`); `work/peaks` was read and not written.
`docs/pair-verdicts.txt`, the NAS clusters file and the answer log are
at their start digests (`work/s89/listening-digests-end.txt`, equal to
session 88's). The session's other builds (`s89-a`, `s89-b`, and `s89-c`,
which was byte-identical to `s89-final`), the smoke store and the scratch
copies of the sweep renders are deleted; the experiments name `s89-b`
and `s89-c` by their commits. Nothing of session 90's was touched.

## Session 90

### What changed

Nothing in Gunfinger changed: no Rust code, no store, no baseline.
`scripts/analysis/panako_compare.py` gained the Linux machine's report
paths, renders in other forms (`.wav`), `summary` (a sweep in short at
its own S*) and `misses` (an exploratory classification). Experiments
0310-0313; brief `docs/brief-90.md`, checklist
`docs/session-90-checklist.md`. UnmixDB is downloaded, unextracted, in
`work/datasets/unmixdb/` (brief, "Step 1"); nothing was evaluated on it.
Reviews: Codex `gpt-6.2-sol` (high) reviewed the scorer before its
first commit, and the code, experiments and these entries once before
the last commits. The second final review ran on Claude Opus 5.5
(high), because Codex reported a usage limit (brief, "The second final
review").

### What Panako is and how it ran here

Panako 2.1 (Joren Six; AGPL-3.0) is the authors' Java software for the
speed-invariant design of Six & Leman (2014) and Six (2021), the design
ADR 0026's `invariant` engine starts from. Commit `f1248f7`, the same as
0150's, built with its own wrapper (Gradle 7.2) under Temurin 11.0.33 in
12 s. On the Linux machine the jar carries its own native code (LMDB
through lmdbjava, JGaborator), so no LMDB build was needed. It ran from
`work/panako/run/` (the jar, the documented `config.properties` with
`STRATEGY=PANAKO`, a launcher that keeps Java's preferences and
temporary files under `work/panako/`); nothing was written to the home
directory. Its unit tests were not run (they download audio); a smoke
test was the self-check. Nothing of Panako is in the repository.

### The numbers (sweep queries of 540 indexed, 57-60 recordings per seed)

| | 0150, the Mac, defaults at 13 | Defaults here at 13 | T', tuned on 2026, at 13 | Gunfinger |
|---|---|---|---|---|
| Seed 2026 (tuning) | 339 | 333 | 371 | 540 |
| Seeds 2027, 2028 | 309, 291 | 311, 278 | 319, 296 | 540, 540 |
| Seed 2029 (added) | 341 | 349 | 370 (1 wrong) | 540 |
| Development mixes, 27 tracks | 26 | 26 | 25 (1 wrong) | 27 |
| Generated mixes, seed 2026 | 104 of 115 (12 mixes) | 136 of 154 (16) | 138 of 154 | 146 of 154 |

No wrong answer unless named. T' is Panako's defaults with
`PANAKO_HIT_PART_DIVIDER=3` and `PANAKO_MIN_SEC_WITH_MATCH=0`; no
extraction setting tried beat it. A scoring error (a run scored before
it ended) first led to T, T' plus `PANAKO_QUERY_RANGE=4` at 12, which
was confirmed too: 338, 317 and 388 with 1, 1 and 5 wrong answers
(0311, brief D11).

### What the session found

- **Reproduced** (0310): seed 2026 at the defaults gives 333-336 of 540
  against 0150's 339, S* = 13 again.
- **Panako's answers vary between runs** (0313): eight default runs of
  seed 2026 printed one of two answer sets, 3 recalls apart net (254 of
  540 queries print other lines). Repeats with identical inputs gave
  their set again; the index and the batch of queries change the set
  reproducibly; one repeat on re-rendered files changed sets, cause
  unknown. Differences of a few queries between single runs are not
  readable. 0150's lost matches at 128 kbit/s and after a 4 ms delay
  were both draw 000 at 0%, the query that scores 507 in one set and
  gets no match in the other (0312).
- **Settings explain little** (0311): T' gains 8, 18 and 21 queries on
  the unseen seeds (3-11% of the gap to Gunfinger) and 2 generated-mix
  plays at the same threshold; the development mixes gain nothing. Its
  threshold, chosen on one seed, lets through 1 wrong answer on seed
  2029 and one on the development mixes (nocny's Anthrax, its own
  recording 11 s past its track's window). The extraction settings
  `PANAKO_TIME_MAX_FILTER_SIZE` 15, `PANAKO_FREQ_MAX_FILTER_SIZE` 51 and
  `PANAKO_TRANSF_TIME_RESOLUTION` 64 stored 2-12 times the prints,
  raised the strongest wrong score from 12 to 38-130, and lowered recall
  at each run's S* to 211-350 (371); `PANAKO_TIME_MAX_FILTER_SIZE=10`
  stores no print at all, silently.
- **The format** (0312): lossless queries add 37 recalls at the
  defaults and 21 at T'; MP3 at 192 kbit/s lies between; most misses
  remain with no encoding (167 and 145). Every form recalls most at 0%
  and least at -8, -5 or +8%; lossless at T' recalls 55 of 60 at 0% and
  38 and 36 at -8% and +8%.
  A 4 ms delay costs 16 at the defaults and 2 at T'.
- **What is missed** (0313, exploratory): of T''s 169 misses on seed
  2026, 124 get no printed answer naming the right file even with the
  acceptance settings opened; 45 get a right answer, mostly weak.
- **Cost** (0310, brief): fingerprinting at 90 times real time on one
  processor here (0150: 58 on the Mac); the library's LMDB 194.1 MB and
  cache 110.6 MB (3.48 M prints, 34 per second of audio); a sweep of 720
  renders 275 s wall on one processor at the defaults, 45 s on 8.
  Gunfinger: 540 of 540 on every seed, 0 wrong.

### Data and how to run it again

- `work/panako/`: the clone (`src-clone/Panako`), Gradle's home, the run
  folder, the databases (`db/all-265`, `db/seed-NNNN-265`,
  `db/cache-default`), Panako's logs. `work/s90/`: the scripts
  (`scripts/run.sh`, the queues; verbatim in the brief's appendix), the
  outputs (`out/`), the scores (`scores/`), copies of Panako's logs
  (`panako-logs/`), Gunfinger's scratch runs (`gf/`: seeds 2027-2029,
  seed 2029's renders) and `gunfinger-columns.json`.
- To run again: build as in the brief, `sh work/s90/scripts/run.sh
  install`, `smoke`, `store all-265 work/panako/lists/265/index-all.txt
  cache-default`, then `store seed-NNNN-265 ...` from that cache, `sweep
  NAME DB SEED [KEY=VALUE...]`, `monitor NAME DB SET`, `mixes NAME DB`;
  score with `panako_compare.py summary`, `scan`, `mixes`. Use a 2 GB
  heap (`PANAKO_HEAP=2g`) when `AVAILABLE_PROCESSORS` is above 1.
- The library is 265 files here (the store's records), 262 on the Mac;
  Panako stores 256 (byte-identical copies once).

### What a NAS-scale run would need

About 4,200 hours of audio decoded again (Panako cannot read
Gunfinger's peaks): about 47 hours on one processor at the rate
measured here, perhaps 10 hours on 8 processors (group B's stores of
seed 2026's 212 files took 3-9 minutes on 8; rough, under load); about
29 GB of LMDB and 16 GB of cache at this library's bytes per second of
audio. Given 0311-0313, a larger run would mainly add wrong answers to
weigh against a recall that stays well below Gunfinger's at 262 tracks;
it stays demoted.

### Open questions

- Why Panako's answers vary between runs was measured, not traced
  (tracing it means reading its code, which ADR 0026 keeps out of the
  engine work's documents).
- UnmixDB: three archives hold more labels files than MP3s (brief,
  "Step 1"); look at it before scoring the dataset.

## Session 91

Brief `docs/brief-91.md` (the prompt, the state at the start, every
decision, D1-D11), checklist `docs/session-91-checklist.md`,
experiments 0304-0309, 0320 and 0321. The second session of the
invariant engine: version 0 under the whole 262-track protocol, with an
acceptance rule registered from the calibration set (0304) and tested
on every other panel, each beside the ladder on the same renders. The
engine's fingerprint and search did not change. The ladder engine did
not change: `regress --strict` is identical at both scales, and the
product's JSON report of the Stakka mix is byte-identical to
`s89-final`'s. The product binary is not byte-identical, because the
core's `confidence.rs` gained `INVARIANT_RULE`, which no product
command reads. The ladder's stores, the NAS clusters file, the panels
and the answer log are unchanged. Session 92 ran at the same time on
its branch (`s92-nas-scale`); session 91 changed none of the core's
`invariant/` files.

### What changed

- Core: `confidence.rs` `INVARIANT_RULE` (confident at 40 hits in 3
  windows, possible from 35), which `Pass::Invariant.rule()` returns.
  Three end-to-end tests of `invariant.rs` on synthetic tones assert
  floors of hits instead of levels (D9).
- Harness, tested and reviewed before the commit (D7):
  `invariant/in_place.rs` builds an invariant index of the ladder
  index's assets in the same order, so an `AssetId` names one file
  under either engine, and `search_either` switches only the search
  call. Through it `--engine invariant` reaches `robust`, `mixes`
  (not `--kind drops`), `seconds` (reports under
  `seconds/engine-invariant/`) and `shared` (not `--harmonic`).
  `scan --engine invariant --leave-out`; `calibrate --engine invariant`
  (`invariant/margin.rs`, which reads the invariant sweep and scan
  reports and adds a table by windows); `sweep --speeds half-bin|key-lock`
  for both engines (key-locked renders under `sweep/seed-N/key-lock/`).
  `invariant-other-store` builds invariant records of the other
  library's files that a ladder store names, read-only from the NAS,
  at most 1,000 files; `--invariant-other-peaks-dir` names it. Without
  `--engine` every output is unchanged (both regressions).
- Documents: `docs/calibration.md` ("The invariant engine's
  provisional rule"), the roadmap ("The invariant engine", active queue
  item 12), `AGENTS.md` (module map).

### Results (the rule: 40 hits in 3 windows, possible 35)

| Panel | Invariant | Ladder | Recordings |
|---|--:|--:|--:|
| Calibration: sweep 2026; Stakka; leave-outs 3, 11 (0304) | 540/540; 11/11; 8/11, 0/11 | the same | 84 |
| Sweep seeds 2027-2029 (0305) | 1,615 of 1,620, 0 wrong | 1,620, 0 wrong | 165 |
| Half-bin speeds, seed 2026 (0306) | 356 of 360 | 360 | 79 |
| Key lock, the sweep's tempos (0306) | 537 of 540 | 540 (both ladders) | 79 |
| `robust`, 65 rows (0307) | 1,742 of 2,600 confident, 0 wrong | 1,937, 0 wrong | 50 |
| Generated mixes, seed 2026: plays confident; possible (0308) | 133; 19 of 154, 0 wrong | 146; 8, 0 wrong (1 wrong possible) | 130 (107 indexed) |
| Seconds of indexed plays labelled right (0308) | 87.4% | 95.4% | |
| 2003; Nocny scans (0309) | 7/7; 9/9, 0 wrong | the same | 16 |
| Shared panel 1, played file left out: queries with a related version confident, of 250 (0320) | 103 | 99 | 14 (+ the blend partner) |
| Shared panel 2, the same, of 169 (0320) | 46 | 6 | 8 |

- No panel has a confident wrong answer on an unrelated recording
  under either engine, and no held-out query is confident.
- The invariant engine's losses have two causes. (1) The window
  condition: 13 of the 14 lost mix plays (all 20.9-37.5 s; the other
  has no detection), 10 of the 12
  sweep, half-bin and key-lock misses, and every needle-skip query
  (0 of 80 against the ladder's 31) have hits in 2 windows only; its
  lines need 3 hits of one asset in a window, and its hits are a
  quarter of the ladder's, so a play's partial end windows drop out.
  (2) The low octaves: under high-pass 1 kHz (21 against 80) and
  broadcast processing (31 against 66), and on the Nocny broadcast
  (identifying hits a median 0.23 of the ladder's; the weakest track,
  Bulletproof - Anthrax, 54 hits against a rule of 40).
- Its gains: the 2% pitch ride (80 against 24), pink noise at 0 dB
  (12 against 0), key lock without a second ladder (0.70-0.99 of its
  turntable hits at the same tempo, the ladder's key-locked rungs
  0.46-0.58 at ±8%), and one brief mix play (Krust - Warhead, Ram
  Trilogy remix, 25.1 s).
- Half-bin speeds keep 0.57-0.76 of the neighbouring speeds' hits,
  better than 0299's hash shares predicted. On three recordings a
  second right chain lies 0.13-0.19 points off the speed at every
  half-bin speed; on one of them (Swarm) it is the answer at two
  speeds.
- Shared material is not weaker under the invariant engine in general
  (the brief's question after 0301's Clockwork remix at 7 hits). A
  relation keeps 0.0-0.47 of the ladder's hits by family: Pyro 2 (0.06)
  and the Clockwork remix are weak, Star Trails and We R The Ones
  (0.38-0.47) strong. Because the invariant rule is a sixth of the
  ladder's, the strong relations become confident: with the played file
  left out, a remix, VIP or edit is confident on 46 of panel 2's 169
  queries against the ladder's 6 (its 113-178 hits stay possible), and
  on panel 1 on 103 of 250 against 99. The rule was set from one
  documented relation (the Clockwork remix, 20 hits) and does not cover
  remixes and VIPs; each variant's run should include the shared
  panels, and a rule or check that counts versions is open.

### Variants for session 93, ordered by this session's findings

1. The window condition at a play's ends: lines of fewer hits in edge
   windows, or a minimum span (decisions queue item 1), with the null
   measured at the same time. It accounts for 13 of the 14 lost mix plays, most
   sweep misses and the needle skips (0305, 0306, 0307, 0308).
2. Ranking by level relative to the band, or a quota per octave: the
   high-pass, broadcast and telephone losses and the Nocny margin
   (0307, 0309). Session 89 placed it fifth because the lowest octaves
   do not hold most triplets; this session's losses move it up.
3. The hash without its three magnitude bits, or with fewer: raises
   every count, which the thin margin needs (the rule sits 1.18 times
   below the weakest identifying detection).
4. Frequency read finer than a bin, or neighbouring frequency values
   looked up: the half-bin loss is a third of the hits, not a half
   (0306), so it ranks below the first three.
5. More partners per anchor and the quota; the top octave.
6. Chains that tolerate an offset jump (needle skips; an excerpt
   effect in `robust`'s 30 s queries).
7. The speed fit between rungs (a second chain 0.13-0.19 points off
   at half-bin speeds, 0306).
8. Then, as before: NAS scale (session 92's), a second pass at the
   fitted speed or the ladder's verifier over the event points, a
   cheaper transform and leaner posting, the authors' documented
   configuration beside ours.

Each variant is registered alone, read against 0299's stage table, then
run under this session's protocol: the calibration set first (the rule
is set again by D8's procedure if the counts move), then the panels in
step 3's order, both engines on the same renders.

### Questions for listening (none answered by agents)

None new. The pack of session 86 (`work/s86/pack/07-breaks-s86.json`)
still waits. Pyro 2's related version (17 hits under the invariant
engine, 266-370 under the ladder) and the Clockwork remix are the two
relations the invariant engine sees far more weakly than the ladder;
why is open, and no listening is asked for it.

### Handoff for the next session

1. Build `work/bin/s91-final/` (the code of `fc4d25f`; `gunfinger`
   `bc3e736232bf...`, `gunfinger-eval` `6ccf4efb0e5b...`), FFmpeg 9.0.2.
   Baselines `session-78-linux` and `session-78-linux-nas`. The ladder's
   stores and the NAS clusters file are unchanged.
2. The invariant store of the library: `work/invariant/peaks-262/`
   (session 89's). Of the other library's 109 files that the shared
   panels add (session 85's ladder store `work/s85/stores/other`):
   `work/s91/invariant-other/`, built by `invariant-other-store` in
   1:05.
3. This session's runs are scripted in `work/s91/` (`setup.sh`,
   `calibrate.sh`, `panels.sh` for the invariant engine, `ladder.sh`
   for the ladder on the same renders, `final.sh`), each run through
   `run.sh` with a log in `work/s91/logs/`. Reports are in
   `work/s91/cal/reports/` (calibration) and `work/s91/w/reports/`
   (ladder; `engine-invariant/` below it; `library-other/` below each
   for the shared panels). `tables.py` and `shared_detail.py` print the
   tables of 0305-0309 and 0320. The renders are deleted; every command
   renders them again from its seed.
4. A variant session reuses the protocol: `calibrate.sh` first
   (leave-outs before the plain scan and the sweep), then `panels.sh`.
   The ladder's side need not be run again: its reports in
   `work/s91/w/reports/` are the comparison, as long as the ladder does
   not change.
5. Not measured: a second seed of generated mixes, `shared-mixes`
   under the invariant engine (no harness path; D10), the validation
   halves, the test set, NAS scale (session 92).
6. The harness commit (`964bdc5`) and the rule's commit (`fc4d25f`)
   were reviewed before they were made by Codex `gpt-6.2-sol` at high
   reasoning effort: eight findings, all taken (D7); then no blocking
   findings (D9). The experiment files' numbers were checked against
   the reports before the final commit by the fallback reviewer, Claude
   Opus 5.5 at effort high, because Codex stopped on a usage limit
   (D12): 11 mismatches in 0304-0308 (among them 0306's whole-bin
   medians, taken from 0301 instead of this session's sweep, and its
   speed error between rungs, which belongs to a second chain, not to
   the answer), then 9 in 0320-0321 and none in the corrections; all
   corrected.

### Times on the Linux machine (32 workers; not measurements: session 92 decoded the NAS at `nice -n 10` throughout)

| Run | Invariant | Ladder |
|---|--:|--:|
| Calibration scans (Stakka, leave-outs) | 0:43-1:19 | |
| Sweep, one seed | 0:43-1:03 | 2:02-2:28 |
| Sweep, half-bin; key lock | 1:18; 1:45 | 1:01; 1:15 |
| `robust`, 3,250 queries | 2:54 | 10:50 |
| `mixes`, 16 | 0:19 | 0:58 |
| Scan of one development mix | 0:30-0:34 | |
| `shared`, panel 1; panel 2 | 17:57; 11:52 | 27:33; 15:09 |
| `invariant-other-store`, 109 files | 1:05 | |
| `regress session-78-linux --strict`; `-nas` | | 3:28; 11:52 (5.3 GiB) |
| `scripts/check.sh` | 28:11 | |

### Final checks

With `work/bin/s91-final/` (`work/s91/final.sh`, logs
`work/s91/logs/final-*.log`): `regress session-78-linux --strict` and
`regress session-78-linux-nas --strict`, each under the shared lock,
identical, every report equal to its baseline's apart from timing.
`scripts/check.sh` green (28:11 under session 92's load; 899 tests, the core's 256 and the harness's 505 among them). `gunfinger identify` on the Stakka
mix gives the same bytes as `s89-final`'s, on standard output and in
the saved report (`work/s91/cli/`; D11 for the product cache it
rebuilt). `docs/pair-verdicts.txt`, the NAS clusters file and the
answer log are at session 89's end digests
(`work/s91/listening-digests-start-of-final.txt`). The builds `s91-a`,
`s91-b` (the same code as `s91-final`) and `s91-start` (byte-identical
to `s89-final`) are deleted; the experiments name them by their
commits. Nothing of sessions 90 and 92 was touched.

## Session 92

### What changed

- **The invariant engine's store of the NAS collection**:
  `work/invariant/peaks-nas/` in the main checkout, 40,666 records,
  every source of the ladder NAS store
  (`~/.local/share/gunfinger/nas-dnb-peaks`), none failed, 3.76 GB;
  profile `events-v0 rate=8000 step=64 cq=72/oct from=110Hz bins=360
  q=brown/36 tile=11x12 floor=-60 blur=3x3`, FFmpeg 9.0.2, build
  `s92-b`. `invariant-store --sources-from <ladder store>` builds it:
  the files that store holds records of, read from its library root,
  each re-checked after decoding (a file that changed meanwhile loses
  its record and is reported); `--list` prints the files without
  writing (brief 92, step 1; experiment 0330).
- **`gunfinger-eval invariant-nas`** (`commands/invariant_scale.rs`,
  `invariant::scale`): version 0 at NAS scale by the padding protocol of
  ADR 0014. The index holds the corpus's records and the collection's,
  less the copies corpus files stand for (`library-map.json`), named
  `second-library/<path>`; the held-out clusters' rips are left out of
  the sweep's index; scoring uses the NAS clusters. Steps: `stats`,
  `sweep --seed N`, `scan SET`, `cost --seed N --queries K`. Options:
  `--ladder-peaks-dir`, `--collection-peaks-dir`, `--pitch free|tied`,
  `--set-aside-fullest PERCENT`. Reports go to
  `reports/engine-invariant/library-<name>/[variant-<changes>/]`; each
  sweep and scan report carries a census of the hits per asset and
  window.
- **The core** (`invariant`): the index builds in batches
  (`index::Builder`, hashing on threads), so the collection's records
  never sit in memory at once; the search runs a query's 10 s windows
  on threads (identical detections: 262-track sweep and both
  regressions); `invariant::Options` holds two opt-in changes, both off
  by default: `PitchRule::Tied` (`lines`) and `bucket_limit`
  (`Index::fullest_cut`). `search::detections_of` suppresses per asset
  (`strongest_per_moment_of_each_asset`; the same output, no longer
  quadratic in the detections). The fingerprint, version 0's defaults
  and the ladder engine are unchanged.
- Experiments 0330-0335; brief `docs/brief-92.md`, checklist
  `docs/session-92-checklist.md`. Reviews: Codex `gpt-6.2-sol` (high)
  before each code commit, of the second merge of master, and of the
  experiments' numbers before the final commit; the review of the first
  merge (15:50) ran on Claude Opus 5.5 (high) because Codex reported a
  usage limit (brief 92).

### What the session found

Every scored run of the invariant engine uses experiment 0304's rule
(confident at 40 hits on one chain in 3 windows, possible from 35); the
ladder's baseline uses its own rule. Both use the padding protocol's
NAS index (40,563 assets in the sweep, 40,688 in the scans). The sweep
has 80 draws of 79 distinct recordings (60 indexed, 20 held out).

| At NAS scale | Ladder (`session-78-linux-nas`) | Invariant, version 0 | `--pitch tied` (c) | `--set-aside-fullest 1` (d) |
|---|--:|--:|--:|--:|
| Sweep seed 2026: indexed queries answered; wrong | 540; 7 (a remix) | 540; 7 (the same remix) | 540; 7 | 538; 7 |
| Weakest right answer (weakest confident); strongest other detection, the remix aside | 704; 100 | 47; 43 | 47; 43 | 33 (48); 29 |
| Scans: tracks; wrong entries | 40 of 40; 0 | 40 of 40; 0 | 40 of 40; 0 | 39 of 40; 0 |
| Search per hour of mix, 32 jobs | about 24 s (roadmap, an earlier measurement) | 19.5-24.4 s | 10.6-14.3 s | 2.0-3.1 s |

- **Version 0 runs at NAS scale** (0330, 0331): the index holds 302.6
  million postings in 2.42 GB (8.01 bytes each), builds in 141 s and
  needs 8.4 GB with a sweep; no field is near its width. It answers every
  indexed query and every referenced track, as at 262 tracks and as the
  ladder, and each query's detection of its own file has exactly the
  hits it had at 262 tracks (on 14 queries another rip in the collection
  scores a little higher). The only wrong answers are a held-out recording found in a
  remix that uses it, which the ladder also names.
- **The margin is what version 0 cannot keep at this size.** A lookup
  reads about 6,000 postings, and 93% of the (asset, 10 s window) pairs
  in which a query has any hit hold 3 hits or more, so the first filter no
  longer filters. The alignment and the chains still keep chance below
  the confident tier, but the strongest other detection reaches 43 hits
  in the sweep and 35 in a mix (Nocny), against weakest right answers
  of 47 and 54. The ladder keeps 7 times between the two in the sweep
  and 2-22 times in the scans. Under 0304's rule none of them is
  confident; Nocny's 35 hits in 4 windows reach its possible threshold,
  and the sweep's 43 has 2 windows. Several of the strongest are related
  recordings by name or by the ladder's pairing (a remix, a VIP, the
  same artist's track of the same year).
- **(c) the pitch tied to the speed** (0332) fails its criterion: it
  removes 79% of the sweep's other detections and lowers the strongest
  other one in 3 windows, the remix aside, from 28 to 13, with every
  right answer keeping 98% of its hits or more, but the strongest other
  detections are related recordings and stay (84 against 85; 43
  against 43).
- **(d) the fullest 1% of buckets set aside** (0333) fails one
  criterion: 2 indexed queries and 1 track fall below the rule. The
  search takes 80% less time on one thread (63% by a rough allowance
  for the lighter load). Chance hits fall by 69-74%, the median right
  answer's by 25%, but some right answers lose 63-79%, and the sweep's
  margin moves only from 1.09 to 1.14 (1.66 among confident answers).
- **The windows on threads** (0334) give version 0's detections
  exactly (262 tracks on six builds; one mix at NAS scale on 1 and 32
  jobs) and search a mix 6.3 times faster on 32 jobs than on one thread
  (155 s per hour of mix on one thread, 24 s on 32). A 30 s query has
  only 3-4 windows, so it gains about 2.1 times (1.47 s to 0.71 s).
- **Both engines at NAS scale** (0335): version 0 matches the ladder in
  what it answers and in search time per hour of mix, from a smaller
  index (2.42 GB against the ladder's 4.58 GB saved index), and falls
  short of it in margin.

### Open questions

- The margin at NAS scale. Version 0's weakest right answers (47-54
  hits) are close to its strongest other detections (35-43), and the
  ladder's are not. Neither registered change widens it. What might:
  evidence beyond the count of hits in a line (the ladder's verifier, a
  tolerant pair count), or a fingerprint that makes fewer chance hits
  per lookup (session 93's variants). A rule tuned to these runs would
  rest on one seed and three mixes.
- Shared material: 0332's strongest other detections are related
  recordings. Whether Karma Sutra and Hazey Bass share material is an
  inference from the ladder pairing them at 8 of 9 speeds; nobody has
  listened.
- The duplicate: master's `invariant-other-store` (session 91, a few
  files of the other library for `shared`) and this session's
  `invariant-store --sources-from` (every file a ladder store holds
  records of, re-checked after decoding) do the same job by two
  routes, with different checks: `--sources-from` refuses a
  destination inside the ladder's store or the library before creating
  it, `invariant-other-store` only a destination equal to the ladder's
  store. Joining them was left for lack of time.
- Three findings of the review of session 92's merge of master
  concern session 93's code (brief 92, "The review of the second
  merge"): `seconds` names its output directory from the current flags
  rather than from the saved report's variant and rule; `event-survival`'s
  `kept_and_met` can credit another triplet of `partners-3` that shares
  the anchor and the span; plain `event-survival` prints pooled damage
  sections for conditions it did not run. They were found at
  `e15c043`; session 93 has since removed its losing variants, so some
  may no longer apply.
- `Options::bucket_limit` applies only to hash designs that read one
  bucket per lookup; the search refuses it with session 93's
  neighbouring lookups. A per-bucket limit would belong in
  `Index::near`.
- `scripts/check.sh` fails one CLI test in this worktree:
  `catalog::fallback_tests::a_partial_library_scan_never_falls_back_to_all_records`
  asserts a phrase that the error renders across a line break when the
  checkout's path is long (brief 92, "Early final checks"). It passes in
  the main checkout.

### Data and how to run it again

- The store: `work/invariant/peaks-nas/` (ignored; outlives the
  worktree). To bring it up to date after the ladder NAS store changes:
  `gunfinger-eval --invariant-peaks-dir work/invariant/peaks-nas
  invariant-store --sources-from ~/.local/share/gunfinger/nas-dnb-peaks`
  (about 80 minutes of a full build per 20,000 records on 32 jobs;
  `--list` first shows what it would read).
- The runs: `work/s92/nas.sh BUILD WORKDIR "OPTIONS" STEP...` (steps
  `stats`, `sweep`, `scans`, `cost`), which calls `gunfinger-eval ...
  invariant-nas --ladder-peaks-dir ~/.local/share/gunfinger/nas-dnb-peaks
  --collection-peaks-dir work/invariant/peaks-nas OPTIONS STEP` with the
  main checkout's corpus, panels and verdicts. A sweep takes 5-7
  minutes and 8.4 GB, a scan about 4 minutes and 7.9-8.8 GB, on 32 jobs under
  load. Reports of the session: `work/s92/w/reports/engine-invariant/library-nas-dnb-peaks/`
  (version 0 and `variant-*/`), `work/s92/w1/` (the one-thread scan);
  logs in `work/s92/logs/`; the comparison scripts `work/s92/table_sweep.py`,
  `table_scans.py` and `eval_change.py`.
- Builds: `work/bin/s92-b` (the store), `s92-h` (the merge `42ebf4c`;
  every scored run), `s92-final` (the final checks).
- The ladder's NAS clusters and stores were read and not changed
  (digests at the start and the end, `work/s92/digests-start.txt`).

### Final checks

With build `work/bin/s92-final` at commit `18875cb` (the branch after
the second merge of master, `e15c043`, and the two fixes its review
asked for), 18:05-18:30, load 35-45 (session 93 running), and again at
commit `16dd0a1` (the third merge, `29b4fdb`, of master at `b62c8c5`;
a test fix after session 93's removal of variants; the destination
check of `invariant-store --sources-from`), 18:49-19:09, load 23-60:

- The 262-track identity check: version 0's sweep of seed 2026 and
  three scans equal session 91's final build's reports (timing left
  out), and their detections equal session 89's.
- `regress session-78-linux --strict` (1:25, then 1:09) and `regress
  session-78-linux-nas --strict` (5:53, then 4:44), each under the
  lock: every report equal to its baseline's apart from timing.
- `scripts/check.sh` stops at one CLI test,
  `catalog::fallback_tests::a_partial_library_scan_never_falls_back_to_all_records`,
  which fails in this worktree because the error wraps at 80 columns
  and the worktree's path is longer than the main checkout's (brief 92,
  "Early final checks"). Its steps run again without failing fast: fmt,
  clippy and clippy for the other platform clean; tests: the CLI 102 of
  103 (that one), its end-to-end tests 18, the core 280 then 276 (after
  session 93 removed its variants' tests), its codec and stall tests 15
  and 2, the harness 515 then 518; the page's and the scripts' tests
  pass. Master's last commits (`be95844` to `4403994`, documents only)
  were merged after these checks; the code is that of `16dd0a1`.
- Digests at the end equal those at the start: `docs/pair-verdicts.txt`,
  the NAS clusters, the ladder NAS store's listing and `work/peaks`'s
  listing (`work/s92/digests-start.txt`, `digests-end.txt`).
- `git status` clean after the final commit.

## Session 93

Brief `docs/brief-93.md` (the prompt, the state at the start, the
decisions D1-D12 and the registrations R0-R3), checklist
`docs/session-93-checklist.md`, experiments 0340-0345. The third session
of the invariant engine: variants of its hash, each registered before its
screening, screened without a search under speed and damage, the passing
ones run through the whole 262-track protocol with a rule derived again
for each, and a recommendation for version 1 by a criterion registered
before the protocol runs. The default stays version 0
(`Profile::VERSION_0`, `INVARIANT_RULE` unchanged), because session 92 is
measuring version 0 at NAS scale. The ladder engine did not change:
`regress --strict` is identical at both scales. The product binary is
not byte-identical, because the core's `invariant/hash.rs`,
`invariant/index.rs` and `confidence.rs` changed; no product command
reads the invariant engine, and the product's output was not compared
in this session. Session 92 ran at the
same time; none of its files, builds or scratch directories was touched.

### What changed

- Core: `invariant::hash::Design`, a value of `Profile` outside
  `Profile::id()` (so the store's records and identifier do not change),
  holds version 0's choices and two opt-in values: `query_quota: false`
  (`query-dense`: a query hashes every triplet it forms; the reference
  keeps its quota) and `Neighbours::IntervalsAndBand` (`neighbours-band`:
  a lookup also reads the next interval class of an interval at a class
  edge, and the next band of an anchor within 9 bins of a band edge; flag
  bits above the 25-bit hash, at most 8 buckets). `Index::near` returns
  the runs of up to 8 buckets (`Near`); the builder calls
  `reference_triplets`. `confidence::choose_invariant_rule` sets the
  invariant rule for a process; no product command calls it. The other
  six variants that were screened left the tree after 0344 (D12); their
  code is in `3a53312`.
- Harness: `--invariant-variant NAMES` (`invariant::variant`; names
  joined by `+`, or `v0`) with reports under
  `reports/engine-invariant/variant-NAMES/`, `--invariant-rule HITS[,POSSIBLE]`;
  `event-survival --variants v0,NAME,...` screens variants beside
  version 0 on the same renders, under speed and three damages
  (high-pass 1 kHz, broadcast, an equal-level blend), with true hits and
  postings per second; `invariant-stats` reports the postings a lookup
  reads when a variant is chosen. Without these flags every output is
  unchanged (version 0's reports at the end equal the start's).
- `scripts/invariant-protocol.sh PROFILE WORK BUILD [JOBS]`: session 91's
  whole protocol for one profile in one scratch directory below `work/`:
  the calibration set, the rule derived by 0304's procedure
  (`scripts/analysis/invariant_protocol.py --derive-rule`), then every
  panel under it and the table (`WORK/table.md`). It is resumable (a
  step whose log ends in `exit 0` is skipped) and refuses another
  profile or build in the same directory.
- Documents: the roadmap ("The invariant engine", active queue item 12)
  and its history, the design note's candidate list (§4), `AGENTS.md`.

### Results

Screening (0340; 24 recordings, true hits per second against version
0's): `magnitude-none` +20.6%, `magnitude-only-12` +17.4%,
`neighbours-intervals` +22.4% (half-bin), `neighbours-band` +23.9%,
`query-dense` +16.0% passed R1; a quota per octave (-24.4%), ranking
within an octave (-13.2%) and a third partner (-6.0%) failed. The
registered combination (`magnitude-none+neighbours-band+query-dense`,
+69.7%) failed bar 4 (a lookup reads 218.8 postings against 55.9) and
ran the protocol as registered.

Protocol (0341, 0343, 0345; each under its own derived rule, 0 wrong
answers on every panel with exact truth for every profile):

| Profile | Rule | Right | Related (of 419) | Right at a common 40 |
|---|--:|--:|--:|--:|
| version 0 | 40 | 4,950 | 149 | 4,950 |
| `magnitude-none` | 50 | 5,027 | 166 | 5,107 |
| `magnitude-only-12` | 50 | 4,995 | 163 | 5,082 |
| `neighbours-intervals` | 50 | 4,950 | 139 | 5,023 |
| `neighbours-band` | 50 | 4,981 | 141 | 5,056 |
| `query-dense` | 50 | 5,000 | 147 | 5,077 |
| the registered combination | 85 | 5,034 | 153 | 5,264 |
| `neighbours-band+query-dense` (check, D11) | 65 | 4,995 | 132 | 5,153 |
| ladder (session 91) | 240 | 5,170 | 105 | |

- Every variant raises its strongest false candidate in the calibration
  set (20 hits to 23-42), so 0304's procedure raises its rule, and most
  of the screening's gain goes into the rule. The low-octave damages
  move little under any variant (high-pass 19-27 of 80, the ladder 80).
- The recommendation by R2 (0344): `query-dense`, confident at 50 hits
  in 3 windows. It changes no event point, posting or index, so session
  92's NAS store serves it; a query reads about twice the postings per
  second. `neighbours-band` also meets R2.
- The pair `neighbours-band+query-dense` names the fewest related
  versions (132) at 4,995 right, but it was chosen after the data were
  read (0345).
- A minimum span of 15 s (first to last aligned hit) in place of 3
  windows under version 0's rule
  (0342, a count): 8 of the 14 mix plays that only the ladder finds
  would be confident, with no new wrong answer and 12 more related
  versions.

### Questions for listening (none answered by agents)

None new. The pack of session 86 still waits.

### Handoff for the next session

1. Build `work/bin/s93-final/` (the code of `7993740`, toolchain 1.98.0;
   `gunfinger` `7df71114104677eb...`, `gunfinger-eval`
   `cd39d9f7bf3372ee...`), FFmpeg 9.0.2. Baselines `session-78-linux`
   and `session-78-linux-nas`. The ladder's stores, the NAS clusters
   file and `docs/pair-verdicts.txt` are unchanged.
2. The invariant store: `work/invariant/peaks-262/` (session 89's); no
   variant needs another.
3. To run a profile: `scripts/invariant-protocol.sh NAME work/s93/p-NAME
   work/bin/s93-final JOBS` (NAME `v0`, `query-dense`, `neighbours-band`
   or their pair); about 75 minutes at 12 threads on a shared machine.
   The ladder's column reads session 91's reports (`work/s91/w`).
   `work/s93/protocol_summary.py NAME=DIR ...` and
   `work/s93/common_rule.py HITS NAME ...` print 0343's table and the
   common-rule row. The protocol directories keep their reports and
   logs; their renders are deleted, and every command renders them
   again from its seed.
4. To screen a hash variant: `gunfinger-eval --work DIR event-survival
   --seed 2026 --files 24 --variants v0,NAME` and `invariant-stats
   --invariant-variant NAME` (0340; `work/s93/screen_table.py`).
5. Next for the engine, in this order (roadmap): adopting `query-dense`
   as the default after session 92's branch is merged, with its rule
   derived again at NAS scale; a minimum span or supported time in the
   rule, with the
   null measured (0342); event points refined below a bin (the second
   half of variant c, a store of its own; not attempted, D2) and the
   pair of 0345 registered and tested on a fresh panel; chains that
   tolerate an offset jump.
6. Not measured: a second seed of generated mixes; `shared-mixes`; the
   validation halves; the test set; any variant at NAS scale.
7. Reviews (Codex `gpt-6.2-sol`, high reasoning effort): the code of
   steps 1-3 before `d6db928` (seven findings, all taken, D7); the
   variant removal and the protocol script's setup before `7993740` (two
   findings on the setup's failure handling, both taken). The final
   check of the experiments' numbers (Codex, the same settings): none
   wrong in 0341 and 0345; in 0342 the upper bound left out the 55
   `robust` queries that neither engine finds (174, not 119), the
   plays' range and names were corrected, and the measure is named a
   minimum span (0136's first-to-last span); in 0343 the combination's
   common-rule count is 5,264 (`common_rule.py` now keeps a play its own
   rule made confident); in 0340 five variants pass, not four, and two
   ranges were corrected; two denominators were labelled. All taken
   (brief D13).

### Times on the Linux machine (not measurements: session 92 and up to eight protocol runs shared the machine)

| Run | Time |
|---|--:|
| `event-survival --variants`, 24 files, 9 profiles; 2; 2 | 6:27; 4:26; 7:56 |
| `invariant-stats --invariant-variant`, one profile | 0:13-0:23 |
| The protocol for one profile, 12 threads | about 75 minutes |
| `regress session-78-linux --strict`; `-nas` (start; final) | 3:50, 11:51; 1:18, 5:06 |
| `scripts/check.sh` (start; final) | 28:33; 19:00 |

### Final checks

With `work/bin/s93-final/` (`work/s93/final.sh`, logs
`work/s93/logs/final-*.log`): `regress session-78-linux --strict` and
`regress session-78-linux-nas --strict`, each under the shared lock,
identical, every report equal to its baseline's apart from timing.
Version 0's invariant sweep of seed 2026 and the Nocny and Stakka scans
(`work/s93/final`) are identical to the start's (`work/s93/start`)
apart from timings. `scripts/check.sh` green (19:00; 926 tests, the core's 274 and the
harness's 514 among them).
`docs/pair-verdicts.txt` is unchanged since `d175434`. The builds
`s93-start` and `s93-a` are deleted; the experiments name their commits
(`d175434`, `d6db928`).

## Session 94

Brief `docs/brief-94.md` (the prompt, the state at the start, the
design, the registration R0-R5, the decisions D1-D9), checklist
`docs/session-94-checklist.md`, experiments 0360-0365. The fourth
session of the invariant engine: a second pass behind the hash search
that counts the reference's event points the query confirms at each
candidate's alignment (the confirmation pass, `--invariant-confirm`),
built, reviewed, registered and measured at 262 tracks and at NAS scale.
It failed one bar of its registration (R2, the NAS sweep's margin), so
its code left the tree by the house rule; it is in `83645db`. The tree's
code is that of `2d99e9c` again: the final build is byte-identical to
the start build, both regressions are identical and version 0's reports
equal the start's. Session 92's texts were moved into the shared files
first (`c2b6113`).

### What was built (now only in `83645db`)

- Core `invariant::confirm`: for each line of a detection's chain, the
  record's event points expected in the line's window are predicted in
  the query (step `(r - offset) / slope`, bin `b + 72 log2(slope)` on a
  turntable, `b` under key lock) and looked for within ±2 steps and ±1
  bin, one query point per reference point; the same at four decoys
  with the reference moved -6.2, -5.0, +5.0 and +6.2 s; evidence is the
  confirmed count less the median decoy share times the eligible points,
  summed over the chain. `invariant::search_confirmed`;
  `search::chained_detections_of` keeps each detection's chain.
- Harness `invariant::confirm`: the global `--invariant-confirm` on
  `sweep`, `scan`, `calibrate`, `mixes`, `robust`, `shared` (with
  `--engine invariant`) and `invariant-nas`; a detection's hits become
  its confirmed evidence; reports under `confirmed/`; every check in
  `confirmations.jsonl` (each run opens with its command line). Records
  are read from the loaded records or, at NAS scale, from the store, one
  per candidate.
- Reviews: Codex `gpt-6.2-sol` (high) before `83645db` (seven findings:
  the decoys' median instead of their mean, the log appended per run,
  `invariant-nas stats` refused, two comments taken; the in-place
  commands' unnamed queries, the 3-window `--invariant-rule` and
  cross-line counting at window edges recorded as limits; brief D6), and
  before the removal `7f161e5` (no findings), and the experiments'
  numbers against the reports before the final commit (every outcome
  reproduced; ranges, rounding and several claims corrected, brief D11).

### Results

| | Version 0 | Confirmation pass | Ladder |
|---|--:|--:|--:|
| Rule from the calibration set (0304's procedure) | 40 in 3 windows | 585 in 3 windows (0360) | 240 |
| Calibration margin; the documented remix aside | 2.35; 2.94 | 2.64; 16.0 | 6.75 |
| Sweeps 2027-2029; half-bin (0361) | 1,615; 356 | 1,616; 357 | 1,620; 360 |
| **NAS sweep: weakest right over strongest other, remix aside (0362)** | 1.09 | **2.68** (bar 3) | 7.0 |
| NAS scans' margins (Stakka, 2003, Nocny) | 20.6, 17.0, 1.54 | 12.7, 13.5, 2.54 | 18.8, 21.7, 1.96 |
| Mix plays confident of 154; without the window condition (0363) | 133 | 131; 144 | 146 |
| `robust` confident of 2,600; without the window condition | 1,742 | 1,740; 1,863 | 1,937 |
| Related version confident, played left out, of 419 (0364) | 149 | 94 | 105 |

- No confident wrong answer on an unrelated recording on any panel;
  every sweep query and development-mix track version 0 answers is
  answered at both sizes.
- What limits the pass is related material, not chance: at NAS scale the
  strongest other detections are a VIP, a pair by one producer and a
  remix, which confirm their shared passages' points (287 points
  against a weakest right answer of 768).
- The share of eligible points confirmed tells plays from related
  versions on the shared panels where counts overlap (0364), and the
  confirmed count without the 3-window condition recovers 12 of 14 brief
  mix plays and 71 of 80 needle skips with no wrong answer (0363). Both
  are descriptions of this session's data, not registered rules.
- Cost, alone on the machine (0365): about 5% of the search or less at either
  size (a 30 s query at NAS scale 0.5716 s on one thread, 0.5728 s with
  the pass; Nocny 7.41 against 7.43 s per hour of mix on 32 jobs), and
  1.1-1.9 record reads per query from the NAS store.

### Questions for listening (none answered by agents)

- Do Aphrodite - Karma Sutra and Aphrodite - Hazey Bass share material
  (287 confirmed points, share 0.28; session 92 inferred it from the
  ladder)? Do Decoder - Dead Fall and Trend - CQ (157 and 232 points in
  two places), Mampi Swift - 2000 and The Kraft - Stab 2 Def (532, 3
  windows), and Ryme Tyme - Payback and DJ Die - On Time (112-114)?

### Handoff for the next session

1. Build `work/bin/s94-final/` (the code of `2d99e9c`; byte-identical to
   `s94-start`, `gunfinger` `a67c1f642c11...`, `gunfinger-eval`
   `aba922d575a8...`), FFmpeg 9.0.2. Baselines `session-78-linux` and
   `session-78-linux-nas`. The pass's build `s94-a` (`83645db`) and
   `s94-start` (identical to `s94-final`) are deleted; rebuild the pass
   from `83645db`.
2. Stores unchanged: `work/invariant/peaks-262/`, `work/invariant/peaks-nas/`
   (no entry changed since the session began), the ladder's stores and
   `docs/pair-verdicts.txt`.
3. Data: `work/s94/p` (the protocol with the pass: reports under
   `reports/engine-invariant/confirmed/`, logs, `confirmations.jsonl`),
   `work/s94/nas` (NAS scale), `work/s94/cost`; scripts
   `work/s94/protocol.sh`, `nas.sh`, `cost.sh`, `compare.py`,
   `brief_plays.py`, `shared_dist.py`. Renders deleted; every command
   renders them again from its seed.
4. To bring the pass back: `git show 83645db -- crates | git apply`
   (the tree's code has not changed since), with a new registration.
5. Next for the engine (roadmap): `query-dense` as the default with its
   rule at NAS scale; a share-of-points condition (0364) and a rule
   without the 3-window condition (0363), each registered on fresh data
   and the validation halves; listening to the related pairs above
   decides whether R2's failure was related material only.
6. Not measured: key lock and `seconds` under the pass (D7); generated
   mixes of another seed; the validation halves; the test set.

### Final checks

With `work/bin/s94-final/` (`work/s94/final.sh`, logs
`work/s94/logs/final-*.log`), on the code of `2d99e9c` after the
removal: `regress session-78-linux --strict` (1:07) and `regress
session-78-linux-nas --strict` (4:54), each under the shared lock,
identical; version 0's invariant sweep of seed 2026 and the Nocny and
Stakka scans (`work/s94/final`) identical to the start's
(`work/s94/start`) apart from timings; `scripts/check.sh` green (13:06,
932 tests). `scripts/check.sh` was also green on `83645db` with the
pass (`work/s94/logs/check-a.log`). `docs/pair-verdicts.txt` is at
`2d99e9c`'s digest; no entry of the invariant stores, `work/peaks` or
the ladder's NAS store changed since 19:10.

### Times on the Linux machine (32 workers; shared between this session's runs unless marked)

| Run | Time |
|---|--:|
| `scripts/check.sh` (start, under the start regressions; final) | 16:26; 13:06 |
| `regress session-78-linux --strict`; `-nas` (start; final) | 2:52, 6:17; 1:07, 4:54 |
| The protocol with the pass (`work/s94/protocol.sh`, without key lock) | 29:14 |
| `invariant-nas` sweep with the pass; one scan | 3:31; 1:37-1:51 |
| The cost runs, alone (0365) | 8:21 |

## Session 95

Brief `docs/brief-95.md` (the prompt, the state at the start, the
candidate C0-C5, the registration B1-B4, the decisions D1-D8),
checklist `docs/session-95-checklist.md`, experiments 0380-0383. The
fifth session of the invariant engine: session 94's confirmation pass as
a revised candidate, its acceptance frozen from session 94's saved data
and registered before any fresh panel, then run on panels no invariant
run had searched. It failed three of four bars, so its code left the
tree again; the candidate is in `7020743`. The tree's code is that of
`d633ca9` (and `2d99e9c`): the final build is byte-identical to
`s94-final`.

### What was built (now only in `7020743`)

- The pass restored from `83645db` (`git show 83645db -- crates | git
  apply`; D3), and `--invariant-accept` (needs `--invariant-confirm`,
  replaces `--invariant-rule`): the rule `confirm::ACCEPTED_RULE`
  (confirmed evidence of 585 in 2 windows, possible tier at 585, so none
  below it) and `Check::meets_share` (summed confirmed over summed
  eligible points of the chain at least one half, in integers); a
  detection failing the share is left out of the answer and kept in
  `confirmations.jsonl` (D4). Reports under `confirmed/accepted/`.
- Reviews: Codex `gpt-6.2-sol` (high) before `7020743` (no finding in
  the calibration's reasoning, the option-off paths or the scoring;
  taken: `u64` sums in the share test, wording of the flag's help; the
  `robust` report's missing file names recorded; D5), and before the
  removal and the final commit (the removal exact; corrections to the
  experiments' counts and claims taken, the outcome reproduced; D9).

### Results

| | Ladder | Version 0, rule 40 | Candidate |
|---|--:|--:|--:|
| Sweeps 2031, 2032 at 262 tracks: right of 540 each | 540, 540 | 538, 540 | 540, 540 |
| The same at NAS scale | 540, 540 | 539, 540 | 540, 540 |
| NAS: confident detections of another recording, same-title credits as right (B2) | 0, 1 | 9, 14 | **7, 7** |
| NAS margin, weakest right over strongest other | 2.28, 2.72 | 0.40, 0.65 | 0.65, 0.84 |
| Mixes of seed 2031: plays of 159 (lost against version 0) | 147 | 139 | 141 (**9**) |
| `robust` of seed 2031: confident of 2,600 (lost) | 1,898 | 1,749 | 1,657 (**224**) |
| Needle skips of 80 | 28 | 0 | 60 |

- B1 and B2 fail on one pair: Bad Company - The Nine (Evol Intent VIP)
  (`second-library/__youtube_archivists/i-witness-dnb/`) on the queries
  of The Nine at seven speeds per seed, 761-931 points in 3 windows,
  shares 0.62-0.73; `docs/pair-verdicts.txt` holds `different` for the
  pair. No other confident detection of another recording on any fresh
  panel.
- B3 fails on the mixes and `robust`: the share, taken over whole 10 s
  windows, falls below 0.5 at a play's edges (windows where another
  track plays in part) and under damage (blends, echo, pink noise,
  high-pass, clipping), while the count stays above 585 (0382).
- B4 holds: 11 mix plays gained, all 20-29 s in 2 windows, no wrong
  entry.

### Questions for listening (none answered by agents)

- Bad Company - The Nine and The Nine (Evol Intent VIP): the verdict
  `different` stands; how much of the VIP reuses the original's audio
  (the candidate confirms about two thirds of the original's points in
  its excerpts)?
- Konflict - Pendulum and Paragliders - Share Of Bitterness (Konflict
  Remix) (verdict `different`; version 0 named the remix confidently on
  7 held-out queries).
- Still open from session 94: Aphrodite - Karma Sutra and Aphrodite -
  Hazey Bass; Decoder - Dead Fall and Trend - CQ; Mampi Swift - 2000 and
  The Kraft - Stab 2 Def; Ryme Tyme - Payback and DJ Die - On Time.

### Handoff for the next session

1. Build `work/bin/s95-final/` (the code of `d633ca9`; byte-identical to
   `s94-final`: `gunfinger` `a67c1f642c11...`, `gunfinger-eval`
   `aba922d575a8...`), FFmpeg 9.0.2. Baselines `session-78-linux` and
   `session-78-linux-nas`. The candidate's build `s95-a` is deleted;
   rebuild from `7020743`.
2. Stores unchanged: `work/invariant/peaks-262/`,
   `work/invariant/peaks-nas/`, the ladder's stores and
   `docs/pair-verdicts.txt`.
3. Data: `work/s95/w` (reports of all three engines on the fresh panels,
   both `confirmations.jsonl`), `work/s95/panels/` (the panels of sweep
   seeds 2031 and 2032, kept out of `docs/panels/` because
   `regress --strict` digests that directory; D7), scripts
   `work/s95/sweeps.py`, `mixes.py`, `base-a.sh`, `base-b.sh`,
   `cand.sh`, `final.sh`. Renders deleted.
4. Seeds 2031 and 2032 (sweeps) and 2031 (mixes, `robust`) are now seen
   by the invariant engine; seed 2030 was seen in session 94 (D1).
5. Next for the engine: adopting `query-dense` with its rule at NAS
   scale; the 2-window form (or a minimum span) registered on its own,
   without the share, on fresh seeds; a share over the span a play
   covers would be a new design. Related recordings that reuse an
   excerpt's audio are not separable by the confirmed points.

### Final checks

With `work/bin/s95-final/` (`work/s95/final.sh`, logs
`work/s95/logs/final-*.log`), on the code of `d633ca9` after the
removal: `regress session-78-linux --strict` (1:06) and `regress
session-78-linux-nas --strict` (4:44), each under the shared lock,
identical (the first attempt of the 262-track run failed on the panels'
provenance digest alone, D7); version 0's invariant sweep of seed 2026
and the Nocny and Stakka scans (`work/s95/final`) identical to session
94's final reports apart from timings; `scripts/check.sh` green (12:40, 932 tests).
`docs/pair-verdicts.txt` is at `d633ca9`'s state; no entry of the
invariant stores, `work/peaks` or the ladder's NAS store changed during
the session.

### Times on the Linux machine (32 workers; runs shared the machine)

| Run | Time |
|---|--:|
| Ladder sweep at 262 tracks (2031, 2032) | 1:03, 1:38 |
| Ladder sweep at NAS scale (2031 with its index built, 2032) | 8:37, 2:43 |
| Version 0, `invariant-nas sweep` (2031, 2032) | 3:06, 1:48 |
| Candidate, `invariant-nas sweep` (2031, 2032) | 3:39, 3:14 |
| `robust` of seed 2031: ladder, version 0, candidate | 5:44, 1:48, 1:55 |
| `scripts/check.sh` (final) | 12:40 |

## Session 96

Brief `docs/brief-96.md` (the prompt, the state at the start, the
decisions D1-D9, the classes of step 3a, the rule and registration
R1-R3), checklist `docs/session-96-checklist.md`, experiments
0390-0393. The sixth session of the invariant engine, the first of an
overnight run, beside session 97 (a public-dataset evaluation in its own
worktree) on the same machine: every time below is indicative only.

### What changed

- Core: `hash::Design::VERSION_1` and `invariant::Profile::VERSION_1`
  (version 0 with `query_quota: false`); `confidence::INVARIANT_RULE` is
  version 1's (50 hits in 3 windows, possible 45; 0343) and
  `INVARIANT_RULE_VERSION_0` version 0's (40, 35); `invariant::design(&Design)`
  replaces `hash::design()` (version 0's text unchanged). The product
  binary changed only by these constants; no product path reads them.
- Harness: version 1 is the default of every invariant search;
  `--invariant-variant v0` runs version 0 under its rule, reports under
  `variant-v0/` (brief D3). `invariant-nas` takes `--invariant-variant`
  and `--invariant-rule` (reports under `engine-invariant/variant-NAMES/library-NAME/`),
  hashes its census and cost queries with the chosen profile, refuses a
  bucket limit with neighbouring lookups, and gains `specificity
  [--ladder-index FILE]` (`invariant::specificity`, D5). An invariant
  `mixes` report records the profile and rule it was made under, and
  `seconds` scores an invariant report only under its own options (D7).
  `event-survival` pools only the kinds that ran. `invariant-other-store`
  left the tree: `--invariant-peaks-dir DIR invariant-store --sources-from
  STORE` is the one route (D2).
- `scripts/invariant-protocol.sh` takes `v1` (the default), `v0` or
  variant names and checks the calibration sweep's recorded profile.
- Documents: the design note's §8 "Version 1", `docs/calibration.md`,
  `AGENTS.md`, the roadmap.
- Reviews (Codex `gpt-6.2-sol`, high): the code of steps 1, 2 and 4 before
  `5339230`, eight findings, all taken or answered (brief D7); the
  experiments' numbers against the reports before the final commit, the
  headline results reproduced and every correction taken (brief D12).

### Results

| | Ladder | Version 0 | Version 1 |
|---|--:|--:|--:|
| 262-track protocol: right; wrong; related of 419 (0390) | 5,170; 0; 105 | 4,950; 0; 149 | 5,000; 0; 147 |
| NAS, seen data: weakest right over strongest class (ii) (0391) | 2.28-2.72 | 0.55-0.67 | 0.53-0.58 |
| The same over strongest class (iii) | 6.67-9.26 | 0.97-1.61 | 1.00-1.68 |
| NAS, seeds 2033, 2034: right of 540 (0393) | 540, 540 | 538, 539 | 540, 538 (rule 67); 540, 539 (rule 50) |
| Confident class (iii); class (ii) | 0; 9 + 0 | 0; 7 + 6 | 0; 9 + 7 |
| Bits per lookup in effect, of those on paper (0392) | 17.3 of 21 | 15.7 of 25 | 15.9 of 25 |

- The classes (bookkeeping, not verdicts): (ii) a verdict line, a shared
  panel's family, or the ladder at 60 hits or more on the same pair and
  query; (iii) none of these. At NAS scale the invariant engine's top
  detections of another recording are class (ii); class (iii) reaches
  about the weakest right answers (version 0 on seed 2031: 66 against
  64), above 40 hits only in 2 windows on the seen data, and once in 3
  windows on the fresh seeds (41 hits, a remix of Funktion by name).
- Version 1's NAS rule by 0304's procedure against class (iii): 67 in 3
  windows (a collision; the geometric mean of 77 and 58). Registered R1
  (no confident class iii) held on both fresh seeds; R2 (none of version
  0's answers lost) failed on seed 2034: Bad Company - The Fear at -8%,
  62 hits. The NAS-scale rule stays open; version 1 keeps its 262-track
  rule, under which both fresh seeds met R1 and R2.

### Questions for listening (none answered by agents)

Every class (ii) pair the invariant engine detected in this session's
runs, strongest first (version 1's strongest hits on the pair; the
ladder's strongest on the same pair in any query of these runs, not
always the same query):
- Bad Company - The Nine (three rips) and Bad Company - The Nine (Evol
  Intent VIP) (202; 314; confident under version 1 on 33 queries of
  seeds 2031-2034, at 50 on the seen seeds and 67 on the fresh, the
  ladder on 10). Verdict `different`.
- Aphrodite - Cool Rock Stuff and Mobb Deep vs Urban Takeover - Cool
  Rock Shook Ones (104; 282). Verdict `different`.
- Konflict - Pendulum and Paragliders - Share Of Bitterness (Konflict
  Remix) (73; 155). Verdict `different`.
- Bad Company - The Nine and The Nine (ChaseR Bootleg) (53; 122).
- In the Nocny scan, Klute - We R The Ones (Klute Remix) (44 and 19; 116
  and 96) and Mampi Swift - 2000 (38; 197); in the Stakka scan, Kemal &
  Rob Data - Star Trails (Synergy Remix) (34; 79) and the Stakka remix
  of Clockwork (25; 94); in the 2003 scan, Digital & Spirit - Phantom
  Force (Fracture's Astrophonica Edit) (21; 118) and Phantom 2018 (14;
  146). Verdicts `different`, or the Clockwork panel's family.
- By the ladder at 60 or more on the same query: Item Code - Protection
  (IBS Faction VIP) and Item Code - Protection (37; 70); Bad Company -
  The Nine and Bad Company - Bullet Time (Maldini VIP) [CUT] (33; 64);
  Ant Miles - China Town and Ant Miles - Sea Of Chaos, two rips (26; 119).
- Weaker, by record: Aphrodite - Wikki Wikki and Aphrodite - Def Jammer,
  two rips (18; 51); Ed Rush & Optical - Dozer and its 2025 Notjamie
  Bootleg (16; 28); Bad Company - China Cup and four files of The Nine
  (13; 16, one shared panel's family); DJ Trace - Sonar and its Mark
  System Revision (13; 22); Aphrodite - Wobble and Aphrodite - Tower
  Bass, two rips (12; 17); Aphrodite - Stalker and its album version (8;
  53).
- Also asked: Aphrodite - Karma Sutra and Aphrodite - Hazey Bass (class
  iii here: 46-56 hits in 2 windows; the ladder 25 on seed 2033's query,
  59-61 on seed 2026's), and Absolute Zero
  & Subphonics - The Code against its Usual Suspects remix (42, class
  iii).

### Handoff for the next session

1. Build `work/bin/s96-final/` (the code of `5339230`; `gunfinger`
   `b2199f06f606...`, `gunfinger-eval` `d40a55b4337c...`), FFmpeg 9.0.2.
   Baselines `session-78-linux` and `session-78-linux-nas`. Builds
   `s96-a` and `s96-b` deleted (`s96-b` equals `s96-final`).
2. Stores unchanged: `work/invariant/peaks-262/`, `work/invariant/peaks-nas/`,
   the ladder's stores, `work/peaks`, the NAS clusters and
   `docs/pair-verdicts.txt` (digests `work/s96/digests-start.txt`, `-end.txt`).
3. Data: `work/s96/p-v1` (the protocol of version 1), `work/s96/nas`
   (version 1 at NAS scale on seeds 2026, 2031, 2032 and the three scans;
   `hash-specificity.json`), `work/s96/fresh` (all three engines on seeds
   2033 and 2034; its copy of the ladder's saved index deleted),
   `work/s96/panels/` (sweep panels 2026 and 2031-2034, kept out of
   `docs/panels/`), `work/s96/v0`, `v0b`, `v1b` (the identity checks).
   Scripts: `work/s96/classes.py` (the classes; `table CONFIG`),
   `registration.py`, `same.py`, `seen.json`, `fresh.json`, the queues
   `nas-v1.sh`, `fresh.sh`, `final.sh`. Renders deleted.
4. Seeds 2033 and 2034 are now seen by both versions at NAS scale; the
   next fresh sweep seeds are 2035 and up.
5. Next for the engine: a rule that weighs windows at NAS scale (on the
   seen data class iii above 40 hits had 2 windows; on the fresh seeds one
   reached 41 in 3), registered on fresh
   seeds; listening to the class (ii) pairs above; then more true aligned
   hits per right answer (0392's conclusion).

### Final checks

With `work/bin/s96-final/` (`work/s96/final.sh`, logs
`work/s96/logs/final-*.log`): `scripts/check.sh` green (21:42, 940
tests); `regress session-78-linux --strict` (1:56) and `regress
session-78-linux-nas --strict` (5:02), each under the shared lock,
identical: every report equal to its baseline's apart from timing (the
provenance names the new build). `docs/pair-verdicts.txt`, both invariant
stores, `work/peaks`, the ladder's NAS store and the NAS clusters equal
their start digests (`work/s96/digests-start.txt`, `digests-end.txt`).
Version 0 by name reproduces its reports (0390). `git status` clean
after the final commit.

### Times on the Linux machine (indicative only: session 97 shared the machine)

| Run | Time |
|---|--:|
| The protocol of version 1, 16-24 threads | 41 minutes |
| `invariant-nas` sweep, version 1 (2026, 2031, 2032); a scan | 4:42, 3:28, 5:28; 1:32-1:47 |
| `invariant-nas specificity` with the ladder's index | 1:10 |
| Fresh seeds 2033; 2034: ladder 262; ladder NAS; version 0; version 1 | 2:04, 5:54, 2:05, 3:26; 1:08, 3:23, 2:17, 3:53 |
| `scripts/check.sh` (final) | 21:42 |

## Session 97

Brief `docs/brief-97.md` (the prompt, the split D1, the decisions
D2-D6, the registration), checklist `docs/session-97-checklist.md`,
experiments 0400-0403, reproduction note
`docs/research/2026-12-06-unmixdb-reproduction.md`. Branch
`s97-unmixdb`, beside session 96 on master.

### What changed

- `gunfinger-eval external-mixes --truth FILE` (`mixes::external`):
  searches mixes made elsewhere with the index of the whole library
  (refusing a run whose index holds fewer files than the library) and scores them with
  `mixes::score`; `search_mix` now renders and calls `search_rendered`.
  `seconds` reads its reports. Neither engine changed.
- `scripts/analysis/unmixdb_truth.py` (UnmixDB's labels as truth, the
  library of hard links, the plain lists; refuses the kept sets) with
  `test_unmixdb_truth.py`, and `unmixdb_tables.py` (the registered
  tables).
- Reviews: Codex `gpt-6.2-sol` (high) before `fdaa111` (D5), and the
  numbers check of the documents (D7).

### UnmixDB

- Archives (`work/datasets/unmixdb/<name>/<name>.zip`), SHA-256:
  044 `a07a5a381ae4bc705c9d04a8583440332368ef9824b5cc9ac1dcb87cd725cf0f`,
  123 `5400e3dbd20795140fdfb5b79388c401aa66ad646d4ce9e64c1f7b4a6a99c91d`,
  222 `d82183a9b5c8cc0894a662f5132f2666335086f01362bde90937b5ecff13802c`,
  230 `1400073892a275f5446d1e93bad08eb6a24a2e644d7ab3267ad72ce736dc4a1c`,
  275 `687b1c5e925a8c379de45e3d551df9f8392778420723d3f83e20ef2f45fff169`,
  281 `735109f45e9eab578af569d34c0d651197507c7e5af519f32517c815e83b808b`;
  `README.txt` `ab32c6765922db53f6f97e1a79f4ce72015ab6d8530b6707a4f5badce19bc657`.
- **Seen**: sets 044, 222 and 281, extracted into
  `work/datasets/unmixdb/mixotic-setNNN-excerpts/extracted/`, searched by
  both engines (all four systems) and with the distractors. **Unseen**:
  sets 123, 230 and 275, still zipped; only their listings were read
  (`work/s97/listings/`), never their labels or audio.
- Data defects: 252 labels files without audio; 41 `resample-compressor`
  mixes shorter than their labels (22 of them below -70 dBFS after track 1) and
  31 more with track 2 below -70 dBFS (D3, D6; `work/s97/silent-plays.json`).
  The clustering of ADR 0004 is unfit for 45 s excerpts (D2).

### Results (0401-0403)

| Whole plays of 3,573 (117 recordings) | ladder | v0 | query-dense |
|---|--:|--:|--:|
| Found confidently (possible) | 2,368 (800) | 2,796 (134) | 2,789 (123) |
| Without distortion, of 2,664 | 2,236 | 2,400 | 2,407 |
| Confident wrong entries, 1,212 mixes | 0 | 0 | 0 |
| Indexed seconds correct | 64.3% | 70.7% | 71.7% |

The key-lock option alone finds every stretched play both playbacks
find and one more (745 against 744). Surprises against E1-E7: E1 fails for every system and E4 for
the ladder (bass and distortion), E3 fails for the invariant engine (stretched
plays found at least as often as resampled), E7 fails narrowly for the
invariant engine (window condition 2.1-2.4%).

### Handoff

1. Build `work/bin/s97-b/` (`fdaa111`): every scored run. Start build
   `s97-a`. The final build is `s97-final` (below).
2. Stores (all under `work/s97/`, outside the private stores):
   `stores/ladder`, `stores/invariant` (the open half's 141 excerpts;
   library `work/s97/corpus/library/setNNN/`, hard links),
   `stores-d/ladder`, `stores-d/invariant` (the same with a reflinked
   copy of the collection's 265 files in `corpus-d/library/collection/`).
   Clusters: `clusters-singletons.json` (used), `clusters-protocol.json`.
3. Truth: `work/s97/truth/truth.json`, `truth-stretch.json`. For the
   next session (Panako, which reads no harness code):
   `work/s97/lists/` (`references.txt`, `mixes.txt`, `truth.tsv`,
   `README.txt` on the columns).
4. Runs: `work/s97/runs/{ladder,keylock,v0,dense,d-ladder,d-v0}/`
   (reports; `seconds/` for the four registered runs), logs `work/s97/logs/`, scripts
   `work/s97/scripts/` (`g.sh`, `gd.sh`, `runs.sh`, `runs-d.sh`), tables
   `work/s97/tables-registered.md`, `tables-distractors.md`.
5. Next: Panako on the lists (the same plays, its own tracklists scored
   by the plain table); then the kept half only after the user decides
   (decisions queue item 9), with the systems frozen and a registration
   written first.

### Final checks

After merging master at `5f31356` (session 96's last commit; only
`docs/session-notes.md` and `docs/status.md` conflicted, both kept),
with `work/bin/s97-final/` (`work/s97/scripts/final.sh`, logs
`work/s97/logs/final-*.log`): `regress session-78-linux --strict` (1:04)
and `regress session-78-linux-nas --strict` (5:27), each under the
shared lock, identical; `scripts/check.sh` green (13:12; its CLI test of
session 92's worktree passed here); the merged build's version 0
(`--invariant-variant v0`) and default (`query-dense`, version 1) give
reports equal to S3's and S4's, detection for detection
(`work/s97/identity/`); the listings of `work/peaks`,
`work/invariant/peaks-262`, `work/invariant/peaks-nas` and the ladder's
NAS store unchanged (`work/s97/digests-*.txt`); `docs/pair-verdicts.txt`
unchanged. Timings shared the machine with session 96.

### Open questions

- Brandon Plank - The Architect reaches 163 hits in 2 windows during
  Brandon Plank - Sie Tanzen (0403): shared material between two tracks
  by one artist, or chance? Not listened to.
- Why the invariant engine finds stretched (tempo-only) plays as often
  as resampled ones was not traced; the hash's design note
  (`docs/research/2026-12-05-invariant-engine-design.md`) is where to
  start.

## Session 98

Brief `docs/brief-98.md` (the prompt, the state at the start, the
registration R0-R4, decisions D1-D8), checklist
`docs/session-98-checklist.md`, experiments 0410-0413. The third
session of the night's invariant-engine run, beside session 99 (the
authors' software on a public dataset) on the same machine: every time
below is indicative only.

### What changed

- Core: `hash::Design::quota` (fingerprints the reference keeps per
  whole second of anchor time; 20 for versions 0 and 1), written by
  `Design::id()` as `quota=N/s`; `invariant::Index::quota` records the
  value an index was built under, and `invariant::search_with` and
  `census` panic on a profile with another. Application unchanged (the
  anchor's whole second, linear energy, the earlier of equals).
- Harness: `--invariant-variant ...+quota-N`; `invariant-nas` builds its
  index under the chosen profile (before: always version 0's design,
  which gave the same postings for every earlier design).
  `invariant_protocol.py --check-profile` compares the quota.
- Documents: the design note's §9, `docs/calibration.md` (quota 40's
  rules, opt-in), decisions queue item 12, the roadmap, `AGENTS.md`.
- Reviews (Codex `gpt-6.2-sol`, high): step 1's code before `8f63147`,
  five findings, one defect (the protocol script's profile check) and a
  test taken, two risks answered (brief D3); the experiments' numbers
  before the final commit (below).

### Results

| | Version 1 (quota 20) | Quota 40 | Quota 60 |
|---|--:|--:|--:|
| Screening: clean true hits per second; postings per second | 10.86; 19.86 | +81%; 39.24 | +116%; 48.67 |
| 262 tracks, own rule: rule; right; wrong; related of 419 | 50; 5,000; 0; 147 | 100; 5,018; 0; 87 | 105; 5,051; 0; 91 |
| NAS, seen seeds: smallest margin over class (iii) | 1.00 | 2.10 | 1.99 (four seeds) |
| NAS: postings read per query-second | 239,766 | 485,953 | 610,794 |
| Fresh seeds 2035, 2036: right of 540; margin over class (iii) | 532, 539; 1.28, 1.00 | 539, 540; 3.34, 3.25 | not run |

- Quota 40 met R2 and the confirmation (rule 128 at NAS scale: no
  confident class iii detection, no answer of version 1 lost); quota 60
  failed R2.3's cap of 47 postings per second; quota 30 was screened
  only (D5).
- The registered test does not refute density as the lever 0392 named:
  the weakest right answer rose 2.15-3.59 times under quota 40, the
  margin over class (iii) rose on every seed, the null's median by at
  most one hit.
- Every confident detection of another recording on the fresh seeds
  under quota 40 is The Nine's Evol Intent VIP (verdict `different`) on
  The Nine's queries (8 and 14; version 1 9 and 14, and Cool Rock Shook
  Ones on 6 more; the ladder 0, with 177-239 hits below its rule).

### Questions for listening (none answered by agents)

- Bad Company - The Nine and its Evol Intent VIP (verdict `different`):
  confident under every invariant profile at NAS scale; under quota 40
  up to 328 hits, as many as the ladder's. Is the shared passage long
  enough that naming the VIP is acceptable as related material?
- Bad Company - Bullet Time (Maldini VIP) [CUT] on The Nine (105-111
  hits in 2 windows under the denser reference) and Aphrodite - Hazey
  Bass on Karma Sutra (76): shared material or chance?

### Handoff for the next session

1. Build `work/bin/s98-final/` (the code of `8f63147`, equal to
   `s98-b`; `gunfinger` `e0091d25d912...`, `gunfinger-eval`
   `34b6d9958bda...`), FFmpeg 9.0.2. Baselines `session-78-linux` and
   `session-78-linux-nas`. Builds `s98-start`, `s98-a` and `s98-b`
   deleted.
2. Stores unchanged (`work/s98/digests-start.txt`, `digests-end.txt`).
3. Data: `work/s98/screen` (the screening), `work/s98/p-quota-40`,
   `p-quota-60` (the protocols), `work/s98/nas` (quotas 40 and 60 at NAS
   scale, seen seeds), `work/s98/fresh` (seeds 2035 and 2036: the ladder,
   version 1, quota 40), `work/s98/panels/` (sweep panels 2035 and
   2036, out of `docs/panels/`), `work/s98/identity` (the final identity
   checks). Scripts: `margins.py` (margins with session 96's classes),
   `costs.py`, `confirm.py`, `screen_table.py`, the queues `screen.sh`,
   `proto.sh`, `nas3.sh`, `nasB.sh`, `nasC.sh`, `fresh-base.sh`,
   `fresh-cand.sh`, `identity.sh`, `final.sh`; configs `seen-all.json`,
   `fresh.json`. Renders deleted.
4. Seeds 2035 and 2036 are now seen at NAS scale by the ladder, version
   1 and quota 40; the next fresh sweep seeds are 2037 and up.
5. Next: the user's decision on quota 40 (decisions queue item 12); a
   NAS rule that weighs windows on the denser reference; the scans at
   NAS scale for quota 40 (cut tonight, D5).

### Final checks

With `work/bin/s98-final/` (`work/s98/final.sh`, `identity.sh`; logs
`work/s98/logs/final-*.log`, `id-*.log`): `regress session-78-linux
--strict` and `regress session-78-linux-nas --strict`, each under the
shared lock, identical (every report equal to its baseline's apart from
timing); `scripts/check.sh` green (18:18, exit 0); the default (version
1) at 262 tracks (sweep 2026, Stakka scan) and at NAS scale (sweep 2031,
whose index is now built under the chosen profile), and version 0 by
name (sweep 2026, Stakka scan), equal to session 96's reports apart from
timings (`work/s98/identity.txt`). `docs/pair-verdicts.txt`, both
invariant stores, `work/peaks` and the ladder's NAS store equal their
start digests. `git status` clean after the final commit.

### Times on the Linux machine (indicative only: session 99 shared the machine, load up to 83)

| Run | Time |
|---|--:|
| The screening (`event-survival`, five profiles) | 3:38 |
| The protocol, quotas 40 and 60 at once, 10 threads each | 77 and 76 minutes |
| `invariant-nas` sweep, quota 40; quota 60 (16 jobs) | 9:52-13:49; 12:31-16:51 |
| `scripts/check.sh` (final) | 18:18 |

## Session 99

Brief `docs/brief-99.md` (the prompt, D1-D5, the registration),
checklist `docs/session-99-checklist.md`, experiments 0420-0422, the
reproduction note's section "Panako 2.1 beside the engines". Branch
`s99-panako-unmixdb`, beside session 98 on master. A benchmark session
under ADR 0026: Panako `f1248f7` unmodified, nothing of it committed.

### What changed

- `scripts/analysis/panako_unmixdb.py` (Panako's `monitor` output and
  `truth.tsv` scored as 0401 counts, with named differences; refuses
  incomplete runs and the kept sets) and `test_panako_unmixdb.py`.
  No Rust code, store, rule or baseline changed.
- Reviews: Codex `gpt-6.2-sol` (high) before `a142d88` (D5); the
  numbers check of the documents, many corrections of wording and rounding, no
  verdict changed (brief D14).

### Results (0421, 0422; 3,573 whole plays of 117 recordings)

| | ladder | v0 | Panako D | Panako T' |
|---|--:|--:|--:|--:|
| Whole plays found (at 13 for Panako) | 2,368 | 2,796 | 2,505 | 2,543 |
| Without distortion, of 2,664 | 2,236 | 2,400 | 2,214 | 2,238 |
| Wrong entries | 0 | 0 | 0 (8 below 13) | 0 (7 below 13) |

Every wrong entry below 13 names Andreas Florin's "Anxious" for its
Steve Pain remix or the reverse. Panako finds fewer plays than v0 in
every effect, timescale and speed class within 8%, and more past 8%
(40-42 of 208 against 14; 36-38 of the 78 within its factor range
0.8-1.2). Surprises: P5 (bass costs 5.8-6.3 points over all
timescales) and P6 (plays 8-20% off native found at 46-49% against
66-67% within 8%, and one play whose truth speed is 0.793 found in 4
variants, with a printed time factor of 0.83).

### Findings no experiment holds in full

- Two stores of the same 141 files under the same extraction settings differ (4%
  of prints, 5 files' durations), and both record about 5% less audio
  than FFprobe gives (0420, D2). Panako's variation between runs starts
  at the store; its cause was not traced.
- Processes sharing one LMDB store fail with `ReadersFullException`
  (D4); one copy of the store per worker avoids it.
- Repeats on 122 mixes moved 1 play each way (R1, the same store) and
  none (R2, the other store and a repeated query, so R2 does not
  isolate the store), while 48-51 mixes printed other rows (0421).

### Handoff

1. Scratch `work/s99/` (main checkout): `run/` (the jar, its
   configuration, the launcher), `db/` (`refs-defaults`,
   `refs-tprime`, the worker copies `-w0`..`-w5`, caches), `out/` and
   `logs/` per run (`defaults`, `tprime`, `r1-defaults`,
   `r2-defaults-store2`, `selfcheck-monitor`), `scripts/` (`run.sh`,
   `main.sh`), `lists/` (shards and the sample), `scores/`
   (`tables.md`, `tables.json`, `compare-defaults.json`),
   `failed-readers/` (D4's stopped run, unscored).
2. The kept half (sets 123, 230, 275) is still unextracted; a
   confirmation there, with Panako beside the engines, is the user's
   decision (decisions queue item 9).
3. `scripts/check.sh`: see "Final checks". No crate changed, so no
   regression was needed.

### Final checks

- `scripts/check.sh` failed one test in this worktree,
  `catalog::fallback_tests::a_partial_library_scan_never_falls_back_to_all_records`
  (log `work/s99/logs/check.log`): miette's graphical report wraps
  the error at 80 columns, and this worktree's path (75 characters,
  against session 97's 68) moves the break into the phrase the test
  looks for. This is the defect of the test that session 92 met; it
  does not depend on this session's changes, and this session writes
  no code in `crates/`. With `NO_GRAPHICS=1` (miette's plain handler)
  the test passes, and the whole `scripts/check.sh` is green (every
  Rust test, 115 Python tests; `work/s99/logs/check-no-graphics.log`).
  The test should be made independent of the path's length in a
  session that may change the crates.
- No crate changed, so no regression was run. `~/.panako` does not
  exist; nothing was written to the home directory.

### Open questions

- Why two stores of the same files differ, and why some windows of an
  excerpt fail to match the excerpt itself (D3), would need Panako's
  code, which ADR 0026 keeps out of these sessions.
- Panako misses 887 plays (D) with no line naming the right excerpt,
  339 of them at native speed; whether `monitor`'s 10 s windows (matched
  spans median 6.4 s) limit it was not tested, since that would tune
  on UnmixDB.

## Session 100

Brief `docs/brief-100.md` (the prompt, the state at the start, D1-D11,
the registration), checklist `docs/session-100-checklist.md`,
experiments 0430-0435. Other work shared the machine, so every time
below is indicative only.

### What changed

- Core: `invariant::SpeedRange` (`Ladder`, the default; `Wider(SpeedGrid)`)
  in `invariant::Options`; `SpeedGrid::new` takes the ladder's grid
  (0.4 percentage points apart, generated as `speed::ladder_with_extra_rungs` does) over a
  range within 0.5-2.0 and refuses an empty one; `lines::Fit` and
  `lines::admitted_slopes`: per asset and window only the slopes that 3
  hits' own time factors admit are tried (exactly the lines of every
  slope). The ladder engine, versions 0 and 1 and every default output
  are unchanged (regressions and identity runs below).
- Harness: `--invariant-speeds SLOWEST..FASTEST` (with `--engine
  invariant` or `invariant-nas`; reports under `speeds-.../`, the design
  text gains `speeds=... fit=admitted`); `sweep --speeds wide|wide-key-lock`
  and `invariant-nas sweep --speeds` (-20% to +30%); `event-survival
  --speeds wide` (0.70-1.40); `in_place` searches with the chosen
  options. The catalog fallback test checks the message, not miette's
  wrapped report, so it no longer depends on the checkout's path.
- Reviews (Codex `gpt-6.2-sol`, high): step 2's code before `992b819`,
  six findings, five taken, one declined (brief D6); the numbers check
  of the experiments before the final commit (D11).

### Results

| | version 1 | quota 40 | ladder |
|---|--:|--:|--:|
| Reach without search: native hits kept at 0.80; 1.30 (turntable) | 0.18; 0.20 | 0.19; 0.18 | |
| 262, inside (4,080 queries): right kept; new other | all; 0 | all; 0 | |
| 262, seed 2037 past 8%: turntable; key lock, of 480 | 450; 414 | 451; 430 | 480; 386 (0.70-1.30) |
| NAS, inside (1,440): right kept; new other | all; 0 | all; **1** | |
| NAS, strongest class (iii) without; with | 77; 77 | 105; 105 | |
| NAS, seed 2037: turntable; key lock | 455; 417 | 417; 374 | |
| UnmixDB, plays past 8% of 208 (without) | 57 (14) | 54 (13) | 10 |
| Search per query at 262, with over without | 1.21 | 1.75 | 3.81 (302 rungs) |
| Search per query at NAS, with over without (one thread) | 1.44 (2.06 to 2.97 s) | 1.90 (4.19 to 7.97 s) | |

- Version 1 met every registered bar; quota 40 failed R1(b) at NAS
  scale by one detection (D10, 0433) and C1 by 1.90 times the search. The option stays, opt-in
  (decisions queue item 13).
- The engines' first run of quota 40 on UnmixDB finds fewer plays than
  version 1 (2,644 against 2,789 without the option): its rule of 100 was set at 262 tracks, and UnmixDB's 40 s excerpts hold fewer event points per second, but the run does not isolate the cause (0434).

### Questions for listening (none answered by agents)

- Bad Company - The Nine and its Evol Intent VIP (verdict `different`):
  confident on 9 of The Nine's 16 queries past 8% under version 1 (6 under quota 40), as inside; its line runs 0.4% slower than the played file's.
- Bad Company - Bullet Time (Maldini VIP) [CUT] on The Nine (77 hits
  under version 1, 105 under quota 40, 2 windows): still the strongest
  detection without a known relation at NAS scale (as session 98 asked).

### Handoff for the next session

1. Build `work/bin/s100-final/` (the code of `992b819`, equal to
   `s100-b`; `gunfinger` `028097a1cf65...`, `gunfinger-eval`
   `7bf6d413ed49...`), FFmpeg 9.0.2. Baselines `session-78-linux` and
   `session-78-linux-nas`. Builds `s100-start`, `s100-a` and
   `s100-b` (equal to `s100-final`) deleted.
2. Stores unchanged (`work/s100/digests-start.txt`, `digests-end.txt`).
3. Data: `work/s100/reach` (0430), `work/s100/w262` (262 runs, the
   ladder at 55 extra rungs), `work/s100/nas` (NAS runs), `work/s100/unmix`
   (UnmixDB), `work/s100/cost` (cost copies), `work/s100/identity`,
   `work/s100/panels/` (seed 2037's panel, out of `docs/panels/`).
   Scripts: `work/s100/scripts/registered.py` (R1-R3), `unmix_compare.py`,
   `cost_table.py`, `reach_table.py`; queues `q262.sh`, `qnas.sh`,
   `qunmix.sh`, `final.sh`. Renders deleted.
4. Seed 2037 is now seen at the wide speeds by both profiles at both
   sizes and by the ladder at 262 tracks; the next fresh sweep seeds are
   2038 and up.
5. Next: the user's decisions on items 12 and 13; for reach past
   0.80-1.30, the band field `f̃1` (looked up in both neighbouring
   bands, or left out) and a partner box in reference time (0430); a
   NAS-scale rule that weighs windows, registered on fresh seeds.

### Final checks

All with build `s100-final`; times indicative (shared machine).

- `scripts/check.sh` green (06:15-06:35: fmt, clippy for both targets,
  `cargo test --workspace`, the JavaScript and analysis tests, all
  passing). No code changed afterwards.
- `regress session-78-linux --strict` and `regress session-78-linux-nas
  --strict` under `work/regress.lock`: every report equal to its
  baseline's apart from timing.
- The default's reports equal to session 96's apart from timings
  (`work/s100/identity.txt`): version 1 sweep 2026 and Stakka, version 0
  sweep 2026 and Stakka at 262 tracks, version 1 NAS sweep 2031.
- Stores and `docs/pair-verdicts.txt` unchanged
  (`work/s100/digests-start.txt` equals `digests-end.txt`).
- Reviews: Codex `gpt-6.2-sol` (high) for the code (D6) and for the
  numbers (D11); no fallback was needed.
- `docs/panels/sweep-seed-2044.json` appeared at 07:24 from another
  session's run; session 100 left it untracked and untouched.

## Session 101

Brief `docs/brief-101.md` (the prompt, the registration R0-R4,
decisions D1-D13), checklist `docs/session-101-checklist.md`,
experiments 0440-0444. The sixth session of the night's invariant-engine
run, on branch `s101-partners` beside session 100 on master: every time
below is indicative only.

### What changed

- `event-survival --variants` renders two more damages after its three,
  with `robust`'s filter and clipping on its own lossless renders:
  `bass-boost-12db` and `clipping-12db` (`robust::BASS_BOOST`,
  `robust::clipped`; D2). The 30 conditions measured before give
  version 0's and version 1's numbers of 0340 and 0411 exactly. Plain `event-survival` is unchanged.
- Nothing else: the four partners candidates (`e2f80cb`) and `refined`
  (`21e4a7a`) were built, reviewed, measured and removed (D9, D10), so
  the branch's code differs from master's `06dc3f0` by the damages alone.
- Master merged twice (`8cff221`, session 100's final state; `467a6c0`,
  its final checks, documents only): the damages test passes
  `Speeds::Sweep` to session 100's `renders`, and `event-survival
  --help` names five damages (D13).
- Reviews (Codex `gpt-6.2-sol`, high): step 2's code before `e2f80cb`
  (three findings, two taken; D3); step 3's before `21e4a7a` (seven:
  four taken, one already met by D4, two recorded as risks; D6); the partners' removal before
  `c37114c` (one, taken; D9); `refined`'s removal before `df3aa09` (two, one taken; D11); the
  numbers check before the final commit (23 findings, all taken; D12);
  the merge of master's code interaction before `8cff221` (one low
  finding, taken; D13).

### Results (0441-0444)

| Against the base `query-dense+quota-40` | S1 damaged | S2 worst clean | half-bin | protocol right; wrong; related |
|---|--:|--:|--:|--:|
| `partners-nearest` | -26.2% | -25.7% | -22.2% | |
| `partners-loudest-nearest` | -17.2% | -18.8% | -15.3% | |
| `partners-loudest-of-8` | -16.0% | -12.1% | -9.1% | |
| `partners-halves` | +2.1% | -1.6% | +0.8% | |
| `refined` (rule 85) | +8.5% | -1.0% | +28.4% | 5,100; 0; 141 |
| base (0411, rule 100) | | | | 5,018; 0; 87 |

- No choice of partners by place beat the loudest two at a fixed
  density; position loses to loudness as registered.
- `refined` passed its screening and P1-P2 and failed P3 (bar 92: 141
  of 419 queries named a related version). Its strongest false
  calibration candidate fell from 48 to 42 hits, so its derived rule
  fell to 85, and the related versions rose with it; at the base's rule
  of 100 its saved detections give 5,044 right with 92 related (an
  analysis, `work/s101/at_rule.py`).

### Questions for listening (none answered by agents)

None new.

### Handoff for the next session

1. Build `work/bin/s101-final/` (`8cff221`, whose code equals the
   head's; `gunfinger` `fff92f5c12a0`, `gunfinger-eval` `baa4afd4c467`). Baselines `session-78-linux`
   and `session-78-linux-nas`. Builds `s101-a` (`e2f80cb`) and `s101-b`
   (`21e4a7a`) deleted; the experiments name their commits.
2. Stores: `work/invariant/peaks-262`, `peaks-nas`, `work/peaks`, the
   ladder's NAS store and `docs/pair-verdicts.txt` equal their start
   digests (`work/s101/digests-start.txt`, `digests-end.txt`). Kept for a
   new registration of `refined`: `work/invariant/peaks-262-refined`
   (265 records, 5,266,788 event points, as many as version 0's; 1:37 at
   16 jobs) and `work/s101/invariant-other-refined` (109 files for
   `shared`). Both need `21e4a7a`'s code (`git revert` of the removal
   commit, or a cherry-pick of `21e4a7a` onto the then master).
3. Data: `work/s101/screen` (the partners' screening),
   `work/s101/screen-refined`, `work/s101/p-refined` (the protocol),
   the tables `screen_table.md`, `screen_refined_table.md`, and the
   scripts `screen_table.py`, `at_rule.py`, `run.sh`, `screen.sh`,
   `refined.sh`, `invariant-protocol.sh` and
   `invariant-protocol-refined.sh` (the protocol script run from the main
   checkout; D1, D4). Renders deleted.
4. A NAS store of refined event points does not exist. Once `21e4a7a`'s
   code is back: `gunfinger-eval --jobs 32 --invariant-peaks-dir
   work/invariant/peaks-nas-refined --invariant-variant
   refined+query-dense+quota-40 invariant-store --sources-from
   ~/.local/share/gunfinger/nas-dnb-peaks`, run from the main checkout;
   an estimate from version 0's NAS store (0330: two builds of 1:44:46
   and 1:18:40, 3.76 GB): about 3 hours and 3.8 GB; what the refinement
   adds was not measured at that size. Then
   lift `invariant-nas`'s refusal of `refined` (`commands/invariant_scale.rs`
   in `21e4a7a`), which guards against a whole-grid NAS store, and pass
   `--collection-peaks-dir work/invariant/peaks-nas-refined`.
5. Next, in order: `refined` registered again with its rule fixed before
   the run (100) on fresh 262-track data, then at NAS scale; the user's
   decision on quota 40 (decisions queue item 12); a rule that weighs
   related versions or windows, since 0304's procedure keys on the
   calibration set's strongest false candidate.

### Final checks

All with build `s101-final`; times indicative (shared machine).

- `scripts/check.sh` green (07:56-08:12: fmt, clippy for both targets,
  `cargo test --workspace`, the JavaScript and analysis tests, all
  passing). Only documents changed afterwards.
- `regress session-78-linux --strict` and `regress session-78-linux-nas
  --strict` under `work/regress.lock` (08:12-08:18): every report equal
  to its baseline's apart from timing. The first runs (07:56-08:05)
  changed no detection but failed on the panels' provenance, because
  session 102 had left an untracked panel in `docs/panels`; their logs
  are kept as `*.panels.log` (D14).
- The reports equal to session 98's (`work/s101/identity.txt`): version
  1 sweep 2026 and Stakka, version 0 sweep 2026, and
  `query-dense+quota-40` sweep 2026 under the rule 100,95.
- Stores and `docs/pair-verdicts.txt` unchanged
  (`work/s101/digests-start.txt` equals `digests-end.txt`).
- Reviews: Codex `gpt-6.2-sol` (high) throughout (D3, D6, D9, D11, D12,
  D13); no fallback was needed.

## Session 102

Brief `docs/brief-102.md` (the prompt, the candidates fixed before any
was scored, the registrations of A58 and of UnmixDB, decisions D1-D5),
checklist `docs/session-102-checklist.md`, experiments 0450-0453. The
last session of the night's invariant-engine run, beside sessions 100
and 101's final checks on the same machine: every time is indicative
only.

### What changed

- `scripts/analysis/rule_candidates.py` and its test: candidate
  statements of the rule (raw hits with one threshold, quota-scaled
  hits, the ratio to the query's runner-up, with floors) computed from
  saved reports, 0304's procedure pooled over configurations, and their
  counts on the 262-track protocol, classed sweeps and scans, generated
  mixes and UnmixDB. It reads reports only; a configuration marked
  fresh is evaluated only under the thresholds it registers. No engine,
  harness, report or default changed (D1).
- Documents: `docs/calibration.md` (A58 as a candidate statement), the
  design note's §12, the roadmap's item, `CLAUDE.md` item 16.
- Reviews (Codex `gpt-6.2-sol`, high): the scoring script before
  `f0997f5` (nine findings, D4) and the mixes and UnmixDB scoring before
  `729d43c` (seven findings, D5), both before anything was scored with
  the code they covered; the experiments' numbers before the final
  commit (below).

### Results

| | v1 262 | q40 262 | v1 NAS | q40 NAS |
|---|--:|--:|--:|--:|
| Own rule, hits (scaled) | 50 (50) | 100 (50) | 67 (67) | 128 (64) |
| Seen, A58: right lost; wrong or class iii; queries naming a related version (0450) | 61; 0; 120 (147) | 78; 0; 65 (87) | 0; 0; 69 (59) | 0; 0; 65 (61) |
| Fresh 2042-2043, A58: lost; class iii (0451) | 0; 0 | 0; 0 | 0; 0 | 0; 0 |
| Fresh mixes 2044, A58: plays (own); wrong | 155 (156); 0 | 156 (158); 0 | | |
| UnmixDB (seen), A58: whole plays (own); wrong (0452) | 2,734 (2,789); 0 | 2,567 (2,644); 0 | | |

- Every pooled derivation collided on version 1 at NAS scale: Bad
  Company - Bullet Time (Maldini VIP) [CUT] on The Nine, 77 hits in 2
  windows, against the weakest right answer, 43 (seed 2036). In 3
  windows the strongest detection of no known relation is 41 (quota
  40: 62 hits, 31 scaled).
- The ratio to the runner-up compares a track in a mix with its
  neighbour across the transition, so as defined it fails on mixes and
  scans; in version 1's NAS sweeps it also made 4 detections of no
  known relation confident.

- A panel file in the main checkout (brief D6): the generated-mix runs
  of seed 2044 were started without `--panels`, so the harness wrote
  `docs/panels/sweep-seed-2044.json` there (untracked); session 101's
  two final `regress --strict` runs failed on it ("provenance (panels)
  incomparable", every detection identical). It was moved to
  `work/s102/panels/` at 08:07 and session 101 was told. Any harness
  run that draws panels needs `--panels` outside `docs/panels/`.

### Handoff for the next session

1. Build `work/bin/s102-a/` (the code of `4466a07`; `gunfinger`
   `c6bccbdbf12e...`, `gunfinger-eval` `2f6aaeb194ef...`, since deleted)
   ran every fresh run. The final build is `work/bin/s102-final/` ("Final
   checks").
2. Stores unchanged: `work/s102/digests-start.txt` (taken at 08:00,
   equal to sessions 98's and 101's start digests) and `digests-end.txt`.
3. Data: `work/s102/stage1.json` (the seen configurations) and
   `stage1.txt`; `work/s102/fresh/` (sweeps 2042 and 2043: the ladder at
   262 tracks and NAS scale, version 1 and quota 40 at both sizes; mixes
   2044 for both; its copy of the ladder's saved index deleted),
   `fresh.json`, `fresh.txt`; `unmixdb.json`, `unmixdb.txt`; panels
   `work/s102/panels/`; queues `fresh-262.sh`, `fresh-nas.sh`; logs
   `work/s102/logs/`.
4. Seeds 2042 and 2043 (sweeps) are now seen by the ladder, version 1
   and quota 40, and generated-mix seed 2044 by version 1 and quota 40; the next unused sweep seeds are
   2045 and up (2036-2041 had panels drawn in session 65).
5. Next: write hits per window (and the query's triplets per window)
   beside the invariant reports behind an opt-in flag, and register a
   rule on the count in each of 3 windows; a quota factor from the
   measured gain in true hits; register later variants (session 101's
   refined event points among them) with the rule fixed in advance.

### Final checks

An early run on the merge of master at `5064dfc` (`6b66d82`, sessions
100 and 101), build `work/bin/s102-final/` (`gunfinger` `c6bccbdbf12e...`,
unchanged from `s102-a`; `gunfinger-eval` `9101e9d20d97...`), by
`work/s102/final.sh` and `final-check.sh` (logs
`work/s102/logs/final-*.log`, `id-*.log`), 08:20-08:44:
`regress session-78-linux --strict` (1:13) and `regress
session-78-linux-nas --strict` (8:23), each under the shared lock,
identical (every report equal to its baseline's apart from timing);
`scripts/check.sh` green without `NO_GRAPHICS` (23:46, exit 0); the
default (version 1) sweep 2026 and Stakka scan, version 0 by name on
the same, and version 1's NAS sweep 2031 equal to session 98's identity
reports apart from timings (`work/s102/identity.txt`); stores and
`docs/pair-verdicts.txt` unchanged (`digests-start.txt` equals
`digests-end.txt`). Those logs are in `work/s102/logs/early/`.

After the merge of master at `e3f2060` (`3f3eed6`, session 103; no
code changed in it, and the rebuilt binaries are byte-identical to
`work/bin/s102-final/`), the same checks again, 09:54-10:11: both
`regress --strict` runs identical (3:49 and 5:25, each under the
lock), `scripts/check.sh` green without `NO_GRAPHICS` (16:30, 531 tests
in the harness), the five identity reports equal to session 98's apart
from timings, stores and `docs/pair-verdicts.txt` unchanged. Builds:
`work/bin/s102-final/` kept, `s102-a` deleted (`gunfinger` equal to
`s102-final`'s). Reviews: Codex `gpt-6.2-sol` (high) for all three; no
fallback was needed.

## Session 103

Brief `docs/brief-103.md` (the prompt, the registration, decisions
D1-D9), checklist `docs/session-103-checklist.md`, experiments
0460-0462. The last session of the night's invariant-engine run, on
master beside session 102 (branch `s102-rule`): every time below is
indicative only.

### What changed

- Nothing in the code, at the end. `band-reach-L-U` and `band-any`
  (opt-in values of the query's lookup, `hash::Neighbours::BandReach`
  and `AnyBand`) and `sweep --speeds wider` were built, reviewed,
  measured and removed (`971b29e` holds them; removal `272c17a`). The
  final build equals the start build byte for byte.
- Reviews (Codex `gpt-6.2-sol`, high): the code before `971b29e` (three
  findings, all taken; D3); the removal before `272c17a` (none); the
  numbers check before the final commit (D9).

### Results (0460-0462)

| | base: v1, 0.80..1.30 | `band-reach-28-24` | `band-any` |
|---|--:|--:|--:|
| Native turntable hits kept at 0.80; 1.30; 0.70; 1.40 (no search) | 0.18; 0.20; 0.05; 0.12 | 0.33; 0.50; 0.19; 0.41 | 0.33; 0.50; 0.25; 0.49 |
| Postings a lookup reads | 44.4 | 78.4 | 244.0 |
| 262, seed 2060 past 8%: turntable; key lock, of 480 | 459; 422 | 476; 421 | 476; 421 |
| 262, seed 2061 inside, of 540 | 534 | 533 | 533 |
| NAS, seed 2060: turntable; key lock | 463; 431 | 478; 430 | 478; cut |
| NAS, seed 2061 inside | 537 | 535 | cut |
| NAS, strongest class (iii): three runs pooled; seed 2060 turntable | 54; 37 | 54; 42 | not shown; 42 |
| 262 search per query over the base's (A B B A) | 1 | 1.94 | 7.39 |
| 262, 0.75..1.35, seed 2062, of 240 | 152 | 234 (`band-reach-32-30`) | |
| UnmixDB open half: past 8% in 0.80-1.30, of 86; outside, of 122; within 8% lost | 57; 0 | 60; 4; 2 lost, 8 gained | |

- Both candidates failed B2 and B3 at 262 tracks and B6; for
  `band-reach-28-24` B2 and B3 failed at NAS scale too, and B1, B4, B5
  (pooled) and W1 (over 0.75-1.35, as `band-reach-32-30`) held. For
  `band-any` B1 and B4 held on the runs made; its other NAS runs were
  cut (D8). The lost answers fall from 3 windows to 2 with as
  many hits or more.
- The band field sets the turntable's reach: read across its edges,
  `band-reach-28-24` keeps 0.19 at 0.70 and 0.41 at 1.40, every band
  0.25 and 0.49; the partner box is the
  next bound (0430, 0460).

### Questions for listening (none answered by agents)

None new. The Nine's Evol Intent VIP (verdict `different`) is confident
on 6 of The Nine's held-out queries past 8% under `band-reach-28-24`
at NAS scale (base 2), as listed by session 100.

### Handoff for the next session

1. Build `work/bin/s103-final/` (the code of `5064dfc`, which equals
   the head's; `gunfinger` `028097a1cf65...`, `gunfinger-eval`
   `d59235f978c6...`, byte-identical to `s103-start`). Builds
   `s103-start`, `s103-a` and `s103-b` (`971b29e`) deleted. Baselines `session-78-linux` and
   `session-78-linux-nas`.
2. Stores unchanged (`work/s103/digests-start.txt`, `digests-end.txt`).
3. Data: `work/s103/screen` (0460), `work/s103/w262` (262 sweeps, cost,
   wider range), `work/s103/nas` (NAS sweeps), `work/s103/unmix`,
   `work/s103/cost`, `work/s103/identity`, panels of seeds 2060-2062 in
   `work/s103/panels/`. Scripts: `work/s103/scripts/` (`screen_table.py`,
   `registered.py`, `score.sh`, `cost_table.py`, `unmix_compare.py`);
   queues `screen.sh`, `q262.sh`, `qnas.sh`, `qwider.sh`, `qunmix.sh`,
   `final.sh`. Renders deleted.
4. Seeds 2060-2062 are now seen; the next fresh sweep seeds are 2063
   and up (session 102 takes 2038-2059).
5. Next: the user's decisions on items 12 and 13. For reach past
   0.80-1.30, a band lookup needs a rule that does not drop an answer
   whose chain moves from 3 windows to 2 (session 102's work on the
   acceptance rule), registered with the lookup; then the partner box
   in reference time (0430, 0460).

### Final checks

All with build `s103-final`, byte-identical to `s103-start`; times
indicative (shared machine).

- Start regressions (D1, D4): both equal to their baselines with
  `s103-start` (08:26-08:39).
- `regress session-78-linux --strict` (08:57-09:00) and `regress
  session-78-linux-nas --strict` (09:00-09:11) under `work/regress.lock`:
  every report equal to its baseline's apart from timing.
- `scripts/check.sh` green (09:16-09:37: fmt, clippy for both targets,
  `cargo test --workspace`, the JavaScript and analysis tests). Only
  documents changed afterwards.
- The default's reports equal to session 100's apart from timings
  (`work/s103/identity.txt`): version 1 sweep 2026 and Stakka, version 0
  sweep 2026 and Stakka at 262 tracks, version 1 NAS sweep 2031.
- Stores and `docs/pair-verdicts.txt` unchanged
  (`work/s103/digests-start.txt` equals `digests-end.txt`).
- Reviews: Codex `gpt-6.2-sol` (high) for the code (D3), the removal
  (D7) and the numbers (D9); no fallback was needed.

## Session 104

Brief `docs/brief-104.md` (the prompt, the registration, decisions
D1-D7), checklist `docs/session-104-checklist.md`, experiments
0470-0473. The first session of the second overnight run of the
invariant-engine work, on master beside session 105 (branch
`s105-window-rule`): every time below is indicative only.

### Handoff for the next session (the store first)

1. **The refined store of the NAS collection**,
   `work/invariant/peaks-nas-refined/`, was still being built at the
   end of this session: tmux `s104-nas-store`, `sh
   work/s104/nas-store.sh`, build `work/bin/s104-b/` (`gunfinger-eval`
   `06ebb08ce1bd...`, the code of `f994921`; keep it until the store is
   done), 16 jobs at `nice 5`, log `work/s104/logs/nas-store.log`. It is
   finished when that log's last line is `exit 0` (and
   `work/s104/logs/queue.log` has `end nas-store exit 0`); the JSON line
   above `/usr/bin/time`'s output gives `files`, `extracted` and
   `failed`. Since 04:39 it reads over the wired link (D7): 174 records
   a minute at 04:40-04:45, 122 at 05:51-05:54 under a load average of
   70 (session 105 beside it); 12,364 of 40,666 records were written at
   05:54, so it should end between about 08:40 and 09:50. If it stops,
   run `sh work/s104/nas-store.sh` again under tmux: `invariant-store`
   keeps what it has written, and the script keeps an unfinished log
   aside as `nas-store.<time>.log`. The ladder's NAS store names no file
   `EM_1999` (brief, "The state at the start"). The first build read over
   Wi-Fi at 31-39 records a minute (D5, D6); its logs are kept.
2. **Session 106 runs N1-N4 of 0470 first**, unchanged, before any other
   use of the store: the fresh NAS runs of the ladder and the base,
   `work/s104/qnas-fresh.sh` (seeds 2067 and 2068; panels and renders in
   `work/s104/panels/` and `work/s104/w262/`; cut here, D5); then the
   candidate with `--invariant-variant refined+query-dense+quota-40
   --invariant-rule 128,123 --invariant-peaks-dir
   work/invariant/peaks-262-refined invariant-nas --ladder-peaks-dir
   ~/.local/share/gunfinger/nas-dnb-peaks --collection-peaks-dir
   work/invariant/peaks-nas-refined sweep --seed S`, for the seen seeds
   2026 and 2031-2034 (`--panels work/s96/panels`; the base's are
   session 98's reports in `work/s98/nas`) and the fresh seeds 2067 and
   2068 (`--panels work/s104/panels`); margins by `work/s98/margins.py`
   (session 96's classes; a configuration as `work/s98/seen-all.json`
   names the reports per engine), and N2-N4 per query as
   `work/s98/confirm.py` did for 0413. Under any failed bar the code leaves the tree,
   reviewed, with the stores kept as data; if all hold, `refined` stays
   opt-in and goes to the decisions queue as the base's successor.
3. Builds: `work/bin/s104-b/` (the store's, kept) and
   `work/bin/s104-final/` (equal to `s104-b`: `gunfinger`
   `b7179c7aa9cc...`, `gunfinger-eval` `06ebb08ce1bd...`); `s104-start`
   (master `391faeb`, byte-identical to `s103-final`) and `s104-a`
   (before the review's fixes) deleted. Baselines
   `session-78-linux` and `session-78-linux-nas`.
4. Stores: `work/invariant/peaks-262`, `peaks-nas`, `peaks-262-refined`,
   `work/peaks`, the ladder's NAS store and `docs/pair-verdicts.txt`
   unchanged (`work/s104/digests-start.txt`, `digests-end.txt`). Session
   101's refined stores (`work/invariant/peaks-262-refined`,
   `work/s101/invariant-other-refined`) equal what this code writes, byte
   for byte (D2; the rebuilt copies were deleted).
5. Data: `work/s104/w262/` (the reports of the 262-track and shared
   runs; renders deleted apart from the sweeps of seeds 2067 and 2068,
   kept with a hard link to the ladder's saved NAS index for
   `qnas-fresh.sh`),
   scored by `work/s104/score262.py` and `score_shared.py` (outputs
   `score262.txt`, `score_shared.txt`); `work/s104/seen_breakdown.py`
   (the seen numbers the bars were set from). Seeds 2063-2068 are now
   seen (2069 unused).

### What changed

- `refined` (`invariant::profile::Refinement::Parabola`, session 101's
  `21e4a7a`) is back, opt-in, by the reverse of its removal with three
  hand merges (D2). `invariant-nas` reads a refined collection store;
  `invariant::scale::check_front_end` refuses a collection store holding
  any record of another front end than the chosen profile's, and
  `scale::build` refuses one from which no record loads. The core's
  search refuses a profile that refines its points and looks
  neighbouring classes up (`invariant::check_profile`). `AGENTS.md`'s
  module map names both (that edit went into `f9bef67`, whose message
  names only the brief).
- Reviews: Codex `gpt-6.2-sol` (high) for the code before `f994921` (six
  findings, three taken; D3) and for the experiments' numbers before
  the final commit (eight findings, all taken; D8).

### Results (0471-0473)

| Rule 100 at 262 tracks, fresh | Base | `refined` | Bar |
|---|--:|--:|---|
| `robust` 2066, of 2,600 | 1,750 | 1,793 | B1 +43, holds (at least +15) |
| Mixes 2065, plays of 151 | 135 | 137 | B2 +2, holds (at least -2) |
| Sweeps 2063, 2064 with half-bin, of 1,800 | 1,798 | 1,799 | B3 +1, holds |
| Lost; wrong; class (iii) | | 15; 0; 0 | B4 at its limit; B5 holds |
| Shared halves (seen), related named, played file left out | 87 (0411) | 92 | S1 at its limit |

### Questions for listening (none answered by agents)

None new.

### Final checks

All with build `s104-final`, equal to `s104-b`; times indicative (the
NAS store and session 105 shared the machine).

- `scripts/check.sh` green (04:29-04:48: fmt, clippy for both targets,
  `cargo test --workspace`, the JavaScript and analysis tests). Only
  documents changed afterwards.
- `regress session-78-linux --strict` (3:19) and `regress
  session-78-linux-nas --strict` (12:11) under `work/regress.lock`,
  04:49-05:04: every report equal to its baseline's apart from timing.
- The default's, version 0's and the base's reports equal to session
  98's apart from timings (`work/s104/identity.txt`): version 1 sweep
  2026 and Stakka, version 0 sweep 2026, `query-dense+quota-40` sweep
  2026 under 100,95, and `query-dense+quota-40` NAS sweep 2031 under
  50,45 (the last also reads the whole-grid NAS store through the new
  guard).
- Stores and `docs/pair-verdicts.txt` unchanged
  (`work/s104/digests-start.txt` and `digests-end.txt` hold the same
  lines, in another order).
- Reviews: Codex `gpt-6.2-sol` (high) for the code (D3) and the numbers
  (D8); no fallback was needed.

## Session 105

Brief `docs/brief-105.md` (the prompt, the candidates fixed before any
was scored, the registrations of T3-38 and of the two checks, decisions
D1-D10), checklist `docs/session-105-checklist.md`, experiments
0480-0484. On branch `s105-window-rule` beside session 104 on master,
under a load average of 60-120: every time below is indicative only.

### What changed

- `--chain-windows PATH` (global, with `--engine invariant` on `sweep`,
  `scan`, `robust`, `mixes`, `external-mixes`, `shared`, or
  `invariant-nas sweep` and `scan`): every invariant search writes one
  JSON line with its label (the audio searched) and each detection with
  its chain's lines (window, hits, first and last hit). The core's
  `invariant::search_traced` returns detections with their lines and
  `search_with` drops them, so no detection changes and reports are
  equal apart from timings (`chain_windows.rs`; 0480).
- `scripts/analysis/window_rule.py` and its test: the candidates'
  statistics, their pooled derivation and their counts from the chain
  lines (sweeps by the render's label, `robust` by condition, number
  and speed, mixes and UnmixDB by the mix's name, scans and shared
  panels by their detections; every join checked against the report).
- Reviews (Codex `gpt-6.2-sol`, high): step 1's code before `1bdd51e`
  (six findings, D3), the scoring script before `5ceacd2` (eight, D4),
  the UnmixDB join before `197d75c` (four, D9), the merge's code
  conflict before `dab16e4` (none in the resolution), and the numbers
  check before the final commit. No fallback was needed.

### Results

Stage one (0481, seen data; settings derived pooled by 0304's idea,
every one a collision on version 1 at NAS scale). Right answers (lost;
gained against A58), and confident class (iii) at NAS scale:

| Rule | v1 262 | q40 262 | v1 NAS, iii | q40 NAS, iii |
|---|---|---|---|---|
| A58 | 4,939 | 4,940 | 3,808, 0 | 3,778, 0 |
| W3, 8 | 5,028 (55; 144) | 5,056 (53; 169) | 3,810, **2** | 3,778, 0 |
| **T3, 38** | **5,070 (16; 147)** | **5,083 (18; 161)** | 3,810, 0 | 3,778, 0 |
| W2, 17 | 5,036 (16; 113) | 5,011 (14; 85) | 3,817, **12** | 3,780, **3** |
| U | 5,144 (1; 206) | 5,127 (1; 188) | 3,820, **12** | 3,780, **3** |

Fresh data, T3-38 frozen (0482; sweeps 2070 and 2071, mixes 2072,
`robust` 2073), bars for version 1; quota 40:

- R1, the null: 262 tracks 0; 0 class (iii), mixes 0; 0 wrong,
  `robust` 0; 0 wrong; NAS scale **1**; 0 class (iii):
  **fails** for version 1 (38 hits in windows of 10, 19 and 9; a query
  of "The Nine" found "Bullet Time (Maldini VIP)", the recording at the
  top of W2's class (iii) at stage one; no verdict written).
- R2, sweeps (right at least A58's less 2): T3-38 against A58 at 262
  tracks +4; 0, at NAS scale +4; 0, none lost: holds.
- R3, mix plays (A58 less 4; less 8): 132 against 133; 129 against
  134: holds.
- R4, `robust` (A58 + 60, at most 20 lost): 1,839 against 1,735 (11
  lost); 1,852 against 1,740 (**22** lost): **fails** for quota 40.

T3-38 is not a candidate statement; A58 stays. The two checks (0483,
seen data): UnmixDB's open half, reports equal to the saved ones
apart from timings,
2,846 and 2,702 whole plays against A58's 2,734 and 2,567 with no wrong
entry (both hold); session 103's six lost answers all hold 2 windows,
so T3-38 keeps none.

### Final checks

With `work/bin/s105-final/` (the merged head `c4bdbf3`; `gunfinger`
`5d77292e...`, `gunfinger-eval` `fc04106b...`; `work/s105/final.sh`,
logs `work/s105/logs/final-*`): `regress session-78-linux --strict` and
`regress session-78-linux-nas --strict`, each under the shared lock,
end with every report equal to its baseline's apart from timing
(`exit 0`, 6:00 and 18:55). Version 1's and version 0's sweep 2026 and
Stakka scan at 262 tracks and version 1's NAS sweep 2031 equal session
98's identity reports apart from timings (`work/s105/identity.txt`, 5
SAME). `digests-end.txt` equals `digests-start.txt` (the stores and
`docs/pair-verdicts.txt`). `scripts/check.sh` on the branch at
`c4bdbf3` passes (`exit 0`, 42:50). The commits after `c4bdbf3` change
documents only.

### Handoff for the next session

1. Build `work/bin/s105-a/` (`1bdd51e`; `gunfinger-eval`
   `169af10b9cce...`) ran every rerun and fresh run. The final build is
   `work/bin/s105-final/` (the merged head; "Final checks").
2. Stores unchanged: `work/s105/digests-start.txt` (equal to session
   102's end digests) and `digests-end.txt`.
3. Data: the reruns with their chain lines, `work/s105/p-v1`, `p-q40`
   (262-track protocol), `nas-v1`, `nas-v1b`, `nas-q40`, `nas-q40b`
   (NAS sweeps 2026, 2031-2036; brief D5), `rerun-identity.txt`;
   `stage1.json`, `stage1.txt`; `work/s105/fresh/` (sweeps 2070 and
   2071 at both sizes, mixes 2072, `robust` 2073, chains in
   `fresh/chains/`), `fresh.json`, `fresh.txt`; `unmix/` (UnmixDB with
   chains), `unmixdb.json`, `unmixdb.txt`; panels `work/s105/panels/`;
   queues `proto.sh`, `nas.sh`, `nas-b.sh`, `shared2.sh`,
   `fresh-262.sh`, `fresh-nas.sh`, `fresh-nas-b.sh`, `unmix.sh`; logs
   `work/s105/logs/`. The renders and the copied NAS index were deleted
   (the seeds regenerate the renders); reports, chains, the mixes and
   the shared panels' renders stay.
4. Seeds 2070-2073 are now seen (sweeps 2070 and 2071 by the ladder and
   both profiles, mixes 2072, `robust` 2073); session 104 took
   2063-2069. The next fresh seeds are 2074 and up.
5. Next: register "A58 or T3" with T3's setting fixed above every class
   (iii) detection seen so far (38 now), on seeds 2074 and up at both
   sizes; it cannot lose an answer A58 gives. The pair "The Nine" and
   "Bullet Time (Maldini VIP)" can go to the user for listening
   first. No rule tested made brief plays or 2-window answers
   confident at NAS scale without class (iii) detections (0484).

## Session 106

Brief `docs/brief-106.md` (the prompt, N1-N4 copied from the
registration, decisions D1-D7 and on), checklist
`docs/session-106-checklist.md`, experiments 0490-0493. The NAS-scale
bars session 104 registered for `refined+query-dense+quota-40` (0470),
run on its finished store, in a worktree on branch `s106-refined-nas`
beside session 108's start check; three of this session's queues
shared the machine, so every time below is indicative only.

### Handoff for the next session

1. **`refined` is out of the tree again** (`dbd3e1f`, the reverse of
   `f994921` fitted to sessions 105 and 107; reviewed by Codex
   `gpt-6.2-sol`, high, six findings taken; brief D6, D7). Its code is
   in `f994921` (and `21e4a7a`). Kept: `scale::check_front_end`, which
   refuses a collection store whose records of the indexed files are of
   another front end (the refined store among them), the refusal of a
   collection store with no loadable record, and `invariant-store`'s
   refusal of a store of another front end; `invariant_protocol.py`
   refuses a report label with `refine=`.
2. **The refined stores stay on disk until the user decides**
   (decisions queue item 12): `work/invariant/peaks-nas-refined/`
   (40,666 records, 3,756,269,984 bytes; listing digest
   `41d836a087b8...`, checked in 0490), `work/invariant/peaks-262-refined/`
   (27 MB) and `work/s101/invariant-other-refined/` (11 MB). To delete
   them: `rm -r` the three directories; nothing in the tree reads them,
   and no build of the current code can.
3. Builds: `work/bin/s106-a/` (the start build, `5ad19dc`, every scored
   run; `gunfinger-eval` `9dbb96f8de6d...`) and `work/bin/s106-final/`
   (the merged head; "Final checks"). `work/bin/s104-b/` (the store's
   build) is no longer needed by any open work.
4. Stores: start digests recorded in `work/s106/digests-start.txt`
   (equal to session 107's end digests, with the two refined stores
   added); the end comparison is under "Final checks".
5. Data: `work/s106/seen` (the candidate's NAS sweeps of seeds 2026,
   2031-2034, with chain lines, and `invariant-nas stats` for both
   profiles), `work/s106/fresh` (seeds 2067, 2068, 2080, 2081: the
   ladder at 262 tracks for 2080 and 2081, the ladder, the base and the
   candidate at NAS scale, chain lines in `fresh/chains/`), panels
   `work/s106/panels/` (2067 and 2068 copied from session 104, 2080 and
   2081 drawn here); scripts `work/s106/scripts/store_check.py` and
   `score_nas.py`; outputs `store-check.txt`, `n1.txt`, `fresh.txt`,
   `margins-fresh.txt`, `hits.txt`, `costs.txt`, `a58.txt`
   (`a58.json`); queues `seen.sh`, `fresh-inv.sh`, `fresh-ladder.sh`,
   `stats.sh`; logs `work/s106/logs/`. Renders deleted.
6. Seeds 2067, 2068, 2080 and 2081 are now seen at NAS scale by the
   ladder, the base and `refined`; 2082-2089 drew nothing.
7. Next: the Bullet Time pair by ear (below), since it set the NAS
   margin on seed 2031 under every invariant profile measured so far;
   the user's decisions in queue items 12 and 13.

### Results (0490-0493)

| NAS scale | Base `query-dense+quota-40` | `refined` | Bar |
|---|--:|--:|---|
| Seen seeds: smallest margin over class (iii); misses | 2.10; 1 | **1.68**; 0 | N1 fails (at least 2.31) |
| Fresh 2067, 2068, 2080, 2081: right of 540 | 540, 536, 538, 539 | 540, 539, 539, 539 | N3 holds |
| Fresh: confident class (iii) | 0 | 0 | N2 holds |
| Fresh: smallest margin over class (iii) | 2.92 | 4.81 | |
| Right answer's hits, fresh: median; weakest | 494; 146 | 514; 202 | |
| Postings read per query-second (fresh) | 494,035 | 440,131 | |

- Every confident related detection of `refined` on the fresh seeds
  (all verdict `different`, 19 in all, 18 of them also confident
  under the base): ƆƐI3C - China Cup on Bad Company - China Cup, 8 held-out
  queries of 2067 (the ladder confident on each; session 96's classes
  count them as same-title credits, so the first listing missed them,
  brief D9); Mobb Deep vs Urban Takeover - Cool Rock Shook Ones on
  Aphrodite's Cool Rock Stuff, 5 queries of 2080 (the ladder confident
  on 7); Bad Company - The Nine (Evol Intent VIP) on a rip of The Nine,
  6 queries of 2081 (the ladder on none).
- The index of the NAS collection is the same size under both
  profiles (596,976,786 postings, 4,777.9 MB); refinement moves event
  points without changing their number.

### Questions for listening (none answered by agents)

- Bad Company - Bullet Time (Maldini VIP) [CUT] on Bad Company - The
  Nine (session 98's question, again): under `refined` it reaches 125
  hits in 3 windows on The Nine at +3% (seen seed 2031), 3 below the
  NAS rule; it decided N1. Shared material or chance?

### Final checks

All with build `work/bin/s106-final/` (the merge `eb04b16` of master at
`8205153`, session 108; `gunfinger` `98a854547117...`, `gunfinger-eval`
`141ca43dde53...`, byte-identical to `s106-b`, the removal's build
before the merge, which was then deleted); times indicative.

- The merge: no code conflict (session 108 changed documents and
  `scripts/analysis/window_rule.py`); documents kept all in session
  order, this file's sections and index and `docs/status.md` reordered
  to 104-108, the design note's session 108 section renumbered 18.
- `regress session-78-linux --strict` (1:12) and `regress
  session-78-linux-nas --strict` (8:13) under `work/regress.lock`,
  10:01-10:10: every report equal to its baseline's apart from timing,
  720 of 720 sweep queries with identical detections in each.
- `scripts/check.sh` green (10:01-10:19, 18:14; 970 tests passed).
- The default's reports equal to session 98's apart from timings
  (`work/s106/identity-s106-final.txt`, 5 SAME): version 1 sweep 2026
  and Stakka, version 0 sweep 2026 and Stakka at 262 tracks, version 1
  NAS sweep 2031 (through the kept front-end guard). The same five with
  `s106-b` before the merge (brief D10).
- Stores and `docs/pair-verdicts.txt` unchanged:
  `work/s106/digests-start.txt` equals `digests-end.txt`.
- Reviews: Codex `gpt-6.2-sol` (high) for the removal before `dbd3e1f`
  (six findings, all taken; D7) and the numbers check before the final
  commit (ten findings, nine taken; D9); no fallback was needed.

## Session 107

Brief `docs/brief-107.md` (the prompt, the registration, decisions
D1-D11), checklist `docs/session-107-checklist.md`, experiments
0500-0505. Run beside other sessions on a loaded machine (load
50-150); from 06:18 every run at nice 15 with at most two at
once (D10), so every time below is indicative only.

### What changed

- `invariant::ladder_count` and the global `--ladder-count` (opt-in,
  harness only; `ea5c9ec`): for each invariant detection of 10 hits or
  more, the ladder's exact pair hashes counted at its alignment and
  fitted speed, per window and at four decoys, from the ladder's store
  (0500). Small visibility changes in `verifier.rs` and
  `verifier/pairs.rs` (`densest_run`, `by_hash`, `take`, `take_near`).
  Without the flag every output is unchanged (the final checks).
- The joint rule (0502) is applied by `work/s107/scripts/joint.py` and
  `unmix_joint.py` to the reports; it is not in the code.
- Reviews (Codex `gpt-6.2-sol`, high): step 1's code before `ea5c9ec`
  (ten findings; seven taken, three recorded as limits; D5); the
  numbers check before the final commit (corrections to 0501 and
  0503-0505, none to a result or a bar; D11).

### Results (0500-0505)

| Fresh panel | Queries | Ladder | Invariant (50 in 3) | Pair | Strongest (ii); (iii), pairs |
|---|--:|--:|--:|--:|--:|
| 262, sweeps 2090, 2091 inside | 540 each | 540, 540 | 536, 539 | 540, 540 | none; 3, 7 |
| 262, 2090, 2091 wide (turntable) | 480 each | 0, 0 | 452, 454 | 475, 475 | none; 2, 0 |
| 262, mixes 2092 (whole plays) | 153 | 146 | 136 | 146 | none; 16 |
| 262, `robust` 2093 | 2,600 | 1,875 | 1,952 | 2,131 | none; 4 |
| NAS, sweep 2090 inside | 540 | 540 | 536 | 540 | 361 (VIP); 28 |
| NAS, 2091 wide | 480 | 20 | 460 | 476 | 221 (VIP); 86 |
| UnmixDB open half (seen), whole plays | 3,573 | 2,368 | 2,832 | 2,379 | no wrong entry |

- The rule: the ladder alone confident, or an invariant detection of
  10 hits with at least 576 ladder pairs in total and 3 windows of 20.
  576 is twice the strongest seen count of another recording (Kemal -
  Animation (Silent Extent Remix), 288 at NAS scale past 8%).
- J1-J5 held (0505). The Nine's Evol Intent VIP (verdict `different`)
  is confident for the pair on the nine speeds of The Nine's held-out
  NAS query, all through clause A (the ladder alone, 276-372 hits).
- The count costs 0.04-0.06 s per 262-track query and 0.2 s per NAS
  query (the invariant search 0.06-0.11 s and 7.5-7.9 s).
- UnmixDB's plays hold a median of 515 pairs at the invariant
  engine's alignment (drum and bass sweeps 777-1,030; 310 for the
  1,610 plays below L), so clause B adds 11 plays (0504).

### Questions for listening (none answered by agents)

None new. The Nine's Evol Intent VIP remains the related recording
that both engines name confidently on The Nine's queries (sessions
100 and 103 listed it).

### Handoff for the next session

1. Builds: `work/bin/s107-b/` (the code of `ea5c9ec`; every scored
   run) and `work/bin/s107-final/` (the merged head, the final checks).
   `s107-a` (before the review) deleted.
2. Stores unchanged: `work/s107/digests-start.txt` (taken at about
   06:20; equal to session 105's end digests) and `digests-end.txt`.
3. Data: `work/s107/smoke` (D4), `w262` and `nas` (seen runs, 0501),
   `fresh262` and `freshnas` (0503), `unmix/v1-count` (0504); dumps
   `work/s107/sep-*.jsonl`; scripts `work/s107/scripts/`
   (`separation.py`, `grid.py`, `joint.py`, `unmix_joint.py`); queues
   `work/s107/*.sh`, logs `work/s107/logs/`. Panels in
   `work/s107/panels/` (copies of seeds 2026-2037 and fresh 2090,
   2091). Renders deleted.
4. Seeds 2090-2093 are now seen; 2094-2099 drew nothing.
5. Next: the user's decision on a product use of the pair (0505 lists
   what it would need: the second engine and its store in the product,
   its place in `identify`, the rule, the possible tier, an ADR). For
   short or sparse plays (UnmixDB), a count relative to the query's own
   pairs, registered before use; under key lock past 8%, a count with
   its own analysis.

### Final checks

All with build `s107-final` (the merge `447d60b` of master at `8eb3918`,
sessions 104 and 105; `gunfinger-eval` `8cc5cf2d524a...`), at nice 15
(D10); times indicative.

- The merge: code conflicts with session 105's `--chain-windows` in
  `commands.rs`, `harness.rs`, `invariant.rs` and `mixes.rs`, both
  sides kept (each search runs once inside `chain_windows::labelled`,
  the count over its detections); reviewed by Codex `gpt-6.2-sol`
  (high) before the commit, no findings. Documents kept all in session
  order; this session's design note section is 16 (17 since session
  106's section was put before it).
- `regress session-78-linux --strict` (07:58-08:01) and `regress
  session-78-linux-nas --strict` (08:01-08:11) under `work/regress.lock`:
  every report equal to its baseline's apart from timing.
- `scripts/check.sh` green (07:58-08:23).
- The default's reports equal to session 98's apart from timings
  (`work/s107/identity.txt`): version 1 sweep 2026 and Stakka, version 0
  sweep 2026 and Stakka at 262 tracks, version 1 NAS sweep 2031.
- Stores and `docs/pair-verdicts.txt` unchanged
  (`work/s107/digests-start.txt` equals `digests-end.txt`).
- Reviews: Codex `gpt-6.2-sol` (high) for step 1's code (D5), the
  numbers (D11) and the merge; no fallback was needed.

## Session 108

Brief `docs/brief-108.md` (the prompt, the setting's procedure written
before any statistic, the setting, the registration, decisions D1-D7),
checklist `docs/session-108-checklist.md`, experiments 0485-0487. On
branch `s108-union-rule` from master at `8eb3918`, beside session 104's
NAS store build and session 107, under a load average of about 50-60:
timings are indicative only (the fresh runs spanned 06:21-07:38).

### What changed

- `scripts/analysis/window_rule.py`: the candidate `AT` ("A58 or T3",
  set by a frozen `T3=S`) and, under it, the list `newly` of detections
  other than right answers that the union makes confident and A58 does
  not (class (ii) and (iii) with the query's start, speed and the
  ladder's hits on the pair; `robust`'s same-title detections). The
  per-seed class (iii) count now includes held-out queries (the
  configuration's total always did). Test `Union`.
- Review (Codex `gpt-6.2-sol`, high) of the script before `d7b2a71`:
  four findings, all taken (brief D4). No fallback was needed. No file
  under `crates/` changed, so the regressions were skipped.

### Results

- The setting (0485): the strongest class (iii) T3 statistic over
  every classed set seen was 33 before session 105's fresh sweeps and
  38 after; S = ceil(38 x 38 / 33) = 44. Frozen in `5058481` before
  the first fresh render.
- Fresh data (0486; sweeps 2074 and 2075, `robust` 2076, mixes 2077),
  version 1; quota 40: U1 0; 0 detections of no known relation and
  wrong entries at every size; U2 0; 0 of A58's answers lost; U3
  `robust` 1,797 against A58's 1,714 (+83) and 1,815 against 1,703
  (+112), bar +40. All hold. Sweeps and mixes give exactly A58's
  answers. U4: two class (ii) detections newly confident, both "Bad
  Company - The Nine (Evol Intent VIP)" for quota 40 at NAS scale
  (queries of two files of "The Nine" at -8%; T3 49 and 53.5 scaled;
  the ladder 170 and 156 hits on the pairs).
- The fresh sweeps' strongest class (iii) T3 statistic was 27, well
  under 44, so the margin was not tested hard.
- UnmixDB's open half (0487, seen, from session 105's saved chains):
  2,828 and 2,694 whole plays against A58's 2,734 and 2,567, none lost,
  no wrong entry; brief plays +55 and +79.
- "A58 or T3-44" is recorded in `docs/calibration.md` as the candidate
  statement in place of A58 alone; no default changed, nothing built
  into the harness.

### Final checks

`scripts/check.sh` on the branch at `69b24ec` passes (`exit 0`, 24:39;
`work/s108/logs/check-1.log`); the commits after it change documents
only. No file under `crates/` changed, so `regress --strict` was not
run (the prompt's rule).

After the merge of master (`80f5d42`, session 107; documents kept all
in session order, the design note's section 17 after session 107's 16,
no code conflict; 18 and 17 since session 106's section 16 was merged
before them), `scripts/check.sh` passes again (`exit 0`, 21:50;
`work/s108/logs/check-2.log`). This session changed nothing under
`crates/`, so no `regress --strict` ran after the merge either.

### Handoff for the next session

1. Build `work/bin/s108-a/` (a copy of `s105-final`, digests in
   `work/s108/build-a.txt`) ran every fresh run. No build of its own.
2. Stores unchanged: this session only read `work/invariant/peaks-262`,
   `peaks-nas` and the ladder's NAS store.
3. Data: `work/s108/fresh/` (reports and `chains/`), `fresh.json`,
   `fresh.txt`, `fresh-262only.*`, `fresh-strongest.*`; the derivation
   `m0.json`, `m.json`, `m0.txt`, `m.txt`; UnmixDB `unmixdb-seen.json`,
   `unmixdb-seen.txt`; queues `fresh-262.sh`, `fresh-nas.sh`, logs
   `work/s108/logs/`; panels `work/s108/panels/`. The sweep and
   `robust` renders and the copied NAS index were deleted (the seeds
   regenerate them); reports, chains and the mixes stay.
4. Seeds 2074-2077 are now seen; 2078 and 2079 were not used.
5. Next: an opt-in harness rule for "A58 or T3-44" (the counted
   windows' number and sum in the invariant search's evidence, a rule
   form beside `--invariant-rule`, reviewed, reports unchanged under the
   default), then a second registration on new seeds whose NAS-scale
   sweeps are numerous enough to test the margin. The pairs "The Nine"
   with "Bullet Time (Maldini VIP)" (class (iii), session 105) and with
   "The Nine (Evol Intent VIP)" can go to the user for listening.

## Session 109

Brief `docs/brief-109.md` (the prompt, decisions D1-D13, the
registration and the drawn panel), checklist
`docs/session-109-checklist.md`, experiments 0510-0514. On branch
`s109-nas-panel` from master at `f1c6c8d`, on CPUs 0-11 and 16-27
(12-15 and 28-31 were session 111's), beside sessions 110-112: timings
are indicative only.

### What changed

- `gunfinger-eval invariant-nas panel` (`crates/gunfinger-eval/src/nas_panel.rs`,
  `commands/invariant_scale.rs`): a panel of excerpts of the
  collection's own files, in three arms (`present`, `absent`,
  `relatives`), rendered under named conditions (`control`,
  `clipping-12db`, `high-pass-1khz`, `blend--6db`) at named speeds; the
  left-out arms' clusters are removed from the index whole, and an audit
  in the report checks that no left-out file is present and every other
  indexed file is. With `--ladder-index` the ladder's default matcher
  searches the same renders with its saved NAS index read as it is
  (refused unless its provenance matches; no store or index written).
  `--chain-windows` is accepted for the invariant run.
  `invariant-nas files` writes the indexed files and their lengths.
  Opt-in; no existing command's output changes.
- `scripts/analysis/query_ledger.py` (written by a child task, Claude
  Opus 5.5, from D1 and D2, read before use): `clusters`, `ledger`,
  `adviser` and `compact` (the committed copy
  `docs/experiments/data/0510-query-ledger.json`). Test
  `test_query_ledger.py`.
- `scripts/analysis/nas_panel.py`: `draw`, `pilot`, `score` (rules R50,
  A58 and U from the chain lines, the ladder under its own rule, groups
  (a)-(d), session 96's classes, paired gains and losses, distances of
  the strongest unresolved detections to each clause; `--quota`,
  `--own`, `--speeds` for the secondaries, which get no bars) and
  `typical` (the corpus comparison). Test `test_nas_panel.py`.
- Reviews (Codex `gpt-6.2-sol`, high): of the code before `5854be9`,
  seven findings, all taken (brief D10); of the script changes before
  `1dfc1c1`, eight findings, all taken (D13; 0512 and 0513's
  typicality percentiles corrected, nothing else moved). No fallback
  was needed.

### Results (0510-0514)

- The exposure count (0510): the adviser's numbers reproduced exactly
  (125 of 131 clusters of the new draws recur, 38 of 39 of the
  left-out). 485 clusters (1,289 files) were exposed before this
  session; 1,084 clusters (1,990 files) after it (the panel's 540
  clusters, its relations' clusters, and the pilots' files).
- The panel (0511, seed 2100, SHA-256 `c0253657fb32...`): 540
  recordings in 540 clusters, none used as a query before; present 80
  clusters (640 queries), absent 400 (3,200), relatives 60 (480).
- The bars (0513): P1 +6.25 points (295 against 265 of 480) holds; P2
  27 clusters holds; P3 0 holds; P4 +14 holds; A1 fails for R50, A58
  and U (confident (d) on the absent arm: 15, 13 and 13 detections in
  3 clusters each; the ladder, a comparator without a bar, 12 in 2); A2
  0 holds. No zero-event
  bound; an exact one-sided 95% bound for 3 of 400 is 1.93% (after the
  run, not registered).
- Confident detections by group for R50, A58, U and the ladder: on the
  present arm (a), detections of the played cluster, 479, 463, 496 and
  620 (in 439, 423, 453 and 565 right queries), (b) and (c) none, (d) 13, 12, 14 and 18; on the absent arm (a), (b) and (c) none,
  (d) 15, 13, 13 and 12; on the relatives arm (no bar) (d) 131, 118, 138
  and 127, nothing in (a)-(c).
- Within 0.92-1.08 the ladder answers 565 of 640 present queries
  against the union's 453 (every high-pass query against 44).
- Secondary (0514; no bars): quota 40 under 128, the union 452 present
  answers (A58 382, R128 366; +70 damaged over A58 in 51 clusters, none
  lost), absent (d) 15 detections in 2 clusters against A58's 12, all
  of the Relic and Submarine Tune pairs; version 1 on 0.80..1.30 gives
  exactly the primary's confident detections at 2.3 times the search
  time.
- Before the final commit a numbers check (Codex `gpt-6.2-sol`, high)
  found no wrong number in the bars or scores; thirteen findings on
  scope and wording, all taken (brief D14).

### Questions for listening (none answered by agents)

Every unresolved confident detection of the present and absent arms
(six pairs in five entries), each with ladder support (session 96's
class (ii)) and no verdict. The relatives arm's 42 pairs (4, 3 and 4
class (iii) detections under R50, A58 and U) are in
`work/s109/score-v1.json`, `confident_other`:

1. Present: "Kaos & Siren - Pathogen" (dfect-dnb upload) against the
   `[ER-1636]` rip `a-siren_and_kaos-pathogen-sour.mp3` and against
   `3zb-gangstep-dnb/Siren & Kaos - Pathogen.m4a`.
2. Present: "The Mysterons - Untitled (Track A2)" against "Untitled
   (Track A1)" (R50 and U only).
3. Absent: "Technical Itch - Relic" (dfect-dnb upload) against the
   MSXEP005 scene rip `xx-technical_itch-relic-sour.mp3`.
4. Absent: "Halogenix - Blej (Synergy Bootleg)" against the CRIT099
   Velvet EP upload of "Blej".
5. Absent: "PFM & Tayla - Submarine Tune (Mikes 4 To The Floor Mix)"
   against "Submarine Tune (Piano Version)".

A verdict of the same recording or the same title on 3-5 would move
those detections out of group (d) in a rescoring, but by the
registration A1 stays failed on this panel: the union needs a new
registration.

### Final checks

Before the merge, with build `s109-b` (the branch's crates with four
clippy fixes that change no behaviour; digest in `work/s109/build-b.txt`):

- `scripts/check.sh` failed first on those four lints (`check-1`), then
  passed (`check-2`, exit 0, 59:05 beside other sessions' runs).
- `regress session-78-linux --strict` (05:40-05:47; also with `s109-a`
  at 04:18) and `regress session-78-linux-nas --strict` (05:47-06:03)
  under `work/regress.lock`: every report equal to its baseline's apart
  from timing.
- Version 1's sweep 2026 and Stakka scan at 262 tracks (`s109-a`) are
  the same as session 98's identity reports (`work/s109/identity.txt`).
- Stores, the NAS index and the NAS share were only read.

After the merge of master (`3c21ca7`; session 110; MERGE-NOW at 06:19):
no code conflict, documents kept all in session order, the design
note's section 19 before session 110's 20. With build `s109-final` of
the merged head (`work/s109/build-final.txt`): `scripts/check.sh`
passed (06:22-06:46), and `regress session-78-linux --strict`
(06:22-06:29) and `regress session-78-linux-nas --strict` (06:46-06:58)
under the lock gave every report equal to its baseline's apart from
timing. `s109-b` was deleted.

### Handoff for the next session

1. Build `work/bin/s109-a/` (the code of `5854be9`, digest in
   `work/s109/build-a.txt`) ran every scored run. The pilots' build and
   renders were deleted.
2. Stores and indexes unchanged: this session only read
   `work/invariant/peaks-262`, `peaks-nas`, the ladder's NAS store and
   `work/indexes/library-nas-dnb-peaks.index`.
3. To rerun the panel: `work/s109/panel.sh` (renders, then version 1
   with `--chain-windows` and the ladder at once, about 70 minutes under
   this night's load), then `nas_panel.py score
   work/s109/panels/s109-panel-seed-2100.json <invariant report>
   work/s109/panel/chains/v1-panel.jsonl <out> --ladder <ladder report>`
   (reports under `work/s109/panel/reports/`); the secondaries:
   `work/s109/secondary.sh`, scored with `--quota 40 --own 128` or
   `--speeds 0.80..1.30`. The renders were deleted;
   `panel.sh` regenerates them from the panel file. A new panel: `nas_panel.py draw
   --seed <fresh> --present 80 --absent 400 --relatives 60 <out.json>`, after
   registering it; seeds 2100 (scored) and 2109 (pilot) are used,
   2101-2108 are not.
4. To extend the ledger: put a session's panels under
   `work/sNNN/panels/` (a panel of the collection's own files, as
   `nas_panel.py` writes it, is recognised by its fields and read by
   arm), add NAS-scale
   uses of a sweep seed to `NAS_DECISIONS`, rerun `query_ledger.py
   ledger` (outputs `work/s109/ledger/` unless `--out`), then
   `query_ledger.py compact` for the committed copy. What is seen now:
   1,084 clusters, this session's 540 panel clusters and their kept
   relatives included.
5. Data: `work/s109/score-v1.*`, `score-q40.*`, `score-wide.*`,
   `typical-v1.json`, the
   ledger in `work/s109/ledger/`, the panels in `work/s109/panels/`,
   logs in `work/s109/logs/`.
6. Next: listening on the six pairs above; then, if the user classes
   them, a new registration for the absent arm on fresh seeds. The ladder's lead on
   high-pass queries inside 0.92-1.08 (160 against 44) is the largest
   gap this panel shows.

## Session 110

Brief `docs/brief-110.md` (the prompt, the registration, decisions
D1-D8), checklist `docs/session-110-checklist.md`, experiments
0520-0523. On branch `s110-agreement` from master at `f1c6c8d`, beside
sessions 109, 111 and 112 (load 40-140), on CPUs 0-11 and 16-27 at nice
15: every time below is indicative only. The work answers an outside
review of 2026-12-15 (`work/advice/astra-2026-12-15.md`, untracked).

### What changed

- `--positions` (opt-in, harness only; `positions.rs`): each detection
  of `sweep`, `scan`, `invariant-nas sweep` and `scan` gains `placed`
  (query and file seconds of its first and last aligned hits, exact
  speed), for either engine. Without the flag no report changes
  (`skip_serializing_if`, `serde(default)` for old reports).
- `scripts/analysis/agreement.py` (test `test_agreement.py`): J, G0, G
  and the ceiling "A or I" from a pair of reports (UnmixDB, sweeps,
  shared panels, scans), every accepted file grouped (a)-(d) by the
  record, the files G0 admits and G rejects with the reason, the two
  engines' disagreement, and `schedule` (0522 (a)).
- Review (Codex `gpt-6.2-sol`, high) of both before `e6100ae`: nine
  findings, seven taken, two recorded (brief D6). No fallback needed.

### Results (0520-0523)

- The replay reproduces every count of the review (0520): J or G 2,838
  of 3,573 whole plays (J 2,379, ceiling 2,907), G's 459 from 77 files,
  483 and 459 of the 485 ladder-possible plays, the pair-share screen's
  95 and its bound of 109; a relative pair count is closed for these
  plays (109 of the 528 plays I finds and J misses, with 3 windows of
  20 pairs).
- G fails its registered test (0521, 0523): "J or G" accepts The Nine
  (Evol Intent VIP) on all nine speeds of NAS sweep 2031 (ends within
  0.017 s) and makes 297 acceptances of related files (20 distinct) on
  the shared panels, where J is clause A alone (brief D3; with the
  played file left out, 169 of 419 queries against J's 116); none of group (d)
  on any control. The scans add 2 right entries; sweeps 2026 and 2073
  add nothing related (J already accepts the Cool Rock remix through
  clause A; China Cup's files are same-title credits).
- The positions rejected right files (repeats, rung edges, drift over
  long plays) and, on panel 2, related files aligned a phrase apart or
  at a different speed; none of the measured position and speed
  differences separates related from right files (0522).
- On UnmixDB, 478 of version 1's 539 gains over the ladder (89%) lie
  where the ladder holds a detection of 60 hits or more below
  confidence, 32,198 s of 126,395 padded (0522; coverage only, the
  runtime and recall of a restricted search are not measured).

- Numbers check (Codex `gpt-6.2-sol`, high) before the final commit:
  every control output reproduced; corrections to wording and counts in
  0520-0523 and the summaries (brief D9), none to a result.

### Questions for listening (none answered by agents)

None new. The related files G accepts are documented relations
already (verdicts and the shared panels' families).

### Handoff for the next session

1. Builds: `work/bin/s110-b/` (`e6100ae`; control 4's NAS sweeps,
   the final checks). `s110-0` (the start commit; the shared runs) and
   `s110-a` (the start commit and the code under review; the NAS runs
   of controls 1 and 3; it writes the same as `s110-b`, brief D5-D6)
   were deleted. Digests in `work/s110/build-*.txt`.
2. Stores unchanged: `work/s110/digests-start.txt` (equal to session
   107's end digests) and `digests-end.txt`.
3. Data: `work/s110/nas/` (NAS sweeps 2026, 2031, 2073 and the three
   development scans, both engines, with `--positions`),
   `work/s110/shared-v1w/` (version 1 over 0.80..1.30 on both shared
   development panels), the scorer's outputs `work/s110/control-*.txt`
   and `schedule.txt`, queues `work/s110/*.sh`, logs `work/s110/logs/`.
   Panels `work/s110/panels/` (copies of seeds 2026, 2031, 2073). The
   renders and the copied NAS index were deleted (the seeds regenerate
   them).
4. Seeds 2110-2119 drew nothing (step 4 was not run).
5. Next: a second search limited to the stretches where the ladder is
   unsure, measured for cost and loss (0522); for titles, evidence that
   differs between versions rather than more shared hashes.

### Final checks

Before the merge, on the branch with build `s110-b` (no file under
`crates/` changed after `e6100ae`); times indicative.

- `scripts/check.sh` green at `64f250f` (03:18-04:00,
  `work/s110/logs/check-1.log`); the later commits change documents
  only.
- `regress session-78-linux --strict` (05:06-05:11) and `regress
  session-78-linux-nas --strict` (05:11-05:38) under `work/regress.lock`:
  every report equal to its baseline's apart from timing.
- Stores and `docs/pair-verdicts.txt` unchanged
  (`work/s110/digests-start.txt` equals `digests-end.txt`).
- Reviews: Codex `gpt-6.2-sol` (high) for steps 2 and 3's code (brief
  D6) and the numbers (D9); no fallback was needed.
- The merge: MERGE-NOW appeared at 05:39 with master still at `f1c6c8d`,
  this branch's base, so `git merge master` changed nothing. No file
  under `crates/` or `scripts/` changed after the checks above;
  `scripts/check.sh` ran again on the final head `49e817a` and passed
  (05:40-06:19, `work/s110/logs/check-2.log`), and the regressions above
  stand for the same code.

## Session 111

Brief `docs/brief-111.md` (the prompt, the state at the start, the bars,
the plan, decisions D1-D11), checklist `docs/session-111-checklist.md`,
experiments 0530-0534. On branch `s111-search-cost` from master at
`f1c6c8d`, beside sessions 109, 110 and 112. The machine was shared
(load averages of 55-130 seen with `uptime` on the other cores); timed
runs had CPUs 12-15 and 28-31 alone, one-thread searches pinned to CPU
13.

### What changed

- `crates/gunfinger-core/src/invariant/probe.rs` (new): opt-in probes
  of the invariant search by stage (times and counts), behind the cargo
  feature `search-profile` of `gunfinger-core` (forwarded by
  `gunfinger-eval`); without it nothing is compiled. A probed run writes
  `search-profile.json` into its work directory
  (`gunfinger-eval/src/invariant/search_profile.rs`); it refuses a
  `--chain-windows` path spelled as the profile's at the start, and at
  the end it does not write the profile over the chain file (compared
  by device and inode). `scripts/check.sh` also runs clippy with the
  feature.
- The NAS command's `cost` arm records each query's search seconds
  (median and 95th percentile beside the mean), takes `--threads
  one|every|both` and `--also-speeds RANGE` (several ranges timed on
  one index), and pauses 2 s at each `timing:` line so a wrapper can pin
  the threads.
- Three cuts to the search, each giving the base's reports and the
  chain lines of its detections (0532): A, a span table (`lines::SpanTable`): no hit is
  made of a posting whose spans no slope admits; B, clusters of offsets
  that cannot win are not scored; C, each slope's admitted hits listed
  once from the table (`lines::BySlope`). The old fit stays in the tests
  as an oracle (`invariant/lines/oracle.rs`).
- The pitch band census (0533), with the probes only.
- Tests: the time-order bit against the ratio (0531), the span table
  against the predicate for every pair of spans, the fit against the
  oracle on tie fixtures and seeded groups.
- Reviews: Codex `gpt-6.2-sol` (high) for each step's code before its
  commit (the probes, A, B, C, the census) and for the numbers, every
  finding taken; for the merge and the two fixes of the profile's write
  that followed it (brief D13). Not taken, from the last review: the
  profile write can still meet the chain file if a directory is renamed
  during the run, and like every report `write_json` follows a link
  planted at the profile's path; both need someone changing the work
  directory under a running probed build. No fallback was needed.

### Results

- The profile (0530; probe build, 90 queries of seed 2031, NAS
  scale, one thread): a query's search averaged 3.31 s (default range),
  4.76 s (0.80..1.30) and 6.20 s (quota 40). The line fit took 67-73%,
  the sort of a window's hits 11-18%, lookups and chains under 1%. Two
  thirds of the hits (47% over 0.80..1.30) agreed with no slope, and
  99% of the clusters scored held fewer than 3 hits.
- The cuts (0532): A, B and C each give the base's reports and chain
  lines on the 262-track sweep of seed 2026 (sweep speeds, half-bin,
  key lock, wide), the NAS sweep of seed 2031 (version 1, version 1
  over 0.80..1.30, quota 40) and the NAS scan of
  `nocny-trans-vertical-2002-08-23`, and the old fit's lines on every
  tie fixture and seeded group. Screens, each on top of the ones before:
  A 0.67 and 0.82 of the search (default range and 0.80..1.30), B 0.62
  and 0.67, C 0.70 and 0.59. Stopped at C (D9).
- The cost (0534; `s111-a` against `s111-K`, two A B B A blocks, one
  thread pinned to CPU 13): over 0.80..1.30 a median of 0.987 s per
  30 s query against 2.995 s (0.330; runs 0.980-1.016 and
  2.848-3.024), bar 0.80, held; over the default range 0.595 s against
  2.065 s, 95th percentile 2.329 s against 5.609 s, held; peak memory
  5.15 GB for both, held. Beside: quota 40 1.326 s against 4.672 s;
  8 jobs on CPUs 12-15, 0.263 s against 0.857 s and 0.418 s against
  1.220 s.
- The fresh seed 2120 (0534): K's NAS sweep of version 1 equals the
  base's, report and chain lines (720 searches, 9,991 detections).
- The time-order bit (0531): equal to "ratio at most 31" for all 8,136
  triplets the engine can form; a hash holds at most 24 bits. The
  design note's statement is corrected.
- The pitch band census (0533): a band of 3 bins chosen by support
  holds more hits in 5.36% (262 tracks) and 4.75% (NAS) of the lines
  found, nearly always one more; it moves no detection across 50 hits
  in 3 windows at 262 tracks and one at NAS scale (48 + 2, another file
  of the query's own title).

### Final checks

All with `s111-K`, whose code equals the branch head's before the
merge (the later commits change documents only), at nice 15 on the
other sessions' CPUs (`work/s111/final.sh`):

- `regress session-78-linux --strict` (06:32-06:35) and `regress
  session-78-linux-nas --strict` (06:35-06:43) under
  `work/regress.lock`: every report equal to its baseline's apart from
  timing. The start regressions with `s111-base` were identical too.
- The default's reports equal to session 98's apart from timings
  (`work/s111/identity.txt`): version 1 sweep 2026 and Stakka, version
  0 sweep 2026 and Stakka at 262 tracks, version 1 NAS sweep 2031.
- Stores and `docs/pair-verdicts.txt` unchanged
  (`work/s111/digests-start.txt`, taken at 06:07, equals
  `digests-end.txt`).
- `scripts/check.sh` green at `e5b9df6` (`exit 0`, 23:14;
  `work/s111/logs/check-1.log`).

After the merge (D13): session 112's branch `s112-union-in-harness`
(`29e474f`, holding master `e2039e6` with sessions 109 and 110) merged
as `4bf1fae`, documents kept in session order, code conflicting only
in `invariant_scale.rs` (both sides kept); the review's two fixes of
the profile's write (`32290a8`, `201a0b0`); then master `4ae8c44`
(session 112's last commits, documents only) as `1171c47`. Checks with
`s111-final` (`201a0b0`; every later commit changes documents only):

- `scripts/check.sh` green at `201a0b0` (`exit 0`, 39:55;
  `work/s111/logs/check-2.log`).
- `regress session-78-linux --strict` (09:24-09:50, most of it waiting
  for the lock) and `regress session-78-linux-nas --strict`
  (09:50-09:59): every report equal to its baseline's apart from
  timing.
- Identity (`work/s111/merged-identity.txt`): the 262-track sweep of
  seed 2026 and the NAS sweep of seed 2031, version 1, equal to a build
  of `29e474f` in every report and chain line; against `s111-base` the
  chain lines are equal and the reports differ only in session 112's
  configuration record (the key `invariant`).

### Handoff for the next session

1. Build `work/bin/s111-final/` (`201a0b0`, the merged branch's code)
   is the one to use; `work/bin/s111-K/` (`3854b51`) is the cheaper
   search before the merge, `work/bin/s111-census/` the same commit
   with the probes.
2. To rerun the profile: build with the feature (`work/s111/build.sh
   NAME COMMIT search-profile`, or `cargo build --release -p
   gunfinger-eval --features search-profile`), then run any search; the
   work directory gets `search-profile.json`
   (`work/s111/scripts/profile_table.py` prints it by stage,
   `census.py` the band census). For cost:
   `invariant-nas ... cost --threads one --also-speeds 0.80..1.30`
   through `work/s111/cost.sh` (pins the threads to CPU 13), blocks
   with `work/s111/block.sh`, read with `work/s111/scripts/blocks.py`.
3. Stores unchanged (`work/s111/digests-start.txt` and
   `digests-end.txt`).
4. Data: `work/s111/id-*` (identity panels per build), `census-262`,
   `census-nas`, `fresh-base`, `fresh-K`, `cost/` and logs
   `work/s111/logs/`; panels `work/s111/panels/` (seed 2120, now seen;
   2121-2129 unused). The renders and the build sources were deleted
   (the seeds regenerate the renders); builds `s111-base`, `s111-a`,
   `s111-A`, `s111-B`, `s111-C` and the probe builds were deleted, and
   `s111-final`, `s111-K` and `s111-census` stay.
5. Next: nothing the rule work needs; the search now costs about 1 s per
   30 s query at NAS scale over 0.80..1.30. Cuts that keep every answer
   and were not tried: a radix sort of a window's hits by asset (a
   second buffer of 20-30 MB per thread on average) and each hit's run of
   slopes stored in the hit. Changes that would alter results (a 6-byte
   posting, a hash without the time-order bit, a second pass, a band
   chosen by support) are listed in the design note's section 21, each
   needing a registration.

## Session 112

Brief `docs/brief-112.md` (the prompt, step 1's acceptance test B1-B5
written before any code, decisions D1-D8), checklist
`docs/session-112-checklist.md`, experiments 0540-0542. On branch
`s112-union-in-harness` from master at `f1c6c8d`, beside sessions 109,
110 and 111, under a load average of about 80: timings are indicative
only. It followed the outside advice of 2026-12-15, now
`docs/research/2026-12-15-outside-advice.md`.

### What changed

- The union "A58 or T3-44" is an opt-in rule, `--invariant-rule
  a58-or-t3-44` (`f566d29`; brief D2-D4). `Evidence` gains `counted`
  (the windows holding at least 5 scaled hits and their hits), computed
  for every invariant detection from the lines the search returns, at
  the profile's quota; `Union { quota }` decides A58, T3-44 and the
  possible tier (45 scaled hits) in whole numbers. Under it every report
  entry of an invariant detection records `counted`; without it nothing
  is written. `rescore` now takes `--engine invariant` and, like
  `seconds`, levels a saved report only under the profile and rule it
  records, and under the union only when every detection holds
  `counted`; `gaps`, `self-match`, `calibrate --engine invariant` and
  `seconds --min-span` refuse the union.
- Invariant reports record how they were made (`variant::Made`, D5):
  profile, rule, quota, speeds, playback, and the panel (a file with its
  SHA-256, or a set by name).
- A design other than versions 0 and 1 has no rule of its own: a
  command that levels its detections needs `--invariant-rule` (D6).
  `scripts/invariant-protocol.sh` passes 40,35 for such a design's
  calibration when the build refuses it, resumes a step only under the
  same command, and scores only after a completeness check with digests.
- Scripts (D7, D8): `scripts/analysis/relation_classes.py` (session 96's
  classes, from `work/s96`), `joint_rule.py` (session 107's joint scoring
  with key joins); `window_rule.py` credits titles in mixes, reads the
  same-title file as the harness does, splits the related count by
  panel; `ladder_count.rs` filters a decoy's `near` by window as its
  `exact`.
- Reviews (Codex `gpt-6.2-sol`, high): step 1 (six findings, D4), steps
  3 and 4 (D8). No fallback was needed.

### Results

- B1-B5 hold (0540; B4 as stated there). With the setting off, step 1's
  code wrote sweep 2074 and `robust` 2076 equal to the base build's apart
  from timings. The replay of session 108's fresh runs gives chain files
  equal as sets of lines, the script's levels wherever the reports record
  them (per sweep detection, per mix play, per `robust` query), and
  0486's totals: sweeps 1,072 and 1,077 at 262 tracks, 1,077 and 1,080
  at NAS scale; `robust` 1,797 and 1,815; mix plays 143 and 145, brief
  63 and 65; wrong 0. `rescore` under the union keeps every play's
  level; `seconds` runs under it (not compared detection by detection);
  each refusal case is refused.
- The scripts reproduce every earlier total (0541): 0450's stage one,
  0486's table byte for byte, 0503's eight outputs byte for byte,
  0504's published counts (its speed band past 8% counted by range: 86
  plays, pair 21; the old script's rows grouped by distance from 1). No
  published total moved.
- The union's cost on related versions reproduces from saved chains
  (0542): 159 and 124 of 419 queries name a related version, against
  147 and 87 under the own rules and 120 and 65 under A58 (ladder 105);
  all of the increase over A58 is T3-44's. Stated in
  `docs/calibration.md`; decisions queue item 14 asks whether the union
  becomes a default (recommendation: keep it opt-in).

### Final checks

- `scripts/check.sh` on `47d565c` passes (`exit 0`, 30:38;
  `work/s112/logs/check-1.log`; a first start without a job limit was
  stopped after a few seconds and restarted with `CARGO_BUILD_JOBS=8`);
  the commits after it change documents only. `cargo test` of the steps
  3-4 code passed before their commit (`work/s112/logs/test-b.log`,
  44:36; a first run in the background reached the 30-minute limit).
- Build `s112-b` (the code of `c359e89`), `work/s112/final.sh`:
  `regress session-78-linux --strict` (06:05-06:07) and `regress
  session-78-linux-nas --strict` (06:07-06:20) under `work/regress.lock`:
  every report equal to its baseline's apart from timing.
- The invariant default's identity reports (version 1 and version 0 by
  name, sweep 2026 and the Stakka scan at 262 tracks, version 1's NAS
  sweep 2031) equal session 98's apart from timings and the new
  `invariant` record, which `work/s112/same112.py` sets aside and names
  (`work/s112/identity-s112-b.txt`).
- Store digests (`work/s112/digests-end-s112-b.txt`) equal session 106's
  final ones.

After the merge of master (`eca09bc`, sessions 109 and 110; every code
conflict a field added on both sides, `counted` beside `placed`, both
kept; session 109's panel arm given the quota, the D6 classification and
`counted` under the union; documents in session order), reviewed (Codex,
brief D10; two findings in the panel arm taken in `29e474f`):

- step 1's replay again on the merged build `work/bin/s112-final/`
  (07:04-08:39, `work/s112/replay-merged`): B2 holds as before, every
  chain file equal and every total 0486's (`work/s112/b2-merged.txt`);
- `scripts/check.sh` on `29e474f` passes (`exit 0`, 48:11;
  `work/s112/logs/check-2.log`);
- `regress session-78-linux --strict` (08:39-08:42) and `regress
  session-78-linux-nas --strict` (08:42-08:59) with `s112-final` under
  `work/regress.lock`: every report equal to its baseline's apart from
  timing.

### Handoff for the next session

1. Builds: `work/bin/s112-final/` (the merge, `eca09bc`, before
   `29e474f`, which changes the panel arm only; digests in
   `work/s112/build-final.txt`); `s112-a` (the code of `f566d29`, B1 and
   the first replay) and `s112-b` (`c359e89`, B4-B5 and the final checks
   before the merge) were deleted, their digests kept in
   `work/s112/build-a.txt` and `build-b.txt`.
2. Stores unchanged: this session only read `work/invariant/peaks-262`,
   `peaks-nas` and the ladder's NAS store.
3. Data: `work/s112/replay/` and `replay-merged/` (reports and
   `chains/`; renders and the copied NAS index deleted), `off-*/` (B1), `b4/` (B4-B5),
   `joint-old/` and `joint-new/`, `related-T3-44.txt` and
   `related-T3-38.txt` (0542), `fresh-final.txt`, `stage1-moved.txt`;
   scripts `b2.py`, `b45.sh`, `joint-new.sh`, the queues; logs
   `work/s112/logs/`.
4. No seed was spent; every panel searched was seen.
5. Next: the user's decision on the union as a default (item 14); a
   second registration of the union that bounds related versions named
   on panels not yet seen and tests the margin at NAS scale; the three
   pre-existing re-levelling paths (`gaps`, `self-match`, `calibrate`,
   D8) could check the rule a report records.

## Session 113

Brief `docs/brief-113.md` (the prompt, the definitions and bars of step
1, decisions D1-D7), checklist `docs/session-113-checklist.md`,
experiments 0550-0555. On branch `s113-scheduled-search` from master at
`dcf19ec`, beside sessions 109, 111 and 112 (load 40-110), on CPUs 0-11
and 16-27 at nice 15: every time below is indicative only; the counted
work (windows, fingerprints, postings) is not. Every search time
here was measured on the search before session 111's changes, which
make it about three times faster with identical results.

### What changed

- `--stretches PATH` and `--search-work PATH` (opt-in, harness only;
  `stretches.rs`): every invariant search of `mixes`, `external-mixes`,
  `sweep`, `scan`, `robust`, `shared` (with `--engine invariant`) and
  `invariant-nas sweep` and `scan` looks up only the fingerprints of
  the 10 s windows its query's stretches select (runs of at most 2
  windows between selected ones filled, so no chain crosses a window
  left out), with the whole query's event points; and writes per search
  the windows, audio seconds, fingerprints and postings it read and its
  analysis and search seconds. `chain_windows::label` exposes the
  query's label. Without either flag the search is called as before and
  no report changes (a smoke run's reports byte-identical).
- `scripts/analysis/schedule.py` (test `test_schedule.py`): `spans`
  writes S1 and S2 from the ladder's report only; `score` scores mixes
  reports (plays found jointly, gains kept and lost by cause, entries by
  group, work); `score-scan` scores a development mix's scans.
- Review (Codex `gpt-6.2-sol`, high) of both before `d825b93`: seven
  findings, all taken (brief D5). No fallback was needed.

### Results (0550-0555)

| Set (plays) | Ladder | Full search, joint | S1 kept / gains, audio | S2 kept / gains, audio |
|---|--:|--:|--:|--:|
| UnmixDB open half, seen (3,573) | 2,368 | 2,907 | 485 / 539, 27.6% | 539 / 539, 78.3% |
| Fresh mixes 2130, 262 tracks (615) | 585 | 586 | 1 / 1, 4.6% | 1 / 1, 65.3% |
| Edge speeds 2131, 262 tracks (585) | 398 | 538 | 49 / 140, 17.0% | 140 / 140, 86.7% |

- No arm accepted a file of group (c) or (d) anywhere; every accepted
  entry is the played recording's (UnmixDB indexes no related version,
  the generated mixes a few, such as Clockwork and its Stakka remix).
- UnmixDB: all 478 gains of 0522's unsure class are kept by S1 (the
  edges cost nothing there); S1's 54 losses are of the gap class (18
  cut at an edge, 36 in gaps; the ladder has no detection of the file
  for 33, a weak one for 18, a possible one away from version 1's span
  for 3); within 0.92-1.08 S1 keeps 479 of 492; postings read 25.4% (S1)
  and 77.0% (S2) of the full search's; search time 21% and 50% (mean of
  the A B B A pair; load fell from 110 to 40 during the runs).
- Fresh run: F1-F3 hold, F1 on the single gain the full search made.
- Edge speeds (D7, no bar): every gain is a play at 8-10%; S1 keeps the
  49 the ladder holds as possible and loses the 91 it holds as weak or
  not at all.
- The three development mixes at NAS scale (seen): S2 searched 428 s of
  10,148 and read 3.4% of the postings (search 25 s against 532 s); the
  full search added no play, only four more files of Future Cut - The
  Specialist under the ladder's confident play in
  `razorjack-2003-03-29`, which no schedule lists (they reach its
  first 19 s only, where version 1 holds 2 windows; 0554).
- The outcome (0555): S2 kept every gain measured (680 plays), at the
  share of the mix the ladder does not answer; nothing enters the
  product.

### Questions for listening (none answered by agents)

None new.

### Handoff for the next session

1. Build `work/bin/s113-b/` (`d825b93`; every scored run and the final
   checks; digest in `work/s113/build-b.txt`). `s113-a` (the code under
   review, the smoke run only) deleted.
2. Stores unchanged: this session only read `work/invariant/peaks-262`,
   `peaks-nas`, the ladder's NAS store and session 97's UnmixDB stores.
3. Data: `work/s113/unmix/` (UnmixDB arms `full-1`, `s1-1`, `s2-1`,
   `s2-2`, `s1-2`, `full-2`, spans `s1.json`, `s2.json`, work lines
   `*-work.jsonl`), `work/s113/fresh*/` (seed 2130), `work/s113/edge*/`
   (seed 2131), `work/s113/nas/` (the development scans by arm, spans,
   work lines); scorer outputs `work/s113/*-score.txt`; queues
   `work/s113/*.sh`, logs `work/s113/logs/`, scripts
   `work/s113/scripts/`. The renders of seeds 2130 and 2131 were deleted
   (their plans stay beside the reports; the seeds regenerate them).
4. Seeds 2130 and 2131 are now seen; 2132-2139 were not used.
5. Next: the user's decision on a product use of a second stage over
   S2 (it would need the analysis restricted to the stretches, the
   rule, an ADR); the analysis's cost when restricted is estimated in
   proportion to the audio, not measured; S2 on mixes with related
   versions indexed (the shared panels' mixes) would test whether the
   schedule changes the exposure to related versions.

### Final checks

Before the merge, on the branch with build `s113-b` (no file under
`crates/` changed after `d825b93`); times indicative.

- `scripts/check.sh` green at `7a6555a` (07:21-08:07, 45:34, 4 build
  jobs beside the NAS scans; `work/s113/logs/check-1.log`); the later
  commits change documents only.
- `regress session-78-linux --strict` (08:17-08:21) and `regress
  session-78-linux-nas --strict` (08:21-08:36) under `work/regress.lock`:
  every report equal to its baseline's apart from timing.
- Without the new flags no report changes: a smoke run's reports with
  and without `--search-work` byte-identical; the full search's
  UnmixDB detections equal 0504's and its NAS scans session 110's.
- Reviews: Codex `gpt-6.2-sol` (high) for step 2's code (brief D5) and
  the numbers (D8); no fallback was needed.

The merge (the orchestrator asked for `s111-search-cost` in place of
master; brief D9):

- `771025d` merges `s111-search-cost` at `4bf1fae` (sessions 109, 110,
  111 and 112). Code conflicts in `commands.rs`, `invariant.rs` and
  `invariant/in_place.rs`, both sides kept: `--chain-windows` as on
  that branch (the panel arm included); `--stretches` and
  `--search-work` only where the search goes through
  `stretches::search_traced` (not `invariant-nas panel`, whose search
  calls the core directly); session 111's quota passed to
  `chain_windows::record`. Documents kept all in session order; the
  design note's section stays 23, after sessions 111 and 112's 21 and
  22.
- `291a269` merges the branch again at `201a0b0`; session 111's guard
  against writing the probes' profile over the `--chain-windows` file
  now covers `--search-work` and `--stretches` too. Three reviews
  (Codex `gpt-6.2-sol`, high) of the resolution; the last listed three
  further files a `search-profile` build's profile could replace (a
  `--same-titles` or `--set-aside-from` file, or a file behind a
  symlink named `search-profile.json` in the work directory), a limit
  of that writer for later work.
- Build `work/bin/s113-final/` (the code of `771025d`). `regress
  session-78-linux --strict` (08:59-09:08, after the lock) and `regress
  session-78-linux-nas --strict` (09:08-09:47) under the lock: every
  report equal to its baseline's apart from timing. They stand for `291a269`, whose later change reaches only
  a build with the probes.
- `scripts/check.sh` green on the tree of `291a269` (09:11-09:35, the
  merge staged on `771025d`; `work/s113/logs/check-3.log`).
- `be4d8e4` merges master at `cdd0f60` (session 111 landed): no
  conflict, documents only (nothing under `crates/` or `scripts/`
  differs from `201a0b0`), so the checks above stand for it and
  `scripts/check.sh` was not rerun, as the orchestrating thread asked.

## Session 114

Brief `docs/brief-114.md` (the prompt, decisions D1-D10, the
registration and the drawn panel), checklist
`docs/session-114-checklist.md`, experiments 0560-0562. On branch
`s114-engines-on-new-recordings` from master at `e2039e6`, on CPUs 0-11
and 16-27 beside sessions 111-113: every time is indicative only.

### What changed

- `invariant-nas panel` plays `robust`'s `pitch-ride-2pct`,
  `pink-noise-snr-<n>db` (seeded by the panel's `seed`),
  `beatmatched-<level>db`, `needle-skip-2s`, and `key-lock<+-n>pct` and
  `speed<+-n>pct` at their own speed (-20% to +30%); `--conditions`
  searches part of a panel (its report is named
  `panel-<name>-<n>-conditions.json` and lists them); each query row
  records `search_seconds`; with `--ladder-index`, `--extra-rungs K`
  reaches the ladder's matcher, the report records the rungs (`rungs`)
  and goes to `extra-rungs-<K>/`; `invariant-nas` refuses
  `--extra-rungs` elsewhere. `robust`'s render helpers are visible to
  the crate; its behaviour is unchanged. Session 109's panel reproduces
  byte for byte apart from time fields (brief D5, with builds `s114-a`
  and `s114-b`: `work/s114/check/compare.txt`, `compare-b.txt`).
- `nas_panel.py draw --design s114 --exposed <ledger.json>`;
  `scripts/analysis/engines_panel.py` scores the four systems by family
  (test `test_engines_panel.py`).
- Reviews (Codex `gpt-6.2-sol`, high; no fallback needed): of the
  harness before `9ef80e6`, four findings taken (D8); of the scorer and
  the registration before `2c4ee7e`, seven taken (D9); the numbers
  check of the documents, no number wrong, findings on claims and
  wording taken (D10).

### Results (0560-0562)

- The panel: 100 recordings in 100 clusters, none used as a query
  before; 2,200 queries (0560). The ledger now lists 1,184 exposed
  clusters (2,108 files).
- By family, U against the ladder of the same range (0561, 0562):
  pitch ride +70 points, noise at 0 dB +22, beatmatched 0 dB +12.5
  (prediction reversed), beatmatched -6 dB -1.5, control and key lock
  inside 0, needle skip -36; beyond 8% against the ladder of 302 rungs,
  turntable -1.25 and key lock +1.0. Six predictions confirmed, two not
  shown, one reversed.
- Costs (seconds of analysis and search per query, build `s114-b`,
  shared machine, each over the queries it searched): version 1 6.01 s
  on the default range (1,400 inside queries) and 13.55 s on 0.80..1.30
  (2,200), the ladder 13.64 s on 82 rungs (2,200) and 36.27 s on 302
  (800 beyond 8%). On the same 800 beyond queries version 1 took
  13.96 s. These are the older invariant search's times: session 111's
  search, merged after these runs, gives the same results about three
  times faster (0534).
- The blends hold 32 of 200 renders per level whose partner played
  unmatched (a shift of more than 10% needed); D10 gives the split.
- Secondary (D7, 0562): on the pitch ride, the noise and both blends
  the ladder with 55 extra rungs answers exactly what the default
  ladder answers (25.52 s per query against 14.44), so each verdict
  holds against a ladder of the same wide range.

### Questions for listening (none answered by agents)

Confident group (d) detections, unresolved, no verdict written:

1. "Konverge - Sketch Offender"
   (`__youtube_archivists/3zb-gangstep-dnb/Konverge • Sketch Offender.opus`)
   against "3X • Konverge ｜ Darkest Hour EP ｜ DSCI4 • miniMix" (same
   folder): every invariant rule, 12-20 detections; the ladder on 2.
   If the minimix holds the track, it is a real match to shared audio.
2. "Champa B - Handle Of Reality" against "Champa B - Haunted Spaces"
   (both `__youtube_archivists/dfect-dnb/`): 6-10 invariant detections;
   the ladder on 2, the extended ladder on 3.
3. "Kid Lib - Greater Wonders" (dfect-dnb), blended at 0 dB over
   "Sketch Offender", against the same minimix: 2 invariant
   detections, perhaps through the partner's audio.

### Final checks

Before the merge, with build `s114-b` (`9ef80e6`; no code changed
after it):

- `scripts/check.sh` passed (07:40-08:26, beside the panel runs).
- `regress session-78-linux --strict` (07:40-07:50) and `regress
  session-78-linux-nas --strict` (08:48-09:23) under
  `work/regress.lock`: every report equal to its baseline's apart from
  timing (720 of 720 sweep queries identical in both).
- Session 109's panel on a slice reproduced with `s114-b` as with
  `s114-a` (`work/s114/check/compare-b.txt`).
- Stores, the NAS index and the NAS share were only read.

The merge (MERGE-NOW at 09:44; the orchestrating thread asked for the
session 111 and 113 branches in place of master):

- `7e2411f` merges `s111-search-cost` at `1171c47` (sessions 111 and
  112 on master). One code conflict, in the panel arm's
  `panel_on_invariant`: session 112's `invariant_rule()` kept with this
  session's `rungs` and `conditions_searched`; reviewed (Codex
  `gpt-6.2-sol`, high): both sides' behaviour kept, no finding.
  Documents kept in session order. `engines_panel.py` reproduces both
  scores exactly under session 112's `window_rule.py` (the render
  digests taken from the saved scores, the renders being deleted). The
  costs now say that version 1 was timed on the search before session
  111's cuts; no number changed.
- `814b2f9` merges `s113-scheduled-search` at `291a269`: no code
  conflict; the design note's section 23 before 24.
- With build `s114-final` of `814b2f9` (`work/s114/build-final.txt`):
  `scripts/check.sh` passed (09:46-10:04), `regress session-78-linux
  --strict` (09:46-09:53) and `regress session-78-linux-nas --strict`
  (10:04-10:10) under the lock gave every report equal to its
  baseline's apart from timing.
- Then master at `e4bfeb7` (sessions 111 and 113 landed) merged:
  documents only (nothing under `crates/` or `scripts/` changed against
  `814b2f9`), so the checks above stand for it, as the orchestrating
  thread asked.

### Handoff for the next session

1. Builds `work/bin/s114-b/` (the code of `9ef80e6`, digest in
   `work/s114/build-b.txt`) ran every scored run, and `s114-final`
   (the merged head) the final checks; `s114-a` (the pilot and the
   first slice check) was deleted.
2. Stores and indexes unchanged: this session only read
   `work/invariant/peaks-262`, `peaks-nas`, the ladder's NAS store and
   `work/indexes/library-nas-dnb-peaks.index`.
3. To rerun: `work/s114/panel.sh` (renders, then the two queues),
   `work/s114/secondary.sh`, then `work/s114/score.sh`
   (`engines_panel.py` on the reports under `work/s114/panel/reports/`
   and the chain lines in `work/s114/panel/chains/`). The renders were
   deleted; `panel.sh` makes them again from the panel file.
4. The ledger: `work/s114/ledger/` (1,184 clusters), the compact copy
   committed. Seeds 2140 (scored) and 2149 (pilot) are used; 2141-2148
   are not.
5. Data: `work/s114/score-primary.*`, `score-secondary.*`, the panels in
   `work/s114/panels/`, logs in `work/s114/logs/`.
6. Next: the three pairs above by ear; a panel of new recordings with
   longer plays (60 s or more), so that the needle skip's loss is
   measured where a play reaches its windows; and the extended ladder's
   cost against session 111's faster invariant search, timed alone.

### After the session: the listening of 2026-12-15

The named pairs of sessions 109 and 114, The Nine against Bullet Time
(sessions 98, 100 and 106) and Karma Sutra against Hazey Bass (session
94) are answered (`docs/status.md`, "the listening of the invariant
engine's unresolved pairs"). Not asked: the relatives arm of session
109, and session 94's Dead Fall and CQ, 2000 and Stab 2 Def, and Payback
and On Time. Verdicts, same titles and
the NAS clusters changed, so `regress --strict` now takes the baselines
`listening-2026-12-15-linux` and `listening-2026-12-15-linux-nas` in
place of `session-78-linux` and `session-78-linux-nas`.

## Session 115

Brief `docs/brief-115.md` (the session's file, decisions D1-D9, the
registration and the drawn panel), checklist
`docs/session-115-checklist.md`, experiments 0570-0574. On branch
`s115-refined-new-recordings` from master at `afc29e8`, on CPUs 0-11
and 16-27 beside sessions 116-118 and 120 (load average 70-77 when
`uptime` was read): every
time is indicative only.

### What changed

- Nothing of the engines in the end: `refined` was restored
  (`3c66ca3`, the reverse of `dbd3e1f` fitted by hand to sessions
  107-114), registered, failed A1 and left the tree again (`fae87cb`;
  the crates equal `afc29e8` apart from the panel's `broadcast`). To
  restore it: `git revert` of the removal, or `3c66ca3`.
- `invariant-nas panel` plays `broadcast` (`robust`'s compressors and
  limiter; `nas_panel.rs`, a small change outside this session's files),
  opt-in like every panel condition.
- `scripts/analysis/refined_panel.py` (`draw` with this session's
  conditions, `score` of two invariant reports paired under U, A58 and
  a hit threshold, `shared` for the shared panels' related versions),
  test `test_refined_panel.py`.
- Reviews (Codex `gpt-6.2-sol`, high; no fallback needed): the
  restore, scorer and registration before `3c66ca3` (six findings, all
  taken, brief "The registration"); the removal before `fae87cb` (no
  finding on the removal, two low findings taken: a test of the shared
  join and wording); the numbers check before the final commit
  (no wrong bar value; corrections to the speed split, the strongest
  other detection, pooled-3's scope and two claims, all taken). The shared join by the render's label (D8) was made after
  the first review and checked by the second.

### Results (0570-0574)

- The restore reproduces session 106's seen NAS sweep 2031 exactly and
  leaves the base's search unchanged (0570). On that sweep the
  candidate names one related version more than the base under A58 and
  the union (Bullet Time (Maldini VIP) [CUT] on The Nine at +3%).
- The panel (0571): 200 present and 300 absent recordings in 500
  clusters, none used as a query (by `exposed-115.json`), 10,000
  queries per system.
- The bars under U (0572): P1 +97 (84 clusters up, 14 down) holds; P2
  400 = 400 holds; **A1 8 fails**; A2 0 holds; S1 117 of 419 holds.
  The gain is +91 at -3.31% (half-bin), +5 at +3% and +1 on key lock.
- Secondary (0573, counts): `refined+query-dense` against version 1
  at quota 20: +83 damaged answers net under U (74 clusters up, 18
  down), 74 at the half-bin speed; no clean loss, no related version;
  (d) detections 70 against 63 (12 against 13 distinct file pairs).
- The outcome (0574): `refined` is not in session 119's candidate. A1
  is one-sided (8 pairs added, 10 dropped), a defect of the
  registration that does not turn the failure into a pass; a next
  registration, with session 121's pooled-3, should compare unresolved
  distinct file pairs in both directions.

### Questions for listening (none answered by agents)

Confident unresolved file pairs on the panel under the union, ten
distinct pairs in six entries (both systems unless named; no verdict
written):

1. B-Key & DJ E - Archive (dfect-dnb) against both uploads of Archive
   VIP (dfect-dnb, i-witness-dnb): absent arm, 19-22 detections.
2. Noisia & The Upbeats - Dead Limit (Ownglow VIP) against Dead Limit
   (Kursiva x Paradox Halftime Edit): absent arm, 15 each, up to 383
   hits; and Subnation - Scottie (Ray Keith remix) blended over the
   Ownglow VIP, on the same edit.
3. The Two G's - Energy against Goldie & A Guy Called Gerald - Energy
   (Extended Mix): present arm, 10 each; and Darkman - I Changed The
   World blended over The Two G's' Energy, on the same extended mix.
4. Bug Kann - Made In Two Minutes (New Class A Edit) against its New
   Class A Remix (same release): present arm, 6-7.
5. AK1200 feat. Dom & Roland - The Lycan Revisited against Dom,
   Gridlok & AK1200 - The Lycan Autopsy: present arm, 4 each.
6. Base only: Raiden - Pinball against Pinball (2024 Remaster), absent
   arm, 3; Future - Mind Control VIP against Mind Control, present arm,
   3.

### Handoff for the next session

1. Builds `work/bin/s115-b/` (the code of `3c66ca3`, every scored run;
   `work/s115/build-b.txt`); `s115-a` (the restore before `broadcast`)
   ran step 1's checks. No build of the final tree was made: its crates
   equal `afc29e8` apart from `nas_panel.rs`.
2. Stores and indexes unchanged: read only, `work/invariant/peaks-262`,
   `peaks-nas`, their `-refined` twins, the ladder's NAS store and
   `work/s101/invariant-other-refined`. The refined stores stay, for a
   joint registration with pooled-3 (decisions queue item 12).
3. Data: `work/s115/check/` (step 1), `work/s115/pilot/` (seen pilot),
   `work/s115/panel/` (reports and chain lines of the four systems),
   `work/s115/shared-cand/` (S1), scores `work/s115/score-primary.*`,
   `score-secondary.*`, `s1.json`; panels `work/s115/panels/` (the
   scored one, for the ledger) and `work/s115/pilot-panel-seed-2159.json`
   (seen). Renders deleted at the end (`panel.sh` makes them again from
   the panel file). Seeds 2150 (scored) and 2159 (pilot) used,
   2151-2158 not.
4. For session 119: `refined` is not a candidate at either quota (A1).
   Next for it: one registration of refinement with session 121's
   pooled-3 (different errors: places at half-bin speeds, the time
   grid's phase, worst in the top octave), with A1 two-sided (distinct unresolved file pairs or
   queries in both directions, barring pairs with no record of shared
   audio).

## Session 116

Brief `docs/brief-116.md` (the session's file, decisions D1-D12 and
the registration D10), checklist `docs/session-116-checklist.md`,
experiments 0580-0583. On branch `s116-across-breaks` from master at
`afc29e8`, beside sessions 115, 117, 118 and 120 on CPUs 0-11 and
16-27: every time is indicative only. The rules shared by the night are
in `work/night-2026-12-16/common.md`.

### What changed

- Core: `invariant::search_traced_on_grid` (windows moved earlier by an
  offset under one window; every line fitted before chaining returned as
  `TracedLine`); `search_traced` is the same search at offset 0. The
  ladder's code and `search/chains.rs` are untouched.
- Harness: `--break-lines PATH` (invariant-nas panel and scan: each
  search's lines of 5 scaled hits or more, of files with such lines in
  two windows) and `--second-grid` (the same fingerprints searched on
  windows moved 5 s, its detections written beside); reports and
  detections unchanged (identity: `work/s116/identity/compare.txt`).
  The panel plays `skip<+-n>s-at<t>s`, `cue<+-n>b-at<t>s`,
  `loop<n>bx<k>-at<t>s`, `cut-at<t>s` and `brief<n>s`; `nas_panel.py`
  draws designs `s116` and `s116r`.
- `scripts/analysis/breaks.py` (`trace`, `score`, `mixes`) with
  `test_breaks.py`: the pooled rule, the moved grid and the bars.
- Reviews (Codex `gpt-6.2-sol`, high; no fallback needed): the harness
  before `912a13f` (the scan path, a clippy type, two recipes, help
  text); `breaks.py` and the registration before `50eaeb6` (D11); the
  numbers of the documents before the final commit.

### Results (0580-0583)

- Pilot (seen, 130 recordings): at the midpoint both sides of a needle
  skip keep two windows of lines in 35-39 of 40 queries (loops: 34 and 35 pass); no chance file
  forms a pair that passes the sides and windows; the rule's constants
  (jump 0.5-30 s, total 79 scaled hits) come from it (0580).
- Development mixes at NAS scale (seen): neither variant adds a file
  (0581).
- Registered panel, 423 new recordings (0582, 0583): pooling holds
  every bar at quota 40 and version 1 (midpoint skips 95 of 100 at
  quota 40, U 0, the ladder 25; long cue jumps 94; loops 77; skips back
  +45.5 points); the moved grid gains +76.5 points on skips near either
  end and fails G6 by one relative on an intact play per configuration.
  The absent arm (300 recordings) holds no confident detection under
  any system.

### Questions for listening (none answered by agents)

Confident group (d) pairs that a variant names and U does not on the
same query; no verdict written. New to their recording (the moved grid
only, on the control): "Chase & Status - Music Club (Vinyl Version)"
against "02-Chase & Status-Music club.m4a" (quota 40); "Astral Vibes
(Alphabet Zoo Mix)" against "Astral Vibes (Zoostrumental)" (version 1,
`Droppin_Science-DSLP002S-2002-Danny_Breaks`). On the pilot (seen), the
moved grid: "Marky & XRS - LK (Danny Byrd Bootleg)" on "DJ Marky & XRS -
LK 'Carolina Carol Bela' (V Recordings) Instrumental"; two rips of
Prisoners Of Technology's "The Trick Of Technology"; the full and cut
uploads of Ryme Tyme & Trace's "Move VIP (Audio Remix)"; "Counterstrike
vs. Size 9 - I Am Ready" against "Josh Wink aka Size 9 - I'm Ready
(Counterstrike VIP Mix)".
Files U names on the same recording's control, added on other queries
by pooling or the moved grid (relatives arm, quota 40): Sketch & Code
"Stop Your Bitchin", Trace & Optical "Mercury Switch" (four files),
Adam F "Original Junglesound" (Switch and Bluenote mixes), Rregula
"Eyes Turn Black" (remaster), Decoder "Eko", DJ Hype "The Big 30th",
Die "Lost Days" (two files), War "Low Rider" (Ganja Kru mix and edit,
two files) and Makai "Beneath The Mask" (Ill.Skillz remix); full lists
in `work/s116/score-q40.json` and `score-v1.json` ("new wrong").

### Handoff for the next session

1. Build `work/bin/s116-b/` (the code of `912a13f`, digest in
   `work/s116/build-b.txt`) ran every registered run; `s116-a` (the
   pilot) is the same code before the review's fixes.
2. Stores and indexes only read; the NAS share only read. The ladder's
   first start failed when the share was briefly down (04:33); its
   second ran whole.
3. To rerun: `work/s116/panel.sh` (`STAGE=render`, then search),
   `work/s116/ladder.sh`, `work/s116/dev.sh`, then
   `work/s116/score.sh`. Data: `work/s116/panel/` (reports, chains,
   lines), `work/s116/pilot/`, `work/s116/dev/`, scores
   `work/s116/score-*.json`, logs `work/s116/logs/`. Panels in
   `work/s116/panels/` (seeds 2160 scored, 2169 pilot; 2161-2168
   unused).
4. For session 119: the candidate is U+pool on the dense query at
   quota 40 under the union, from `--break-lines` and `breaks.py`'s
   rule (`RULE`); its 37 relatives-arm query-file pairs are of files
   the base names on the intact play, and count under a per-query rule.
   The moved grid is not a candidate. Moving the pooled rule into the
   harness is untested.
5. The ladder misses many of the same skips; its saved detections
   bound what pooling of its detections could add (0583); a test needs
   its positions. Added 2026-12-16: session 124 ran that test; with the
   same pooling for both engines the ladder leads (364 of 400 breaks
   against 245; 0662-0663).

## Session 117

Brief `docs/brief-117.md` (the session's file verbatim, decisions
D1-D7, the screening bar S0-S5), checklist
`docs/session-117-checklist.md`, experiments 0590-0591, design note
section 27. On branch `s117-reference-selection` from master at
`afc29e8`, on CPUs 0-11 and 16-27 beside sessions 115, 116 and 118:
no time here is a product timing.

### What changed

- Kept (opt-in harness): `event-survival --before-quota` follows every reference
  candidate before the quota to the step that loses it, by the
  anchor's octave (`eligible` in its report), counts the true hits a
  query's hashes would have against an index of every candidate
  (`query_hashes_meeting_before_quota`), and records each file's true
  hits per 10 s window (`window_hits_per_file`); two damages after the
  earlier five, `bass-kill-26db` (`bass=g=-26:f=225`, measured response
  in D1) and `low-pass-2khz` (`robust`'s); its report's name ends in
  `-before-quota`. Without the option the command's renders, report and
  output are as before (0590's version 1 and base rows equal 0441's in
  every earlier condition). The registered run used build `s117-b`,
  where these measures ran without an option.
  `invariant-nas panel` gains the conditions `bass-cut-250hz`,
  `bass-kill-26db`, `low-pass-2khz` and `broadcast` (`robust`'s recipes
  as constants in `robust.rs`, the bass kill new).
- Removed after failing S1 (0591): `Partners::UpperZone`,
  `Design::upper_reserve`, the index's record of the whole selection,
  and the names `upper-zone` and `upper-reserve-N`. Their code and
  tests are in commit `42ee611`; `hash.rs`, `index.rs`, `invariant.rs`
  and `variant.rs` equal master's again.
- Reviews (Codex `gpt-6.2-sol`, high): of the code before `42ee611`,
  six findings, five taken, one declined (brief D6); of the removal and
  the code that stays, see "Final checks".

### Results (0590-0591)

- At quota 40, under the high-pass, of about 50 candidates per second:
  25.3 lose the anchor, 5.8 a partner, 11.8 the choice of partners, 3.0
  a field; the quota keeps 3.27 of 3.78 alike. Every candidate indexed:
  1.16 times the true hits (clean 1.20; version 1 2.20). The octaves
  from 880 Hz hold 89% of what is kept; the top octave misses a third
  of its anchors on clean audio.
- Windows under the high-pass are never empty; their median is 24-27
  true hits (a third of A58's 116 at quota 40, rounded up, is 39), and
  the three windows of 15 of 48 renders sum to 116 or more (a total at
  the true alignment, not a search's detection).
- Screening (S0-S5): upper zone +7.6% under the high-pass, -0.9% to
  -3.0% elsewhere; reserve +1.1%, replacing a triplet in 6.4% of
  seconds observed; both equal the zone. All fail S1 (+15%); S2-S4 pass. No protocol and no
  NAS panel ran (the session file's step 5).

### Handoff for the next session

1. Builds: `work/bin/s117-b/` (commit `42ee611`, with the variants) ran
   the registered screening (`work/s117/build-b.txt`); `s117-final`
   holds the branch's head (`work/s117/build-final.txt`). `s117-a` and
   the development screening were deleted.
2. Stores and indexes unchanged; this session wrote none. The NAS share
   was not read.
3. Data: `work/s117/screen/` (the report,
   `reports/engine-invariant/event-survival-seed-2026-variants.json`,
   and each variant's `index-stats.json`), `work/s117/screen_table.md`
   (copied to `docs/experiments/data/0591-screen-table.md`), logs in
   `work/s117/logs/`. The screening reruns from `work/s117/screen.sh`
   with build `s117-b` (the variants exist only there); the base's
   decomposition reruns on the branch's head with `event-survival
   --variants query-dense+quota-40 --before-quota`.
4. For session 119: nothing of this session enters the combination.
   The bass kill and the low-pass are available to its panel. Seeds
   2170-2179 are unused; no panel was drawn, so the ledger gains
   nothing from this session.
5. Untested directions for the filters: re-ranking the base's
   candidates has about 16% headroom under the high-pass; beyond it,
   more candidates above the filter, from steadier top-octave event
   points (session 115's refined
   points are one test: rerun `event-survival` with the decomposition
   on the refined store) or a band above 3.5 kHz (a new store).

### Final checks

With build `s117-final` (commit `4f77b48`, digest in
`work/s117/build-final.txt`):

- `cargo fmt --check`, clippy with `-D warnings` on `gunfinger-core`
  and `gunfinger-eval` (all targets), and the tests of the changed
  modules (`survival`, `nas_panel`, `robust`: 33 passed) are green.
  `gunfinger-core` equals master's. `scripts/check.sh` is left to
  session 119's merge (common rules).
- `regress listening-2026-12-15-linux --strict` under
  `work/regress.lock` (03:52-03:57, `work/s117/logs/final-regress-262.log`):
  every report equal to its baseline's apart from timing.
- Identity on 2 files (`work/s117/identity.sh`): `event-survival
  --variants query-dense+quota-40` without `--before-quota` writes a
  report equal to master's build `s114-final`'s (whose crates equal
  `afc29e8`'s); with it, the base's 38 conditions equal those of the
  registered build `s117-b` in every field the removal kept.
- Reviews: Codex `gpt-6.2-sol` at high effort for all three (code
  before `42ee611`; the removal before `4f77b48`; the documents'
  numbers before the final commit). No fallback was needed.
- `s117-a` and the development screening were deleted; `s117-b` and
  `s117-final` are kept.

## Session 118

Brief `docs/brief-118.md` (the session's file, decisions D1-D13),
checklist `docs/session-118-checklist.md`, experiments 0600-0605. On
branch `s118-invariant-first` from master at `afc29e8`, beside sessions
115-117 and 120. Timed runs alone on CPUs 12-15 and 28-31 with 8 jobs
(the rest of the machine loaded, memory bus shared: times indicative);
other runs on CPUs 0-11 and 16-27 at nice 15.

### What changed

- Nothing in the tree's code. The schedule (`search::RungMask`,
  `search::search_scheduled`, the per-window mask in `search/lines.rs`,
  `--rung-schedule` and `--rung-work` in `rung_schedule.rs`,
  `scripts/analysis/rung_schedule.py` with `make`, `ceiling`,
  `compare`, `cost` and its test) failed R3 and left the tree (D12); it
  is in `bb5ae19`. The branch's code under `crates/` and `scripts/`
  equals `afc29e8`'s.
- Reviews (Codex `gpt-6.2-sol`, high; no fallback): of the code before
  `aea206c`, six findings, all taken (D8); of the scorers and the
  registration before `bb5ae19`, eight, all taken (D11); the numbers
  check of the documents, many corrections of wording and rounding, no
  verdict changed (brief D14).

### Results (0600-0605)

| Three development mixes, NAS scale (seen) | Full ladder | Scheduled, quota 40 | Scheduled, version 1 |
|---|--:|--:|--:|
| Ladder search CPU, s | 2,036.2 | 842.5 | 854.3 |
| Invariant search; analysis at most | - | 606.8; 93.8 | 302.7; 92.0 |
| Cascade / full search (the registered charge) | 100% | 75.78% | 61.34% |
| Plays kept; seconds; added | - | 118/118; 99.77%; 0 | 118/118; 99.85%; 0 |

- At 262 tracks (37 plays) and on 64 new mixes of seed 2180 (651
  plays, 192 indexed files in 180 clusters) every play was kept and
  nothing added; on the fresh mixes the all-rungs arm wrote the full
  ladder's report byte for byte.
- The union as a by-product: no new track on the development mixes
  (four more files of one recording carrying two titles), one play on the fresh mixes, no
  wrong answer, no group (c) or (d).

### Questions for listening (none answered by agents)

None new.

### Handoff for the next session

1. Build `work/bin/s118-a/` (`aea206c`, digest in
   `work/s118/build-a.txt`) ran every registered run; `s118-dev` (the
   code under review: smoke, `b2.sh`) was deleted. Baselines of step 1
   ran on `work/bin/s114-final/`.
2. Stores and indexes unchanged; this session only read
   `work/invariant/peaks-262`, `peaks-nas`, the ladder's NAS store and
   `work/indexes/library-nas-dnb-peaks.index` (the copies in its work
   directories were deleted).
3. Data: `work/s118/` (queues `b1.sh`-`b4.sh`, `r1.sh`, `r2.sh`; logs
   `logs/`; invariant passes `nas/`, `nas0/`, `nasv1/`, `nasv10/`,
   `w262/`; schedules `sched/`; runs `runA/`, `runB/`, `runC/` with the
   comparisons and costs; the ceilings `ceiling-*.txt`). The renders of
   seed 2180 were deleted (the seed regenerates them).
4. Seed 2180 is used; 2181-2189 are not.
5. Next: nothing for session 119 to compose from this session. The
   decisions queue (item 15) proposes reopening only with a first pass
   that costs well under a fifth of the ladder's search.

### Final checks

- The tests of `gunfinger-core` (318 unit, 17 integration) and
  `gunfinger-eval` (574) passed on the code of `bb5ae19`
  (`work/s118/logs/tests-1.log`); `cargo fmt` and clippy (`-D
  warnings`) were run on that code before `aea206c` (not logged); the tree's final code equals
  `afc29e8`'s, so the ladder's regression was not rerun (D12).

## Session 119

Brief `docs/brief-119.md` (the session's file verbatim, decisions
D1-D15), checklist `docs/session-119-checklist.md`, experiments
0610-0618; the night's rules are in `work/night-2026-12-16/common.md`.
On branch `s119-composed` from `s116-across-breaks` at `1070ad2`,
beside sessions 120-123 on a shared machine: every time is indicative
only.

### What changed

- Merged, each followed by its checks: sessions 117 (`c1ae520`), 118
  (`3bb8445`), 120 (`8185e35`, then `2970b82`), 122 (`888bca7`) and 115
  (`ae6f7b2`); documents placed in session order. `work/s119/MERGE-1`
  holds the first passing merge (`3935b4d`).
- `crates/gunfinger-eval/src/pool_breaks.rs` (a child task, Claude
  Opus 5.5, high, in its own worktree; `7f70ef2`): `--pool-breaks`
  reports pooled plays with both spans in `invariant-nas panel`, `scan`
  and `robust`. `--invariant-rule a40-or-t3-36` is session 122's rule,
  and `confidence::Union` takes its settings. Its sums follow Python's
  (review 2's fix). `--break-lines` is accepted with `mixes` under
  `--engine invariant`.
- `scripts/analysis/composed.py` (the registered scorer, test
  `test_composed.py`), `cascade.py` (step 5), `ladder_arms.py` (0617);
  `nas_panel.py`'s design `s119`; `query_ledger.py` reads session 115's
  pilot from outside a panels folder (`OTHER_PANELS`).
- Reviews: Codex `gpt-6.2-sol` (high) of the scorer, the harness change
  and the registration before `3ebb6f0` (review 1, all findings taken,
  D10); of the child's port and `cascade.py` after its merge, before
  `ae0d8b2` (review 2: the sums, the candidate rule from chains, pooled
  spans, credit, joins; all taken); the numbers check of 0610-0616
  before `61c0031` (all taken, with the adviser's recount). No fallback
  model was needed.
- Deviations: the child's identity run held a NAS slot beside this
  session's render and NAS regression, so three of the session's
  NAS-scale runs ran at once for a few minutes (D11), and the child's
  renders ran outside the slot script. The first NAS regression ran
  without `--other-peaks-dir` and was rerun (log kept).

### Results (0610-0617)

- Admitted on seen data (0610, D9): pooling and A40 or T3-36; not
  refined points (115), triplet selection (117), the rung schedule
  (118) or the second record (120).
- The registered panel (seed 2190; 150 present, 300 absent, 35
  relatives; 6,790 queries): C 1,580 of 2,100 present, B 1,097, V
  1,126, the ladder 1,394 (the midpoint breaks give +215 of C's lead;
  without them C trails by 29). K1a 146/150, K1b +60.7, K1c +140 and
  +128, K1d +52, K2 0 lost, K3 0, **K4 1 (fails)**, K5 45 of 96;
  strict count 46. P: the same K4 pair, K5 30 of 50.
- Fresh mixes (seed 2191): ladder 289 of 307 plays, C 284, B and P 283,
  V 278, no wrong entry. The development mixes at NAS scale: 40 of 40
  lines for C, V and the ladder, 39 for B and P.
- The ladder on every arm (0617, 0618): it names a group (d) file on 9 absent and 69 relatives queries against C's 6 and 102, and makes no pair without a record (0618).
- Cascade estimate (0615): 1,813 of 2,100 on the panel, 31.5-38.7% of
  the ladder on the development mixes and 53-56% elsewhere.

### Questions for listening (none answered by agents)

1. Concord Dawn - Morning Light against Concord Dawn - Morning Light
   (ChaseR Bootleg), named on the loop by pooling (K4) and by every
   system on the blend at -6 dB.
2. Jenna G - Rising against Artificial Intelligence - Rise, and Krust -
   Kloakin Devices against Kloakin Device (Vocal Mix): new detections
   with a measured record.

### Handoff for the next session

1. Builds: `work/bin/s119-reg` (the registered runs; `3ebb6f0`),
   `work/bin/s119-pool` (the port), `work/bin/s119-final` (the final
   checks, `dda6cc7`: `scripts/check.sh` passed and both `regress
   --strict` runs were equal to their baselines; later commits change
   documents and add `ladder_arms.py`, whose tests pass). `s119-m1` was
   deleted. Stores, the NAS index and the NAS share were only read.
2. Data: `work/s119/panel/` (reports, chains, lines; renders kept for
   0617), `work/s119/panel-arms/` (0617's run on hard links of the same
   renders), `work/s119/mixes/`, scores `work/s119/score-panel.*`,
   `score-mixes.*`, `cascade-*.json`, `dev-table.json`, the ledger in
   `work/s119/ledger/`, the scripts and their digests
   (`registered-scripts.txt`), logs in `work/s119/logs/`.
3. Seeds 2190 (scored panel) and 2191 (fresh mixes) are used; 2192-2199
   are not. The panel's 485 clusters are now exposed (the ledger: 4,493
   clusters).
4. To rescore: `work/s119/score.sh`; 0618: `work/s119/score-arms.sh`.
5. Next: the user's decisions on items 12, 14 and 16; the listening
   above; pooling registered again only after it, with K4 stated as one
   reading beforehand (a test fixture of the two readings in
   `composed.py` is not written yet). The adviser's ordered proposals
   for the next sessions are in `work/advice/astra-2026-12-16-b.md`,
   "Next sessions": the ladder's precision on the negative arms first
   (0617 measures it), then additions beside the ladder on annotated
   ordinary mixes, the front ends together at 262 tracks, window
   geometry against short plays, and a cascade only if precision
   holds.
- Added 2026-12-16 after session 124: with the same pooling for both
  engines and cuts placed at random, the ladder leads across breaks
  (364 of 400 against 245; 0662-0663), so C's lead on the midpoint
  breaks is the pooling's.

## Session 120

Brief `docs/brief-120.md` (the session's file, decisions D1-D13),
checklist `docs/session-120-checklist.md`, experiments 0620-0623. On
branch `s120-second-record` from master at `afc29e8`, run unattended on
the night of 2026-12-16 beside sessions 115-118, on CPUs 0-11 and 16-27:
every time is indicative only.

### What was measured

- **The bound** (0620, seen): with a louder record's event points taken
  out at its true place, a blend's quieter record gains 18%, 35% and
  51% true hits at 0, -6 and -10 dB (the base), at a cost of 2-8% of
  its own found points. Above the stop line.
- **The second pass** (D3): a confident detection's stored points are
  mapped through each window's own line, coinciding query points (2
  steps, 1 bin) removed, triplets formed again, only changed windows
  searched, the pass levelled by itself. Its own file is left out;
  other uploads of it are the first record again (D4).
- **The registered panel** (0621, 0622): 427 new recordings at NAS
  scale, five arms of blends at 0, -6 and -10 dB, plain and
  beatmatched. The base fails B1 (4 of 8) and B2 (6 of 10); version 1,
  the secondary, passes all five bars (14, 23). No first-pass change and
  no new wrong or related detection under either, in any arm.
- **The development mixes** (0623, seen, the base): the first pass
  equals the plain scan's; the union identifies no missed track, moves
  one play per mix by 1.5-17.6 s (two more by under a second), adds
  11-18 s of two records at once per mix and one entry the slots count
  as wrong: Tee Bee - Two Faced in a React CD upload (the reference's
  cluster) at 19:11-20:04 of razorjack's mix, which continues the first
  pass's play of it where the tracklist's note says Two Faced still
  plays under Omni Trio - Kinetic; the slot ends at 18:53 (0623). The
  passes took 1.3-2.2 times the first search's time.

### What changed in the tree

- The second pass, the bound's measurement (`event-survival
  --second-record`), `invariant-nas panel --second-record` and `scan
  --second-record`, and the chain windows' line fields left the tree
  after the failed registration; they are in `3cb5bbe` (reviewed three
  times by Codex `gpt-6.2-sol`, high: brief D7 and D12).
- Stays: a panel's partner may carry its own arm and cluster
  (`nas_panel.rs`, `Partner::arm`, checked as an excerpt's cluster; a
  test), so that a blend can have one record left out;
  `scripts/analysis/second_record_panel.py` draws such panels and
  scores the second pass's saved reports.

### Reviews

Codex `gpt-6.2-sol` at high effort reviewed the code before the first
commit (`0f3ac76`), the scorer and registration before it, and the scan
form before `3cb5bbe`; every finding but one was taken (brief D7, D12).
The numbers check before the final commit (Codex, read-only) found
the panel's counts, digest, bars and the scan table right and eight
other mismatches, all fixed: 0622's "a third of the blends" (the first
pass finds either record in 54 and 61 of 100 at 0 dB), its post hoc
counts of the other record (37-41, 37-38 and 25-28 passes detect it in
the second pass alone), the passes from a played file (55 and 62, 70
and 75 with other uploads), the median 723.5 fingerprints; 0620's clean
rate (14.6-19.6 hits/s) and one -10 dB loss; 0623's two plays moved by
under a second and 11-18 s of two records.

### Handoff for the next session

1. Builds: `work/bin/s120-c/` (`0f3ac76`, the panel's runs) and
   `s120-d/` (`3cb5bbe`, the mixes' scans); digests in
   `work/s120/build-*.txt`. `s120-a` and `s120-b` were deleted.
2. Stores and indexes unchanged: the session read
   `work/invariant/peaks-262`, `peaks-nas` and the ladder's NAS store.
3. To rerun the panel: check out `3cb5bbe`, build, then
   `work/s120/panel.sh` and `second_record_panel.py score PANEL REPORT
   OUT --without REPORT --system base|v1` (scores in
   `work/s120/score-*.json`, `.txt`); the renders were deleted and
   `panel.sh` makes them again.
4. Seeds 2200 (scored panel) and 2209 (pilot, seen) are used; 2201-2208
   are not. The panel's 427 clusters are new recordings now exposed;
   session 119 extends the ledger for the night.
5. For the user: "B-Key & DJ E - Archive" found while its VIP plays
   (an inherited first-pass detection, `louder-out` arm, under both
   systems: no verdict, no measured relation); and whether Tee Bee - Two
   Faced still plays at 19:11-20:04 of razorjack's mix under Omni Trio -
   Kinetic, where the second pass's entry continues the first pass's
   play (0623; unresolved by ear, no verdict written).
6. Next: the second pass registered again under version 1 on fresh
   recordings (`3cb5bbe` holds the code); and, for session 119, the
   observation that version 1's first pass finds more of each blend
   than the base's on this panel (0622, post hoc).

## Session 121

Brief `docs/brief-121.md` (the session's file verbatim, decisions
D1-D14, the registration), checklist `docs/session-121-checklist.md`,
experiments 0630-0636, design note section 31. On branch
`s121-upper-octaves` from `c1ae520` (session 117's head), on CPUs 0-11
and 16-27 beside sessions 119, 122 and 123, and from 05:51 also on
CPUs 12-15 and 28-31 for the NAS store: no time here is a product
timing.

### What changed

- Kept (opt-in harness): `event-survival --lost-points` describes every
  reference event point (its lead over the tile's next peak, its shape)
  and gives each one not found again a cause by octave, with two more
  renders at speed 1.00 on the reference's grid of steps and half a step
  off it (`invariant/lost_points.rs`; the report's name ends in
  `-lost-points`); `event-survival --avoid REPORT` leaves out the
  recordings of an earlier report, by duplicate cluster.
  `invariant-store --first FILE --order-seed SEED` orders the queue of a
  store built with `--sources-from`; `invariant-nas --collection-files
  FILE` indexes only the files of a list that `invariant-nas files
  --out` wrote, requires a current record of each in the store, refuses
  saved ladder indexes, and reports below
  `collection-files-<count>-<digest>/`. Without these options every
  command behaves as before (0632's base rows equal 0590's).
- Copied verbatim from session 115's branch, to keep the merge simple:
  `variant::profile()` where `invariant.rs`, `in_place.rs` and
  `scale.rs` named `PROFILE`, and the store's front-end check in
  `scale.rs`.
- Removed after failing (0635, 0636; D14): `Profile::upper`
  (`pooled-N`, `smoothed-B`; the longer atoms after 0632), the
  transform's pooled and smoothed analyses, `--invariant-front-end` and
  `invariant/front_end.rs`. Their code is in commit `9cc08eb`;
  `profile.rs`, `transform.rs`, `harness.rs` and `variant.rs` equal
  `c1ae520`'s. Session 123's merge keeps them in the tree, opt-in, because the NAS store of refined places on pooled-3 (`work/invariant/peaks-nas-pooled-3-refined`, 0655) is built and read with that code; pooled-3 remains a failed registration.
- Scripts: `scripts/analysis/upper_panel.py` (the NAS panel's draw and
  registered scorer, from session 115's `refined_panel.py`).
- Reviews (Codex `gpt-6.2-sol`, high): the code and registration (D5),
  the protocol's scorers and the panel (D10), the store ordering and
  `--collection-files` (D12), the removal and the numbers (D15).

### Results (0631-0636)

- 0631: the top octave keeps 98% of its points on the grid and loses
  31% half a step off it; 91% of the lost ones are beaten in their tile
  by another peak, mostly by under 1 dB, while their own level barely
  changes.
- 0632-0633: `pooled-3` +45.5% and +48.8% true hits under the
  high-pass, +26.6% and +24.8% under the bass kill, +12-18% clean,
  -1.3% and -3.2% under the low-pass at 2 kHz; the longer atoms gained
  nothing under the high-pass.
- 0635 (262 tracks): P1-P5 hold under the union and rule 100,95
  (`robust` +53 and +55, 12 and 13 answers lost, nothing wrong); P6
  fails, 103 related versions named against at most 92 (base 87).
- 0636 (new recordings, 7,688 of the NAS collection's 40,423 files):
  +64 damaged queries under the union (+42 under the high-pass), clean
  equal, group (c) none; N4 fails on one unresolved relative, N5 on
  strangers' weak detections (28 to 34 of 3,300 absent queries; the
  strongest 55 to 87 hits).
- Cost: three analyses per step, about 2.5 times version 0's front end
  (0632); a 262-track sweep took 2.4 times the base's processor time
  (0635), and the NAS panel 1.79 times its wall time per query (0636).

### Handoff for the next session

1. Builds: `work/bin/s121-c/` (commit `18566d0`) ran the screening, the
   confirmation, the 262-track stores and the protocol; `s121-f`
   (commit `724633f`) ran the NAS store and the panel. Both hold the
   pooled front end, which the branch's head does not. `s121-a`,
   `s121-b`, `s121-d` and `s121-e` were deleted.
2. Stores (event points of the removed front end, read only by builds
   `s121-c` and `s121-f`): `work/invariant/peaks-262-pooled-3` and
   `work/s121/invariant-other-pooled-3` (complete);
   `work/invariant/peaks-nas-pooled3`, partial (8,559 of 40,666 files,
   stopped at the thread's request). The partial store may be deleted
   once the panel's full-size repeat (item 4) has run. No ladder store,
   index or cluster file was written.
3. Data: `work/s121/` (scripts `run.sh`, `screen.sh`, `confirm.sh`,
   `q262.sh`, `shared.sh`, `nas-store.sh`, `nas-store-b.sh`,
   `first_list.py`, `freeze.sh`, `panel.sh`; logs in `logs/`; the
   protocol's reports in `w262-union`, `w262-100` and `wshared` (their render caches deleted; the seeds make them again); the panel in
   `panel/`, its frozen list `nas/frozen.json`, its score
   `panel/score.json`). Panels drawn: seeds 2212-2216 (ledger); seeds
   2217-2219 ordered the store only.
4. The panel at full size (the thread's choice): on session 123's
   store of refined places on the pooled analysis,
   `work/invariant/peaks-nas-pooled-3-refined`, read as `pooled-3`
   alone with session 123's `--invariant-refined-records`, with a build
   of session 123's branch (`s123-pooled-and-refined`) that has that
   option and the pooled front end, and its 262-track store of the same
   kind. The renders exist (`work/s121/panel/nas-panel/`); without
   `--collection-files` the reports go to the whole collection's
   directory. The base (`S121F=work/bin/s121-f/gunfinger-eval`,
   `L=$HOME/.local/share/gunfinger/nas-dnb-peaks`):
   `work/night-2026-12-16/nas-slot.sh $S121F --work work/s121/panel
   --jobs 12 --invariant-variant query-dense+quota-40 --invariant-rule
   128,123 --chain-windows work/s121/panel/chains/base-full.jsonl
   --invariant-peaks-dir work/invariant/peaks-262 invariant-nas
   --ladder-peaks-dir $L --collection-peaks-dir work/invariant/peaks-nas
   panel --panel work/s121/panels/s121-panel-seed-2216.json
   --collection-root /mnt/atlas/Music/dnb`; the candidate the same with
   session 123's build, `--invariant-front-end pooled-3`, its refined
   records option, its 262-track store, `--chain-windows
   .../cand-full.jsonl` and `--collection-peaks-dir
   work/invariant/peaks-nas-pooled-3-refined`. Score with
   `scripts/analysis/upper_panel.py score
   work/s121/panels/s121-panel-seed-2216.json --quota 40 --own 128
   --base REPORT CHAINS --candidate REPORT CHAINS --registered OUT`;
   its configuration check expects `upper=pooled-3` in the candidate's
   profile, so a profile named otherwise needs that check widened first,
   in a commit before the numbers are read.
5. Open: a rule fixed above the base's for the pooled front end,
   registered on data of its own; 0636's N4 pair (two files of Ram
   Trilogy, "Terminal 2") by ear; session 123's refined places on the
   pooled analysis (0650, 0653).

### Final checks

- `scripts/check.sh` on `8022243`, the head after the removal: exit 0
  (formatting; clippy, also with `search-profile` and for
  `aarch64-apple-darwin`; tests 103, 18, 312, 15, 2 and 575 passed; the
  listening page's 14 tests passed; log `work/s121/logs/check.log`). A
  first run was stopped by a time limit during the end-to-end tests
  (`check-stopped.log`), with nothing failed.
- No regress: the ladder's code is unchanged (D14).

## Session 122

Brief `docs/brief-122.md` (the session's file verbatim, decisions
D1-D11, the registration), checklist `docs/session-122-checklist.md`,
experiments 0640-0644; the rules shared by the night are in
`work/night-2026-12-16/common.md`. On branch
`s122-rule-after-listening` from master at `afc29e8`, beside sessions
115-121 on a shared machine: every time is indicative only.

### What changed

- `scripts/analysis/rule_after_listening.py` (new, test
  `test_rule_after_listening.py`): `pool` labels saved NAS-scale panel
  detections with the present verdicts, same titles and clusters
  (played and partner clusters from the present cluster files; panel
  hash, run rule, query list and `excluded` checked); `strangers`,
  `curve`, `classed` (session 108's sets re-classed), `protocol`
  (session 105's 262-track protocol under free settings) and
  `registered` (0642's bars).
- `window_rule.py`: candidate `G`, `general()`, the two clauses with
  free settings (added, nothing else changed). `nas_panel.py`: design
  `s122`. No engine or harness code changed, so the ladder's path is
  untouched and no regression was needed before WORK-DONE.
- Reviews: Codex `gpt-6.2-sol` (high) on the scripts and the
  registration before `bae1b66`, five findings, all taken (brief D10);
  the numbers check before the final commit (below).

### Results (0640-0644)

- Strangers with no record of shared audio (seen): version 1 42 in T3
  (Ricky Force ft. Mecca - Risen found Blame - Sith), quota 40 28 (the
  Funktion remix) and 24 on the panels. Two windows: version 1 33 and
  30, quota 40 17.
- The rule: quota 40 A40 or T3-36; version 1 keeps A58 or T3-44.
- Registered run (seed 2220, 777 recordings, 772 never queried, 5,439 queries per
  configuration): B1 0, B2 0, B3 +61 in 50 clusters (bar 33), B4 +10
  (bar 20). Quota 40 under it 676 of 1,050 present right against
  version 1's 659.

### Questions for listening (none answered by agents)

1. Ilk - The Heather (Ilk's BS7 Mix) against Ilk - The Heather (both
   rootzdnb): confident on the absent arm under the union for both
   configurations, no record of shared audio.
2. The 11 recorded pairs newly confident on the relatives arm under
   A40T36 (0643), and from sessions 115 and 116's panels Raiden -
   Pinball and its 2024 Remaster, Kid Drama - Static Terms and B-Key &
   DJ E - Archive VIP, Darkman - I Changed The World and Goldie & A Guy
   Called Gerald - Energy (Extended Mix).
3. Version 1's strongest strangers: Risen and Sith (42), Ras -
   Intracept and Rogue Unit - Urban Blues (41), Vince Rollin - X Point
   and Combined Operations - Offensive (37).

### Handoff for the next session

1. Build: none of this session's; the runs used `work/bin/s114-final/`
   (master's crates). Stores, the NAS index and the NAS share were only
   read.
2. Data: `work/s122/derive/` (pools and outputs of steps 1-3, the
   tonight pool of D11), `work/s122/registered.txt`, the reports and
   chains under `work/s122/panel/reports/` and `chains/`, logs in
   `work/s122/logs/`. Renders deleted; `render.sh` makes them again
   from the panel file. Seeds 2220 (scored) and 2229 (pilot) are used,
   2221-2228 are not.
3. To rescore: `rule_after_listening.py pool work/s122/pool-fresh.json
   <out>`, then `registered <out>`.
4. Next: session 119's admission of A40T36 for quota 40 (0644: the
   recorded relatives it newly names are the open point); the user's
   view on version 1's thin margin (decisions queue item 14).

## Session 123

2026-12-16, branch `s123-pooled-and-refined` from `s121-upper-octaves`
at `16346b4`. Brief `docs/brief-123.md` (decisions D1-D14), checklist
`docs/session-123-checklist.md`, experiments 0650-0655, design note
section 33, decisions queue item 17.

### What changed in the tree

- Session 115's refinement (`3c66ca3`'s engine and harness parts:
  `Refinement`, the parabola below the grid, the refined hash fields,
  the index's refinement check, `refined` and `variant::profile_of`) on
  session 121's branch beside `Upper::PooledSteps`. Left out on purpose:
  `nas_panel.rs`'s `broadcast` and `refined_panel.py`, which session
  115's branch keeps in its net change (D1). `Upper::LongerAtoms` stays
  for session 121's branch to remove.
- `--invariant-refined-records` (opt-in, `front_end::records_id`): a
  profile with whole places reads its refined twin's records, rounding
  each place; writing still uses the profile's own identifier.
- `invariant-nas` takes `--invariant-front-end` (with `--invariant-rule`
  where it levels detections; `levels_invariant_detections`), so a
  pooled store of the collection can be searched; a refined profile
  with a tile under +-3 steps is refused (`front_end::check`).
- `lost_points.rs`: clippy's semicolon (session 121 has the same change
  uncommitted). `peaks::vertex_offset` is `pub(crate)` (from `3c66ca3`);
  nothing of the ladder's behaviour changes.

### Handoff

1. Stores: `work/invariant/peaks-262-pooled-3-refined` (265 records,
   identifier `... upper=pooled-3 ... refine=parabola`, 27 MB; build
   `s123-a`, log `work/s123/logs/store-262.log`). Read only from now on.
2. Builds: `work/bin/s123-a` (the store) and `work/bin/s123-b` (every
   scored run; the code of `5e25e68`).
3. Scored data: `work/s123/screen-S`, `screen-C` (0651), `work/s123/w262`,
   `wid`, `wid2` and `chains/` (0652, 0653); the scorers
   `work/s123/additivity.py` and `score262.py` (copied to
   `docs/experiments/data/0651-additivity.py` and
   `0652-score262.py`). Probes (not committed): `work/s123/probe/`.
4. The protocol was cut to the time under a load near 90 (D10-D14):
   under the union pooled-3's `robust` and three of its sweeps, and the
   base's `robust` and mixes, are session 121's (identical builds, D14);
   pooled-3's half-bin sweep 2212 and mixes 2215 are this session's.
   Refined's 262-track arm was not run; the pair's seed 2213 was stopped
   unfinished and is not used.
5. For session 119: the pair is not a candidate tonight (AU3 failed,
   0651); what it would need is in 0655. Seeds 2230-2239 are unused; no
   panel was drawn, so the ledger gains nothing.
6. The next NAS store is being built (the orchestrating thread took
   0655's recommendation at 08:35): refined places on pooled-3, build
   `work/bin/s123-b` (keep it), script
   `work/night-2026-12-16/nas-store-pair.sh` (resumable), into
   `work/invariant/peaks-nas-pooled-3-refined`, log
   `work/night-2026-12-16/logs/nas-store-pair.log`. It serves the pair
   and, with `--invariant-refined-records`, pooled-3 alone (0653); the
   NAS-scale registration is in 0655 (corrected after 0656), decisions
   queue item 17. Before session 121's panel is repeated at full size on
   this store, `scripts/analysis/upper_panel.py`'s configuration check
   (it expects `upper=pooled-3` in the candidate's profile) needs
   widening for the profile name the run records, in a commit before the
   numbers are read (session 121's handoff, item 4).

### Checks and reviews

- At `5e25e68` (the code is unchanged since; later commits are
  documents and data): `cargo fmt --check`, clippy with `-D warnings`
  on `gunfinger-core` and `gunfinger-eval` (all targets), `cargo test
  --release -p gunfinger-core -p gunfinger-eval` (326, 15, 2 and 580
  passed) and `scripts/test_invariant_protocol.py` green.
- `regress listening-2026-12-15-linux --strict` was not run: the ladder's
  code path changes only by `peaks::vertex_offset`'s visibility, and the
  new checks in `commands.rs` act only on invariant commands or when
  `--invariant-refined-records` is given.
- Reviews by Codex `gpt-6.2-sol` at high effort, read-only: review 1 (the
  code, the screening's scorer and the registration; 7 findings, all
  taken, D5), review 2 (the protocol's scorer; 6 findings, all taken,
  D8) and the numbers review before the final commit (experiments
  against the reports; 11 findings, all taken: two increments' rounding,
  the low-pass product within 0.02 points rather than exact, shares of
  the product's gain, indexed sweep queries, which runs are whose, the
  core test's small profile, the one-FFT saving of 4-10%, the short-frame
  probe's FFTs, CPU seconds with system time, the panel's control
  condition, a timing in D2). After review 2 the scorer gained three fixes of
  its own: chain files compared as sorted lines, the longest arm prefix,
  and session 121's reports read only where D14 allows.

### The second merge (08:35-09:32)

- `e498cc5` merges `s121-upper-octaves` as it stands (`9cc08eb`) and
  `e983c32` merges master (`3e43a14`: session 119 with sessions 115-120
  and 122). Conflicts in code kept both sides (the commits' messages);
  `refined` stays opt-in although master removed it (fae87cb), since
  master's net change to the refined code is nil. Documents in session
  order; this session's decisions queue item is 17 after master's 15
  and 16.
- Checks at `e983c32` (build `work/bin/s123-m2`, sha256 `11dd1304...`):
  `scripts/check.sh` exit 0 (46 min under load; log
  `work/s123/logs/m2-check.log`); `regress listening-2026-12-15-linux
  --strict` and `regress listening-2026-12-15-linux-nas --strict` (with
  `--other-peaks-dir`) every report equal to its baseline's apart from
  timing (`m2-regress-262.log`, `m2-regress-nas.log`).
- Review of both merges by Codex `gpt-6.2-sol` at high effort, read-only:
  no regression from either merge; the refined code, the records
  identifier and their tests survive; the ladder's code is master's. One
  finding in session 121's code (`9cc08eb`), left for session 121, whose
  code is final: `--collection-files` checks a listed record's header
  only, so a record with a valid header and a truncated payload passes
  `Collection::open`, the index build counts it missing, and `stats`,
  `sweep` or `scan` can finish on fewer files than the frozen list (the
  panel refuses missing records).

### The third merge and experiment 0656 (09:35-10:20)

- `8e44249` merges session 121's final commit (`8022243`), `407c7ff` its
  notes commit (`e550aa4`). Session 121 removed the pooled and smoothed
  front ends after pooled-3 failed; the merge keeps `crates/` exactly as
  at `e983c32` (pooled-N, smoothed-B, refined places, all opt-in),
  because the NAS store of refined places on pooled-3 is built and read
  with that code. The reason is written where session 121's documents
  record the removal; its results stand. `crates/` unchanged, so the
  checks are the Python scripts' tests (261, OK; log
  `work/s123/logs/m3-python.log`); `e983c32`'s checks and regress runs
  hold for the code.
- 0656 (seen data, no bar; `data/0656-curve.py`): pooled-3's answers
  against related versions named, each base rule matched by pooled-3's
  lowest integer rule naming no more. At the base's point (rule 100, 87;
  pooled-3 rule 117) `robust` -12 and the NAS panel -18, the high-pass
  +14 and +21; ahead above that count, behind below it; the `robust`
  high-pass ahead at every equal count, the NAS panel's high-pass level
  or 3-5 behind where the shared panels' counts stand still. The numbers
  review (Codex `gpt-6.2-sol`, high) found the first version matched on
  a 5-hit grid (rule 120: -27, -36) and asked for integer rules, which
  this version uses. 0655's registration corrected: each front
  end's own rule derived on the shared panels first, two-sided counts,
  no bar that a uniform rise of every hit must fail.

## Session 124

Brief `docs/brief-124.md` (the session's file, decisions D1-D5, the
review and the running log), checklist `docs/session-124-checklist.md`,
experiments 0660-0663, design note section 34. On branch
`s124-matched-pooling` from `s119-composed` at `fd8c8fa`; registration
committed in `bb6fe7a` before any scored query.

- **Code.** `--ladder-lines PATH` (`ladder_lines.rs`, opt-in, only with
  `invariant-nas panel --ladder-index` and no search over the gaps):
  each render is searched with `search::trace_with`, the same
  `Search::samples` as `Matching::search`, and its first-pass lines (5
  hits or more, files with lines in two windows) and detection spans are
  written. Two panel conditions, `skip2s-drawn` and `cue-drawn`, read an
  excerpt's own `breaks` (drawn by `nas_panel.py draw --design s124`,
  `drawn_breaks`). `scripts/analysis/matched_pooling.py` (`seen`,
  `score`) applies `breaks.py`'s rule to the ladder's lines (constants
  `LADDER_FLOOR`, `LADDER_SIDE`, `LADDER_TOTAL`). `gunfinger-core` is
  unchanged. Small changes outside the session's own files: `harness.rs`
  (the option), `commands.rs` (its checks, open and finish),
  `commands/invariant_scale.rs` (`panel_on_ladder` calls
  `ladder_lines::search`), `main.rs`.
- **Checks.** `cargo fmt --check`, clippy `-D warnings` on
  `gunfinger-eval` (all targets) and the tests of `nas_panel`,
  `ladder_lines` and `pool_breaks` (23 passed) are green.
  `regress listening-2026-12-15-linux --strict` under
  `work/regress.lock` with build `s124-b` (09:20-09:26,
  `work/s124/logs/final-regress-262.log`): every report equal to its
  baseline's apart from timing. The traced ladder's detections equal
  session 119's untraced run on all 600 seen present-arm queries (0660).
  `scripts/check.sh` is left to session 119's merge (common rules).
- **Builds.** `work/bin/s124-a` (the runs; the committed code differs
  in comments and tests only) and `work/bin/s124-b` (`bb6fe7a`'s Rust,
  the regression).
- **Data.** Seen: `work/s124/seen/` (session 119's renders of three
  breaks and the controls, copied; reports, lines, `seen.json`).
  Registered: `work/s124/panels/s124-panel-seed-2240.json` (SHA-256 in
  0661), renders, reports and lines under `work/s124/panel/`, scores in
  `work/s124/score-panel.json` and `.txt`; scripts `seen.sh`,
  `seen-control.sh`, `panel.sh`, `score.sh`, `final.sh`, `checks.sh`,
  logs in `work/s124/logs/`.
- **Reviews.** Codex `gpt-6.2-sol` at high effort for the code and the
  scorer before `bb6fe7a` (taken: the identity check keyed by excerpt,
  full-precision pass counts, the null excused only by the control, M3
  from the confident file sets, both reports' digests; not taken: a core
  change to export the fitted offset, D1), and for the experiments'
  numbers before the final commit. No fallback was needed.
- **Result.** The ladder's pooling met M1-M4 (0662). With the same
  pooling, the ladder answers 364 of 400 randomly placed breaks and the
  invariant engine 245; the gain across breaks is the pooling's (0663).
- **The night's last merge.** Master (`cf933ae`, sessions 115-123) and
  `s119-composed` (`58dd4c9`) merged into this branch, documents in
  session order; dated notes point to 0662-0663 where the composed
  result read as a lead over the ladder across breaks. Full checks of
  the merged state `eb831a8` with build `work/bin/s124-merged`:
  `scripts/check.sh` exit 0, both `regress --strict` runs
  (`listening-2026-12-15-linux` and `-nas`, the latter with
  `--other-peaks-dir`) equal to their baselines apart from timing;
  logs `work/s124/logs/merged-*.log`. The registered renders were
  deleted after `READY-TO-MERGE`; reports, lines and scores stay.
- **Open.** Decisions queue item 18 (the ladder's pooling in the
  product); a registered test of it on real mixes; the ladder's misses
  at 9-13 and 17-21 s, where one side likely holds a single window (a second
  grid of windows was never tested on the ladder).

## Session 125

Brief `docs/brief-125.md` (the session's file, decisions D1-D9, the
review and the running log), checklist `docs/session-125-checklist.md`,
experiments 0670-0674, design note section 35. On branch
`s125-ladder-pooling-real` from master at `e278355`; registration 0670
committed in `1cd32db` before the registered comparisons.

- **Code.** `--ladder-lines` also traces the ladder's `scan` (one
  record per mix, labelled with the set) and `shared` (one per query and
  index, labelled `path | index`), through
  `ladder_lines::search_audio`; refused with the invariant engine,
  `shared --harmonic` or a search over the gaps (`commands.rs`, with a
  test). `breaks.pairs_of` lists every eligible pooled pair;
  `matched_pooling.py` gains `reproduce` and `real`;
  `scripts/analysis/cut_plays.py` is new (step 6). Small changes outside
  the session's own files: `scan.rs` and `shared.rs` (the call and the
  label), `harness.rs` (the option's help), `invariant_scale.rs` (the
  jobs argument). `gunfinger-core` is unchanged.
- **Checks.** `cargo fmt --check`, clippy `-D warnings` on
  `gunfinger-eval` (all targets), its tests (599 passed).
  `regress listening-2026-12-15-linux --strict` under
  `work/regress.lock` with build `s125-a` (04:11-04:14,
  `work/s125/logs/final-regress-262.log`): every report equal to its
  baseline's apart from timing. B1 (0671): the six traced scans equal
  their untraced runs record for record (the shared panels were not run
  untraced, D9). `scripts/check.sh` and the NAS
  regression are left to the merging session.
- **Builds.** `work/bin/s125-a` (the Rust of `1cd32db`; every run).
- **Data.** `work/s125/`: NAS scans and shared reports with lines in
  `nas/` (traced) and `nasu/` (untraced scans); generated mixes in
  `gen/` (seeds 2250-2252; truth files and reports kept, the MP3
  renders deleted), cut extracts in `cuts/all/` (1,234 WAVs, 7.2 GB,
  deleted; `cuts.json` and the search report in `cuts/reports/` kept);
  the shared renders and the two copies of the saved index deleted;
  scores `score-scans.*`, `score-real.*`, `score-cuts.*`,
  `reproduce-0662.json`; pilots `pilot262*/` (seen); scripts `real.sh`,
  `real2.sh`, `cutsearch.sh`, `score.sh`, `pilot.sh`, `gen*.sh`,
  `final.sh`; logs in `work/s125/logs/`.
- **Reviews.** Codex `gpt-6.2-sol` at high effort for the code, the
  scorers, the scripts and the registration before `1cd32db` (every
  finding taken, D7), and for the experiments' numbers before the final
  commit. No fallback was needed.
- **Deviation.** The untraced shared runs were dropped for time, and the
  first traced run of shared panel 1 ended when I stopped the queue's
  shell (D9); both traced shared runs ran again from 04:09.
- **Result.** On the development mixes pooling adds nothing and names no
  file, intact or left out (0671); on the shared panels it failed B3
  with 13 occurrences of other Fire remixes at 242-272 hits, none new to
  its recording (0673); one break never cost the ladder a play of 2 minutes or more
  (0672); the product code is not recommended, and 0674 holds the
  protocol for released sets (decisions queue item 18).
- **Open.** The ladder's pooled total derived again above the related
  pairs of 0673 (272 hits) before any further test; the user's release
  of live sets (items 6 and 18); the
  harness change for `--ladder-lines` on a set without a manifest; how
  much pooling recovers of the short plays a break costs, in whole
  mixes (measured only on 30 s excerpts, 0662).

## Session 126

2026-12-17, branch `s126-refined-pooled-nas` from master at `e278355`,
beside sessions 125, 127 and 128 on a shared machine (load 25-67): no
time here is a product timing. Brief `docs/brief-126.md` (the session's
file, decisions D1-D10), checklist `docs/session-126-checklist.md`,
experiments 0680-0683, design note section 36.

### What changed

- No Rust. `scripts/analysis/pooled_refined.py` (new; `rules`, `draw`,
  `score`) with `test_pooled_refined.py`; `upper_panel.py` is unchanged.
  The scorer refuses another panel, configuration (quota and front-end
  markers) or renders, run rules that differ between reports, unequal
  audits or store record sets, and cluster files other than the
  frozen ones; the primary reading needs the frozen verdict and
  same-title files by digest, other files `--secondary`.
- Registration `2f66c75` (0680, 0681, the scorer), the panel's digest
  `511b92e`, both before any search.
- Review 1 (Codex `gpt-6.2-sol`, high) of the scorer and the draft
  registration: seven findings, all taken (D8). Review 2 (Codex
  `gpt-6.2-sol`, high), the numbers against the reports before the final
  commit: it reproduced `registered.json` byte for byte and every bar;
  its findings on wording and units were all taken (query-file changes
  on the absent arm, the RBDB pair's played file, B6's 300 clusters, the
  52 blends without a beat match, P2 against P3 not called refinement's
  share, thresholds stated per rule, binary units, timing as similar on
  a shared machine, 30 s excerpts). No fallback model was needed.
- Deviations (D5, D10): R's seen shared runs are session 105's (the
  same chains on `robust`, 3,250 of 3,250); for some minutes the session
  held about 17 jobs, and for five minutes three NAS-scale runs.

### Results

- 0680: the store is sound; the pair keeps R's rule (A 80 hits or T3
  72), pooled-3 takes A 81 or T3 73.
- 0682: every bar of 0681 met by both; the pair +150 of 2,200 present
  (110 clusters up, 6 down), pooled-3 +72; errors: no new recording-file
  pair on the absent arm, relatives arm +1 -1 each; 30 s excerpts.
- 0683: wall time and memory similar to R's on a shared machine; the
  analysis about three times version 0's in a synthetic probe. The pair is recommended as the next research front
  end.

### Question for listening (none answered by agents)

1. The played excerpt `second-library/__youtube_archivists/i-witness-dnb/Brian McKnight - Stay Or Let it Go (Danny Byrd Drum & Bass Mix).m4a`
   (its cluster is named after `second-library/__full_scene/dnb_scene - 2000 - Part 2/2000-09/r_and_b_vs_d_and_b_vol1-rbdb001-2000-sour/a-r_and_b_vs_d_and_b-volume_1-unknown-sour.mp3`)
   against `second-library/__youtube_archivists/alien5ive/NOT ON LABEL [ RBDB 001 ： DANNY BYRD - should i stay or should i go - ] drum and bass.m4a`:
   the only new confident group (d) pair (the pair and pooled-3, on
   broadcast and clipping, 73-82 hits); the shared catalogue number is a
   clue, and the identity is left open.

### Handoff

1. Build `work/bin/s126-a` (`e278355`'s code; every run). No other
   build was made; the crates are unchanged, so no regress was needed.
2. Stores, only read: `work/invariant/peaks-262`, `peaks-nas`,
   `peaks-262-pooled-3-refined`, `peaks-nas-pooled-3-refined`; written:
   `work/s126/invariant-other-pooled-3-refined` (the shared panels'
   other files for the pair, 10.5 MB). Which stores can be deleted:
   decisions queue item 17 (for the orchestrating thread).
3. Data: `work/s126/` (scripts `run.sh`, `timed.sh`, `systems.sh`,
   `pilot.sh`, `proto262.sh`, `shared1.sh`, `panel.sh`,
   `panel-queue.sh`, `score.sh`; logs in `logs/`); seen runs
   `p262-R` (`robust` only), `p262-P2`, `p262-P3`, `pilot/` (session
   121's panel at full size, all three systems; renders hard-linked from
   `work/s121/panel/nas-panel/`, scores in `pilot/score/`); rules in
   `rules/`; the registered panel `panels/s126-panel-seed-2260.json`, its
   reports and chains in `panel/`, scores in `score/registered.*` and
   `secondary.*`. The registered renders (`panel/nas-panel`, 2.7 GiB) are
   kept until the merge; delete them after it (the scorer reads only
   reports and chains). The seen runs' render caches and the pilot's hard
   links were deleted.
4. Seeds: 2260 drew the panel (and ordered the store check's scratch
   queue); 2261-2269 are unused. The panel's 523 clusters are now
   exposed; the merging session adds them to the ledger.
5. To rescore: `sh work/s126/score.sh`.
6. Next: the user's decision on items 12 and 17; the RBDB 001 pair by
   ear; the pair under 0613's other conditions (rides, breaks) and on
   longer plays, where session 127 measures R; the analysis's cost
   (0654's shorter frame needs its own screening).

## Session 127

Brief `docs/brief-127.md` (the session's file verbatim, decisions
D1-D12, the running log), checklist `docs/session-127-checklist.md`,
experiments 0690-0694, design note section 37; the night's rules are in
`work/night-2026-12-17/common.md`. On branch `s127-longer-plays` from
master at `e278355`, beside sessions 125, 126 and 128 on a shared
machine: every time is indicative only.

- **Code.** `nas_panel.rs`: a panel may set `lengths_seconds` (and
  `left_out_lengths_seconds`); each excerpt and condition is rendered at
  the longest length and the shorter plays are its middle
  (`LongerPlay`), the blend's partner cut to the play before its level
  is set. `pitch-ride-2pct` in a longer play rides over the middle 30 s
  with the speed held around it; `pitch-ride-2pct-throughout` rises at
  the same rate over the whole play (`ride_source_time`). `invariant-nas
  panel --lengths` searches part of the lengths (report
  `panel-<name>-<lengths>s.json`). Small changes elsewhere: `robust.rs`
  (`beatmatched_partner_over`, `resampled_over`; `robust`'s renders
  unchanged), `commands/invariant_scale.rs` (the option),
  `composed.py` (`mix_label` accepts a kind's render folder, D11).
  `nas_panel.py` draw design `s127`; `scripts/analysis/longer_plays.py`
  (`score`, `digests`, `mixes`, and the descriptive `windows` and
  `noise`) with `test_longer_plays.py`.
- **Checks.** 28 renders of session 119's 30 s panel are byte for byte
  as before (twice, before and after review 1's fixes). fmt, clippy
  `-D warnings` on `gunfinger-eval` (all targets) and its 602 tests are
  green. `regress listening-2026-12-15-linux --strict` under
  `work/regress.lock` with build `s127-reg` (04:32-04:34,
  `work/s127/logs/final-regress-262.log`): every report equal to its
  baseline's apart from timing. `scripts/check.sh` is left to the
  merging session.
- **Reviews.** Codex `gpt-6.2-sol` (high): review 1 of the harness, the
  scorer and the brief before `4e4f6c3` (eight findings, all taken,
  D9); review 2 of the numbers of 0691-0693, the descriptive
  subcommands and the `composed.py` change (see the brief's log). No
  fallback model was needed.
- **Builds.** `work/bin/s127-reg` (`4e4f6c3`, every scored and
  descriptive run and the regression). `s127-dev` was deleted.

### Results (0690-0694)

- Registered (0690, seed 2270; 120 present recordings at 30, 60, 90 s,
  60 absent at 90 s; 3,780 queries per engine): **the lead survives on
  one of four conditions at 60 s**, noise at 0 dB (+29.2 points,
  [+20.8, +37.5]). The held ride 0 (120 and 120), clipping -0.8, the
  equal-level blend -4.2 (0691). At 90 s R leads on noise alone (+40)
  and trails on the equal-level blend (-7.5) (0693).
- No stranger on the absent arm at 90 s for either engine; on the
  present arm R names Andy Skopes - Jah Jah Man as its VIP on three
  90 s queries (group (d)), the ladder nothing (0693).
- Mixes (0692): rides 2272 and 2273, both engines find all 190 indexed
  plays, the ladder covers 3.5% more seconds than R; short 2274, the
  ladder 281 of 302, R 269 (13 and 1 found alone). No wrong entry.
- Descriptive (0694, after the registered runs, at the orchestrating
  thread's request): R passes in fewer windows under clipping and the
  equal-level blend, the ladder reaches as many within six windows; R's
  lead under noise begins between +6 and +3 dB (at 60 s: +6 dB 114 and
  108, +3 dB 101 and 62, 0 dB 52 and 8, -3 dB 12 and 0). 0694 was
  written after review 2 and checked against its outputs by the
  session.

### Questions for listening (none answered by agents)

1. Andy Skopes - Jah Jah Man against Andy Skopes - Jah Jah Man VIP,
   named by R at 90 s on control and both rides (0693).

### Handoff for the next session

1. Data: the panel `work/s127/panels/s127-panel-seed-2270.json`
   (SHA-256 in 0690), renders `work/s127/panel/nas-panel/` (kept for
   session 131, with the mixes' renders of seeds 2272-2274 in
   `work/s127/mixes/mixes/`; the merging session deletes them later),
   reports under `work/s127/panel/reports/`, R's chains in
   `work/s127/panel/chains/`, the ladder's 60 s lines in
   `work/s127/panel/lines/`, digests `work/s127/render-digests.json`,
   scores `work/s127/score-*.json`, the descriptive runs in
   `work/s127/noise-levels/` and `work/s127/windows-60.json`,
   `noise-*.json`; scripts `panel.sh`, `mixes.sh`, `score.sh`,
   `descriptive.sh`, `final.sh`; logs `work/s127/logs/`. The pilot
   (seed 2271, seen) in `work/s127/pilot/`. The pilot's and the noise
   levels' renders and the identity check's were deleted; their reports
   stay.
2. Seeds 2270-2274 are used; 2275-2279 are not. The panel's 180
   clusters are now exposed.
3. To rescore: `work/s127/score.sh`.
4. Next: the user's decision on the invariant engine's future
   (decisions queue item 19).

## Session 128

Brief `docs/brief-128.md` (the session's file verbatim, decisions D1-D9),
checklist `docs/session-128-checklist.md`, experiments 0700-0705, design
note section 38; the night's rules are in
`work/night-2026-12-17/common.md`. On branch `s128-first-loss` from
master at `e278355`, beside sessions 125-127 on a loaded machine (load
40-70): every time is indicative only. Registration 0700 committed in
`59d7b5c` before any run.

### What changed

- `gunfinger-eval grid` runs under `--engine invariant` too, with
  `--chain-windows`, `--break-lines` and `--second-grid` (`grid.rs`,
  `commands.rs`, `commands/mixes.rs`); its report gains `invariant`
  (profile and rule). Under the ladder it is unchanged.
- `robust::BroadcastPart`: the broadcast chain's three stages and the
  chain without its fast compressor, as opt-in panel conditions
  (`broadcast-slow-compressor`, `broadcast-fast-compressor`,
  `broadcast-limiter`, `broadcast-without-fast`; `nas_panel.rs`) and as
  `event-survival --broadcast-parts` damages (`survival.rs`, rendered
  after every earlier damage, report name ending `-broadcast-parts`).
  A test checks that the stages joined are `BROADCAST`.
- Scripts: `first_loss.py` (step 1), `broadcast_parts.py` (step 2),
  `short_plays.py` (steps 3-4), `unmixdb_r.py` (step 5).
- Reviews: Codex `gpt-6.2-sol` (high) of the code and three scripts
  before `59d7b5c` (all findings taken, D7) and of `broadcast_parts.py`
  before `3e80766` (all taken, D8); the numbers check of 0700-0705 and
  their summaries before the final commit (every finding taken: the
  ladder's 2 losses with lines in 2 windows, inferences marked, the
  grid's times, files against clusters, UnmixDB's speed band and
  overlap wording, the scorer's commit in the reproduction note). No fallback model was needed. Two
  later fixes of a profile check (`3aa7067`, and `unmixdb_r.py`'s)
  read quota 40 from the report's own fields; no number depended on
  them before they were fixed.

### Results (0701-0705)

- Step 1 (0701): of 82 queries-sources only the ladder names, R's
  evidence is 51 linked chains under the rule, 7 in two windows and 24
  missing; all 103 of the ladder's losses are detections of 3 windows
  under 240 (101 with lines on the mapping in 3 windows). The five short
  plays of 0614 are too few windows (their edges faded; the fades' part
  inferred).
- Step 2 (0702): the fast compressor alone costs R 31 answers and the
  ladder 12; without it the chain costs 4 and 1. Candidates go at the
  anchor (19.1 per second against 7.0 clean).
- Step 3 (0703): with hard cuts, phase alone costs R 85 of 480 queries
  at 20 s and the ladder 46; nothing from 30 s on; 23 recordings.
- Step 4 (0704): R+grid2 on seed 2283's mixes, under 31 s: ladder 68,
  R 60, R+grid2 70 of 82, no wrong entry; the registered criterion holds.
  For broadcast and the blends no candidate is named: the loss is at
  the anchors, and a rule low enough would sit below the strongest
  detection of no known relation seen (0485); other configurations were
  not tried.
- Step 5 (0705): UnmixDB's open half, audible whole plays: R 2,795,
  ladder 2,368 of 3,542; only R 482 (75 recordings), only the ladder 55
  (19); no wrong entry.

### Reproduction digests (UnmixDB, 0705)

- `work/s97/truth/truth.json` `af76ae670e9e7ba8c46f21564ba650d3535ccb77c9b6173e76dd61adf18f4181`
- `work/s97/silent-plays.json` `1329fdbe95368a8a4d2c3848992a2ec1f55495ca4615cb04ff44e60eceafaf73`
- `work/s97/clusters-singletons.json` `59dad624f9af2b060f72540dd1c9324c937daec5dd67307e670648994f09f92a`
- ladder report `work/s128/unmix/ladder/reports/external-mixes-truth.json` `9ba589a910a66c0d1dadcc75cef495cfc1891f275770731f14088d49156e22ab`
- quota 40's report `work/s128/unmix/q40/reports/engine-invariant/variant-query-dense+quota-40/external-mixes-truth.json` `f5f8b0c8c2569c25d555d64766e054252c59034167eed28c7fcf7338ce2de82a`
- its chains `work/s128/unmix/q40/chains.jsonl` `8c09f1637d835a3ddff58cabfde640622a2613a4f204d8438d0504ee7e832ab7`

### Handoff

1. Build `work/bin/s128-a` (`59d7b5c`; SHA-256 in
   `work/s128/registered-scripts.txt` with the run scripts). No code
   changed after it. Stores, the NAS index and the NAS share were only
   read; no ladder store, index, cluster file, manifest or committed
   panel was written.
2. Data under `work/s128/`: `seen/` (the seen panel copy, reports,
   chains, R's and the ladder's lines), `grid/` (seeds 2280-2282),
   `mixes/` (seed 2283, renders kept), `mixes2191/` (seed 2191 with a
   second grid; the renders are session 119's),
   `survival/`, `unmix/`; scores `first-loss-*.json`,
   `broadcast-*.json`, `grid-table.json`, `mixes-*.json`,
   `unmixdb-r.json`; logs in `logs/`. The grid's and the seen panel's
   renders were deleted.
5. Final checks of this branch (before `WORK-DONE`): `cargo fmt
   --check`, clippy with `-D warnings` and the 600 tests of
   `gunfinger-eval` pass; `regress listening-2026-12-15-linux --strict`
   with `s128-a` under the shared lock: every report equal to its
   baseline's apart from timing (`work/s128/logs/final-regress-262.log`).
   The full checks are the merging session's.
3. Seeds 2280-2283 are used (all on seen recordings); 2284-2289 are
   not. No new recording was exposed: the ledger does not change.
4. Next: register the second grid for short plays on new recordings,
   with both engines given it and a null arm (0704); front-end work on
   event points that survive fast compression, if broadcast matters to
   the user (0702).

## Session 129

Brief `docs/brief-129.md` (the session's file verbatim, decisions
D1-D9), checklist `docs/session-129-checklist.md`, experiments
0710-0713, design note section 39; the night's rules are in
`work/night-2026-12-17/common.md`. On branch `s129-second-grid-both`
from `s128-first-loss` at `886d5fd`, beside sessions 125-127 on a
loaded machine (load 30-47): every time is indicative only.
Registration 0711 committed in `ae0c79f` before any scored search.

### What changed

- `--ladder-second-grid PATH` (`ladder_grid.rs`): in `invariant-nas
  panel --ladder-index`, each render is searched again after 5 s of
  silence (`--ladder-grid-lead`, default 5), and both searches'
  detections are written with levels and spans in the render's time.
  Reports keep the first grid's detections; their search times include
  both searches.
- `--scan-lead SECONDS`: the ladder's `scan` searches the mix after the
  silence and moves every detection back before plays are grouped and
  scored; the report records `lead_seconds`. Run it in its own work
  directory (a few lines in `scan.rs`, session 125's file).
- Panel conditions `amid<n>s-cut` (1-30 s) and `amid<n>s-fade` (7-30 s)
  (`nas_panel.rs`, session 127's file; `Join`): a play between two
  passages of the excerpt's partner, which must be left out of the
  index, at a phase under one window.
- `short_plays.py draw` (`nas_panel.draw` with absent-arm surroundings
  for the present arm, and `--seen-relatives` for a seen relatives
  arm), `panel` (L, L+2, R, R+2, B(15); bars; strengths), `dev`.
- Reviews: Codex `gpt-6.2-sol` (high) of the code and scripts before
  `77797c4`, twice (D5, D8; every finding taken or written down). The
  numbers check of 0710-0713 and their summaries by the same model
  before the final commit (every finding taken, D10). No fallback model
  was needed.

### Results (0710-0713)

- Pilot (seen, 0710): gains of about 15% of brief plays for each
  engine; on the absent and relatives arms the second grid's null as
  strong as the first's, not stronger; a 10 s lead changes 1 confident
  answer of 144 (plausibly the frame phase).
- Registered (0712): both second grids pass every bar. Brief plays of
  900: L 636, L+2 777, R 580, R+2 716. Absent arm: no confident
  detection under any system. New (d) recording-file pairs, both on the
  seen relatives arm, unresolved with measured shared material (that
  each is a copy is an inference), for the user:
  - ladder: "Breakbeat Era - Rancid" (relatives arm, faded plays) names
    `full_scene/.../moving_shadow-ez_rollers_vocal_mixes-shadow146r-2000-sour/y-ez_rollers-science_funktion_(vocal_mix)-sour.mp3`
    during the lead, whose audio is an upload of that mix.
  - R: `youtube_archivists/cryptic-jungle/Mad-E - Liquid Sky.opus` (its
    intact play) names `youtube_archivists/michal-slabosz/Mad-E  - Liquid Sky.m4a`.
- Development mixes (seen, 0713): nothing added or lost.

### Handoff

1. Build `work/bin/s129-a` (`77797c4`; SHA-256 in
   `work/s129/registered-scripts.txt` with the run scripts). Later
   commits change scripts and documents only. Stores, the NAS index and
   the NAS share were only read; no ladder store, index, cluster file,
   manifest or committed panel was written.
2. Data under `work/s129/`: `panels/` (pilot seed 2290, panel seed
   2291), `pilot/`, `panel/` and `dev/` (reports, chains, break lines,
   the ladder's grid lines; renders and index copies deleted), scores
   `pilot-score.json`, `panel-score.json`, `panel-score-trial.json`,
   `dev-score.json`, scripts `score.sh`, `score-dev.sh`; logs in `logs/`.
3. Seeds 2290-2292 are used; 2293-2299 are not. New recordings exposed:
   the present and absent arms of `s129-panel-seed-2291.json` (150 and
   120 clusters, each played; the absent ones also as the present arm's
   surroundings); its 30 relatives are seen. The merging session extends
   the ledger.
4. Final check before `WORK-DONE`: `regress listening-2026-12-15-linux
   --strict` with `s129-a` under the shared lock: every report equal to
   its baseline's apart from timing (`work/s129/logs/final-regress-262.log`).
   `cargo fmt --check`, clippy with `-D warnings` and the 605 tests of
   `gunfinger-eval` pass (`work/s129/logs/fmt.log`, `clippy.log`,
   `test.log`). The full checks are the merging session's.
5. Next: the fair shared-material test of the second grid on the shared
   panels' development halves (decisions queue item 1); for the
   invariant engine, short plays with faded edges (its edge window).

## Session 130

Brief `docs/brief-130.md` (the session's file, decisions D1-D8, the
running log), checklist `docs/session-130-checklist.md`, experiments
0720-0724, design note section 40. On branch `s130-seconds-of-real-mix`
from master at `e278355`; registration committed in `a269081` before
any scored search.

- **Code.** `invariant-nas pieces --plan FILE [--ladder-index FILE]`
  (`crates/gunfinger-eval/src/pieces.rs`): each mix of a plan decoded
  once at 8 kHz, every piece cut from those samples by rounded sample
  index and searched as a query of its own on the whole index, by the
  invariant engine (any variant and rule the global options name) or
  by the ladder's matcher on its saved index read by its provenance,
  nothing left out; each piece's SHA-256 of samples in the report.
  Outside that file: the subcommand's arm in
  `commands/invariant_scale.rs` and `mod pieces;` in `main.rs`. No
  `--chain-windows` for `pieces` (`commands.rs` untouched). The ladder's
  and the invariant engine's search code are unchanged, so no regression
  was run for this branch. `scripts/analysis/mix_pieces.py`: `plan`,
  `score`, `levels`, `unmixdb`.
- **Checks.** `cargo fmt --check`, clippy `-D warnings` on
  `gunfinger-eval` (all targets) and its tests (598 passed) are
  green. `scripts/check.sh` is left to the merging session.
- **Build.** `work/bin/s130-a` (`a826fc5`, the registered runs); the
  pilot's `work/bin/s130-pilot` differs only by the plan-name check.
- **Data** (kept for session 131, D8). Plan
  `work/s130/plan/mix-pieces-seed-2300.json` (SHA-256 in 0720); reports
  `work/s130/{r,ladder,v1}/reports/.../pieces-mix-pieces-seed-2300.json`;
  scores `work/s130/score.json` and `.txt` (R, the ladder, version 1),
  `work/s130/score-r-ladder.json` (the first scoring, the same primary);
  `work/s130/levels.json`; the pilot under `work/s130/pilot/`; scripts
  `pilot.sh`, `runs.sh`, logs in `work/s130/logs/`. The pieces are not
  files: a later run needs only the plan and the mixes. Another engine
  reads them with `invariant-nas pieces --plan` and its own
  `--invariant-*` options in a scratch `--work`, then `mix_pieces.py
  score` (its `EXPECTED` names each system's configuration).
- **Reviews.** Codex `gpt-6.2-sol` at high effort for the code and the
  scorer before `a826fc5` (findings taken: D6), and for the experiments'
  numbers before the final commit (every count reproduced; taken: exact
  counts at 60 and 90 s in place of "equal", ranking in place of "finds
  first", elapsed seconds named as such, GiB, the fades' range, the
  scope to excerpts of three seen mixes).
- **Result.** At 30 s R answers 185 of 196 one-track pieces, the
  ladder 163, version 1 174; at 60 s 161, 160 and 157 of 161, at 90 s
  130, 130 and 128 of 130; nothing confident at 10, 15 or 20 s; no
  confident group (d) file or non-adjacent track of the mix (R: 3
  documented relatives, 9 adjacent tracks). The ladder's misses that R
  answers hold the right file at 91-239 hits under its 240. Summed
  elapsed seconds per hour of audio: the ladder 732, R 234, version 1
  155 (indicative).
- **Open.** Whether the ladder's confident threshold could ask less of
  3 windows without new wrong answers (a NAS-scale null, never lowered
  on a strongest-false figure alone, `docs/session-rules.md`); a rule
  for fewer than 3 windows, for either engine, if recognition of a few
  seconds becomes a use; real recordings of a different style.

## Session 131

2026-12-17, branch `s131-pair-everywhere` from `s126-refined-pooled-nas`
at `7962f5f` (crates equal master's `e278355`), beside sessions 127-130
on a shared machine (load 18-37): no time here is a product timing.
Brief `docs/brief-131.md` (the session's file, decisions D1-D7),
checklist `docs/session-131-checklist.md`, experiments 0730-0735, design
note section 41.

### What changed

- No Rust. `scripts/analysis/pair_everywhere.py` (new; `panel`,
  `pieces`, `mixes`, `scans`, `unmixdb`, `cost`) with
  `test_pair_everywhere.py`. It imports the scorers of sessions 127
  (`longer_plays.py`, `composed.py`, `nas_panel.py` at `03870d1`), 128
  (`unmixdb_r.py` at `886d5fd`) and 130 (`mix_pieces.py` at `a269081`)
  inside its subcommands, so this branch's tests pass alone; the scores
  ran from `work/s131/scorers/`, built by `work/s131/assemble.sh` as the
  merged tree will hold those files (digests in
  `work/s131/scorer-digests.txt`). After the merge it runs from
  `scripts/analysis/` as it is.
- Registration `168a6d0` (0730) before any run; the scorer `571ce19`
  after review 1 and before any P2 report was opened (brief D1: the
  runs started before the scorer's commit, a departure from the common
  rules taken for time).
- Review 1 (Codex `gpt-6.2-sol`, high), the scorer: eight findings, all
  taken in code or in the write-up (D7). Review 2 (Codex `gpt-6.2-sol`,
  high), the numbers: all 18 score files reproduced byte for byte; its
  corrections were to wording and units, all taken (D8): both mix tests
  partly seen at the level of recordings, UnmixDB's units, the closure
  criterion named as such, errors by category (one unresolved VIP pair,
  documented relatives, `neighbour` pieces), indexed plays as the
  denominator, resident set size, the CPU ratio's scope. No fallback
  model was needed.

### Results

- 0731: at 60 s P2 leads the ladder on 1 of 6 conditions (noise); the
  high-pass deficit closed by the registered criterion (118 against
  120), broadcast's not; 30, 60 and 90 s excerpts.
- 0732: real pieces of 30 s, P2 - ladder +9.7 [+4.0, +16.3] ("more
  sensitive"), P2 - R -1.5 [-4.4, +0.9].
- 0733: every real track by all three; generated short plays 127, 122,
  141 of 176 (P2, R, ladder); no wrong entry apart from P2's documented
  remix in the Stakka scan.
- 0734: UnmixDB 2,835, 2,795, 2,368 of 3,542 audible plays; no wrong
  entry.
- 0735: the one table and the judgment: the front end improves R at
  short damaged audio and does not change what the engine is good for.

### Question for listening (none answered by agents)

1. `second-library/__youtube_archivists/dfect-dnb/Andy Skopes - Jah Jah Man.m4a`
   played (session 127's panel, 90 s) against
   `second-library/__youtube_archivists/rootzdnb/Andy Skopes - Jah Jah Man VIP.m4a`:
   named confidently by P2 (4 queries, at most 121 hits) and R (3), not
   by the ladder; no record or verdict links them. The VIP is probably
   a different version; the identity is left open. It is not new against
   R (session 127 meets it too).

### Handoff

1. Builds, both other sessions': `work/bin/s127-reg` (`4e4f6c3`) for the
   panel, the scans, the generated mixes and UnmixDB; `work/bin/s130-a`
   (`a826fc5`) for the pieces. No build of this branch; the crates are
   unchanged, so no regress was needed.
2. Stores, only read: `work/invariant/peaks-262-pooled-3-refined`,
   `peaks-nas-pooled-3-refined`, `peaks-262`, `peaks-nas`, the ladder's
   NAS store and saved index. Written: `work/s131/unmix/store-p2` (P2's
   store of UnmixDB's open half, 2.1 MiB).
3. Data: `work/s131/` (queues `run.sh`, `nas.sh`, `small.sh`; scoring
   `score-panel.sh`, `score-mixes.sh`, `score-rest.sh`,
   `score-unmixdb.sh`; logs in `logs/`, scores in `score/`; copied
   panel files in `panel-files/`, kept out of the ledger's path because
   they are session 127's and 128's draws). Reflink copies of session
   127's panel renders (`panel/nas-panel`, 3.7 GiB apparent, shared
   extents) and of the generated mixes (`mixes/mixes`): the scorers hash
   them again on every rerun, so keep them while the scores may be
   rerun, and delete them together with session 127's and 128's renders.
4. Open for the user: decisions queue item 12 (whether the research
   base moves to the pair's points); the pair above by ear.

## Session 132

Brief `docs/brief-132.md` (the session's file verbatim, decisions
D1-D6), checklist `docs/session-132-checklist.md`, experiments
0740-0743, design note section 42; the night's rules are in
`work/night-2026-12-17/common.md`. On branch `s132-equal-cost` from
`s130-seconds-of-real-mix` at `135a856`. Registration committed in
`054f5de` before any answer count at a new rule was read.

- **Code.** `scripts/analysis/equal_cost.py` (`cost`, `score`,
  `--check`) and `test_equal_cost.py` (9 tests). No Rust, no search, no
  render, so no regression was run: the ladder's and the invariant
  engine's code are untouched.
- **Reviews.** Codex `gpt-6.2-sol` at high effort: review 1 of the
  scorer, the tests and 0740 before `054f5de` (six findings, all taken:
  brief D6); review 2 of the experiments' numbers against the reports
  before the final commit (every count reproduced; corrections taken:
  R's strongest unrelated file is governed by T3, 1.07 and 1.39 times,
  not 1.19 and 1.51; the name reading labelled post hoc; group (d)
  named as such; the trial reading's changes in full; Rampage has a
  measured passage; the curves at common sampled costs; point (ii)
  against the ladder at 220; condition claims scoped to each point).
- **Data.** `work/s132/cost.json` (SHA-256 `1abefb97...`, pinned in the
  scorer), `score.json` and `.txt` (the frozen snapshot), `score-trial.*`
  (the 13 proposed lines of 2026-12-17). Inputs: the ladder's shared
  run `work/s91/w`, R's `work/s105/p-q40`, P2's `work/s126/p262-P2`;
  panels of sessions 109, 119 (`panel-arms` for the ladder), 124, 127
  (30-60 s and 90 s) and the pilots of 127 and 129; session 130's
  pieces. To rescore: from the main checkout,
  `python3 <worktree>/scripts/analysis/equal_cost.py score
  work/s132/cost.json OUT [--reading trial]` (about 3 minutes).
- **Result.** Matched points: the ladder at 131 hits in 3 windows
  (spread 118-141 with one family left out), R at A101 or T3-93 (k +21,
  spread +18 to +27), P2 at k +25. At the ladder's 131, R's 30 s lead
  on session 127's panel goes from +10.9 to -2.2 [-5.8, +1.5]
  (inconclusive, the registered primary) and on the real-mix pieces
  from +11.2 to -1.5; the ride and heavy noise survive both points. On
  the absent arms the lowered ladder names 6 unresolved group (d)
  pairs against R's 3, among them (post hoc, by names) the unrelated
  Genotype - Code Reds as Just Jungle - Bassline (155 hits); R's rule
  stands just above its strongest unrelated file (1.07 times).
- **Not done.** A ladder rule with a per-window floor (its saved
  detections hold no windows' hits; D2); UnmixDB at equal cost; the
  dated notes for 0682 and 0705, which are on unmerged branches (D5:
  written in 0743 and design note 42 for the merging session).

### Questions for listening (none answered by agents)

1. Genotype - Code Reds against Just Jungle - Bassline (session 109,
   absent arm; the ladder at 138-155 hits).
2. Rampage - Red Alert against Rampage - Countdown (session 129's seen
   pilot, absent arm; the ladder at 147-169 hits; a measured shared
   passage, no verdict).
3. Gremlinz - Frankie Gunns against Gremlinz - Frankie Gunns VIP
   (session 109, absent arm; the ladder at 132-137).
4. The four pairs without a record on session 119's relatives arm,
   equal-level blend (0742).
5. DJ Rap - Spiritual Aura (Basher Remix) against its Lavery Jungle
   Remix (session 127, present arm, 140-155 hits).

### Handoff

1. Decisions queue item 20 (a second ladder level) waits for the user.
2. If the ladder's per-window lines are wanted, they must be saved on
   the shared panels and on an answer material in the same run.

## Session 133

Brief `docs/brief-133.md` (the session's file, decisions D1-D9 and the
plan), checklist `docs/session-133-checklist.md`; no experiment of its
own. Branch `s133-merge` from master at `e278355`. Design note 43.

- **Merged**, with merge commits, in this order: `s125-ladder-pooling-real`
  (`5b10985`), `s126-refined-pooled-nas` (`7962f5f`), `s128-first-loss`
  (`886d5fd`), `s127-longer-plays` (`5ff61d1`), `s130-seconds-of-real-mix`
  (`135a856`), then `s129-second-grid-both` (`81204af`),
  `s131-pair-everywhere` (`261281e`), `s132-equal-cost` (`4a74be5`)
  and `s134-second-grid-cost` (`085aaee`, which had merged 129 and 132
  itself; its documents were taken as its own changes on top, D9). The
  documents keep every session's entry once, in session order (D1).
  Code conflicts: `nas_panel.rs` (127's lengths and 128's broadcast
  stages; then 129's `amid` conditions, placed like `brief` and refused
  in a panel with lengths), `scan.rs` (125's `--ladder-lines` trace and
  129's `--scan-lead`, combined; `commands.rs` refuses the two options
  together and `--ladder-lines` and `--ladder-second-grid` on one path),
  `shared.rs` (125's `--ladder-lines` for shared queries and 134's
  second grid for them: the traced first search, then the second grid's
  record). Session 132's notes for 0682 and 0705 were appended at the
  merge. Not merged: `s135-stranger-tail` (running; the orchestrating
  thread merges it on top) and `s136-product-second-grid` (the option in
  the product's code, ADR 0027 as a draft; stays unmerged until the user
  decides).
- **Reviews** (Codex `gpt-6.2-sol`, high, read-only): review 1 of the
  first five merges (no code finding; trailing blank lines fixed), review
  2 of the last three (three findings taken, D6), review 3 of the final
  text (D8).
- **Checks.** On the five first branches (`ad112d3`, build
  `work/bin/s133-five`): `scripts/check.sh` exit 0 (`work/s133/logs/five-check.log`);
  `regress listening-2026-12-15-linux --strict` and
  `listening-2026-12-15-linux-nas --strict` (with `--other-peaks-dir`),
  each under `work/regress.lock`: every report equal to its baseline's
  apart from timing (`five-regress-262.log`, `five-regress-nas.log`).
  On the eight branches 125-132 (`0d2701b`'s code, build
  `work/bin/s133-eight`): `check.sh` exit 0 and both regressions equal
  apart from timing (`eight-*.log`). After every merge: fmt, clippy `-D
  warnings` on `gunfinger-eval` and its tests (605 after 127, 610 after
  129, 611 after 134); the analysis scripts' tests. **The final state**
  (all nine branches; Rust as committed in `be5f2b5`, build
  `work/bin/s133-final` from `fea2b0d`, SHA-256 `e4c78bd5...` in its
  `commit.txt`): `scripts/check.sh` exit 0 (`final-check.log`, 611 and
  302 tests among the rest), and `regress listening-2026-12-15-linux
  --strict` and `listening-2026-12-15-linux-nas --strict` (with
  `--other-peaks-dir`), each under `work/regress.lock`, every report
  equal to its baseline's apart from timing (`final-regress-262.log`,
  `final-regress-nas.log`). Run in full because 129's and 134's code
  reaches the ladder's harness paths (`scan`, `shared`, the panel).
- **The query ledger** (`docs/experiments/data/0510-query-ledger.json`):
  4,493 to 5,488 exposed clusters: 545 from session 126's panel, 180
  from session 127's and 271 from session 129's (one cluster in both 126
  and 129); sessions 125, 128, 130, 131 and 132 drew no new recordings.
  Built by `query_ledger.py ledger` and `compact` through
  `work/s133/ledger.py`, which leaves out session 135's panels (drawn
  while this session ran; the orchestrating thread merges 135); output
  `work/s133/ledger/`. No entry of the earlier copy was lost.
- **Design note 43**, where the invariant engine stands, and dated notes
  where older summaries read the 30 s leads as leads on plays: design
  notes 24, 29 and 40, the roadmap's lines of sessions 114 and 119, the
  status entries of sessions 116 and 119, and 0724.
- **Decisions queue**: items 1, 5, 7, 12, 16, 17, 18 and 19 state the
  night's evidence once with one recommendation each (item 1 and item
  20 with session 134's result); nothing moved to "Decided".
- **Deleted** (07:40): the registered renders of sessions 126 and 127
  (`work/s126/panel/nas-panel`, 2,675 MB; `work/s127/panel/nas-panel`,
  3,732 MB) and the rendered mixes of sessions 127 and 128 (the `.mp3`
  and `.complete` files under `work/s127/mixes/mixes`, 1,265 MB, and
  `work/s128/mixes/mixes`, 203 MB; their `truth.json` files stay): 7,875
  MB of files, 2.6 GB of disk, since session 131's kept copies of 127's
  renders share their blocks. Sessions 129 and 130 had left no renders;
  `work/s131/` is kept whole (its scorers check its copies), and so are
  every report, chain, line, score, panel and log. Left for the user:
  the stores decisions queue item 17 names, and session 125's copy of
  the saved index (`work/s125/nas/indexes`, about 1.1 GB).
- **Builds:** `work/bin/s133-eight` and `work/bin/s133-final` (each with
  `commit.txt`, its commit and SHA-256); `s133-five` deleted.
- **Open for the user:** decisions queue items 1 (the second grid's
  last registered step), 12, 17, 18, 19 (the engine's future) and 20;
  pairs for listening: Andy Skopes - Jah Jah Man against its VIP (0693,
  0731), the RBDB 001 pair (0682), the pairs 0742 and 0762 list.

## Session 134

Brief `docs/brief-134.md` (the session's file verbatim, decisions
D1-D9), checklist `docs/session-134-checklist.md`, experiments
0760-0763, design note section 44; the night's rules are in
`work/night-2026-12-17/common.md`. On branch `s134-second-grid-cost`
from `s129-second-grid-both` at `2552279`, with `s132-equal-cost`
(`d745c0f`) and session 129's last commit (`349e33c`) merged. A loaded
machine (load 10-140): every time is indicative only. Registration 0760
committed in `f03ddea` before any answer count at a matched rule. No new
recording was drawn: shared panels and pieces are seen, 0712's panel was
scored before (new recordings, read again from its saved detections).

### What changed

- `shared --only-index NAME` (`everything`, `played left out`, `source
  left out`): one index only; needed with either second grid, whose
  lines name the render, not the index.
- `--ladder-second-grid PATH` with `shared` (the ladder, downmix front
  end) and with `invariant-nas pieces --ladder-index`
  (`ladder_grid::record`, unchanged format); `--break-lines PATH
  --second-grid` with `shared --engine invariant`. Reports keep the
  first grid; no engine and no default changes.
- `scripts/analysis/grid_cost.py` (`cost`, `score`, `--check`) and
  `test_grid_cost.py` (11 tests).
- Reviews: Codex `gpt-6.2-sol` (high) of the harness diff (review 1,
  D6) and of the scorer and 0760 (review 2, D9); every finding taken
  before the registration commit. Review 3 (the same model) checked
  0761-0763 and their summaries against the data: the primary
  recomputed exactly; its ten findings (the trial reading on session
  132's absent arms, margins stated as numbers, R's strangers, the
  matched point stated as a ceiling, the one play a lower threshold
  buys, B(15)'s comparators, the pieces' claim, name readings as
  inferences, the protocol as an adaptation) taken before the final
  commit. No fallback model was needed.

### Results (0760-0763)

- Cost (0760): ladder 105, L+2 109, B(15) 106, 240 or B(15) 106; R 181,
  R+2 197. Matched: H* 187 (107), H2* 249 (105); k* -23, k2* +5. Both
  first grids equal the saved runs query by query.
- Registered primary (0761): L+2 at 240 777, L at 187 637 of 900: +15.6
  [+13.3, +17.8], favours the grid (L at 187 names 107 related versions,
  under L+2's 109). The plain ladder's brief plays stay at 636-637 from
  60 to 280 hits; R's at 580 at k 0 and -23.
- Strangers (0762): no system names a file on 0712's absent arm; the
  margin over the strongest unresolved detection 126 hits for the grid,
  73 at 187. New unresolved pairs, for the user (none judged here):
  - L+2 (and B(15)): 0712's Breakbeat Era - Rancid named as E-Z Rollers
    - Science Funktion (Vocal Mix), already listed by session 129
    (consistent with matching the surroundings; an inference).
  - L at 187, 0712's seen relatives arm: Mad-E - Liquid Sky as another
    upload, Marvellous Cain - The Hitman (Dream Team Remix) as a scene
    rip, Krust - Transmission as DJ Krust - Transmission; on session
    132's absent arms Krust - Freak Show as the Full Cycle LP file of
    the same title, by name an apparent further upload (named by 0742
    at 131).
- Pieces (seen, 0762): at 20 s the grid answers 120 of 209 one-track
  pieces, the first grid's 3 windows none at 240 or 187, B(15) 115; at 30 s 187 hits answers 183 of 196, the
  grid 165, 240 163; no confident file of another track at any rule.
- Outcome (0763): the second grid for item 1, after the registered step
  0763 proposes; item 20 unchanged (no lower level).

### Handoff

1. Builds: `work/bin/s134-a` (`66c19649...`) ran the shared panels;
   `s134-b` (`57b99d6c...`) the pieces; `s134-c` (`95cfa7e3...`, the code of
   the final commit; review 1's validation changes only) the final
   regression. Stores, the NAS index and the NAS share were only read;
   no ladder store, index, cluster file, manifest or committed panel was
   written.
2. Data under `work/s134/`: `cost.json`, `score.json`, `score-trial.json`
   (and `.txt`), `lines/` (both engines' grid lines on the shared panels
   and the ladder's on the pieces), `w/reports/` (the shared panels'
   reports; renders deleted), `pieces/` (the cut plan and its report),
   scripts `shared.sh`, `pieces.sh`, `score.sh`, logs in `logs/`.
3. Final check before `WORK-DONE`: `regress listening-2026-12-15-linux
   --strict` with `s134-c` under the shared lock (07:29-07:34): every
   report equal to its baseline's apart from timing
   (`work/s134/logs/final-regress-262.log`). fmt, clippy with `-D
   warnings` and the 606 tests of `gunfinger-eval` pass; the scorer's 11
   tests pass. The full checks are the merging session's.
4. Next: 0763's registered step for the second grid (product code
   opt-in first), if the user wants short plays answered.

## Session 135

Brief `docs/brief-135.md` (the session's file verbatim, decisions
D1-D11), checklist `docs/session-135-checklist.md`, experiments
0770-0773, design note section 45; the night's rules are in
`work/night-2026-12-17/common.md`. On branch `s135-stranger-tail` from
`s129-second-grid-both` at `81204af`, with `s132-equal-cost` merged
first (`67efc56`). Registration 0770 committed in `1f7decc` before any
scored search. The searches ran 07:28-08:42 beside session 133's checks
(load 18-155): every time is indicative.

- **Code.** `scripts/analysis/stranger_tail.py` (`draw`, `score`) and
  `test_stranger_tail.py` (20 tests). No Rust change; the searches used
  build `s129-a` (`77797c4`). No regression was needed.
- **Reviews.** Codex `gpt-6.2-sol` at high effort: review 1 of the
  scorer, tests, scripts and 0770 before `1f7decc` (every finding taken:
  brief D10); review 2, the numbers of 0771-0773 against the scores,
  before the final commit (every finding taken: bounds of 4 in 3,000
  rounded to 0.30%; the reading's rates and bounds tied to their system;
  the second grid's effect stated per level, none at 155 or 200;
  passage shares and one listening time corrected; the trial files
  described; the load range 18-155).
- **Data** (main checkout, `work/s135/`): the ledger of tonight
  (`ledger/`, SHA-256 `a3c5e515...`), panels (`panels/`: pilot seed 2350,
  panel seed 2351 in 6 chunks), `pilot/` and `panel/` (reports, chains,
  break lines, the ladder's grid lines; renders deleted at the end),
  `score.json`, `score-trial.json`, `pilot-score.json`, the scripts
  (`chunk.sh`, `render.sh`, `searches.sh`, `score.sh`,
  `registered-scripts.txt`) and `logs/`. To rescore: `sh
  work/s135/score.sh $PWD/work/s135/panel panel 2351 OUT 6` (about 20
  s).
- **Result.** On control, group (d2) detections (no shared artist or
  title) on 7 recordings of 3,000 at the ladder's 100 hits, 5 at 131 and
  155, 4 at 200, 1 at 240 (second grid: 8, 6, 5, 4, 2); R 3 at its rule
  (both grids). No group (c) detection; nothing in (d2) at 100 or R's 48
  on the 996 blends. Read by name: the two (d2) recordings at 240 are
  plausibly the same material; the strongest apparently unrelated file
  is at 216 hits (230 with the second grid) for the ladder and level 79
  for R. The registered criterion for a second ladder level fails at
  131, 155 and 200; R's rule does not keep its margin. The trial files
  change nothing.
- **Not done.** P2 on the same renders (time went to the size of the
  panel); damaged conditions; plays.
- **New recordings exposed:** the 3,000 clusters of the panel files
  `work/s135/panels/s135-panel-seed-2351-c*.json` (each played; 996 also
  as blend partners). Seeds 2350-2351 used, 2352-2359 not. The query
  ledger holds them since the merge of 2026-12-17 (5,488 to 8,488
  exposed clusters).

### Questions for listening (none answered by agents)

The ten pairs of 0772, with paths and times there; first Undercover
Business - Opera against Cyba Space - I Bless The Day (Ray Keith Remix)
(ladder 230 hits) and Chatter B - In To Sound against Sumone - Edge Of
The Solar System (R level 79).

### Handoff

1. Decisions queue items 1 and 20 hold the evidence; no rule changed.
2. A defect of the name rule found after the results: an invisible
   left-to-right mark before a dash hides an artist (Mode-M - Harm). The
   registered reading keeps that pair in (d2); a later use of
   `name_link` should strip such marks first.
3. If a later session wants the damage conditions on the same scale,
   the renders are deleted but the panel files and draw are kept; a
   chunk of 500 takes about 10 minutes for the ladder at 20 jobs on a
   quiet machine (indicative).

## Session 136

2026-12-17, branch `s136-product-second-grid` (from `s134-second-grid-cost`),
**left unmerged until the user decides** (decisions queue item 1). Brief
`docs/brief-136.md`, checklist `docs/session-136-checklist.md`,
experiments 0780-0783, ADR 0027 (proposed, not decided).

### What was built

- `gunfinger identify --shifted-windows` (off by default): the search
  runs again with the 10 s windows shifted by 5 s and the two lists are
  merged before plays are grouped. Core: `search::Options::grid`
  (`Grid::First`, the default, or `Grid::Second`), applied to the window
  index of the first pass (`lines::on_ladder`, `in_blocks`,
  `in_windows`) and of the second pass's count (`refine::hits_near`,
  `per_stretch`); `search::search_both_grids_with_progress`;
  `search::merged_grids` (the rule: brief "One play from two grids",
  ADR 0027); `search::both_grids_design`. CLI: the flag, the report's
  `search.second_grid`, `SearchSettings::with_second_grid` and its
  difference for `--save-dir`; README paragraph.
- Harness (small changes outside the session's crates, named here):
  `--ladder-grid-shifted` beside `--ladder-second-grid`
  (`ladder_grid.rs`, `matching.rs::search_on_second_grid`, `harness.rs`,
  `commands.rs`), which writes what the product's merge adds;
  `short_plays.py` accepts such grid files; `shifted_grid.py` compares
  two `short_plays.py panel` scores of one panel.
- Reviews: Codex `gpt-6.2-sol` (high), twice before the code commit
  (`5fcb6d0`). Review 1 found that the first merge rule (by detections)
  could add hits of both grids in one play, extend a confident play by
  a disjoint second-grid segment within 90 s and drop one side of a
  pitch ride; the rule now works on the first grid's plays. Review 2
  found the revised rule sound and asked for checks in the harness and
  the comparison script, taken (brief D6, D7). The numbers review
  (Codex `gpt-6.2-sol`, high) of 0780-0782 and their summaries confirmed
  the headline figures; its findings (units, the scope of claims, the
  regression's timing fields, how ratios are taken) were taken before
  the final commit. No fallback model was needed.

### Results (0780-0783)

- Off (0780): byte-identical JSON, tracklist and table on the three
  development mixes at 262 tracks against the start build (`085aaee`);
  `regress listening-2026-12-15-linux --strict` equal to its baseline
  apart from timing.
- On, development mixes (0780, 0782): no play, level, gap or gap repeat
  changes at 262 tracks or at NAS scale; only the setting line.
- On, 0712's panel (0781, seen): 776 of 900 brief plays (harness 777,
  L 636), +140 on 95 recordings, none lost; first grid identical on all
  2,100 queries; group (d) recording-file pairs 14, the harness's; none
  on the absent arm. One play only the harness finds (Futurist Shock,
  250 hits on the harness's frames).
- Cost: search 1.7-2.1 times (means per mix); at NAS scale +28-32 s
  per hour of mix; peak memory at most 0.04 GiB more.
- 0783: the fresh NAS panel of 0763 step 2(b), drafted for the product's
  path; not registered, not run.

### Handoff

1. Builds: `work/bin/s136-start` (`085aaee`, `b2889e66...`),
   `work/bin/s136-a` (`5fcb6d0`, `gunfinger` `dabbb7c1...`,
   `gunfinger-eval` `2a846f1f...`). Stores, indexes, clusters and the
   NAS were only read; the saved indexes `identify` built went to
   `work/s136/cache`, not the user's cache, and were deleted at the end,
   with the panel's renders and the start build's target directory.
2. Data under `work/s136/`: `dev262/` (pre-review build), `dev262b/`,
   `devnas/`, `panel/` (reports and the grid file; renders deleted),
   `scoring/` (`panel-score*.json`, `compare*.json`), scripts
   `render.sh`, `panel.sh`, `nasdev.sh`, `dev262b.sh`, `regress.sh`,
   `score.sh`, logs in `logs/`.
3. Checks on the final code: fmt, clippy with `-D warnings`, and the
   tests of `gunfinger` (122), `gunfinger-core` (352) and
   `gunfinger-eval` (606) pass (`work/s136/logs/final-checks.log`).
   Not run: the NAS-scale regression (`listening-2026-12-15-linux-nas`);
   the code change touches the ladder's search path, so the merging
   session runs both regressions with the option off.
4. For the user (decisions queue item 1, not edited here): the option
   is ready to try (ADR 0027, "Trying it"). What is missing before a
   default could change is 0763's steps 2 and 3 (0783 drafts 2(b)).
5. Possible optimisation, not built: share the first pass's analysis
   between the grids (one STFT per rung and block, two window loops).

## Session 138

Brief `docs/brief-138.md` (the session's file verbatim, decisions
D1-D7), checklist `docs/session-138-checklist.md`, experiments
0800-0805, design note section 46; the night's rules are in
`work/night-2026-12-19/common.md`. On branch `s138-risk-curves` from
`base-2026-12-19` at `ce14e84`. Registration 0801 committed in
`89d46fd` before any curve was read. Beside sessions 137 and 139;
times are indicative.

- **Code.** `scripts/analysis/risk_curves.py` (`inventory`, `split`,
  `score`, `pack-pairs`, `pack`) and `test_risk_curves.py` (25 tests).
  No crate changed; no regression needed.
- **Reviews.** Codex `gpt-6.2-sol` at high effort: review 1 of the
  scorer and the registration before `89d46fd` (findings taken: brief
  D7; among them queries whose audible partner falls on the other side
  are left out of both sides, clusters read from the frozen map by
  file, tolerances on every ranking), review 2 of those fixes (taken),
  and review 3, the numbers of 0802-0805 against the scores, before
  the final commit (taken: relatives-arm rates per query, not per hour;
  the break conditions span sessions 119 and 124; R's lead under heavy
  noise at the strict budgets; one-step rounding; the pack's estimand).
  No fallback model was needed.
- **Data** (main checkout, `work/s138/`): `inventory.json`,
  `split.json` (SHA-256 `d703a065...`), `score.json` (snapshot),
  `score-trial.json` (trial files of 2026-12-17), `score.txt`,
  `listening/` (the pack), `pair/` (`gunfinger-eval pair` with build
  `s133-final` on the pack's 62 pairs; the peak store only). To rescore:
  `python3 scripts/analysis/risk_curves.py score OUT.json` (about 30 s).
  Committed curves: `docs/experiments/data/0803-risk-curves.json`.
- **Result.** At the most lenient budget both engines meet (4 related
  and 0.5 other wrong names per hour; the ladder at 75 hits, R at level
  17), the ladder leads at 30 s (-9.5 [-12.7, -5.8]) and the engines tie
  at 60 s (-0.2 [-2.8, +4.7]); the user's reading agrees. Six break
  conditions of sessions 119 and 124 carry most of the 30 s gap (post
  hoc +1.7 without them, -3.0 without session 119's four). By condition
  R leads under rides at every budget with a claim and under heavy
  noise at B1-B3; at B4 clipping turns to the ladder.
  At the strict budgets the ladder leads by 10-19 points.
- **No new recordings exposed**; nothing searched or rendered.

### Questions for listening (none answered by agents)

The pack `work/s138/listening/questions/13-pack-s138.json`: 48 sampled
strongest wrong names (sampling probabilities in `sample-s138.json`)
and the 10 pairs of `work/listening-2026-12-17b/`, blind to the engine.
Run `gunfinger-eval audition work/s138/listening/questions/13-pack-s138.json`.

### Handoff

1. Decisions queue items 19 and 20 carry the new numbers; no rule
   changed.
2. Not drawn: the second grids (s129, s135 only) and P2 (s127 only).
3. A prospective reading of the same curves needs new recordings, real
   mixes and the Mixotic split of 2026-12-19; the registration (0801)
   can be reused unchanged with a new split salt.

## Session 140

Download and describe only, on the night of 2026-12-19, at one CPU
thread. Branch `s140-public-mixes`, made from master and fast-forwarded
to `bc7853d4` (the user's decision on the roles); no code changed.
Brief `docs/brief-140.md`, checklist `docs/session-140-checklist.md`,
experiments 0820-0822.

- **What is on disk.** `work/datasets/public-mixes/` (main checkout,
  untracked; README first): `<mix>/mix/` and `<mix>/tracks/<position>/`,
  one file per directory, 86 files, 1.12 GB. The manifest is tracked:
  `docs/experiments/data/0820-public-mixes-manifest.tsv` (90 rows,
  relative paths, a `role` column). Scripts, saved pages and logs:
  `work/s140/scripts/`, `work/s140/pages/`, `work/s140/logs/`.
- **What failed.** Toucan 2017's whole mix (the label's link held the
  connection without a byte, three times) and volume 3's position 5
  (ccMixter redirects it to `ccmixtermedia.org`, which does not
  resolve). Position 8 of volume 3 stays unlocated.
- **How the sites behave.** ccMixter serves its MP3s only with the
  track page as referrer (403 otherwise). Volume 2's positions 1 and 3
  failed three times before the referrer was added and came on a fourth
  try, one more than the session file allows; recorded in 0820. Toucan serves files from
  `click.php` without a redirect, with a Content-Disposition name and no
  length; its HEAD requests take up to a minute. The Archive publishes
  MD5 for each file, ccMixter base32 SHA-1 for most; all 43 match.
- **Reviews.** Codex `gpt-6.2-sol` (high) reviewed the scripts (eight
  findings, seven fixed; brief 140) and, in a second run, the numbers
  of 0820-0822.
- **Changes outside the session's own files.** CLAUDE.md item 18 (the
  documents of this session), the roadmap ("Public DJ-mix datasets and
  per-second scoring"), status. No decisions-queue item: the roles were
  decided by the user during the session.

### Questions for the user

1. Annotating start and end times by ear: whether, by whom, and the
   licence of the published annotations (0822 gives the form and an
   estimate of 11-22 h per listener for all five mixes).
2. Toucan 2017's whole mix: try the label's link again another day,
   or ask the label; the tracks are on disk.
3. Which file is the one played, for B1 #15 (the upload's second file,
   with the featured vocal) and T10 #2, #13 and #15 (the mix page links
   other files, two of them shorter); listening settles it, and for the
   development mixes this may be done at annotation.
4. The rights questions of 0821; Q4, Q5, Q7, Q8 and Q9 bear on the
   planned release itself.
5. How the kept mixes are to be played for annotation by ear, since
   the decision of 2026-12-20 bars sessions from decoding them (0822).

### Handoff

1. The kept mixes (B2, B3, T17) and their tracks must not be decoded,
   fingerprinted, indexed or searched before the final test is
   registered (CLAUDE.md item 18, the dataset README).
2. A development run on B1 and T10 needs annotations first; 0822
   proposes indexing only the development mixes' tracks during
   development, so that no search can name a kept track.
3. `describe.py` reads durations without decoding (Xing header or a
   count of frame headers); a later session that may decode the
   development files can compare those durations with decoded lengths.

## Session 143

2026-12-20, branch `s143-evidence-bundle` (from `night-2026-12-19`).
Brief `docs/brief-143.md`, checklist `docs/session-143-checklist.md`;
experiments 0840-0843; `docs/publication/` (README and the schema).
Nothing searched, rendered or read from the NAS; no crate changed.

**Handoff.**
- Code: `scripts/analysis/evidence_bundle.py` (`export`, `check`, `rule`)
  and `test_evidence_bundle.py` (34 tests). `export` needs the main
  checkout's `work/`; `check` and `rule` need the bundle and the standard
  library only.
- The bundle: `work/release/2026-12-20/` (untracked, not released),
  manifest SHA-256 `9878b04499b408da7030ec6ccad1abb374a349eec3fc2292d0d24f0a99b51f12`;
  22,749 queries, 55,574 searches, 580,026 candidates, 6,650 timed
  candidates (session 137's seen panel and shared queries); 56.1 MB. The
  check's output `work/s143/check.txt`, `check.json` (`184b4b7b...`); the
  second rule `work/s143/rule.json` (`b7514404...`); the mutation run
  `work/s143/mutation.txt`.
- **The key**: `work/s143/bundle-key.txt` (mode 0600). Never commit,
  copy into a bundle or release it; a later export must use the same key
  for its identifiers to join this bundle's. `export` refuses a key inside
  its output directory or readable by others.
- Reviews: code and schema by Codex `gpt-6.2-sol` (high), 12 findings,
  all taken (brief, D8); the experiment files' numbers by the same model
  (below).

**Findings that no experiment holds.**
- The scorers' loaders agree with each other where they overlap: on
  0712's panel R's first grid from the chains equals the report's
  detections on all 2,100 queries, and `grid_cost.py`'s group (d) equals
  `risk_curves.py`'s f, d1 and d2 on every detection.
- Session 137's seen re-render of 0712's panel gives the ladder 636 brief
  plays on the first grid, as 0712's original renders; the product's
  shifted windows give 776, as 0781 on session 136's re-renders of the same panel (0712's harness grid on the original renders: 777).

**Requests to the harness** (no crate was changed tonight): write each
render's play onset (`play_onset_seconds`) and each ladder detection's
span into the NAS panel reports; save timed hits (`--ladder-evidence`) on
every panel that a publication cites, so a window rule can be scored on
it; for R, save hits per window on every run (the T3 clause can be
replayed only from them).

**Open.** Queue item 21 (releasing the bundle). The bundle does not yet
cover 0741's answer tables, 0802's intervals and readings by condition,
0703-0705, 0710, 0713, or session 137's fresh panel.

## Session 142

2026-12-20, branch `s142-shifted-windows-safety` (from `base-2026-12-19`,
which holds session 136's unmerged `identify --shifted-windows`). Brief
`docs/brief-142.md`, checklist `docs/session-142-checklist.md`,
experiments 0830-0834 (registration 0831, commit `255f4f54`). The core
and the product crate are unchanged; defaults unchanged.

### What changed

- Harness, opt-in: `shared --silence-offsets` (each `alone` cut after
  0-9 s of digital silence, `<scenario>-silence-<o>s-alone-<L>s`,
  rebuilt from 0146's description; session 29's code was on the Mac and
  is lost); `grid` takes `--ladder-second-grid PATH --ladder-grid-shifted`
  through `mixes::search_rendered` (no work while the option is off;
  `ladder_grid::recording`).
- `scripts/analysis/shifted_safety.py` (`shared`, `first`, `grid`,
  `adviser`) with `test_shifted_safety.py`.

### Results

- 0830: the rebuilt queries reproduce 0148 at 262 tracks plus the 109
  files the panels name: 169 wrong answers (0148: 168) and 388 + 286
  true plays (388 + 287); each difference is one detection within 35
  hits of the rule.
- 0832: with the option 179 wrong result-file pairs; the 10 added are related
  versions in passages already wrong at other offsets; 47 more true
  plays; 0831's bars hold. The adviser's arithmetic gave 182 (+13).
- 0833: 0 flips of 640 short-play queries for both systems in each
  comparison (added 399 records; removed 100); the option's added plays
  hold 357 hits or more.
- 0834: merge opt-in, by the rule fixed in 0831.

### Decided this session, open to change

- 262 tracks with `work/s85/stores/other` in place of 0148's NAS-scale
  index (the session's file allowed no NAS-scale run); the passages and
  results match 0148 in number.
- Every run used this branch's builds (`s142-a` for the reproduction,
  `s142-b` for every registered run), whose core and product crates are
  the base's; first grids checked against 0830 and session 81's report
  (equal).
- Review 1 (Codex `gpt-6.2-sol`, high) on the code and the
  registration; its findings taken but one (rounded cut names that
  could collide for passages just over 20 or 30 s: none in the panels).
  The numbers review (Codex `gpt-6.2-sol`, high) confirmed the counts
  and the reading; its corrections (record count, Ignorance's hits,
  wall times, units, 399 records) are taken.

### Handoff for the next session

1. Builds: `work/bin/s142-b/` (the code of `255f4f54`, `gunfinger-eval`
   `ece18ce5b78ea5ff...`) for every scored run; `s142-a` (pre-review,
   the reproduction only).
2. Data in `work/s142/`: the shared renders (about 275 MiB, kept) and the
   reproduction `ws/`, shifted runs `wr-*/`, grid reports `wg/` (its
   renders and every saved index deleted), lines `lines/`, scores
   `scoring/`, queues `repro.sh`, `shifted.sh`, `grid.sh`, `score.sh`,
   `score-grid.sh`, `regress.sh`, logs `logs/`. `s142-a`'s binary is
   deleted (its diff and commit are kept beside).
3. Regression: `regress listening-2026-12-15-linux --strict` with
   `s142-b` under the lock: every report equal to its baseline's apart
   from timing (720 of 720 sweep queries identical; 9:39 wall clock,
   `work/s142/logs/regress-262.log`).
4. For the user (decisions queue item 1): recommendation merge opt-in;
   not yet run: the shared panels' validation halves, 0783's NAS panel,
   NAS-scale repeats of 0832 and 0833, real mixes, both regressions with
   the option on.
5. No new confident group (d) pair: every wrong answer added is a
   documented relation of the panels (roles `version` and `related`);
   nothing needs listening.

## Session 139

2026-12-19, branch `s139-shifted-windows-cost` (from `base-2026-12-19`:
master with `s136-product-second-grid`). Brief `docs/brief-139.md`,
checklist `docs/session-139-checklist.md`, experiments 0810-0812, ADR
0027's "Cost" rewritten. A product session: the cost of `identify
--shifted-windows`.

### What was built

- Core (`search.rs`, `search/lines.rs`): one first pass for any number
  of grids, as a const generic (`lines::on_ladder::<GRIDS>`,
  `in_blocks`, `in_windows`, `Search::first_passes`). Each block and
  rung is analysed once over the frames every grid's windows need, each
  pair hash looked up once, its postings kept in each grid's own
  `WindowHits`; lines, `distinct`, chains, the second pass and
  suppression per grid as before. `search_both_grids_with_progress`
  calls it with both grids; `merged_grids` is unchanged. The default
  search is the same code with one grid.
- CLI: `--shifted-windows`'s help (and so the man page) and the README
  say what it costs now. Nothing in `gunfinger-eval` changed (its
  `--ladder-grid-shifted` still runs two separate searches).
- Tests: the two grids searched together find the lines of each alone
  (several block sizes, adjacent key-locked rungs of one hop); the
  search on both grids equals the two searches merged.
- Review: Codex `gpt-6.2-sol` (high), once before the code commit
  (`38a7a7f`): no output or merge defect; two test gaps and a comment
  taken; progress reporting left as is (brief, "Decisions and
  review"). The numbers review (Codex `gpt-6.2-sol`, high) of 0810-0812,
  the ADR, README, help, queue and roadmap lines found no wrong number;
  its findings on scope (identity on the outputs checked, `--jobs`
  differing in part of I3, the I2 row mixing two kinds of comparison),
  on 0810's denominators and on how much of the NAS time is grouping
  were taken. It ran before T4, T5 and I4, whose figures were checked
  here against `timing-t4.json` and the logs. No fallback model was
  needed.

### Results (0810-0812)

- Where the time goes (0810, a scratch build with counters, Stakka,
  4 jobs): at 262 tracks the STFT and peaks are 89% of a grid's search;
  at NAS scale making each window's lines is 77% (grouping about 1.8
  million hits per window and rung by file), the STFT 19%, the second
  pass 3%. Shared between the grids: STFT, peaks, pair hashes, posting
  lists (91% and 20%).
- Identity (0811): I1 18 of 18 files, I2 10 of 10 reports, I3 625 of
  625 reports on and 625 of 625 off (the option changes 196 of these
  625 reports against off, so the merge is exercised), I4: both regressions with `s139-a`, `--strict`, every report equal to its baseline's apart from timing (`logs/regress-262.log`, `regress-nas.log`).
- Cost (0812): under the earlier load (T1, T2, 23:22-23:37, load
  average 10-15) the option costs 1.11 times the search at 262 tracks
  (2.01 before) and 1.80 at NAS scale (2.00 before); peak memory +0.1
  GiB at NAS scale. After the machine was freed at 00:05 (T4, load
  average 35-42 on 32 threads) 262 tracks gave 1.14 against 2.15, while
  at NAS scale the series drifted by more than the change (1.87 against
  1.91). T5: the default search costs the same CPU in both builds
  (100.05 s against 99.98 s, 12 alternated runs).

### Handoff

1. Builds: `work/bin/s139-start` (`ce14e84`, `gunfinger`
   `a66799e0...`), `work/bin/s139-a` (`38a7a7f`, `gunfinger`
   `11a719df...`, `gunfinger-eval` `dba07d16...`; every check and
   timing ran on it) and `work/bin/s139-b` (`86fda58`, the same code with
   the option's new help text). The scratch probe
   builds (`work/s139/gunfinger-probe*`, `probe*.patch`) are not
   products; the patches are kept for a later measurement.
2. Stores, indexes, clusters and the NAS were only read. Saved indexes
   that `identify` built went to `work/s139/cache` and were deleted at
   the end, with the panel's renders (`work/s139/panel/nas-panel`).
3. Data under `work/s139/`: `probe/`, `pre262/`, `i1/`, `i2/`,
   `t-262/`, `t-nas/`, `t4-262/`, `t4-nas/`, `i3/` (the subset's lists,
   `subset.json` and the saved reports of both builds, on and off);
   scripts `checks.sh`, `i3.sh`, `t4.sh`, `regress.sh`, `render.sh`,
   `compare.sh`, `timing.py`; logs in `logs/` (`logs/failed/`: I3's
   first start and the regression stopped at 23:48, brief D3).
4. Not changed: `gunfinger-eval` (its `--ladder-grid-shifted` still runs
   two separate searches, so the harness's panel runs cost what they
   did); the merge rule; every default.
5. For a later session: the further saving at NAS scale is grouping the
   hits once for both grids (ADR 0027, "Cost"; brief 139, "Not chosen
   tonight (B)"); 0810's counters say it could share another 119 of
   163 thread seconds of a grid's lines. The progress line with the
   option counts the shared first pass only.
6. For the user (decisions queue item 1, updated): the option now costs
   1.11 times the search with 262 tracks and 1.80 at NAS scale (one mix,
   the lighter load), every report checked unchanged.

## Session 147

Figure data for the website, on the night of 2026-12-19 to 2026-12-20,
at 4 CPU threads. Branch `s147-figure-data`, made from
`night-2026-12-19` at `e5301561`, with session 137's registration
commit `fa91108f` merged at the start. Brief `docs/brief-147.md`,
checklist `docs/session-147-checklist.md`, experiments 0880-0883.

- **What was made.** `gunfinger-eval figure-data speed` and
  `figure-data grid` (`crates/gunfinger-eval/src/figure_data.rs`,
  `commands/figures.rs`): exports from the core's public functions and
  both engines' searches; no core or product code changed.
  `scripts/analysis/figure_grid.py` (137's rules replayed),
  `figure_risk.py` (138's material with intervals at each threshold),
  `figure_preview.py` (static previews). Data, formats, sizes, commands
  and the audio excerpt with its attribution:
  `docs/publication/figures/` (README first).
- **Build and runs.** `work/bin/s147-final/gunfinger-eval` (commit
  `df594fca`, SHA-256 `9540bab6...`), `work/s147/run-final.sh` and its
  logs; the evidence of figure 2 `work/s147/final-grid.jsonl`; previews
  `work/s147/preview/` (open from disk). Each export took 1.5 min at 4
  jobs on a shared machine (indicative). `work/s147/grid/explore.jsonl`
  is the screen that found the shared passage (D3).
- **Material.** Development public material only (T10 and B1 of 0820);
  no kept mix or its tracks, no private audio. The figure 1 excerpt is
  CC BY 4.0 (D1); the other plays' files are non-commercial licences,
  so only their data is exported.
- **Reviews.** Code: Codex `gpt-6.2-sol` (high), eight findings, all
  fixed before the final runs (brief D4). Numbers of 0880-0883: Codex
  `gpt-6.2-sol` (high), see the brief.
- **Not run.** `regress`: the change adds a subcommand and touches no
  search code path of either engine.
- **Changes outside the session's own files.** CLAUDE.md item 18, the
  roadmap ("Public DJ-mix datasets and per-second scoring"), status,
  decisions queue item 22. The merge of `fa91108f` brings session 137's
  files as of its registration.

### Questions for the user

1. Whether the website publishes the 20 s audio excerpt
   (`docs/publication/figures/audio/`, CC BY 4.0, attribution beside
   it) and the figure data (decisions queue item 22).
2. Whether T10/2 and its compilation edit (figure 2's shared passage)
   are different edits, as their titles and lengths suggest; nobody has
   listened (also session 140's question 3).

### Handoff

1. The website's author starts at `docs/publication/figures/README.md`;
   the previews show one plain way to draw each file.
2. The invariant engine reports no line membership: the posting marks
   and triplet overlay of figure 1 are approximate (README), the line
   counts exact. A read-only accessor in the core that returns each
   line's hits would make them exact; that is a core change, recorded
   here as a request.
3. Figure 2's population is 0791's seen panel; when session 137's fresh
   panel is scored, `figure_grid.py` can read its score file instead (the
   same `figure` rows) after its report is reviewed.

## Session 141

2026-12-20, 00:19-01:31, branch `s141-public-window-test`
from `night-2026-12-19`, with session 137's registration commit
`fa91108f` merged first and the night branch at `3dea1336` merged after
the scored run. Brief `docs/brief-141.md`, checklist
`docs/session-141-checklist.md`, experiments 0850-0854, recipe
`docs/publication/unmixdb-window-test.md`. Publication work.

### What was done

- 0850 (registration, commit `7eea7db`, before any generated query was
  searched): 702 queries from UnmixDB's open half (117 played excerpts
  as targets, 24 unplayed as surroundings, never indexed), plays of 15,
  20 and 25 s at -3%, cut or 3 s crossfades, one continuous phase per
  recording; searched with `--ladder-evidence` with the targets present
  and with each fold of 23-24 held out; 0790's rules and thresholds.
- 0851: (a) the second grid holds, 559 against 463 (+13.68 points
  [+11.11, +16.24], 117 recordings); (b) 0790's primary favours V3 at
  200 (647; -12.54 [-14.39, -10.54]), almost all at 15 s; (c) placement
  165 of 239 misses (0.690 [0.589, 0.796]): the mechanism holds on
  these data. Held out: nothing named under any rule.
- 0852: recall by phase (15 s cut plays inside two windows: today's
  rule 2 of 54, the second grid 39, V3 47; touching a third window: 51,
  51, 59), the causes by cell, events at IoU 0.30 equal to the
  any-overlap counts, labelled seconds.
- 0853: 0705 rescored at 0741's points by effect, as threshold transfer.
- 0854: three regenerations into empty folders at 6, 3 and 4 jobs, 843
  of 843 digests equal (queries and decoded excerpts).

### Decided this session, open to change

- D1: `external-mixes` serves `--ladder-evidence` (two lines in
  `mixes.rs` and `commands.rs`; with no sink open the search is the old
  call). At the night-branch merge, session 142's `--ladder-second-grid`
  recording in the same closure was kept after it.
- D2-D5: the query geometry of `nas_panel::amid`; seeds 2410 (draws)
  and 2411 (folds); the held-out truth holds no play; 0790's thresholds
  written into the scorer and checked against `work/s137/cost.json`.
- D10: step 5 skipped (the NAS store cannot be added to
  `external-mixes` without harness work; `scan` would build the index
  702 times).
- The evidence bundle (the orchestrating thread's request at 01:00):
  not exported; it needs more than 30 minutes. What it needs, in session
  143's `evidence_bundle.py`: vocabulary values (panel
  `s141-unmixdb-seed-2410`, runs `s141-present` and `s141-held-out`);
  an exporter writing one `excerpt` material row per query
  (`collection` `unmixdb-open`, `public_name` the target, `arm`
  `present` or `absent`, `play_onset_seconds`, `play_seconds`, `join`,
  `speed_percent` -3, `partner_recording` the surroundings, classes `a`
  for the target and `d2` otherwise), opportunity rows for `ladder/g0`
  and `ladder/shift5` of both runs from `work/s141/runs/*/evidence.jsonl`
  (floor 0: the runs keep every detection; timed hits from 40), the
  evidence rows, and a `check` that recomputes 0851's table and (a)-(c)
  with the replay it already has (V3, W2 and Z20 need their definitions
  from `window_rules.py`).
- Reviews: review 1 (Codex `gpt-6.2-sol`, high) of the code and the
  registration, all findings taken (D7); the numbers review (Codex
  `gpt-6.2-sol`, high) of 0851-0854.

### Handoff for the next session

1. Build `work/bin/s141-a/` (session 137's engine code with D1;
   `gunfinger-eval` `985823d7...`) for every scored run. The merged
   branch is `s141-b` (`6587e641...`): `cargo fmt --check` and clippy
   clean, 617 tests of `gunfinger-eval` pass, and `regress
   listening-2026-12-15-linux --strict` under the lock gives every
   report equal to its baseline's apart from timing (720 of 720 sweep
   queries identical; 9:31, `work/s141/logs/regress.log`).
2. Data in `work/s141/` (main checkout): the queries `plays/` (4.1 GB,
   kept for session 143's bundle and a figure; deletable, as the
   generator rebuilds them), the libraries and stores `lib/`, the runs
   `runs/present` and `runs/fold-0`-`fold-4` (reports, evidence, logs),
   `score.json`, `score.txt`, `transfer.json`, `registered.txt`, the
   scripts `generate.sh`, `libraries.sh`, `search.sh`, `score.sh`.
3. Seen now: the 702 generated plays and every rule's result on them.
   UnmixDB's kept half (sets 123, 230, 275) was not touched.
4. For the publication: the figure is recall against phase, one curve
   per rule (`docs/experiments/data/0851-unmixdb-window-plays.json`).
   0790's reading of the fresh private panel (session 137) was not read
   before 0850 was registered.
5. No confident group (d) pair: nothing was named on either arm apart
   from the played targets; nothing needs listening.

## Session 145

On the night of 2026-12-19 to 20, branch `s145-public-mixes-search`
from `night-2026-12-19` at `e5301561`, 6 CPU threads and one NAS slot.
Brief `docs/brief-145.md` (the session file verbatim, decisions
D1-D9), checklist `docs/session-145-checklist.md`, experiments
0870-0874. Registration 0870 committed in `795327cb`, revised after
review 1 and frozen with the scorer in `67c589f3`, before any search.
Times are indicative (shared machine).

- **Code.** `scripts/analysis/public_mixes.py` (`lists`, `score`,
  `times`, `compare`) and `test_public_mixes.py` (20 tests; the refusal
  of kept rows, paths, links, digests and stale corpus files is tested).
  No crate changed; no regression needed.
- **Build and stores.** `work/bin/s145-a` (`e5301561`; `gunfinger`
  `367c4e46...`, `gunfinger-eval` `68ef2159...`). Scratch stores in
  `work/s145/stores/` (ladder, R, P2; digests in D5 and
  `work/s145/store-digests.txt`), 37 files each. The user's stores,
  saved indexes, clusters and the NAS were only read; `identify` ran
  with `--saved-index off` and `XDG_CACHE_HOME` in `work/s145/cache`.
- **Kept material.** No file of B2, B3 or T17 was read beyond the
  manifest's rows: the file lists (`work/s145/lists/`) name B1 and T10
  files only, and the logs under `work/s145/logs/` name paths of the
  scratch corpus and, in the NAS runs, of the collection, never of a
  kept mix. The collection was searched by name for the kept
  tracks (D6): none by artist and title.
- **Reviews.** Codex `gpt-6.2-sol` (high): review 1 of the scorer and
  the registration before any search (findings taken, D7); the numbers
  review of 0871-0874 before the final commit (findings taken: D10). No fallback
  model was needed.
- **Data** (main checkout, `work/s145/`): `corpus/` (copies of the 37
  files and the two mixes, placeholder starts, D2), `positions.json`,
  `runs/public/` (identify JSON), `w/public-*/reports/` (harness
  scans), `nas/reports/` (the collection runs), `score/` (`public.json`,
  `nas.json`, `compare.json`, text versions), `private/` (collection
  paths and the name checks; not for tracked files), `scripts/`
  (`stores.sh`, `map.sh`, `public.sh`, `nas.sh`, `score-public.sh`,
  `score-nas.sh`, `show.py`, `namecheck.py`, `contents_one_file.py`),
  `smoke/` (the format check of D4). To rescore:
  `sh work/s145/scripts/score-public.sh` and `score-nas.sh`.
- **Result.** At the public index (0871) every system names 14 of 15
  positions of B1 and 17 of 18 of T10, in order, with no wrong name;
  `--shifted-windows` and `--under` change nothing. B1 #7 has no
  candidate in any report; T10 #16 only a 6-hit trace during #18. With the collection around (0873) nothing changes,
  and no collection file comes near confidence. Contents (0872): detected
  spans of 46 to 387 s, none under 30 s by the ladder (one each by R
  and P2); T10 faster than its files at every play but #11 (+0.9% to
  +6.5%), B1 mostly unchanged; successive detected spans overlap a
  median 15 s by the ladder (gaps counted as negative overlaps).
- **Harness note.** The harness's own summary lines for these scans
  (for example "2/15 identified, 13 wrong" at NAS scale) are not
  meaningful for a scratch corpus with placeholder starts and an empty
  map (D9); the detections are correct.

### Questions for the user

1. Check the proposed times by ear (0874: about 3-5 h for one
   listener), or annotate without them; a listener independent of the
   proposals is needed if the engines' times are to be tested.
2. B1 #7 (Lasswell, "Get It On Mix") and T10 #16 (Yakoozai, "Caribbean
   Dream (Hyperterminal remix)"): where do they play, and is the page's
   file the version played? By the tracklists' order they fall in the
   only long stretches without a confident play (B1 23:39-26:13, T10
   63:45-69:02).
3. Which file is played at B1 #15 and T10 #2, #13 and #15 (0820's
   question): by hits the first upload at B1 #15 and the release
   pages' files in T10 (0871), to be confirmed by ear.
4. T10 #8's start (23:42 by the ladder, 24:35 by R and P2), T10 #10's
   weak evidence (33 hits per window), and T10 #6's first passage
   (19:03-19:49, under #5).

### Handoff

1. The kept mixes' registered test can reuse `public_mixes.py` with
   the kept mixes added to a new registration; `lists` refuses them
   today by design (constants `DEVELOPMENT` and `KEPT`).
2. These two mixes do not test related versions or short plays (0872,
   0873); the drum and bass mixes B2 and B3 are the kept test's.
3. The harness's ladder at NAS scale took about 7.5 min per mix with
   `--saved-index off`, of which 2.5 to 3.6 min were the scan. A saved
   index of corpus plus collection in a scratch work directory would
   most likely load faster (not measured), but it writes a private
   derived file, which this session avoided.

## Session 137

Brief `docs/brief-137.md` (decisions D1-D11), checklist
`docs/session-137-checklist.md`, experiments 0790-0795, branch
`s137-window-rules` from `base-2026-12-19`. Run unattended on the Linux
machine; the registration commit `fa91108f` is in `work/s137/REGISTERED`.

### What was done

- `--ladder-evidence PATH` (harness only): for each query, both grids'
  searches before any merge; for every second-pass candidate with 40
  hits or more collected near its fitted alignment, the hits with their
  query times and deviations, unrounded. The ladder's path is unchanged
  (`regress listening-2026-12-15-linux --strict` equal apart from
  timing). `Condition::Amid` takes plays in tenths of a second
  (`amid22.1s-cut`).
- `scripts/analysis/window_rules.py` replays the rules (L@g, L+S, L2r,
  W2, V3, V4, A15, S15, Z20), the cost on the shared panels'
  development halves, the panel readings and the registered score;
  `window_rules_continuous.py` computes the continuous start on several
  processes (D11). Tests in `test_window_rules.py`.
- Two reviews (Codex `gpt-6.2-sol`, high) before the registration; all
  findings taken (D6, D7); runs made before review 1's fixes were
  discarded (`work/s137/v1/`). A numbers review (Codex `gpt-6.2-sol`,
  high) of 0793-0795 and these notes: its findings (the integer sweep's
  gain, the ranges of margins and pairs, the fresh search's times, the
  absent arm's controls, L2r's recall stated as close rather than
  equal, d2 described as name-unlinked) were taken before the final
  commit.

### Results

- Replay: 0 of 27,560 saved candidates differ from their search (shared
  panels 2,125, 0712's panel 4,525, fresh panel and session 135's chunks
  20,910).
- Seen (0791-0793): see 0795's table. On 0712's panel, 255 of today's
  264 misses hold 240 hits in fewer than 3 windows; 139 of L+S's 140
  rescues come from the second decision on unchanged evidence. Continuous start: one grid 625.9, two grids 774.0 of 900,
  the integer sweep 625.1 and 774.2.
- Fresh, registered (0794): L+S at 240 2,894 of 4,000 plays of
  11.0-25 s, V3 at 200 3,772; -21.95 points [-22.68, -21.18], favours
  the alternative. D4: 469 of 476 rescues on unchanged evidence (0.985
  [0.974, 0.996]).
- Strangers: on 200 fresh absent recordings the strongest unrelated
  (d2) file is named by every one-search rule at its matched threshold
  but L2r (margins -4 to -10, Z20 -57; L2r +1; L+S +43); on session
  135's 3,000 absent recordings, searched again with the evidence, -22
  to -41 and Z20 -91 (L+S +12).

### Handoff

1. Builds: `work/bin/s137-c/gunfinger-eval` (`8b025300...`; ran every
   scored search; the code of `bce17c83` apart from formatting) and
   `work/bin/s137-d/gunfinger-eval` (`1b9e9ec8...`; the final code; ran
   the regression). `s137-a` and `s137-b` were superseded and deleted.
2. Data under `work/s137/` (main checkout): evidence
   (`shared/`, `seen/`, `fresh/`, `s135/lines/`, `evidence*.jsonl`),
   reports, `cost.json`, `seen-score.json`, `fresh-score.json` (and
   `-trial`), `seen-continuous.json`, `fresh-continuous.json`,
   `s135-c1..c6-score.json`, `registered.txt` (SHA-256s), the scripts
   (`run.sh`, `fresh.sh`, `score-fresh.sh` and its registered copy,
   `figure.py`) and `logs/`. Renders were deleted at the end; the panel
   files remain in `panels/` (never committed).
3. Exposed: the 600 clusters of `work/s137/panels/s137-panel-seed-2360.json`
   (400 present, 200 absent; the present arm's surroundings come from
   the absent arm), for the next ledger merge. `unused-200-120-seed-2360.json`
   was drawn and never rendered. 0712's panel and session 135's chunks
   were exposed before.
4. Unresolved pairs named by some rule, for listening (none heard):
   fresh absent arm, Unknown Artist - Boom Bye Bye as Fellowship -
   Desperate Measures (2000 scene rip; 171-204 hits) and Stranjah -
   Redemption as its VIP; fresh present arm, Chubrub (Buunshin Remix) as
   an upload titled Chubrub, The Dominion - In The Mood (Mix 1) as Mix 3,
   and under Z20 at 114 Undercover Business - Opera for I Bless The Day;
   0712's relatives arm under V3 at 200, the five pairs (four played recordings) listed in 0793.
5. Not done: the placement-aware shared-passage test for any rule; the
   W2 at 240 reading is beside, not registered (0795).
6. Other sessions' results cited as theirs: session 141 (UnmixDB,
   0850-0852), session 147 (0882), session 148 (V3 as an `identify`
   option).

## Session 148

On the night of 2026-12-19 to 20, branch `s148-window-vote` from
`night-2026-12-19` at `e64e1ced`, a NAS slot and 4-6 CPU threads.
Brief `docs/brief-148.md` (the session file, decisions D1-D12),
checklist `docs/session-148-checklist.md`, experiments 0900-0909, ADR
0028 (proposed). Paused about 02:05-03:30 by the usage limit. Times are
indicative (shared machine).

- **Code.** `search::Options::window_rule` and `refine::overlapping`
  (the second pass counts each candidate's hits on the grid 5 s later
  alone and on both grids together), `confidence::WindowRule` and
  `Overlapping` (rules `shifted`, `two-windows`, `overlapping` at 200 or
  242), `identify --window-rule shifted|two-windows|overlapping`
  (product; `overlapping` is 242), the harness's global `--window-rule
  shifted-240|two-windows-240|overlapping-200|overlapping-242` (panel,
  pieces, scan, shared and identify-like paths; refused by recall, sweep,
  calibrate, robust, baseline, regress, with `--ladder-second-grid` or
  `--ladder-evidence`, and by `invariant-nas` without a ladder index).
  Reports carry `overlapping: {windows, hits, shifted_windows,
  shifted_hits}` per detection (the harness also the rule's name; reports
  of the first option `--overlapping-windows` still read as V3 at 200).
  Scorer `scripts/analysis/window_vote.py` (`select`, `plays`,
  `strangers`, `strangers-replay`, `replay-at`, `passage`,
  `product-check`, `devmix`, `shared`), tests `test_window_vote.py`.
  Defaults and thresholds unchanged.
- **Commits.** `e92bb4de` (the first option, review 1), `cd4a6e95`
  (registration 0900, review 2), `c1e1ace3` (0903: the strangers' bar
  fails), `2d7cd283` (`--window-rule`, amendment 0904, review 3; 0902),
  then the results and this handoff.
- **Builds** (`work/bin/`): `s148-base` (`e64e1ced`), `s148-a`
  (`e92bb4de`), `s148-b` (`2d7cd283`); `commit.txt` holds the commit
  (and for a and b the binaries' SHA-256).
- **Reviews.** Codex `gpt-6.2-sol` (high): review 1 (the option), review
  2 (scorer and registration), review 3 (the three rules: the harness's
  value names, V3 above 240 dropping today's detections, the product
  check's coverage), and the numbers review of 0901-0909; findings taken
  (D5, D9, D13). No fallback model was needed.
- **Data** (main checkout, `work/s148/`): `panels/` (the strangers'
  selection and panels), `seen/` (0712's plays with s148-a),
  `strangers/` and `strangers-b/`, `wv-*` (the shared panels with
  s148-b), `cost-a/`, `cost-b/`, `devnas-b/`, `identity-s148-{a,b}/`,
  `scoring/` (every scored output), `logs/`, the run scripts and
  `registered.txt` (their digests at each registration). To rescore the
  shared panels: `sh work/s148/score-shared.sh`.
- **Result.** V3 at 200 in the product (0902) gives 137's replay on all
  900 plays, but names files beyond today's rule on 6 of 3,000 absent
  recordings (0903: the registered bar fails; none is named from 242).
  Of the three one-search rules (0904-0908), `shifted` (L2r at 240)
  passes the shared panels' bars (175 wrong pairs; today 169, the second
  grid 179), names nothing on the absent recordings, finds the second
  grid's plays (778 and 2,897 against 776 and 2,894) and costs what
  today's search costs at NAS scale (the second grid 1.66-1.76 times).
  `two-windows` and `overlapping` (242) give identical shared-panel
  counts, 204 wrong pairs with 4 passages of 10 s newly wrong (N1 and N3
  fail), and find 891 and 3,642-3,643 plays. The product's counts equal
  the replay on 242 control queries (0906). Off is byte-identical, and
  both regressions pass (0901).

### Questions for the user

1. Take `--window-rule shifted` (ADR 0028) instead of `--shifted-windows`
   (ADR 0027) as the opt-in answer to short plays (decisions queue item
   1)? Both are on unmerged branches; this branch holds both.
2. Keep `two-windows` and `overlapping` in the code as research values,
   or remove them before a merge?

## Session 146

2026-12-20, night, unattended; branch `s146-ladder-ablation` from
`night-2026-12-19` (`e64e1ced`). Brief `docs/brief-146.md` (D1-D14),
checklist `docs/session-146-checklist.md`. Experiments 0890
(registration, commit `298cf571`), 0891 (plays found), 0892 (wrong
names, CPU), 0893 (against the adopting experiments). Reviews: Codex
`gpt-6.2-sol` (high) of the harness options, the scorer and the
registration (D8); the numbers review of 0891-0893, same model.
Everything stopped from about 02:05 to 03:30 (the usage limit; D9).

### State

- **Builds.** `work/bin/s146-a/gunfinger-eval` (SHA-256 `8ae66eef...`),
  built at the registration's code; the commit after it changes only
  two tests' initialisers. Harness only: `--ladder original` (the
  turntable rung at speed 1.000 alone; the report records its rungs)
  and `--first-pass-only` (the default without its second pass: same
  index view, links and set-aside, judged at `Pass::Ladder`'s 200 in 3).
  The panel report now records the matcher's rule (`matching.rule()`,
  unchanged for the default) and the rungs when `--ladder` is not
  `both`. No store, saved index or cluster file was written. Defaults
  unchanged; fmt, clippy and the 622 tests of `gunfinger-eval` green.
- **Ledger.** `work/s146/ledger/` (session 109's `query_ledger.py
  ledger`, 9,088 clusters with session 137's panels). The panels
  `work/s146/panels/s146-seed-2460-b{1,2,3}-*.json` expose 180 present
  and 120 absent clusters (blocks 1-2 searched, block 3 drawn and
  rendered but never searched; all 300 count as exposed) and 40 seen
  relatives. The pilot `work/s146/pilot/panels/` uses seen clusters only.
- **Data.** Reports in `work/s146/runs/<arm>/`, the default's evidence
  `work/s146/runs/default/evidence-*.jsonl`, renders
  `work/s146/runs/renders/` (1.5 GB, kept for the merging session to
  delete or reuse), calibration `work/s146/calibration.json`, score
  `work/s146/score.json`, the alternating series `work/s146/timing/`.

### Findings no experiment holds

- On the shared panels' development halves the window condition makes
  no difference to related versions named: hits alone at 241 names 105,
  the default at 240 names 105 (0890's calibration).
- The default's runs ran about 1.6 times slower than the pilot under
  the night's load (51-60 min a block at 5 jobs).

### Questions for the user

1. The default's 14 group (d) pairs on the seen relatives (0892), most
   of them relatives by session 86's measured passages and several
   probably other copies of one recording: The New Nexus - Temperature
   Rising (two files); Ram Trilogy - Titan (two rips); Reverb - Juice
   (two folders); Militia - Brainwash (two files); Facs & Scythe -
   Cloned You (opus and m4a); Gremlinz & Aspect - Kilo VIP against two
   files of Kilo; Concord Dawn - Morning Light against its ChaseR
   Bootleg; Dose, Menace & Trei - Valium Express against its VIP;
   Rregula - Eyes Turn Black against its remaster; Serum - Look Sharp
   against its VIP; Aphrodite - All Over Me (radio edit against the
   white label); E-Z Rollers - Science Funktion (two files); E-Z
   Rollers - Walk This Land (full length against the edit). Which are
   the same recording, which related versions?
2. Whether the publication's ablation should add the set-aside of
   common hashes (an option that empties the cut) and real double drops
   for `--under` (0893).

### Handoff

1. Block 3 (`work/s146/block.sh 3 5`, about 70 min at 5 jobs and
   one NAS slot) would raise the present arm to 180 recordings; its
   renders exist. Score with `work/s146/score.sh 1 2 3`; that is a new
   reading, not the registered one.
2. The absent arm (80 recordings) is too small to show any rule's
   protection: no arm names anything there. A test of the window
   condition's protection needs session 135's style of absent panel
   (thousands of recordings) under hits alone at 241.
3. The ladder's cost by part: key lock 1.75 times the turntable ladder,
   second pass nothing measurable, the second grid 1.80 times (0812).

4. `regress listening-2026-12-15-linux --strict` with build `s146-a`
   (05:39, under the shared lock): every report equal to its baseline's
   apart from timing; 720 of 720 sweep queries identical
   (`work/s146/logs/regress-262.log`).

## Session 150

2026-12-20, 05:40-08:30, branch `s150-paper-draft` (from
`night-2026-12-19`; the night branch merged again at 06:05 for session
146). A writing session: no code beyond the short checker, no search, no
new experiment (0910-0919 unused). Brief `docs/brief-150.md`.

- **Deliverables** (`docs/publication/paper/`): `claims.md` (every claim
  of the paper with its kind of support, files, material, interval,
  falsifier, the referee's likely objection and a status: 16 ready, 5
  need one more experiment, 4 dropped), `draft.md` (the paper for an
  ISMIR full paper, about 4,500 words of text, two tables, three figures
  named by their data files), `open-questions.md` (ranked experiments,
  text, rights, the venue), `check.md` and `check_numbers.py` (the number
  check).
- **The argument as drafted.** (1) Short plays are lost to the placement
  of the windows with the evidence in hand: 1,225 of 1,582 fresh misses
  hold 240 hits in under 3 windows (0794), placement 0.690 [0.589, 0.796]
  of public misses (0851), and a second decision on the same hits makes
  0.985 [0.974, 0.996] of the second search's rescues (0794). (2) Rules
  matched in related versions on the shared panels are not matched in
  risk: the one-search rules find 22 points more fresh short plays
  (0794) but name unrelated files on absent recordings (0793, 0794,
  0903) and related versions on 10 s shared passages (0905). Session
  146's ablation (0893, no protection from the window condition on its
  panel) is printed beside 0905, as the orchestrating thread asked. (3)
  The engine comparison at equal risk (0741, 0802) is a retrospective
  secondary result; UnmixDB at transferred thresholds (0853); the two
  public mixes descriptive (0871-0873).
- **Checks.** `evidence_bundle.py check` 241 of 241 (`work/s150/bundle-check.txt`);
  `check_numbers.py` on the final draft: `work/s150/number-check.txt`
  (main checkout).
- **The three largest holes** (open-questions.md, items 1-3): the second
  point rests on seen shared-passage panels and seen absent recordings
  (a fresh registered test is needed); no real mix with short plays
  (the user's material and listening); the registered fresh panel is
  not in the evidence bundle (session 151's export).
- **Venue.** One ISMIR full paper on the mechanism and the comparison
  lesson, then a TISMIR benchmark paper; a short ISMIR paper on the
  mechanism alone if the fresh shared-passage test cannot run first.
- **Review.** Codex `gpt-6.2-sol` (high) as an ISMIR referee, read-only,
  on `19d76684` and `3d5bbc48`. Six major findings, all taken
  (`docs/publication/paper/check.md`, section 3): the headline had joined
  different rule settings (the matched overlapping-window rule at 200
  for plays and absent files; the rules at 240 and 242 for the shared
  passages, where 200 was never run); registration before the search
  and before rescoring are now told apart, with 0712's 5 s silence lead;
  "unrelated" became "unresolved without a name link"; the engine
  comparison gives its achieved rates and the second matched point; the
  bundle is "prepared, release pending" with its gaps; detected spans no
  longer stand for the absence of short plays. No fallback model was
  needed.
- **For the next session on the paper.** The draft is longer than an
  ISMIR paper (open-questions.md, "Text"); the figures are named, not
  drawn; the reviewer's point that the errors in Section 5.3 (b) are at
  other thresholds than the matched plays is the reason for
  open-questions item 1 (c).

## Session 144

2026-12-20, branch `s144-gap-key-lock` (from `night-2026-12-19` at
`e64e1ce`, which holds session 139's shared first pass). Brief
`docs/brief-144.md`, checklist `docs/session-144-checklist.md`,
experiments 0860-0864, ADR 0029 (proposed). A product session: key lock
searched only where the turntable ladder finds nothing confident, as an
option of `identify`.

### What was built

- Core: `gap_search.rs` (new): session 84's stretches moved from the
  harness unchanged (`stretches`, 10 s, padded 10 s); `GapJoin::{Hits,
  ConfidentFirst}`; `over_gaps`; `search_key_lock_over_gaps_with_progress`
  (the product's search, both grids with `--shifted-windows`, each
  grid joined then merged by `merged_grids`) and
  `search_key_lock_over_gaps` (for `--under`, dropped detections
  covering no time). `search.rs`: `suppressed_in_order` split out of
  `joined`, `search_each_grid_with_progress` split out of
  `search_both_grids_with_progress` (the same code paths).
- CLI: `--playback gaps` (`playback.rs`; `explain` searches both
  ladders for it), `identify.rs`, `under.rs`, the report's
  `search.key_lock_over_gaps` (`report.rs`), help text, README.
- Harness: `gap_search.rs` calls the core; `--gap-join hits|confident-first`
  (default `hits`; 0862's Gh reproduces 0293's counts).
- Tests: the core's stretches and joins (ties, 0293's case, the shifted
  composition), saved-report invalidation, an end-to-end key-locked play
  in a gap with and without `--shifted-windows`.
- Review: Codex `gpt-6.2-sol` (high), once before the code commit
  `13ceabb`: nine findings, all taken (brief D8), among them the grids
  joined apart under `--shifted-windows` and dropped residual
  detections in `--under`. The numbers review of the experiment files
  is in "Decisions" of the brief. No fallback model was needed.

### Results (0861-0864)

- Off (0861): `identify` byte-identical to the base build (19 files at
  262 tracks, 3 at NAS scale); both regressions equal their baselines
  apart from timing.
- Generated key-locked mixes (0862): fresh seed 1441, 110 and 109 of 117
  key-locked plays (both 113); seed 2026, 98 and 95 of 109 (both 99;
  session 84's join 97 and 94); every turntable play kept, 1-2 gained
  per condition; no wrong confident answer new. Losses: returning plays joined to
  their own earlier play, and plays cut to 2 windows at a stretch's edge.
- Robust and the protocol (0863): both's confident answers query for
  query; all confident plays kept, with some evidence and detections
  below the confident tier changed.
- Development mixes at NAS scale (0864): every confident play kept, the
  gaps unchanged; CPU 0.57-0.59 and wall 0.60-0.63 of both's (load
  29-40); with `--shifted-windows` the same plays as without it in both
  arms, CPU 0.53-0.59 of both's (one run each).

### Handoff

1. Builds: `work/bin/s144-start` (`e64e1ce`, `gunfinger` `f3412cea...`),
   `work/bin/s144-a` (`13ceabb`, `gunfinger` `79a36167...`,
   `gunfinger-eval` `5b883356...`); every scored run used `s144-a`.
   `work/bin/s144-b` (`e765aa9`, `gunfinger` `70520ce6...`, the
   verbose fix of item 5) and `work/bin/s144-c` (the merge `611f3e5`
   with session 148, `gunfinger` `0921c795...`, `gunfinger-eval`
   `2f494dac...`) are kept; `s144-c` is the branch's final build.
   `s144-start`, `s144-a` and `s144-night` (`4803a49`, used only for
   the identity check after the merge) were deleted.
2. Stores, indexes, clusters and the NAS were only read. The scratch
   work directory `work/s144/w` (reports of every harness arm) and the
   identify outputs `work/s144/out/` are kept; the saved indexes that
   `identify` built in `work/s144/cache` and the renders were deleted.
3. `mixes --seed <new seed>` writes the seed's held-out panel to the
   checkout's `docs/panels/` (here `sweep-seed-1441.json`, moved to
   `work/s144/panels/`); while such a file is there, every
   `regress --strict` fails on the panels digest (brief D12).
4. ADR 0029: drafted as 0028, renumbered when session 148's ADR 0028
   (windows every 5 s on one search) was merged first.
5. `--verbose` printed "-0.0 s" for a mix without stretches (an empty
   sum of floats) in `s144-a`; fixed after the scored runs in `s144-b`
   (a fold from 0.0), which changes no report; `s144-b`'s
   `gunfinger-eval` is byte-identical to `s144-a`'s. The 262-track
   regression with `s144-b` passed (brief D13).
6. After the merge (brief D15, 0861): with the option off, `s144-c`
   gives files byte-identical to `s144-night`'s (18 of 18), and both
   regressions `--strict` with `s144-c` give reports equal to their
   baselines' apart from timing.

### Questions this leaves for us

- Decisions queue item 9: `gaps` as the default (recommendation: not
  yet; keep `both`, offer `gaps`).
- A real CDJ set with master tempo to search; none is in the corpus.

## Session 152

2026-12-20, branch `s152-bundle-fresh` (from `night-2026-12-19`).
Brief `docs/brief-152.md`, checklist `docs/session-152-checklist.md`;
experiments 0930-0934; `scripts/analysis/evidence_bundle.py` and its
tests, `docs/publication/` (README, schema, `paper/check_numbers.py`,
`paper/check.md`, `paper/open-questions.md`). Nothing searched or
rendered, nothing read from the NAS, no crate changed.

**Handoff.**
- The bundle: `work/release/2026-12-20-b/` (untracked, not released),
  237.2 MB, manifest SHA-256 in `work/s152/MANIFEST-SHA256`; session
  143's content plus runs `s137-fresh`, `s137-s135`, `s141-present`,
  `s141-held-out`; session 143's key, so identifiers join
  `2026-12-20`. Its public part `2026-12-20-b-public` (9.7 MB). The
  `.gz` tables are now written with a zero header time, so a re-export
  gives the same digests (two exports of the public part did; the three
  exports of the whole bundle have identical decompressed tables, by
  `cmp` during the session; the earlier exports were then deleted, D8).
- The check: `work/s152/check.txt`, `check.json`; the public check from
  an empty directory `work/s152/empty-check.txt`; the mutation runs
  `work/s152/mutation-1.txt`, `mutation-2.txt` (`mutate.py`); the
  disclosure measure `work/s152/disclosure.json`; the draft's number
  check `work/s152/number-check.txt`.
- New commands: `export-public` (the public part from a plays file and
  runs, any key, no private file), `public` (the public rows of a bundle),
  `check --public`, `disclosure`.
- Reviews: code by Codex `gpt-6.2-sol` (high), six findings, five taken
  and one recorded as a limit (brief, D7); the experiment files' numbers
  by the same model: 11 corrections (fold sizes, condition names, times
  and memory, the 11 s cell of 0932, session 143's 6,650 timed
  candidates, the recordings timed hits cover, a citation) and three
  qualifications, all taken; no fallback model was needed.

**Findings that no experiment holds.**
- Session 137's and session 141's scorers ported to the bundle agree
  with the originals on every published count; the classes of
  `risk_curves.classify` give 0794's and 0906's (d) and d2 values on
  these data, although class `f` hides a name link (D7, item 3).
- 0794's published intervals cannot be reproduced from any bundle whose
  identifiers are keyed: they resample private cluster keys in sorted
  order. A scorer that sorts units by keyed identifiers would make later
  intervals reproducible; the bundle's own values are printed by the
  check (0931).

**Open.** Queue item 21 (the release; now also the timed hits'
disclosure, 0933). Not covered: 0741's tables, 0802's intervals, 0794's
continuous start (its evidence is in the bundle; not run for time),
0793's values after session 135's two explained pairs.

## Session 151

2026-12-20, 05:58-07:30, branch `s151-window-rules-fresh` (from
`night-2026-12-19` at `dcc95fff`). Brief `docs/brief-151.md`, checklist
`docs/session-151-checklist.md`, experiments 0920-0923, scorer
`scripts/analysis/fresh_strangers.py` with tests. No change to any
crate; build `work/bin/s151-a/` is the base's code.

- **Result** (0921, registered in 0920 at `aed46f13` before any query
  was searched). On 3,000 absent recordings new to the ledger (3,000
  control excerpts, 996 blends), recordings on which a file of group
  (c), (d1) or (d2) is named beyond today's rule: second search 2 (95%
  bound 0.21%), `shifted` 0 (0.10%), two windows 0 (0.10%), overlapping at 200
  3 (0.26%; one (d2), 9 hits over), overlapping at 242 1 (a remaster,
  243 distinct hits). Reading S (shifted no more than the second
  search) holds; reading O (overlapping at 200 more than the second
  search) holds by 3 against 2. Blends: only overlapping at 200 names a
  group file (2 blends containing SUV - Parklands name a second copy of it). Product
  check (0922): 217 queries, identical first grids, no file differs,
  every rule's confident files agree. Outcome for item 1 and the paper
  in 0923.
- **Dropped.** The shared-material arm (D1): no sound panel of new
  related pairs could be designed, piloted and reviewed before the
  registration. Review 1 found 79 candidate pairs new to the ledger in
  session 86's saved alignments (`work/s86/`), a start for the session
  that builds it; their passages are the engine's own answer.
- **Ledger.** `work/s151/ledger/` (`query_ledger.py ledger` at 06:00,
  9,388 clusters, SHA-256 `bed5e3be...`; it adds sessions 137, 146 and
  148's panels to 0510's copy). Exposed by this session: the 3,000
  clusters of `work/s151/panels/s151-panel-seed-2511-c{1..6}-*.json`
  (blend partners are panel recordings), all searched; the product
  check's panels in `work/s151/check/panels/` reuse them. The pilot used
  session 135's seen pilot (seed 2350).
- **Data** (main checkout, `work/s151/`): reports and evidence in `w/`
  (renders deleted), `score.json` (`d627c7c5...`), `check.json`
  (`ef53bd55...`), `dev-s135-score.json` (the scorer on session 135's
  panel, seen), `K`, `replay-check.txt`, `logs/`, `table.py` (formatting
  only). The run scripts are committed in
  `docs/experiments/data/0920-run-scripts/`.
- **For listening** (an agent's reading of names; none heard): Liftin
  Spirits - Cup A Cha as UFO (Ray Keith) - Untitled (Volume 4 - B side)
  (overlapping at 200 only); Kryptic Minds - The Truth as another channel's
  upload of The Truth (its name carries the label's catalogue name) and
  as its 2021 remaster; Andy Skopes - Jah Jah Man VIP as
  Jah Jah Man; Bug Kann - Made In Two Minutes (New Class A Remix) as the
  New Class A Edit (second search only); SUV - Parklands as a second
  copy (on control, and on the blends of Ricky Force - Make Ya Move with
  SUV and of SUV with Isotop & Kaiza - The Kernel); Loxy & Resound - The Story as Storyboard; Trust feat. Mental
  Sharp - P.H.I.L.L.Y (VIP) as the original; Audio & Illusive - Vader as
  another copy; Dom & Roland - The Storm as its remix.
- **Reviews.** Codex `gpt-6.2-sol` (high): review 1 of the registration
  and scorer (all findings taken, brief D6) and the numbers review of
  0920-0923 before the final commit (all findings taken, brief D7).
- **Handoff.** Not done: a shared-passage panel on new related pairs; a
  present arm (plays) registered for `shifted`; the validation halves
  (the user's release). Claims B2, B3 and N2 and open questions 1 and 8
  are updated; `draft.md` gained one sentence on what is registered and
  what stays exploratory.

## Session 154

2026-12-20, branch `s154-paper-second-draft` (from `night-2026-12-19`
at `40ca6ef3`). Brief `docs/brief-154.md`, checklist
`docs/session-154-checklist.md`. Files: `docs/publication/paper/`
(`draft.md`, `claims.md`, `open-questions.md`, `check.md`, the new
`figures/`) and `docs/publication/findings.md`. No experiment numbers
used, nothing searched, no Rust or crate changed.

**Handoff.**
- The draft: 5,451 words of prose to 4,067 (three tables, two figures;
  `check.md`, section 5, by section). The counting script is
  `work/s154/wc.py` in the main checkout.
- **Session 153's result goes into two marked places** of `draft.md`:
  the sentence before Table 3 and Table 3's last row, both with a
  `PENDING 0940 and up` comment. The abstract's shared-passage clause
  and the conclusion's second sentence depend on it too; if 0940 shows
  no excess wrong versions by placement on new material, those narrow
  to the absent recordings.
- Figures: `docs/publication/paper/figures/draw.py` (matplotlib 3.11.2,
  Python 3.15.3, in `work/s154/venv`, not installed system-wide), run
  with `--bundle-check work/s152/check.json`; it writes
  `figure-1-phase.svg`, `figure-2-risk.svg` and
  `figure-2-points.json`, and `--view DIR` writes PNG copies.
- The number check: `work/s154/number-check.txt` (430 numbers, 0
  missing, 157 equal to a recomputed value).
- Review: Codex `gpt-6.2-sol` (high), read-only, nine findings, all
  taken (brief, D4); no fallback model was needed.

**Findings that no experiment holds.**
- Figure 1's fresh curves show the second search and the shifted
  decision overlapping at every phase of 15 and 20 s plays, and the
  three-window rule at 0 for 15 s plays starting in the first 5 s of a
  window; the public curves follow the same shape with 14-34 plays a
  point.
- The related-version counts of session 137's rules (0792's
  `work/s137/cost.json`) are in no committed data file; a figure or a
  supplement that plots them needs that file committed as data.

**Open.** 0940's result into the draft; the listening pack and real
mixes (the user); the related work read at the source; the bundle's
release form (queue item 21).

## Session 153

2026-12-20, 07:01-08:55, branch `s153-relatives-by-placement` (from
`night-2026-12-19` at `40ca6ef3`). Brief `docs/brief-153.md`, checklist
`docs/session-153-checklist.md`, experiments 0940-0942, scorer
`scripts/analysis/relatives_by_placement.py` with tests. No change to
any crate; build `work/bin/s153-a/` is the base's code.

- **Result** (0941, registered in 0940 at `87253182` before any query
  was searched). 1,400 recordings new to the ledger, each with an indexed
  file of another cluster with the same artist and title keys (the
  frozen snapshot relates no new recording: D1); 4,200 plays per arm.
  Present arm, plays found: today 1,927, second search 2,624, `shifted`
  2,623, two windows 3,918, overlapping 200 4,023, overlapping 242
  3,919; plays newly wrong over today: 0 for every rule. Absent arm,
  plays with a relative named newly over today: second search 0,
  `shifted` 1, two windows 1, overlapping 200 3, overlapping 242 1. All
  four readings not tested (floor of 5 recordings not reached); 0905
  neither repeated nor refuted. Product check on 600 plays holds.
  Outcome for item 1 and the paper's rows B2, B3, N2 (text to fold in)
  in 0942.
- **Ledger.** `work/s153/ledger/` (`query_ledger.py ledger` at 07:05,
  12,388 clusters). Exposed by this session: the 1,400 played clusters
  of `work/s153/panels/s153-panel-seed-1532-c{1..7}-*.json` (all
  searched), their 1,400 surroundings and 1,898 relative clusters,
  written for the next ledger into
  `work/s153/panels/s153-ledger-extension.json` (the ledger reads
  excerpts' assets and relations, not partners). The ledger does not
  record detected files: four played files (Trust - P.H.I.L.L.Y,
  Stranjah - Redemption VIP, SUV - Parklands, Audio & Illusive - Vader)
  appear by name among files sessions 137 and 151 saw detected. A
  question for the ledger's owner: whether detected files should count
  as exposed. The pilot used 30 clusters exposed only by NAS panels
  (seed 1530, `work/s153/pilot/`).
- **Data** (main checkout, `work/s153/`): reports and evidence in `w/`
  (renders deleted), `score.json` (`c5c42bb0...`), `panel-check.json`
  (`c151683a...`), `K`, `replay-check.txt`, `logs/`, `table.py`
  (formatting only), `panels-v1/` (the first draw, replaced before
  registration, D9). Run scripts committed in
  `docs/experiments/data/0940-run-scripts/`.
- **For listening** (an agent's reading of names; none heard): Royce &
  Freesteppa - Galactica as the Zeal & Litta VIP (named by the one-search
  rules, not by today's rule or the second search); Death In Vegas -
  Rocco (DRVRSLZ Edit) as the Sing For A Drink Mix (newly by overlapping
  at 200 on a 10 s play); Trust - P.H.I.L.L.Y as the VIP (today's rule
  names the VIP and not the played recording on one 20 s play); Noisia -
  Deception VIP as Deception; Stranjah - Redemption VIP as Redemption;
  War - Heat as its VIP. `same-name` pairs (possibly the same audio in
  two clusters): SUV - Parklands, Audio & Illusive - Vader, Kosheen -
  Yes Men (Decoder Remix), Krust - Bad Intentions, Krust - Freak Show,
  Twisted Anger - Judder as Judder Dub.
- **Reviews.** Codex `gpt-6.2-sol` (high): review 1 of the registration
  and scorer (two high, four medium findings, all taken before
  registration, D9) and the numbers review of 0941-0942 before the
  final commit (D12).
- **Handoff.** Not done: a shared-passage panel of passages known to be
  shared (random passages reach a relative on 6 of 1,400 recordings);
  the validation halves stay the user's release. The paper's rows B2,
  B3, N2 and one draft sentence are in 0942 for the orchestrating
  thread; `docs/publication/paper/` is untouched (session 154 owns it).

## The night of 2026-12-19

The orchestrating thread's handoff (2026-12-20, 09:00).

- **Where the work is.** Branch `night-2026-12-19` (worktree
  `~/.t3/worktrees/gunfinger/night-2026-12-19`): `base-2026-12-19`
  (master with `s136-product-second-grid`) plus sessions 137-155,
  merged as they finished; 149 was planned as a merging session and not
  needed. Master is unchanged since `bc7853d4`. Nothing is pushed.
- **Checks.** `work/night-2026-12-19/final-check.sh b` on `18ab7cb3`
  (sessions 137-150): `scripts/check.sh` exit 0, both strict regressions
  equal to their baselines apart from timing. Sessions 151-155 changed
  no Rust; on the head the Python tests (499) and `cargo fmt --check`
  pass, and the paper's number check finds its 439 numbers. Audit of
  `master..night-2026-12-19`: every commit by the user's identity, no
  attribution lines, no em dash added, nothing under `corpus/`, `work/`,
  the verdict files, manifests or panels.
- **Merges that needed judgment.** Sessions 146 and 148 each added a
  matching option to the harness (`--first-pass-only`, `--window-rule`):
  both kept, exclusive of each other, and a report's rule is the window
  rule's or the judging pass's. Sessions 143 and 147 each opened a
  decisions queue item 21: 147's is 22. Session 144 merged 148 itself
  and showed its option off byte-identical on the merged build.
- **What ran when.** Seven threads from 21:40 used up the usage limit by
  about 02:05; every session stood still until 03:30 while runs in tmux
  went on. From then at most three sessions at once, as the user asked.
- **Builds.** `work/bin/night-b/` is the branch at `18ab7cb3`
  (`COMMIT` beside the binaries).
- **Evidence and data outside the repository.** The bundle
  `work/release/2026-12-20-b/` (237 MB, with its public part beside it;
  not released), its key `work/s143/bundle-key.txt` (never to be
  committed), session 137's evidence `work/s137/`, the public mixes
  `work/datasets/public-mixes/` (the kept ones undecoded), the figures'
  previews `work/s147/preview/`.
- **The ledger.** Session 153's rebuild, `work/s153/ledger/ledger.json`
  (12,388 clusters), does not yet hold 153's own 1,400 recordings; its
  surroundings and relatives are in
  `work/s153/panels/s153-ledger-extension.json`. Session 153 asks
  whether files that were only detected, not played, should count as
  used: open.
- **Open for the next sessions.** A registered test of wrong versions on
  passages known to be shared (the paper's open question 1; needs the
  validation halves or a new design); the bundle's release form (item
  21); 0794's continuous grid start in the bundle check; an anonymised
  supplement if the paper goes to a double-blind venue; the related
  work's unread sources.

## Session 155

2026-12-20, 08:51-09:55, branch `s155-two-windows-threshold` (from
`night-2026-12-19` at `05db48ec`). Brief `docs/brief-155.md`, checklist
`docs/session-155-checklist.md`, experiments 0960-0962, scorer
`scripts/analysis/two_window_threshold.py` with tests. No search, no
render, no build, no Rust change; no NAS read.

- **Result** (exploratory; H read on seen panels). The rule "today's
  rule (or `shifted`), or H first-grid hits in 2 windows" replayed for
  H = 240-600 in steps of 20, through each session's own scorer. At 240
  the replay reproduces 0905 (204 wrong pairs, 4 passages newly wrong),
  0908 (3,643), 0921 (0) and 0941 (3,918; 1,134 / 1,388 / 1,396; 0
  newly wrong). Both forms meet 0831's bars on both development halves
  from H = 380 on the sampled grid (from 361, by the numbers review's check); below, the fire-6 10 s cut stays newly wrong (N1).
  "`shifted` or 380": 175 wrong pairs (as `shifted`); 153's plays 3,004
  against `shifted`'s 2,623 (10 s 252 against 0); 137's 3,124 against
  2,897; nothing beyond today's rule on either absent panel.
- **The distributions overlap.** Wrong files on the shared 10 s cuts:
  845 result-file pairs, median 62 hits, 95% below 166, but the 26 at
  240 or more hold 299-360. True 10 s plays (153): median 306, 75% at
  356 or fewer; 252 of 1,400 hold 380 or more.
- **For item 1 and ADR 0028.** A two-window clause at a higher threshold
  is not worth a registered test of its own: the fresh panels are spent
  for 380, and only the validation halves (or a new panel of measured
  shared passages) remain; if the user releases
  them for `shifted`, register "`shifted` or 380" beside it. Paragraphs
  added to decisions queue item 1, ADR 0028's "What is missing" and the
  roadmap. No default or option changes.
- **Reviews.** Review 1 (Codex `gpt-6.2-sol`, high: the script passed
  150 lines): two small points taken (distribution unit, the shared
  replay's completeness checks), replay run again (D5). Numbers review (the same model, high): no
  count wrong; its wording points taken (D6).
- **Data.** `work/s155/replay.json` (log `replay.log`, `exit 0`); the
  curve `docs/experiments/data/0961-two-window-threshold-curve.json`.
- **Handoff.** Nothing running; nothing to delete. Times are indicative
  (shared machine).

## Session 156

2026-12-20, daytime, branch `s156-window-rule-decided` (from master at
`bba93940`). Brief `docs/brief-156.md` (the cut, D1-D6), checklist
`docs/session-156-checklist.md`, experiments 0970-0971. Code commit
`7f69ed23`; 8 CPU threads, one NAS slot.

- **What left the product.** `identify --shifted-windows` and its
  branch under `--playback gaps`; the values `two-windows` and
  `overlapping` of `identify --window-rule`, which keeps `shifted` under
  its approved name (D1). Clap rejects each removed option as an
  unknown argument or invalid value; no alias. A report saved with the
  removed option keeps `search.second_grid`, which the product reads so
  that `--save-dir` searches it again (D2).
- **What left the tree.** `search::search_both_grids_with_progress`,
  `search_each_grid_with_progress`, `both_grids_design`, and session
  139's shared first pass for two grids (`38a7a7f7`; `lines.rs` restored
  to `38a7a7f7^` byte for byte): after the cut nothing called it with two
  grids (D3-D4). `bba93940` holds their last implementation; each
  experiment names the builds it ran.
- **What stays, for committed experiments** (D5): `Grid::Second`,
  `merged_grids`, `WindowRule` with all three kinds, `refine::overlapping`,
  and the harness's `--ladder-second-grid`, `--ladder-grid-shifted`,
  `--ladder-evidence` and `--window-rule` with its four values. D6 lists
  the product commands of committed experiments that now run only from
  `bba93940` (or `e92bb4de`, for 0907's V3 arm).
- **Results.** 0970: 18 of 18 standard outputs (JSON, tracklist,
  table) byte-identical to master at 262
  tracks (twice) and 18 of 18 at NAS scale, off and with `shifted`.
  0971: both harness product checks reproduced, 533 of 533 queries equal
  to the saved reports apart from timing and render directories, both
  scorers' outputs byte-identical; `--ladder-evidence` on 156 queries
  equal to master's query by query; both strict regressions equal to
  their baselines apart from timing.
- **Documents.** ADR 0027 superseded by ADR 0028; ADR 0028 accepted as
  an option off by default, with what is missing before a default and
  the two-window clause as future work; ADR 0029's note on the removed
  combination and on `shifted` shortening a gap; README and help text
  for `shifted`. Decisions queue item 1 shortened to what is open (the
  default, the validation halves, the two-window clause); its text up to
  `bba93940` moved verbatim to
  `docs/history/decisions-queue-item-1-2026-10-27-to-12-20.md`. Roadmap
  item and active queue item 5 updated.
- **Interpretation of the decision's wording.** The help text no
  longer says that every listed track stays listed: with `--playback
  gaps` a play that `shifted` makes confident can leave a stretch below
  the 10 s minimum, so a key-locked play under it is not searched
  (review 1; this predates the session). The help text keeps the brief's
  wording ("plays of 10 s are still missed", "no measurable search
  time"); the README gives their measurements (0 of 1,400 plays of 10 s
  on one panel, 0941; 1.01 times on one mix at NAS scale, 0907). 0908
  finds some 11 s cut plays.
- **Kept a one-valued option.** `--window-rule shifted` stays an option
  with one value, not a flag: the approved name, the reports' rule text,
  and room for a two-window value later (D1).
- **Reviews.** Review 1 of the code (Codex `gpt-6.2-sol`, high): no
  search path changed; wording findings taken. Numbers review (the same
  model, high): every total, comparison and exit line verified against
  the saved data; its wording points taken (the scope of the 10 s and
  timing claims in the README, the reproduction builds, the evidence
  matched by label, the JSON fields, standard output named as what was
  compared).
- **Builds.** `work/bin/s156-base` (`bba93940`), `s156-a` (before
  review 1; deleted), `s156-b` (`7f69ed23`, the final build).
  Scratch in `work/s156/`; nothing running at the end.

## Session 158

2026-12-20, daytime, branch `s158-website` (from master at `bba93940`,
fast-forwarded to `ec59a9b6` after session 156 was merged, before its
first commit). Brief `docs/brief-158.md` (with the decisions D1-D13);
how the site is built, checked and published: `docs/website.md`.
Experiments 0980-0981. Code commits `9f507e1d` and `fc38bb18` (after
the review); at most 8 CPU threads;
the NAS was not used.

- **What was made.** `website/`: an Astro site with Svelte figures for
  `gunfinger.razorjack.net`, ten pages: start, "How it works", the
  research index with the paper's second draft, the findings and the
  draft's open questions, the public material with the recipe of the
  public test, install and use, and why. `npm run build` builds it;
  `.github/workflows/website.yml` deploys it to GitHub Pages only when
  started by hand. Nothing was pushed or deployed.
- **"How it works"** has twelve figures. Eight are interactive (the
  sound as a picture, one column of it, the peaks, the peaks under
  damage, pairs and hashes, ten seconds of a real mix against 265
  files, the speed ladder, a 20 s play moved across the windows);
  four are drawn at build time from the same data (the mix's timeline,
  two records at once, every detection against the rule, found or
  missed by the play's start). The browser computes the spectrogram,
  the peaks and the pair hashes of the excerpt with a TypeScript copy
  of the front end (`website/src/lib/engine.ts`); the unit test
  compares it with `fig1-speed/reference.json`: all 775 peaks (767
  equal in every digit, the rest within 1/64 and 0.5 dB, from the 16-bit
  samples) and all 1,534 hashes. The search is not run in the browser.
- **`gunfinger-eval figure-data mix`** (new, harness only): one mix
  against a library's peak store, the detections with the second pass's
  count in each window, every window's strongest lines and two windows'
  hits. The export fails unless its counts are the search's own (0981;
  `docs/publication/figures/data/fig4-mix/`, the README's "Figure 4").
  The Stakka & Skynet mix is named by the user's decision of
  2026-12-20; the export was run through a link named as the README
  names the mix, because the recorded command keeps the file's name.
- **Figure 1's data exported again** (0980). `figure-data speed` wrote
  its 46 speed-only renders without the limiter, and this excerpt passes
  full scale, so they were clipped: 931 of 1,534 hashes at native speed
  where the limited render gives 1,489. Every render is now limited; the
  six damaged renders are byte-identical. 0881's counts for speed-only
  renders are replaced by 0980's table. No table of the paper or of the
  evidence bundle reads this data.
- **Kept out of the site.** The three data files of the bundle's public
  part (`PUBLISH_UNMIXDB_EVIDENCE = false` in
  `website/src/data/material.ts`; only the manifest is committed, in
  `docs/publication/release/2026-12-20-b-public/`). Every name of the
  private collection: the site test searches the built files for paths,
  upload names, addresses of videos, the other sets' names and any audio
  file's name outside a short list.
- **Checks.** `npm run check` (astro check, svelte-check, Prettier, the
  unit test) and `npm run test` (13 checks on the built site in
  Chromium with the network cut off: 10 pages at 4 widths in both
  modes, the draft marks, the theme switch, every state of every figure
  from the keyboard, reduced motion) pass. Screenshots of every page and
  of every state of every figure, both modes, desktop and phone width,
  were looked at. `scripts/check.sh` passes. No `regress` run: the
  change adds a harness subcommand and limits the renders of one
  export; no search path is touched.
- **What the site says differently from other documents.** 265 library
  files where the README says 262 tracks (the export read the peak
  store as it is today). 9.7 MB for the bundle's public part where the
  decisions entry says 9.4 MB.
- **Open, for the user.** The wording of the why page (a draft from the
  user's facts). The licence question on the three data files, and where
  they are published. Whether audio of the Stakka & Skynet mix may be
  used: the matching figure would gain a play button on the ten seconds
  it shows. What the source texts still say from the conference plan
  ("not for circulation", "before submission", the open questions
  written as an internal list). When to publish.
- **Review** (Codex `gpt-6.2-sol`, high; 11 findings, all taken or
  answered). The largest: figure 4's two windows were analysed from a
  piece of the mix, so their counts were a hit or a rung off the
  search's, and the second look's count was not the second pass's; the
  export now uses the search's analysis and checks itself against the
  trace (36 to 35 hits and 1.012 to 1.016 in the blend, 183 to 182).
  The page compared a first-pass line of 14 hits with the rule's 240
  and left the remix out of "tracks not in the mix"; it now gives the
  second pass's numbers (315 for the weakest play, 94 for the remix, 35
  for the strongest other candidate). The offsets figure highlights the
  hits the search counted (159, where it drew 161); the rule figure
  says it draws one file per recording; the offset is explained with
  the record's speed; the use page says what the tracklist does with
  possible matches and `titles disagree:`; the ladder, blend, pairing
  and noise sentences say no more than the data; the unit test now
  requires every hash equal; draft marks on the open-questions page and
  the test that looks for them; states for the checkbox, the play
  buttons and the animations. Not changed: `corpus/library` in the
  figures README and 0981 is the repository's own directory name, used
  in 29 other documents, and is not on the site. Left as it is: the
  sound picture's readout under the pointer has no keyboard equivalent
  (`docs/website.md` says so).
- **After the review**: `scripts/check.sh`, `npm run check` and the 13
  site checks pass on the final tree. The changed figures' screenshots
  were taken again (87 files), and three were looked at: the offsets
  figure in the light mode and, with the playing track left out, in the
  dark mode, and the rule figure in the light mode. Not looked at again
  after the review: the mix overview, the blend, the ladder, the
  windows by start and the pages' text on a phone. The session was
  closed early to spare the user's usage limit.
- **Scratch.** `work/s158/` in the main checkout (exports, logs, the
  link to the mix); nothing running at the end.

## Session 159

2026-12-20, branch `s159-website-design` from master at `8477cd43`.
Brief `docs/brief-159.md`, checklist `docs/session-159-checklist.md`,
build and checks in `docs/website.md`. Website and session record only.
No experiments, changes to the detectors or new exports. Session 158's
figure data, publication sources and audio credits still apply.

- **Design.** The first pass on the built site gave the plots more
  width and shortened the introduction. The home page led with
  the mix timeline. The guide opened with the line of hits for Kontempt
  in ten seconds of the set. We stopped with the work uncommitted and
  compared pictures with the previous version, in both modes and at
  both widths. The user approved the direction with two changes, now
  recorded under Decided in `docs/decisions-queue.md`.
- **After approval.** The command and its eleven lines of output come
  first, always visible. The test compares the rendered text with the
  exported tracklist and checks that it wraps at phone widths. The
  timeline follows and stays in the guide. Headings are smaller
  throughout. On a phone the two rows of navigation scroll out of view.
  The guide puts the music before the technical notes. Figures share
  spacing, labels for the source of the numbers and controls. The
  spectrogram has time and frequency sliders, a level readout and a
  playhead across both plots.
- **Review** (Codex `gpt-6.2-sol`, high, read-only). We addressed all
  five findings. The opening rounds the fitted speed of +2.93% to
  about 2.9% and labels the close-up as a first pass at +2.8%. The
  text beside the hit count explains which hashes are skipped. The
  guide points to the whole-track view for every hit of one file.
  The ranking counts files, including separate rips. Sliders have
  darker rails in light mode and lighter ones in dark mode.
  Focusing a slider or using its keys clears the pointer
  preview even at the end of the range. The accessible values always
  follow the sliders.
- **Pictures.** In the main checkout, `work/s159/before/`, `after/`
  and `final/` hold matching sets of 32 PNGs. The middle set records
  the approval checkpoint. The final set includes both openings,
  the full pages, mix overview, sound picture, peaks and speed ladder.
  The wider review is in `work/s159/visual/`. The pictures come from
  Chromium reading the local build through `website/tests/browser.ts`.
  No server or external requests were needed.
- **Checks after review.** In `website/`, `npm run check` (including
  both comparisons against the core's export), `npm run build` and
  `npm run test` (14 checks) passed. The browser test covers 320,
  390, 768 and 1280 px in both modes. We also worked every slider and
  the file list with arrow keys at 390 and 1280 px. We inspected the
  ten pages, twelve figures and 29 additional states in both modes
  at those two widths, including the mix, blend, ladder, starts and
  phone text left over from session 158. The phone checks use narrow
  Chromium viewports. No physical phone or other browser was tested.
- **Handoff.** The main session runs `scripts/check.sh` and merges.
  No push or deployment. The publication decisions and the author's
  revision of the personal account remain open as in session 158.

## Session 160

2026-12-20, branch `s160-paper-website` from master at `530d4e25`.
See `docs/brief-160.md` and `docs/session-160-checklist.md`.

- The paper now follows the fixed-hit comparison through the controls
  and the limits of matching one count. The companion pages distinguish
  generated plays, real mixes, listening labels and withheld evidence.
  Section 6 of `docs/publication/paper/check.md` records the sources
  and numerical checks. The site reads the same three Markdown files.
- All 12 references checked at source, using the author manuscript
  for the journal quad paper. The unchanged checker found 439 numbers
  before and 528 after, none missing. Of the latter, 173 match a value
  in the recomputed pool. The separate check of both figure datasets
  and tables passed.
- Read-only review by Codex `gpt-6.2-sol` at high reasoning effort.
  All six findings addressed, including threshold selection, error
  units, shared computation and the limits of the listening sample.
- After review, `npm run check` (two unit tests), `npm run build`
  (ten pages) and `npm run test` (14 checks) passed in `website/`.
  Offline Playwright inspection covered the three articles and both
  listings at 1280 and 390 px, light and dark. All 87 links to
  fragments resolve uniquely. The narrow plot scrolls to the last
  label and shows a hint. Captures, scripts and logs in `work/s160/`
  in the main checkout.
- Handoff to master for audit and merge. No publication. No new queries,
  changes to scoring, labels, release switches or reserved material.
  Independent shared passages, real mixes timed before search and
  prospective engine comparisons remain open. See brief 160 for the
  internal follow-ups that used to be on the questions page.

## Session 161

2026-12-20, branch `s161-docs-rewrite` from master at `31c49f85`.
See [brief 161](../brief-161.md) and its [checklist](../session-161-checklist.md).

- Start at [AGENTS.md](../../AGENTS.md). We removed the parallel instructions
  after checking all 19 items against [session rules](../session-rules.md),
  [task reading](../reading.md) and the linked guides. Historical references
  and the immutable brief remain as written. The assignment and handoff
  replace the obsolete current-session pointer.
- [Using Gunfinger](../cli.md) covers the report and options. For evaluation
  start with [the protocol](../evaluation.md), then the [command guide](../harness.md)
  or [question format](../audition-questions.md). The protocol includes
  the third development mix (0100). The seven errors on the NAS sweep
  (0188, 0239, queue item 5) still conflict with the zero-wrong
  requirement. Reproducing a baseline does not waive it. Check the
  sweep before any scan.
  CLI help still calls `--playback gaps` proposed. ADR 0029 accepts
  it as an option. The default remains `both`.
- [The site](../website.md) follows the eighth track from Stakka & Skynet’s
  set. The registered results and article sources are unchanged in meaning.
  The public recipe now keeps its outputs together on one filesystem
  and distinguishes query digests from key-dependent bundle digests.
  The calibration register records a shared sample at 64 hits, so
  we dropped the claim in 0981 that chance alone reached possible.
  The three UnmixDB data files stay withheld pending a licence decision
  despite “released” in queue item 21. No publication. The personal
  account remains a draft for its author.
- Scratch in `work/s161/` in the main checkout. Inventory, reading ledger,
  notes, migration check, help output and website checks stay there.
  All 602 numbered experiment notes and the evaluation ledger were read
  as documentation. No private inputs, searches, store changes or new
  measurements. No changes to the baselines or release switches.
- One read-only review by Sol. We removed the guide’s shortcut
  that ran a fresh sweep and scans together, distinguished detected spans from
  audible time, corrected the claim about chance and explained how
  confidence orders names and which plays cover gaps. The use page’s
  commands and sample output now fit at 390 px.
- Built the workspace offline. Checked both command trees, all six
  formats of `show` on a fixture, `validate demo` on an empty-file
  manifest, the example syntax, the saved tracklist and the README
  rendered locally. Rust formatting and 14 listening page tests passed.
  Master covers the unchanged Rust checks. The full suite uses panels
  and judgments outside this session’s access.
- The unchanged paper checker before and after found all 528 numbers
  (173 also matched the bundle check). Original source comments intact.
  In `website/`, `npm run check`, `npm run build` and `npm run test`
  passed after review (2 unit tests, 10 pages, 14 browser checks).
  Inspected offline captures of all pages and 41 figure views including
  interactions at 1280 and 390 px, light and dark. All 90 links to
  fragments resolve uniquely. Checked repository links locally.
- Merged locally at `4e298bc1`. The integration check filled in the
  recipe’s missing counts by duration and transition from 0851 and
  checked all six rendered rows against the 702 public play records.
  The crates, scripts and build inputs match the passing full check
  from session 159. No push or deployment.
