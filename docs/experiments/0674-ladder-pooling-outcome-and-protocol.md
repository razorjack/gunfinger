# 0674: the outcome for the ladder's pooling, and a protocol for released mixes

**Question** (brief 125, step 7). How many plays per hour could the ladder's pooling add in real mixes, how many hours of new mixes would a test need, and is the product code worth writing?
**Method.** No new search. From 0662 (pooling on 30 s excerpts), 0671 (the development mixes), 0672 (the loss of a cut play) and 0673 (the shared panels).
**The product.** Plays gained per hour G = r x L x R, with r the breaks per hour that fall inside an indexed play (unknown: neither the user nor any annotation knows it), L the chance that one break costs the ladder the whole play, and R the chance that pooling then names the play.

| Part | Measured | Rests on |
|---|---|---|
| L, plays of 2-6 minutes | 0 of 386 breaks, two per play (0.8% if the 386 were independent trials: an illustration for the generated conditions) | 0672, generated mixes, 193 plays in 136 clusters |
| L, plays of 45-60 s | 0 of 80 skips, 5 of 80 cue jumps | 0672 |
| L, plays of 20-45 s | 26 of 130 skips, 47 of 130 cue jumps | 0672 |
| R | 57 of 93 breaks the ladder missed (61%), borrowed from 30 s excerpts | 0662, cuts at 4-26 s |
| Plays under 100 s in the development mixes | none of 41 tracklist entries (shortest 105 s, median about 4 minutes) | 0671's scans' tracklists |
| Qualifying pairs outside any known play | 0 candidates in 2.82 hours of seen mixes (Poisson 95% upper bound 1.06 per hour); no gain verified or possible | 0671, seen |

- **In mixes like the development mixes**, whose plays last minutes, L is at most 0.8% per break, so G is at most 0.008 r per hour even with R = 1. At one break inside a play per hour, the mean wait for one gain is about 125 hours at that rate, and the point estimate is zero. Three expected gains, the adviser's threshold for considering adoption, need at least 375/r hours.
- **In mixes with quick cuts**, where a share s of the breaks falls in plays of 20-45 s the ladder would otherwise find (a share of time only if breaks fall uniformly in time), G is about r x s x (0.20 to 0.36) x 0.61 (skips to cue jumps; R borrowed from 0662): with s = 10%, about 0.012-0.022 r per hour, a gain in 45-82 hours at one break per hour.
- **Hours a test needs.** A test sees nothing until a candidate occurs. Assuming candidates arrive as a Poisson process, with no candidate in H hours the 95% upper bound on the rate is 3/H per hour: 10 empty hours bound it at 0.3 per hour, 30 hours at 0.1. Given the bound above, an empty result is the expected outcome of 30 hours of ordinary sets.
- **Errors.** On the development mixes no arm added a file of any group, intact or with every played recording left out (0671). On the shared panels B3 failed (0673): 13 occurrences of other remixes of one record (Fire), 242-272 hits against the total of 240, each a file the ladder alone names on another query of the same scenario. The total sits at the scale's floor, and related versions reach it on loops and context.

**Protocol, ready to register when the user releases mixes** (decisions queue items 6 and 18).
1. The user names which live sets on the NAS may be searched for development; the evaluator draws them by a recorded seed, one per broadcast, stratified by source, after excluding duplicates of one broadcast, sets whose whole recording is indexed, mixed CDs, 0065's candidates (unless the user releases them by name) and the held-out set. Names, order and exclusions are frozen in a commit before any search. 10 hours first; 30 if the user extends it.
2. Each set is searched once by the ladder's default matcher at NAS scale with `--ladder-lines` and once without (the harness's `scan` needs a manifest; a set without a tracklist needs `--ladder-lines` on a search of plain audio, a small harness change, registered with the test).
3. Count per set and per hour, as 0671: qualifying occurrences, those outside a confident span of the file, those outside any known play of its cluster, with the distance to the rule.
4. The user hears every occurrence of the last kind, and every added occurrence whose correctness is unresolved (also those inside known plays), blind, mixed with as many controls (confident ladder plays and stretches with no play), system and score hidden, and answers whether the same recording plays on both sides of the break and whether the jump matches the one heard. A title alone verifies nothing; uncertain answers stay unresolved.
5. The rule: 0661's, with the total derived again on seen data before the test (at least the strongest related pair of 0673, 272 hits, plus a margin fixed then), and the shared panels' development halves run again under it.
6. Bars: the untraced and traced detections equal; nothing lost; no wrong or unresolved file occurrence added, per query and per recording-file pair; at least 3 verified new plays across at least 3 sets to consider adoption; one or two gains justify more hours, not adoption; stop at the first confirmed error.

**Recommendation.** The product code is not worth writing now. A break costs the ladder a play only when both sides are short (every loss in 0672 had both sides under 24 s), real sets hold few such plays, the seen mixes offered no opportunity, and on shared material the rule as registered names related versions (0673). Keep `--ladder-lines` and the scorer in the harness; run step 2 of the protocol on the first released sets, and write product code only if released sets show occurrences outside known plays that the user verifies. Limits: L comes from generated mixes and one break per play; R from 30 s excerpts; r is unknown.
