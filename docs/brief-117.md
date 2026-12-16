# Session 117 brief: which triplets the invariant engine's reference keeps, under equalisers and filters

Written on 2026-12-16, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `AGENTS.md`, `docs/session-rules.md` ("The invariant engine"), and the
   rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md`
   (not copied here; it binds this session).
2. This file and `docs/session-117-checklist.md`.
3. Experiments 0300, 0340, 0343, 0411, 0441 and 0512; the adviser's
   section "117" and its last section in
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-16.md`.
4. "Running now" at the end of this file.

## The session's file (verbatim)

    # Session 117: which triplets the reference keeps, under equalisers and filters
    
    Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md` first; its rules bind this session.
    
    - NN is 117. Branch `s117-reference-selection`. Fresh seeds 2170-2179. Experiments 0590-0599. Design-note section 27.
    - Yours: `crates/gunfinger-core/src/invariant/hash.rs` (selection, quota, partners), names in `crates/gunfinger-eval/src/invariant/variant.rs`, the survival screening. Session 115 restores the refined event points (`events.rs`, `profile.rs`, how fields are computed from refined places); 116 chains and the rule; 118 a new scan path. Keep your design orthogonal to the refinement: session 119 may combine them.
    - Time: start about 02:55. WORK-DONE by about 06:45.
    
    ## Why
    
    A 1 kHz high-pass leaves the invariant engine 44 of 160 queries on new recordings where the ladder answers all 160 (0512). Every damage costs it 70 to 80% of its true hits (0340, 0411, 0441). Equaliser and filter moves are the most common thing a DJ does to a record, the bass kill above all. Two choices in the hash's design explain much of the loss by inference: the quota per second ranks triplets by linear energy, so low octaves fill it (110 to 880 Hz hold 41% of the triplets, 0300), and an anchor's two loudest partners are taken within 63 bins either side, so a filter that removes one point destroys the triplet or changes its partners. The stores hold event points, not triplets, so any change here needs no new store: the index is rebuilt in memory.
    
    What the record closed: a quota per octave and ranks relative to an octave's level at quota 20 (0340), three partners, partners chosen by place (0441), dropping magnitude bits for good (0343). Read those before you design, and do not repeat them.
    
    ## Steps
    
    1. Say where the hits go, on the renders of 0441 (24 recordings), plus a bass kill (about -26 dB below 200 to 250 Hz) and a low-pass around 2 kHz. Match every eligible reference triplet, before the quota, at the known alignment, and split the misses in this order: anchor gone, partner gone, partner selection changed, a hash field changed, quota rejected it. Count windows with no hit as zeros. The triplets before the quota bound what any re-ranking can recover: if that bound gains under 10% under the filters, drop the arms that only change the quota. The adviser's arithmetic from 0411 and 0441 says quota 60 would give only about 16% more high-pass hits than 40, so the quota alone is probably weak and the partners the better lever.
    2. Candidates, at most four. The adviser's design: for anchors at 880 Hz (bin 216) and above, both partners also at or above it, still the two loudest in the box; lower anchors stay free to reach upwards, which protects clean matches; and eight of the 40 reference slots reserved for the most energetic wholly upper triplets, the rest filled by energy as today. Compare the zone alone, the reservation alone and both. A reservation must replace slots, not add them. Count how often it binds, and how often a change of speed moves an anchor across the zone's edge. A fourth candidate only if step 1 points to it.
    3. Screen without a search (true hits per second by condition; postings per second; postings per lookup), against `query-dense+quota-40`. Fix the bar before it runs. The adviser suggests: at least 15% more true hits under the high-pass, at most 3% lost per clean group and 5% per other damage, postings per second within 5%, postings read per second of query within 1.15 times. Take the simplest arm that passes.
    4. The survivor goes through the 262-track protocol (`scripts/invariant-protocol.sh`) under A58 and the union, fixed in advance, then a registered run at NAS scale on new recordings: a present arm (about 150 clusters: control, high-pass 1 kHz, bass kill, low-pass, broadcast, clipping, blends, key lock, two speeds each) and an absent arm (about 300 clusters). Bars of your choosing, written with their reasons: a gain on the filtered conditions over quota 40 and over version 1 under the union (the adviser asks for 15 points under the high-pass, with a second cutoff reported apart), no net loss on clean and on blends beyond a stated allowance, no new confident group (d) detection on the absent arm, related versions within a small allowance, index size and postings read as cost.
    5. If nothing passes the screening, stop early: write up the decomposition of step 1, which is worth having by itself, and say what bound it sets (for example, that only a wider band or a steadier top octave can help, which needs a new store).
    
    The reviewer should look for: reference and query formed under different designs without the search refusing it, unequal postings behind a claimed gain, a filter rendered otherwise than named, screening recordings reused as new ones, and wrong denominators.
    
    Your final message: the decomposition, the screening table, the registered results by condition with gains and losses, the null, the cost, and your recommendation for session 119 (which design, at which quota, and whether it should combine with refined points).

## The state at the start

- Branch `s117-reference-selection` from master at `afc29e8`; started
  02:40 (the session file says about 02:55). Sessions 115, 116 and 118
  run beside it in their own worktrees; CPUs 12-15 and 28-31 are session
  118's.
- The base is `query-dense+quota-40` (version 1's dense query, 40
  triplets per second in the reference); the comparator is version 1
  (quota 20). On 0441's 24 recordings the base's true hits per second
  are 19.60 (whole-bin), 3.40 (high-pass), 3.52 (broadcast), 3.36 (blend
  0 dB), 15.57 (bass boost), 5.52 (clipping); 39.24 postings per second
  and 88.4 postings read per lookup.
- Closed by the record and not repeated here: a quota per octave and
  ranks relative to an octave's level (0340), three partners (0340),
  partners chosen by place (0441), dropping magnitude bits (0343).

## The plan (times are targets)

1. 02:45-03:20 code: the candidates in `hash.rs` (`Partners::UpperZone`,
   `Design::upper_reserve`, the index's record of the selection), their
   names (`upper-zone`, `upper-reserve-N`), the survival screening's
   decomposition of the candidates before the quota, true hits per
   window, the reserve's binding, two damages (bass kill, low-pass 2 kHz),
   and the panel conditions `bass-cut-250hz`, `bass-kill-26db`,
   `low-pass-2khz`, `broadcast`.
2. 03:00-03:30 a development run of the screening on build `s117-a`
   (seen data, before the review); the review; fixes; commit.
3. 03:30-03:40 the registered screening (S1-S5 below, committed first).
4. If an arm passes: 03:45-04:45 the 262-track protocol and the NAS panel
   (registered before any query is searched); 04:45-06:15 scoring and
   experiments; 06:15-06:45 documents, WORK-DONE.
5. If none passes: write up the decomposition and the bound it sets, and
   finish early.

## Decisions

- D1 (the bass kill). No recipe of `robust` is a bass kill: its
  `bass-cut-250hz` is a 4-pole high-pass at 250 Hz. The bass kill is a
  -26 dB shelf, `bass=g=-26:f=225`, measured on sines through FFmpeg
  9.0.2: -25.8 dB at 50 Hz, -23.5 at 100, -14.8 at 200, -11.3 at 250,
  -4.7 at 400, -0.2 at 1 kHz. The low-pass is `robust`'s
  `low-pass-2khz` (`lowpass=f=2000` twice). On the NAS panel the second
  high-pass cutoff the adviser asks for is `robust`'s `bass-cut-250hz`.
- D2 (the zone's edge). Bin 216 (880 Hz, three octaves above 110 Hz), as
  the session file and the adviser give it. An anchor at bin 216 or above
  takes its partners from bins 216 and above, the two loudest in the
  usual box; a lower anchor reaches into the zone as before. The zone
  applies to reference and query alike (partners are formed on both
  sides); the reserve applies where a quota applies (the reference; a
  query under the dense design keeps every triplet).
- D3 (the reserve). Of the 40 slots of a second, 8 go first to that
  second's most energetic triplets wholly at bin 216 or above (all three
  points), then the other slots are filled by energy from the rest; a
  second with fewer than 8 such triplets gives the free slots back. It
  replaces slots and never adds them.
- D4 (refusal). An index records the reference's selection (quota,
  partners, reserve) and a search or census under another is refused
  (`check_quota` compares the whole selection), so a reference and a
  query formed under different designs cannot be searched together.
- D5 (the decomposition). Over the reference's candidates before the
  quota (every triplet the design forms) anchored in the excerpt's
  interior, each counted at the first step that loses it: anchor not found
  again; partner not found (or two points found in one query point);
  the found points are not a triplet the query forms (partner choice
  changed, or a partner no longer follows the anchor); formed but hashed
  otherwise (bucket differs or ratio beyond the window); hashed alike but
  not kept by the reference's quota; kept and alike. The last two
  together bound what any re-ranking of the same candidates can keep.
  Windows: the true hits of each query in each 10 s window of query time
  (the search's windows from the excerpt's start), zeros included.

- D6 (the first review: Codex `gpt-6.2-sol`, high, on the uncommitted
  tree; six findings). Taken: (2) S0 now uses the true-hit test itself
  (each query hash at the true alignment) against an index of every
  candidate, on the same query hashes, so it bounds the scored hits;
  the step-by-step decomposition stays as a diagnostic; (4) windows are
  reported by position (the first and last hold 8 s of interior, the
  middle 10 s) with `search::WINDOW_SECONDS`, and the reserve's binding
  beside the seconds it could bind in; (5) the scorer checks each
  profile's design text against its name, applies S0 before S5 and
  prints the S5 choice; (6) `check_quota` is `check_selection`, its
  documentation updated. Covered as registered: (3) the zone can form a
  triplet where the base's two partners lie too close (span under 16
  steps), so its postings per second can differ; S4 reads them. Declined:
  (1) tagging fingerprints with the design they were formed under would
  change the core search API that sessions 115, 116 and 118 also touch
  tonight; every command of the harness forms the index and the query
  under one process-wide profile (`variant::profile()`), and the index's
  check catches an index of another selection.
- D7. Build `s117-a` ran a development screening before the review
  (`work/s117/screen-dev/`, seen data). Its numbers are not read; the
  registered run uses build `s117-b` of the committed code.

- D8 (the outcome, 03:22). The registered screening (build `s117-b`,
  `work/s117/screen_table.md`): every arm fails S1 (zone +7.6%,
  reserve +1.1%, both +7.6%) and passes S2-S4. By S5 none advances; by
  the session file's step 5 the session stops early: no protocol, no
  NAS panel, no draw of seeds 2170-2179. The variants leave the tree
  (`hash.rs`, `index.rs`, `invariant.rs`, `variant.rs` back to master's;
  their code stays in `42ee611`). Kept as opt-in harness: the
  decomposition, the bound, the windows and the two filters in
  `event-survival`, and the four panel conditions (a later session's
  panel may want them). A draft panel scorer was deleted unused.
- D9 (the second review: Codex `gpt-6.2-sol`, high, on the removal and
  what stays; six findings, all taken). The diagnostics and the two
  filters are opt-in (`event-survival --before-quota`, report name
  ending in `-before-quota`), so the command without it writes what it
  wrote before; `Eligible` is described as a reference-side diagnostic
  and `query_hashes_meeting_before_quota` as the bound; 0590's window
  bullet no longer says every window falls below the rule (15 of 48
  high-pass renders reach 116 over three windows), its version 1 bound
  is the query-hit ratio (2.20, not the candidate ratio 2.17), and its
  crossings under key lock are 0.01 per second, not none; 0591's causes
  are marked as inferences and the reserve's 6.4% as observed
  replacements; CLAUDE.md names the variants as removed.

## The screening bar (registered before the registered run)

Run: `event-survival --seed 2026 --files 24` (0441's 24 recordings, seen
data) with `query-dense`, the base `query-dense+quota-40` and the three
candidates `upper-zone+B`, `upper-reserve-8+B`, `upper-zone+upper-reserve-8+B`
on the same renders; then `invariant-stats --invariant-variant` of the
base and each candidate at 262 tracks. True hits per second pooled per
group, against the base. Scoring: `work/s117/screen_table.py` (copied to
`docs/experiments/data/0590-screen_table.py` in the registration commit).

- S0 (step 1's cut). If, under the high-pass at 1 kHz, the base's true
  hits against an index of every candidate (no quota; the same query
  hashes and test) are less than 1.10 times its true hits, the
  reserve-only arm is dropped before S1-S4 are read.
- S1: high-pass 1 kHz true hits per second at least +15% over the base.
- S2: each clean group (whole-bin, half-bin, key lock) loses at most 3%.
- S3: each other damage (broadcast, blend 0 dB, bass boost, clipping,
  bass kill, low-pass 2 kHz) loses at most 5%.
- S4: postings per second of reference within 5% of the base's, and
  postings read per second of query (query hashes per second at the
  whole-bin speeds times the mean postings a lookup reads in
  `invariant-stats`) at most 1.15 times the base's.
- S5 (the choice). Of the arms passing S1-S4, the one changing one thing
  (zone alone or reserve alone) before the one changing both; between the
  two single arms, the larger high-pass gain. These are the adviser's
  bars as proposed; I keep them because they were set before any of this
  session's numbers and match 0441's S1-S3 in form.

## Running now

- Nothing of the screening. The final regression
  `listening-2026-12-15-linux --strict` runs before WORK-DONE (log
  `work/s117/logs/final-regress-262.log`).
