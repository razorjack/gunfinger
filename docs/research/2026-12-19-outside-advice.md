# Outside advice of 2026-12-19 (GPT Astra 6.3, high)

One consultation by the orchestrating thread on how to turn the project's
findings into a publication, after the literature review of 2026-12-17
and the user's decisions of 2026-12-19 (`docs/decisions-queue.md`,
"Decided"), before the night of 2026-12-19. The adviser read saved
evidence only. What became of it: sessions 137 (its items 1 and 2), 141
(its public test of 702 plays), 142 (its item 3), 143 (its harness
priorities 2 and 3) and 147 (its three figures); session 137's
registered result went against the headline it proposed in one respect
(rules of one search do better than a second grid, 0794), and session
148 settled which of them holds on shared material (0909).

The adviser's text follows unchanged.

---

# How window placement affects recording identification in DJ mixes

**Claim.** On controlled 15–25 s drum and bass plays, a second window grid recovered many matches that lowering the total hit threshold barely affected, and the same sensitivity to window placement can increase how often the system names a wrong version.

I would submit a short ISMIR mechanism paper if the replay and public replication below hold. Reserve a TISMIR benchmark for independently audited material. I disagree with making equal wrong-version risk a co-headline yet. The evidence supports sensitivity to the choice of operating point. The best link between the two questions is to measure the effect of phase on true and false calls alike.

## What I checked

Experiment numbers refer to the repository. I checked the review and notes, design §§43 and 45, decisions, briefs, experiment records, scoring scripts and selected saved tables. I treated 137–139 as plans. I ran no searches and made no listening judgments.

1. **The positive result.** At collection scale, 150 new recordings supplied six plays each at −3%, with cuts or 3 s fades. The ladder found 636/900. With a 5 s silent lead and the union of both searches it found 777. Lowering 240 hits to 187 while retaining three windows found 637. The paired difference was 141 wins and one loss, +15.6 percentage points, 95% interval [13.3, 17.8] over recordings (0712, 0761). The latter comparison reused the panel. Against 240, 112 of 141 gains came from just two cells, 15 s cuts and 20 s fades. At 25 s there were two gains. The proposed product option shifted windows over the same peaks and found 776 (0781, session 136 branch). A shared peak set still allows different fitted lines.
2. **Errors also depend on placement.** In 0703, all 46 ladder misses among 480 placements of 20 s cuts occurred at exactly offset zero. In 0148 the same boundary protected against wrong versions. My calculation from the first panel’s saved `grid_dependence` rows pairs offsets five seconds apart modulo ten and accepts either result. Wrong result–file pairs rise **from 168 to 182**, with zero newly affected passages. At 20 s, Fire adds four across two scenarios and two indexes. Pyro 1 goes from offsets {1, 5} to {0, 1, 5, 6}, adding six across three indexes. Pyro 2 adds four across two. The 30 s cases already account for 110 calls and stay there. This counterfactual union of recorded silence-led trials uses their original labels. It does not measure the product option.
3. **The ranking is conditional.** On 1,080 damaged and control excerpts from 120 recordings at 30 s, the invariant research profile R led by 10.9 points at the two original rules. Matching 181 related calls by lowering the ladder to 131 yielded −2.2 [−5.8, +1.5], inconclusive even under the registered ±5 band. Matching 105 by raising R yielded +5.1. Another 30 s panel already favoured the ladder by 10.9 at original rules (0741–0743). Two ride conditions out of nine in 0690 give rides considerable weight. These averages describe test recipes.

Drop priority claims for overlap or invariant hashing, general engine rankings, a guaranteed safety margin, scaling laws and jump handling. Keep duration, noise and the existing external comparison (0421, different score policy and denominator) as context. The three real development mixes already score 40/40 referenced lines (0713).

## Likely objections, in order, and cheapest answers

**1. The intervention changes retrieval.** On 137’s replay and all 900 seen plays, save each grid’s candidates, fitted lines and timed hits before merging. Cross evidence from origins 0 and 5 with decisions at both origins. Require each diagonal to reproduce its own unmerged search, or tabulate every disagreement. Count base misses rescued with identical evidence, those requiring changed evidence, and those rescued only in replay. Include missing candidates and overlapping failure reasons. “263 lack a third window” (0761) does not say how many already have 240 hits. Claim a predominantly decision-level effect only if a majority of actual rescues reproduce on frozen base evidence, with the recording-level lower confidence limit above half.

**2. A ten-point grid overweights exact boundaries.** For a fixed evidence set let A(t) mean acceptance at origin t. Under uniform phase the extra acceptance from either grid equals half the probability that A(t) and A(t+5) differ, since their marginal rates agree. Apply this separately to targets and wrong files. For pure window membership, integrate exactly between hit times modulo 10 s and their half-window shifts, weighting intervals by length. Report the integer sweep beside it. Validate against fresh random placements in 137. A spike confined to exact boundaries cannot support a population gain.

**3. The obvious cheaper competitor is missing or misnamed.** In 0136–0148, B(15) counts distinct supported seconds. In `grid_cost.py`, B(15) tests last minus first hit, formerly A(15). In 0147 these found **504 versus 5 of the same 522** 15 s trials at 240 hits. The 599/900 in 0761 cannot dismiss supported time. Replay both alongside 137’s two-window, pooled half-hop and sliding rules. Count each hit once. Select the best affordable competitor on development data, freeze it, and require a positive paired interval on fresh recordings before preferring two grids. If supported time wins, the diagnosis still stands.

**4. Cost and truth are inconsistent.** The 107 versus 109 calls in 0761 count a designated relative at 262 tracks. Two of nine families supply 199/419 queries. Even 0763 lists four additional queries with other family names outside that role. Recount any nonplayed family member per eligible opportunity on all 419, excluding audible partners. Show family means, leave-one-family-out results and both phase measures. Repeat at collection size with identical removals for both engines. Keep exact cluster, same-title credit, verified relation and unresolved separate. An artist key cannot establish a version. Audit 138’s roughly 60 blinded pairs, retaining sampling probabilities and separating the ten deliberately included cases. Report bounds counting unresolved cases both ways. Claim a ranking only where both achieved risks meet prespecified tolerances for substitutions and other false calls. Recalibrate inside paired family resamples. A retrospective split remains retrospective. Clockwork and Stab 2 Def already appeared in development mixes (0297).

**5. Controlled queries may overstate field utility.** 0771 removed 3,493 files together. At 240 the count of recordings with an unresolved, name-unlinked detection rose from one to two of 3,000. Neither is a verified stranger. The 230-hit example in 0772 is a name-based inference. Report events per audited hour separately from trials. For two owner-designated new development sets, mark 20 short or overlapping passages and ten random stretches by ear before search, blind to output. Score both decks, uncertainty and added false names. If too few short plays exist, publish that count and withhold a field claim.

## A reproducible public experiment

Use UnmixDB 044, 222 and 281. First reproduce 0705 from the 141 excerpts and 1,212 mixes, excluding 63 clipped and 31 silent plays. R found 2,795/3,542 against 2,368. Only 43 s had no track in 0401. The median play spans about 40 s including fades, and 0402 attributed just nine in-range ladder misses to sufficient hits in two windows. This tests transfer under effects, barely the proposed mechanism. Rescore the saved detections at both 0741 operating points by effect. Call that threshold transfer until public risks are measured.

For the mechanism, publish a local recipe using the 117 played sources as targets and the 24 unused excerpts as unindexed surroundings. Draw one continuous phase per target, use paired cuts and 3 s fades at 15, 20 and 25 s at −3%, giving 702 embedded plays. Run the same queries with targets present and held out in fixed recording folds. Record splice positions. Compare frozen policies by source. Alongside the old any-overlap score, match exact events one-to-one at temporal IoU ≥0.30 and report false events and labelled track-seconds. Require the grid advantage over total relaxation to repeat with a paired interval above zero. This small catalogue cannot validate private version risk.

When available, use only Mixotic 044, 222 and 281 for development. Register one final run of the other seven and UnmixDB 123, 230 and 275 together. Group overlapping recordings across datasets, report each set separately and mask uncertain transitions. Keep the private held-out mix untouched.

## Harness and release priorities

1. **Versioned evidence per opportunity.** Include empty results, candidate floors, both grids before and after merging, stable hit IDs and times, window counts, fits, intervals, deck truth, admissible IDs, family, partner, exclusions and label provenance. Preserve rejected candidates. Refuse replay below the saved floor.
2. **One material manifest.** Pin builds, decoder, public file and decoded-sample digests, index membership, omissions, seeds, renders, split and judgment versions. Extend the existing reproduction recipe to generate the silent list now supplied as `SILENT`. Keep private file hashes and paths local. Release opaque linked IDs, recipes, annotations, sampling weights and checksums of the exported tables.
3. **One offline command** regenerates every figure, estimate and interval from the bundle and checks published totals. A second mode rebuilds public evidence from reader-supplied archives. Test from an empty work directory. Readers can verify decisions, pairing, exclusions and uncertainty without private audio. They cannot verify missing matches, extraction or listening truth. Omit private peak stores and reusable fingerprints. Export only the relative timing evidence needed for replay, subject to release review.

## Three interactive figures

- Animate a real pair and triplet through the same public speed change. Export event coordinates, surviving correspondences, hash agreement, winning rung or fitted slope and rejected hits. Show a failed example beside a success.
- Drag the grid over a true play and a shared passage. Draw timed hits, qualifying windows and acceptance intervals. Toggle frozen replay and actual search, with the population curves underneath.
- Step through attainable thresholds. Show recall, any-family substitutions and other errors together, defaults marked. Export paired outcomes, family weights, achieved budgets and intervals. Leave unsupported points blank.

## Next eight sessions, in priority order

Costs are planning estimates in engineering hours, excluding unattended runs.

1. **Publication, 4 h.** Can 137 reproduce both diagonals? Export the 900 plays and resolve the two span definitions. Decide the causal wording.
2. **Publication, 4 h.** Does phase help both kinds of call? Integrate the 900 plays and 419 shared queries, compare competitors and freeze the public test.
3. **Product, 6 h.** Is the shifted option stable? Combine 139’s identity checks with 0285’s perturbations and 0148’s development offsets. Decide whether to retain it opt-in.
4. **Publication, 4 h.** Does 138 survive audited labels? Score the blinded sample in batches of 20 and bound unresolved errors. Decide whether risk merits a main result.
5. **Publication, 6 h.** Can others reproduce the effect? Run the 702 public plays and reproduce 0705. Decide the scope of transfer.
6. **Product, 7 h.** Is the surviving rule safe enough? Pilot 0783 and check availability of 150 fresh present, 200 absent and 40 relative recordings (0711 had to reuse relatives). If feasible, register and run the fresh panel and placement-aware shared validation once. Require no new unrelated file and report changes per placement. Otherwise keep validation sealed. Retain 240 meanwhile.
7. **Publication, 4 h.** Do real sets contain these opportunities? Run the two-set audit if assigned, otherwise validate scoring on the 101 open playlists. Decide whether to claim field utility.
8. **Publication, 4 h.** Can an outsider rebuild the three figures offline? Rehearse from a clean checkout and freeze the final protocol only after agreement.

Next product priority after shifted windows is keeping both polarities for flagged files (0288–0289 recovered 48/48 corrected excerpts while keeping 48/48 original ones, on just four recordings). Keep R for research and defer lower confidence, pooling and default residual search.
