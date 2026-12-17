# Identifying tracks in DJ mixes

*Literature review  /  evidence through 17 December 2026 · One-page summary*

**Lead with the decision rule.** Test whether the same aligned fingerprints yield a different tracklist when the time grid moves, and whether the two methods still differ at the same rate of wrong-version calls.

## What the literature already establishes

The closest benchmark compared peak pairs, triplets and quads on 18 DJ mixes, ablated quad verification and enlarged the index by about 430,000 recordings [08](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf). Voting over 50% overlapping windows predates it [02](https://perso.telecom-paristech.fr/grichard/Publications/ISMIR_2011_Fenet.pdf). A DJ patent describes overlapping blocks and additional searches [P5](https://patents.google.com/patent/US20190272834A1/en). A doctoral thesis explicitly links high scores to electronic remixes and originals [09](https://www.cp.jku.at/research/papers/Sonnleitner_Dissertation.pdf).

| Claim | Verdict · confidence | Where a contribution remains |
|---|---|---|
| **1**  Pair ablation | Partly known · high | Separate coupled speed, key lock, refinement and the confidence rule on identical mixes. |
| **2**  Short plays | Partly known · high | Isolate a coverage failure with fixed hits. Compare two grid origins against retuning at equal risk. |
| **3**  Related errors | Partly known · high | Measure the share of audited errors by type and score in a single genre, including unresolved cases. |
| **4**  Equal version risk | No prior work found · moderate | Compare exact recall at a common wrong-version rate and show what happens to the ranking. |
| **5**  Duration | Partly known · high | Test the paired 30 to 60–90 s contrast within the same plays and distinguish convergence from saturation. |
| **6**  Catalogue size | Known · high | Estimate a repeated, within-genre curve that separates family density from unrelated distractors. |
| **7**  Broken plays | Known · high | Recover otherwise rejected plays across verified source-time jumps while limiting false joins. |

## What still needs to be shown

A 2026 study already finds large exact-track losses from grid mismatch while version retrieval stays near perfect [23](https://arxiv.org/abs/2608.19919). Its grid affects embeddings. Your strongest test changes only the decision windows. A second grid also creates more chances for a false name. Calibrate the complete procedure, then evaluate once on unseen mixes and recording families.

> **Recommended paper**  An open-set evaluation of exact recording identification in dense dance catalogues, centred on claims 2 and 4. Treat the seven claims as hypotheses. No results from your tool were supplied or independently measured.

Confidence concerns the precedent assessment. “No prior work found” applies to the specific combined comparison, with no assertion of global priority. Bracketed references and study titles are clickable.


---

# Which recording was actually played?

*Review design  /  reading guide · Scope and interpretation*

A DJ can simultaneously play two recordings, use a short sample of a third and play an edit missing from the listener’s collection. Each of those situations requires a different answer.

## Define the task before comparing algorithms

The target here is **open-set, time-localized recording identification**. Return zero, one or several recording identities and their intervals from a user-controlled collection. “Open set” means that the correct recording can be absent. Match a play even if the DJ changes speed, preserves pitch while changing tempo, or cuts between two positions in the source.

| Question | Permitted knowledge | Why its score cannot substitute for yours |
|---|---|---|
| Recording ID [08](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf) | Catalogue, no playlist | A correct version, time interval and decision to abstain all matter. |
| Segmentation [10](https://archives.ismir.net/ismir2014/paper/000311.pdf) [32](https://pure.royalholloway.ac.uk/files/23415080/IJEIS2014.pdf) | Audio, sometimes track count | A good boundary can carry the wrong identity. A double drop can have two correct labels. |
| Alignment or unmixing [11](https://program.ismir2020.net/static/final_papers/352.pdf) [12](https://arxiv.org/abs/2410.04198) [36](https://mac.kaist.ac.kr/pubs/KimYangNam-dafx2022.pdf) | Candidate tracks or playlist already known | Can localize difficult edits after retrieval. Cannot establish false alarms for unseen tracks. |
| Version or sample retrieval [17](https://arxiv.org/abs/2101.02098) [23](https://arxiv.org/abs/2608.19919) [30](https://arxiv.org/abs/2510.11507) | Related work or source sample can count as a hit | The same output may be a useful lead and an incorrect exact-track credit. |

## What the two systems contribute

**A** uses Wang-style peak pairs [01](https://labrosa.ee.columbia.edu/~dpwe/papers/Wang03-shazam.pdf) with the supplied 82 speed settings across coupled speed and key-locked tempo, optional refinement and a rule spanning multiple 10 s windows. **B** uses event triplets from a constant-Q representation [04](https://archives.ismir.net/ismir2014/paper/000122.pdf) [05](https://biblio.ugent.be/publication/8726851/file/8726856.pdf) and chains aligned lines over windows. These are your descriptions. The grid endpoints, spacing, exact support rule and jump tolerances were unspecified. The two-grid OR below is a proposed test, not an assumption about your implementation.

> Treat “invariant” as an idealized geometric property. Ratios and log-frequency differences can survive scaling while the detected peaks, bins and match verification change. Report measured robustness separately for each transformation.

## How to use this review

Pages 3–9 assess each claim. Pages 10–13 compare 24 core works. Datasets, the protocol, experiments and venues follow. The final tables cover supporting studies and patent disclosures. The companion CSV gives one source and locator per row.

**F** means full text read for the relevant methods, results or descriptions, including selected sections of long works. For datasets and official documents it means the record or relevant terms were read. **A** means abstract only. No findings rely on a cited-by-others reference.


---

# What does each part of the peak-pair search buy?

*Claim 1   /   Partly known   ·   High confidence · Novelty assessment*

The ingredients have close precedents. A controlled test of their individual and joint effects across two playback modes remains a defensible contribution.

## Closest evidence

**Peak pairs and multiple speeds.** Wang scores aligned pairs by relative time offset and selects a threshold against the strongest incorrect match [01](https://labrosa.ee.columbia.edu/~dpwe/papers/Wang03-shazam.pdf). Van Balen and colleagues varied landmark settings and searched repitched queries in overlapping chunks [03](https://vbn.aau.dk/ws/files/75169177/CMMR2012ProcceedingsFinal.pdf#page=561) [28](https://www.iiia.csic.es/media/filer_public/4f/fe/4ffe4c5b-f001-4a19-bcbb-d91030aa237a/5014.pdf). With 76 hip-hop queries, 68 candidate originals and 320 distractors, nine copies spaced half a semitone plus local rescaling yielded mean average precision 0.390. This was coupled repitching for samples.

**Confidence across time.** Fenet et al. used 5 s frames with 50% overlap, 12 successive decisions and a vote threshold of six for a consistent identity and offset [02](https://perso.telecom-paristech.fr/grichard/Publications/ISMIR_2011_Fenet.pdf). On seven days of radio with 7,309 reference excerpts, the Wang baseline found 381 of 459 occurrences and their constant-Q transform (CQT) pairs found 447, both with zero observed alarms.

**DJ ablations.** On Mixotic in [08](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf), dropping quad verification nudged correct referenced seconds from 87.6% to 88.9% while specificity fell from 92.7% to 64.7%. A narrower neighbourhood raised specificity to 98.7% but cut correct seconds to 57.0%. The result changes with the decision policy. The paper tested earlier triplets and unswept pairs.

**Multiple passes.** The Dubset disclosure revisits unidentified material at different pitch and timing tolerances [P5](https://patents.google.com/patent/US20190272834A1/en). Gracenote describes sets of time, pitch and resampling hypotheses [P7](https://patents.google.com/patent/US11748403B2/en). POLARIS adds query fingerprints conditionally, excluding pitch and tempo changes from its synthetic test [48](https://arxiv.org/abs/2609.14820). A verification pass, a broader search and a fine local re-search do different work.

## Review judgement

I found no exact four-factor ablation of this DJ system. Wang and Culbert had already distinguished speed variation from pitch-corrected tempo [P1](https://patents.google.com/patent/US7627477B2/en). The number 82 is an engineering choice. Specify the grid in playback ratios and cents, any duplicated identity setting, where the second pass searches and how often the first pass puts the true track inside its search region.

> **Decisive control**  Compare against an equally expensive denser single pass, then repeat with the correct transform supplied. The latter estimates what an improved grid could recover. Report changes in recall, both false-name rates and time per mix hour.

**Searches run**  “audio fingerprinting” “brute force” speed changes time scale DJ pitch · “Automatic Identification of Samples in Hip Hop Music” pitch shifting · “DJ mix monitoring” verification · site:patents.google.com “pitch shifts” tempo fingerprinting “multiple versions”.


---

# Does the window grid hide short plays?

*Claim 2   /   Partly known   ·   High confidence · Novelty assessment*

Half-window overlap is established. I found no direct test of the full 15–25 s explanation with frozen landmark evidence, an independent second decision and a threshold control.

## Closest evidence and competing explanations

Fenet et al. explicitly discuss the inadequacy of a raw pair threshold, the cost of strict voting and 5 s analyses with 50% overlap [02](https://perso.telecom-paristech.fr/grichard/Publications/ISMIR_2011_Fenet.pdf). A DJ patent gives a six-second example with three seconds of overlap [P5](https://patents.google.com/patent/US20190272834A1/en). Ly et al. use 10 s reference clips every 5 s for 50 songs, expressly to reduce boundary effects [47](https://doi.org/10.3390/engproc2026164015). Neither work identifies an occupancy failure rate for real short DJ plays.

The strongest measured alternative explanation is upstream. In Discogs-VI validation, Araz et al. used 10 s Fish embeddings at a 5 s reference hop. Snapping clean 10 s queries to the reference grid improved exact top-1 from 92.7% to 99.9% [23](https://arxiv.org/abs/2608.19919). They could use the true offset for this diagnostic. Changing the audio or recomputing fingerprints might similarly change which hits you get.

**Prior doubts about coverage.** On Mixotic set 282, Sonnleitner varied the minimum match count from 4 to 100. The thesis also reports that density and coverage could not be made reliably useful with the available labels [09](https://www.cp.jku.at/research/papers/Sonnleitner_Dissertation.pdf). That is a reason to run a controlled intervention, not proof that coverage explains your errors.

## A diagnostic example from the review

Suppose a play occupies [6, 24) seconds and hits are uniform. For illustration only, require two cells with at least 6 s of support. Both grids have the same 18 s of evidence.

| 10 s window starts | Support by cell | Cells passing | Outcome |
|---|---|---|---|
| 0, 10, 20 s | 4 + 10 + 4 s | 1 | Reject |
| 5, 15 s | 9 + 9 s | 2 | Accept |

Lowering a total-hit threshold cannot change the first row’s cell count. Lowering its per-cell cutoff to 4 s could. If the real rule only counts nonempty windows, splitting support may even help. State precisely which threshold was lowered and quantify the trade-off at matched risk.

> **Test the mechanism**  Freeze candidates, hits and fitted lines. Sweep decision origin through [0, 10) s. Log each failed gate. Compare pooled 5 s hops with the logical OR of two independent 10 s grid decisions. They see the same window positions but need not accept the same plays. Never count a hit twice as independent support.

**Searches run**  “audio fingerprinting” “overlapping” windows monitoring short segments · “window boundaries” radio track detection · overlapping windows audio fingerprinting fixed mismatch · “Unified Music Identification for Tracks and Versions” · site:patents.google.com “DJ mix” fingerprint key changes.


---

# What explains the strongest false names?

*Claim 3   /   Partly known   ·   High confidence · Novelty assessment*

The qualitative observation about high-scoring electronic remixes has direct priority. A blinded estimate of the proportions for a defined catalogue and error tail would go further.

## What the sources establish

Wang reported apparent mistakes caused by real sampling [01](https://labrosa.ee.columbia.edu/~dpwe/papers/Wang03-shazam.pdf). Sonnleitner and Widmer found likely duplicates even among nominally absent probes against 100,000 songs [07](https://doi.org/10.1109/TASLP.2015.2509248). The clearest statement about electronic remixes is in Sonnleitner’s dissertation, §4.6.1, p. 75 [09](https://www.cp.jku.at/research/papers/Sonnleitner_Dissertation.pdf). The author says high verification scores often reflect confusion between versions, especially repetitive passages of long remixes.

A separate thesis experiment used 104,011 nominally absent 20 s probes against about 430,000 references. Of 8,144 matches, 7,897 remained after duplicate-query hits were removed. The author listened to roughly 350 and describes actual audio reuse, including beats and melodies [09](https://www.cp.jku.at/research/papers/Sonnleitner_Dissertation.pdf). This is evidence of contamination, without a population share for each cause.

In [23](https://arxiv.org/abs/2608.19919), the unaligned Fish condition scored 92.7% exact and 99.6% version-inclusive. **Review calculation**  If exact hits nest inside version hits on the same trials, (99.6 − 92.7) / (100 − 92.7) ≈ 95% of top-1 misses still hit the family. The rates are rounded, the data deliberately contain versions and the system must name a candidate. This is a poor estimator of your open-set error composition.

## Evidence against overgeneralizing

Burges et al. found ten of twelve false positives in low-variation audio and two in related language variants [25](https://doi.org/10.1109/TSA.2003.811538). Hockman and Davies classified Amen, Apache and Funky Mule at 87.1% mean accuracy on 93 excerpts [18](https://repositorio.inesctec.pt/server/api/core/bitstreams/3805bee7-922e-41ae-ab53-f77fd30e6329/content). Recognizability of a break does not establish that it caused any particular aligned fingerprint match.

**The missing evidence**  A tie-break for edits sharing fingerprints is already described in [P4](https://patents.google.com/patent/WO2016189307A1/en). The TISMIR replication [29](https://doi.org/10.5334/tismir.4) also attributes apparent errors to duplicate or sampled material. I found no measured breakdown that separates VIPs, identical reissues, direct sample donors and two unrelated tracks sharing a break in one drum and bass (DnB) catalogue.

> **Publishable test**  Predefine strongest as the highest-scoring wrong candidate per opportunity or an upper quantile on development data. Audit that tail and random controls blind to method. Group identical masters first. Require aligned shared audio to attribute a break. Report unresolved and low-information cases separately.

**Searches run**  “false positives” “audio fingerprinting” remixes duplicates · “verification scores” “remixes” Sonnleitner · drum and bass breakbeat sample identification Amen · music fingerprinting VIP edits reissues · “audio identification method” remix tie-break.


---

# Does the ranking survive equal wrong-version risk?

*Claim 4   /   No prior work found for the specific test   ·   Moderate confidence · Novelty assessment*

I found no direct DJ comparison in which thresholds were selected to equalize wrong-related-version calls and the apparent advantage was then shown to vanish. Nearly every component has precedent.

## The closest results

Wang sets a tolerable false-positive probability using the highest incorrect score and catalogue size [01](https://labrosa.ee.columbia.edu/~dpwe/papers/Wang03-shazam.pdf). In 96 h of French radio, Fenet et al. explicitly separate 259 exact occurrences, 36 similar live or cover occurrences and unrelated alarms [13](https://archives.ismir.net/ismir2013/paper/000046.pdf). Their conventional system found 254 exact, five similar and no unrelated items. An extended system found 253 exact, 28 similar and eight unrelated items. Their task rewards similar detections. In your task some would be errors.

Araz et al. report exact-track and version-inclusive top-1 results [23](https://arxiv.org/abs/2608.19919). Chen et al. match a comparator’s recall in one short-broadcast analysis and report a large precision cost [24](https://arxiv.org/abs/2603.23947). Both provide precedents for separating targets or comparing at an operating point. Neither holds a DJ version-error rate fixed.

Haseeb et al. [49](https://arxiv.org/abs/2606.17301) calibrate on seen and unseen queries and compare six 1 s votes with single-window decisions. Their separate 1,000-work test treats radio edits and live renditions as desired matches. They explicitly flag confident near-duplicate errors, without calibrating a shared rate of these errors.

**A serious counterargument.** Ramona et al. favour stand-alone benchmark submissions without retuning [39](https://doi.org/10.1080/08839514.2012.629840). That tests the user’s experience. Give frozen defaults their own result, alongside a separately calibrated comparison of attainable performance.

## Review proposal for the paper

On fixed opportunities where the master is absent but at least one related version is indexed, count a failure if the system reports any wrong family member. Divide by all such opportunities. Compare exact-play recall on master-present positives at a shared risk ceiling. Also cap unrelated false events per certified unknown hour. Otherwise a system can avoid wrong-family errors by guessing unrelated tracks.

> **Do not pick cutoffs on the final mixes.** Choose on disjoint development data and report achieved rates and intervals on the test set. If rates differ, present the frontier or feasible bracket. If abstention is the only common point, a ranking there carries no information.

**Searches run**  “audio fingerprinting” “operating point” · “equal false” recognition rates · “music identification” “fixed precision” · “audio fingerprinting” versions hard negatives thresholds · Fenet similar music detection · “open-set” audio identification false alarms · arXiv full-text version retrieval.


---

# Do 30-second gains survive longer plays?

*Claim 5   /   Partly known   ·   High confidence · Novelty assessment*

Method rankings depend on duration, and past experiments show both convergence and persistent advantages. I found no paired, risk-matched DJ study at exactly 30, 60 and 90 seconds.

## What previous duration comparisons measured

| Study and population | Authors’ result | Limit of the comparison |
|---|---|---|
| [04](https://archives.ismir.net/ismir2014/paper/000122.pdf) Panako, about 30,000 Jamendo references | Longer probes generally helped. For coupled speed, 20 to 40 s helped more than 40 to 60 s. | The pair comparator in the plotted comparisons uses 40 s. This is not a two-method duration interaction. |
| [41](https://www.ee.columbia.edu/~dpwe/pubs/EllisWP11-echoprint.pdf) Echoprint, 100,000 files plus 2,000 absent queries | Weighted error was 0.0109 at 30 s and 0.0030 at 60 s for WAV. Recompressed MP3 improved much less. | An audio-quality interaction for one system. The metric is a weighted error probability. |
| [24](https://arxiv.org/abs/2603.23947) FMA, 500 targets and 10,000 distractors | VLAFP vs NAFP top-1 was 59.55 vs 53.85% at 1 s, 96.00 vs 96.10% at 5 s and 99.20 vs 99.15% at 10 s. | Strong convergence near a ceiling. Short closed-set probes under noise and room effects. |
| [14](https://www.mangolassi.org/covell/pubs/detection2007_CB.pdf) Waveprint, 35,000 min, 1,000 probes | Authors report over 80% relative error reduction against their comparator at both 30 and 60 s. | Counterexample to a universal disappearance. The head-to-head comparison excluded timing changes. |

## What to test

Hold the event, competing music, speed and query centre fixed, then reveal nested 30, 60 and 90 s crops. This estimates the value of more evidence among long plays. Separately report naturally short plays against naturally long plays. A DJ may reserve 20 s for a teaser and 90 s for a main track, so the two populations differ.

Convergence is not inevitable. A sample-identification comparison [51](https://arxiv.org/abs/2506.14684) has a larger top-1 gap at 20 s than at 5 s. Longer context can disambiguate shared passages [P3](https://patents.google.com/patent/WO2011140269A1) or introduce a second track.

> **A disappearing advantage needs positive evidence.** Define G(t) as recall of A minus recall of B. Give paired intervals for G(30), G(60), G(90) and G(30) − G(90). Predefine a practically negligible band. An interval crossing zero alone is inconclusive. Check ceiling effects, speed drift, unequal overlap and common-intro ambiguity.

**Searches run**  “audio fingerprinting” “30” “60” “90” query length · fingerprinting duration performance convergence threshold · “Segment Length Matters” · “Variable-Length Audio Fingerprinting” · music identification 30-second 60-second probes Waveprint.


---

# How do false matches grow with the catalogue?

*Claim 6   /   Known   ·   High confidence · Novelty assessment*

The broad experiment has already been done on real DJ mixes. A repeated curve over realistic personal collections would add evidence about the cause and shape of growth.

## The direct DJ benchmark

Sonnleitner, Arzt and Widmer [08](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf) compared three methods on eight Disco and ten Mixotic sets, initially with 296 and 723 reference tracks. They then tested the quad method on both collections combined with roughly 430,000 Jamendo tracks. The numbers below are **specificity on unreferenced seconds**, not false tracks per hour.

| Real sets | Original index, label entire 20 s | Expanded index, label entire 20 s | Expanded index, use reported span |
|---|---|---|---|
| Disco | 94.2% | 71% | 89% |
| Mixotic | 92.7% | 56% | 80% |

The expanded Mixotic index contained a genuinely played track missing from the original ground truth. Calling this identification false biases the comparison. Changing the span policy also changes measured sensitivity. Compare the first two columns for size and the last two for scoring policy.

## Contradictions and neighbouring tasks

In a paired 1,000 to 20,000 track experiment [06](https://www.dafx14.fau.de/papers/dafx14_reinhard_sonnleitner_quad_based_audio_fingerpr.pdf), quads held up on present 15 s tempo queries, with added false positives mainly at large coupled speed changes. Fenet et al. saw zero false alarms at 7,309 and 30,000 references on different streams [02](https://perso.telecom-paristech.fr/grichard/Publications/ISMIR_2011_Fenet.pdf). Neither finding establishes size-independent open-set behaviour.

Yesiler et al. added 0, 15k, 30k, 45k and 55.7k songs to 1,298 concert references. The post-classifier false segment counts were 177, 220, 217, 241 and 244 [17](https://arxiv.org/abs/2101.02098). These are version-retrieval errors. Bhattacharjee et al. scale synthetic distractor vectors, a different unit again [45](https://arxiv.org/abs/2509.18620).

Haseeb et al. [49](https://arxiv.org/abs/2606.17301) already span the requested scale with FMA catalogues of 100, 1,000, 5,000, 10,000 and 25,000. That comparison measures closed-set identification. Their open-set test is separate. A broad claim based on scale endpoints alone is especially vulnerable.

> **Contribution to aim for**  Keep target availability fixed. Vary unrelated and version-rich additions separately, with repeated nested draws. Report unique recordings and indexed hours alongside file counts. Measure both the deterioration at frozen cutoffs and the recall cost of recalibration.

**Searches run**  “audio fingerprinting” “database size” false positives · “extended database” DJ Mixotic Jamendo · version retrieval setlist reference set size · synthetic latent fingerprint generation · distractor size sample identification.


---

# Can two fragments support one play?

*Claim 7   /   Known   ·   High confidence · Novelty assessment*

Joining fragments, tolerating interruptions and estimating offset changes all have precedents. The narrower question is whether a blind search can correctly rescue a weak DJ play without fusing distinct plays.

## Three different alignment problems

| Event | Expected source time versus mix time | Closest evidence |
|---|---|---|
| Masking, dropout or silent break | The same line resumes. Reference time advanced during missing evidence. | Wang’s offset votes tolerate missing points [01](https://labrosa.ee.columbia.edu/~dpwe/papers/Wang03-shazam.pdf). Same-offset runs are joined in edited radio and TV [44](https://doi.org/10.1007/s11042-020-09912-4). |
| Needle skip, hot cue, repeated loop | A new intercept after a forward or backward discontinuity. Slope may stay fixed. | Ramona and Peeters [15](https://www.dafx.de/paper-archive/2011/Papers/94_e.pdf) fit fragments with a shared slope and distinct offsets. Duong and Thudor [43](https://dihana.cps.unizar.es/proceedings/ICASSP/2013/pdfs/0003632.pdf) retain multiple diagonals for reordered film edits. |
| Tempo drift, reset or replay | A slope change, or a fresh occurrence. Identity alone cannot tell whether it is one play. | Known-source DJ transcription illustrates loops and non-linear mapping [12](https://arxiv.org/abs/2410.04198). DJ sequence merging predates this study [09](https://www.cp.jku.at/research/papers/Sonnleitner_Dissertation.pdf) [P5](https://patents.google.com/patent/US20190272834A1/en). |

## What the closest work demonstrated

In [15](https://www.dafx.de/paper-archive/2011/Papers/94_e.pdf), 29 of 30 deliberately wrong annotations were detected among 100 radio occurrences. That number measures annotation verification. In [43](https://dihana.cps.unizar.es/proceedings/ICASSP/2013/pdfs/0003632.pdf), 264 synthetic film edits gave synchronization F1 of 0.97 for removals and 0.92 for reordering. Both had strong information about which signals should align.

The DJ sequence detector in [09](https://www.cp.jku.at/research/papers/Sonnleitner_Dissertation.pdf) merges nearby same-file runs, prunes short runs, then merges again. Its automatic 50 s minimum is critical for your short-play comparison. A patent explicitly allows neighbouring query fragments to match non-neighbouring reference fragments with a position penalty [P6](https://patents.google.com/patent/US10540395B2/en).

> **Decisive test**  Compare no linking, same-intercept gaps and penalized intercept changes. Score recovery where both sides individually fail. Add separate plays of the same record, shared-break neighbours and brief cutaways as hard negatives. Preserve the two supported spans even when one event ID links them.

**Searches run**  “audio fingerprinting” gaps discontinuities edit synchronization · “movie synchronization” audio landmark cuts · DJ loops jumps transcription NMF · site:patents.google.com audio fingerprint skipping nonconsecutive portions · radio partial matches insertions.


---

# Landmarks, speed and confidence

*Evidence table  1 / 4   ·   studies 01–06 · Evidence table  ·  24 studies*

The first three columns summarize the publications. The last column gives the review’s interpretation. Select any title to open its source. **F** = full text read for the cited material.

| Work and link | Method | Data and reported result | Relevance to this study |
|---|---|---|---|
| **01 · F** A. Wang · ISMIR 2003. [An Industrial-Strength Audio Search Algorithm](https://labrosa.ee.columbia.edu/~dpwe/papers/Wang03-shazam.pdf). §§2–3, Fig. 4. | Spectral peak pairs. Vote for a common time offset and threshold the strongest incorrect score. | 250 sample recognitions, 5/10/15 s and pub noise, 10k popular tracks. Also reports mixed-source identification and apparent errors due to sampling. | Foundation for A, overlapping sources and false-alarm control. No search over tempo hypotheses. |
| **02 · F** S. Fenet, G. Richard & Y. Grenier · ISMIR 2011. [A Scalable Audio Fingerprint Method with Robustness to Pitch-Shifting](https://perso.telecom-paristech.fr/grichard/Publications/ISMIR_2011_Fenet.pdf). §§3.5, 4.2–4.3, Tables 1–2. | CQT peak pairs and votes across twelve overlapping frames. | Seven days of RTL radio, 7,309 references. Proposed 447/459 vs Wang 381/459, zero observed alarms for both. Also tests 30k references. | Direct half-hop and multi-window precedent. No phase-controlled replay. |
| **03 · F** J. Van Balen, M. Haro & J. Serrà · CMMR 2012. [Automatic Identification of Samples in Hip Hop Music](https://vbn.aau.dk/ws/files/75169177/CMMR2012ProcceedingsFinal.pdf#page=561). §2, Tables 2–3, proceedings PDF p. 561 onward. | Peak-pair parameter study, overlapping queries, repitch grid plus local landmark scaling. | 76 hip-hop queries, 104 verified relationships, 68 source songs plus 320 distractors. Best mean average precision (MAP) 0.390 and correct source ranked first on 29/76. | Prior search over copies of query audio. The retrieval target is a sample donor. See [28](https://www.iiia.csic.es/media/filer_public/4f/fe/4ffe4c5b-f001-4a19-bcbb-d91030aa237a/5014.pdf). |
| **04 · F** J. Six & M. Leman · ISMIR 2014. [Panako – A Scalable Acoustic Fingerprinting System Handling Time-Scale and Pitch Modification](https://archives.ismir.net/ismir2014/paper/000122.pdf). Figs. 2–6, evaluation and discussion. | Constant-Q event triplets. Relative frequency and time features, then alignment. | Around 30k Jamendo songs. Altered 20/40/60 s fragments plus absent queries. No false positives observed in this test. Performance varied with pitch bins and duration. | Basis of B. Contrast the low false-alarm observation with [08](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf). Different test populations. |
| **05 · F** J. Six · ISMIR late-breaking demo 2021. [Panako 2.0 – Updates for an Acoustic Fingerprinting System](https://biblio.ugent.be/publication/8726851/file/8726856.pdf). §§2–3, Figs. 1–2. | Constant-Q nonstationary Gabor transform, near-exact hashes, linear time fit. | Free Music Archive (FMA) probes of 10 and 20 s with 80% of files indexed. At +10% speed, 20 s top-1 true-positive rate rose from 18% to 83% over the 2014 system. | The 2016 comparison cannot stand in for B. Separate improved peak extraction from chaining. |
| **06 · F** R. Sonnleitner & G. Widmer · DAFx 2014. [Quad-Based Audio Fingerprinting Robust to Time and Frequency Scaling](https://www.dafx14.fau.de/papers/dafx14_reinhard_sonnleitner_quad_based_audio_fingerpr.pdf). §6, Figs. 5–7. | Four spectral points, normalized geometry, neighbourhood lookup and verification. | 100 source songs, 15 s excerpts. Reused probes against 1k and 20k full songs. Performance similar overall, with extra errors at large speed changes. | Essential counterexample to a universal size penalty. Separate tempo and speed tests. |

> **Reading the numbers**  A true-positive rate on modified clips, top-1 retrieval and detection of a track anywhere in a long broadcast have different denominators. These figures cannot be ranked across rows.


---

# DJ identification and reconstruction

*Evidence table  2 / 4   ·   studies 07–12 · Evidence table  ·  24 studies*

The first three columns summarize the publications. The last column gives the review’s interpretation. Select any title to open its source. **F** = full text read for the cited material.

| Work and link | Method | Data and reported result | Relevance to this study |
|---|---|---|---|
| **07 · F** R. Sonnleitner & G. Widmer · IEEE/ACM TASLP 24, 2016, 409–421. [Robust Quad-Based Audio Fingerprinting](https://doi.org/10.1109/TASLP.2015.2509248). Author manuscript pp. 10–11, §VII, Table I. | Quad fingerprints with independent time and frequency scales, local peak verification. | 100k references. Specificity 0.9617 on 18,229 screened absent Jamendo probes and 0.9726 on 50,000 other probes, each 20 s. Suspected duplicates. | Go beyond metadata deduplication. Use the thesis [09](https://www.cp.jku.at/research/papers/Sonnleitner_Dissertation.pdf) for the explicit remix observation. |
| **08 · F** R. Sonnleitner, A. Arzt & G. Widmer · ISMIR 2016, 185–191. [Landmark-Based Audio Fingerprinting for DJ Mix Monitoring](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf). §§3–6, Tables 1–2 and Extended Database. | Pairs, triplets and quads. Top ID covers each non-overlapping 20 s block. | 8 Disco and 10 Mixotic mixes. Correct referenced seconds on Mixotic were 63.7%, 36.0% and 87.6% respectively. Quads lost specificity with 430k additions. | Closest direct benchmark. Respect scoring spans, incomplete references and the age of the compared systems. |
| **09 · F** R. Sonnleitner · PhD thesis, JKU Linz 2017. [Audio Identification via Fingerprinting. Achieving Robustness to Severe Signal Modifications](https://www.cp.jku.at/research/papers/Sonnleitner_Dissertation.pdf). §4.6.1 p. 75, §6.2.6 pp. 107–111, chs. 7–8. | Whole-recording quad matches, sequence merging, pruning and duplicate audit. | On expanded Mixotic, Table 8.1 reports 0.88 accuracy, 0.96 precision and 0.90 specificity. Also reports high-score electronic remix errors. | Closely related to [07](https://doi.org/10.1109/TASLP.2015.2509248) [08](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf). Corrected labels and multiple changes confound a direct attribution to joining. |
| **10 · F** N. Glazyrin · ISMIR 2014. [Towards Automatic Content-Based Separation of DJ Mixes into Single Tracks](https://archives.ismir.net/ismir2014/paper/000311.pdf). §4, Tables 4–5. | Merge segments using spectral content and supplied mix structure. | 103 mixes, mostly trance and house. Both methods struggled with variable track lengths. Mean absolute distance 330.67 s for the proposed method on only two DnB sets. | Short segments can be absorbed in segmentation. Different failure from insufficient fingerprint votes. |
| **11 · F** T. Kim, M. Choi, E. Sacks, Y.-H. Yang & J. Nam · ISMIR 2020. [A Computational Analysis of Real-World DJ Mixes Using Mix-To-Track Subsequence Alignment](https://program.ismir2020.net/static/final_papers/352.pdf). §§2–6, Table 1, tempo and cue analyses. | Beat-synchronous chroma and MFCC subsequence dynamic time warping (DTW). | 1,557 retained sets, 13,728 unique tracks, 24,202 plays. Estimated tempo change under 5% for 86.1%, under 10% for 94.5%. | Useful speed prior, conditional on successful collection and alignment. Semitone estimates cannot identify a key-lock switch. |
| **12 · F** É. P. André, D. Fourer & D. Schwarz · preprint 2024. [DJ Mix Transcription with Multi-Pass Non-Negative Matrix Factorization](https://arxiv.org/abs/2410.04198). §§I, III, V, Fig. 3. | Multi-pass non-negative matrix factorization (NMF) of known sources. | 1,931 generated UnmixDB v1.1 mixes. An example captures a looped mashup. Affine DTW gave better warp error on constant-scale material. | Evidence for non-linear paths after retrieval. The loop illustration supplies no estimate of blind jump recall. |

> **Citation distinction**  The doctoral study extends the DJ and quad papers. Count it as one research programme. Its changed reference annotations are particularly important when interpreting apparent gains.


---

# Related errors, timing and reuse

*Evidence table  3 / 4   ·   studies 13–18 · Evidence table  ·  24 studies*

The first three columns summarize the publications. The last column gives the review’s interpretation. Select any title to open its source. **F** = full text read for the cited material.

| Work and link | Method | Data and reported result | Relevance to this study |
|---|---|---|---|
| **13 · F** S. Fenet, Y. Grenier & G. Richard · ISMIR 2013, 569–574. [An Extended Audio Fingerprint Method with Capabilities for Similar Music Detection](https://archives.ismir.net/ismir2013/paper/000046.pdf). §§2.4, 4.2, Tables 2–3, pp. 573–574. | Extended fingerprint pairs, temporal checks, DTW and adaptive thresholds. | Four days of radio, 15,007 one-minute references. Exact / similar / other detections were 254 / 5 / 0 for SAF and 253 / 28 / 8 for ESAF. | Closest earlier separation of related and unrelated alarms. Similar items include live and cover versions. |
| **14 · F** M. Covell & S. Baluja · ICASSP 2007. [Known-Audio Detection Using Waveprint. Spectrogram Fingerprinting by Wavelet Hashing](https://www.mangolassi.org/covell/pubs/detection2007_CB.pdf). §§3–4, Fig. 1, Table 1. | Wavelet hashes, DTW, temporal coverage and a learned decision. | 35k min of audio. 1,000 probes with and without the source. Halving reference stride from 0.928 to 0.464 s reduced equal-error rate by 28% relatively. | Shows stride and temporal support matter. Reference stride differs from a final decision grid. |
| **15 · F** M. Ramona & G. Peeters · DAFx 2011. [Automatic Alignment of Audio Occurrences. Application to the Verification and Synchronization of Audio Fingerprinting Annotation](https://www.dafx.de/paper-archive/2011/Papers/94_e.pdf). §§4.2–4.5, 5–6. | Fit common-slope segments with different offsets to fingerprint matches. | 100 Quaero radio occurrences, 30 deliberately wrong annotations. Detected 29 of those errors. Models insertions and cuts. | Strong precedent for piecewise alignment given a proposed ID and approximate time. |
| **16 · F** G. Cortès, A. Ciurana, E. Molina, M. Miron, O. Meyers, J. Six & X. Serra · ISMIR 2022. [BAF. An Audio Fingerprinting Dataset for Broadcast Monitoring](https://0110.be/files/publications/2022/2022.ISMIR.Cortes.BAF.pdf). §§3–4, Fig. 3, Table 3. | Broadcast monitoring with match-level and time-based scoring. | 57 h TV vs 2,000 references. Match F1 / seconds F1 were 0.81 / 0.47 for PeakFP and 0.49 / 0.12 for Panako 2.0. | An apparent track hit can localize little of a play. Their annotation scheme can accept some edits. |
| **17 · F** F. Yesiler, E. Molina, J. Serrà & E. Gómez · 2021 manuscript. [Investigating the Efficacy of Music Version Retrieval Systems for Setlist Identification](https://arxiv.org/abs/2101.02098). §§2.3–3.2, Tables 2, 4–5. | Version retrieval on sliding concert windows, consolidation and a duration/distance classifier. | 75 concerts, 99.5 h, 1,298 references. Re-MOVE at 120 s / 30 s hop identified 67.8% of annotated segments after filtering, 56.2% with 55.7k extras. | A genuine graded size experiment. Covers live versions with a single label at each instant. |
| **18 · F** J. Hockman & M. E. P. Davies · DAFx 2015. [Computational Strategies for Breakbeat Classification and Resequencing in Hardcore, Jungle and Drum & Bass](https://repositorio.inesctec.pt/server/api/core/bitstreams/3805bee7-922e-41ae-ab53-f77fd30e6329/content). §3, Tables 1–2. | Breakbeat classification from drum timbre, using support vector machines and neural models. | 93 passages, 31 per break, mean three-way accuracy 87.1%. Separate 148 Amen / 132 other examples, 83.6% class mean per drum. | Direct jungle and DnB evidence. Shared breaks can be recognized, but the study did not measure wrong track credits. |

> **Scoring matters**  A known sample is a positive for sample retrieval. Crediting its donor as a separately played DJ track is a false event unless that donor was itself played.


---

# Neural fingerprints and versions

*Evidence table  4 / 4   ·   studies 19–24 · Evidence table  ·  24 studies*

The first three columns summarize the publications. The last column gives the review’s interpretation. Select any title to open its source. **F** = full text read for the cited material.

| Work and link | Method | Data and reported result | Relevance to this study |
|---|---|---|---|
| **19 · F** S. Chang, D. Lee, J. Park, H. Lim, K. Lee, K. Ko & Y. Han · ICASSP 2021. [Neural Audio Fingerprint for High-Specific Audio Retrieval Based on Contrastive Learning](https://arxiv.org/abs/2010.11910). §4, Table 3. | Contrastive CNN, segment embeddings and sequence search. | Nominal 100k-song FMA database. Table 3 exact-segment top-1 for 128 dimensions rose from 62.2% at 1 s to 95.6% at 10 s. | Canonical learned baseline. Check the sequence-sampling caveat in [21](https://arxiv.org/abs/2506.22661). |
| **20 · F** G. Cortès-Sebastià, B. Martin, E. Molina, X. Serra & R. Hennequin · ISMIR 2025. [PeakNetFP. Peak-Based Neural Audio Fingerprinting Robust to Extreme Time Stretching](https://arxiv.org/abs/2506.21086). §§3.3–4.2, Fig. 4. | Contrastive learning on sparse spectral peaks treated as point clouds. | 500 FMA clips plus a stated 100k distractor tracks. For 10 s queries, over 98% hit rate at rank one for stretch factors 0.7–1.4 and over 90% at extremes tested. | Strong modern comparator for key-locked tempo. No guarantee for varispeed, unknown songs or layered audio. |
| **21 · F** R. O. Araz, G. Cortès-Sebastià, E. Molina, J. Serrà, X. Serra, Y. Mitsufuji & D. Bogdanov · ISMIR 2025. [Enhancing Neural Audio Fingerprint Robustness to Audio Degradation for Music Identification](https://arxiv.org/abs/2506.22661). §3.4, Tables 6–7. | Neural music fingerprints with revised training, degradation and benchmark design. | 95,163 FMA tracks and 3,692 real venue pairs. On real track ID, NMFP vs GraFP reached 63.9 vs 46.6% at 1 s and 84.6 vs 82.5% at 10 s. | A narrowing gap. Venue pairs were selected with prior matching. The authors identify cross-track sequences in an earlier protocol. |
| **22 · F** S. Singh, K. Bhat, X. Riley, B. Resnick, J. Thickstun & W. De Brouwer · NeurIPS workshop manuscript 2025. [Robust Neural Audio Fingerprinting Using Music Foundation Models](https://arxiv.org/abs/2511.05399). §§2–3, Tables 1–2. | Fine-tuned music foundation model, candidate filtering and robust line fitting. | MuQ on Pex-Hard-Medium, 1,000 synthetic queries and 953 references. Track, bounding-box and length F1 were 87.3%, 74.7% and 81.4%. | Multi-source localization and a time/pitch test. The segment procedure fits one strongest line per pair. |
| **23 · F** R. O. Araz, J. Serrà, Y. Mitsufuji, X. Serra & D. Bogdanov · ISMIR 2026 manuscript. [Unified Music Identification for Tracks and Versions](https://arxiv.org/abs/2608.19919). §5.1, Tables 1, 3–5. | Joint track and version retrieval. Changes embedding context and grid alignment. | Discogs-VI validation, 10 s clean queries, exhaustive search. Fish exact / family 92.7 / 99.6% vs 99.9 / 100% after alignment, Table 4. | Closest precedent for joint phase and version effects. Query placement uses the known reference grid. |
| **24 · F** H. Chen, H. Meng, H. Zeng, R. Rossi, L. Lu & J. Kimball · ACM Multimedia 2026 manuscript. [Variable-Length Audio Fingerprinting](https://arxiv.org/abs/2603.23947). §5.2, Tables 3 and 7, appendices B and H. | Variable-length neural fingerprinting, plus fixed-window comparisons. | FMA, 500 targets and 10k distractors. Top-1 gap vs NAFP fell from 5.70 points at 1 s to 0.05 at 10 s. Separate broadcast tests include variable duration. | Duration convergence is established at shorter scales. The FMA comparison did not simulate beatmatching. |

> **Comparison rule**  A forced top-1 method needs a time-localized rejection stage for this task. If that is infeasible, report its closed-set retrieval separately and explicitly limit claims about complete systems.


---

# Which DJ mixes can be evaluated?

*Data inventory  /  audio, metadata and access · Public data  ·  1 / 2*

**F** = full text of the relevant paper section or dataset record read. Links open the source records. Download bundles and third-party media were not tested file by file.

| Corpus and access | Size, style and labels | Licence and evaluation limits |
|---|---|---|
| **JKU Mixotic** · real  [D1](https://www.cp.jku.at/datasets/fingerprinting/) [D2](https://creativecommons.org/licenses/by-nc-nd/3.0/) [08](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf) **F**. Follow the three JKU links for mixes, annotations and references. | 10 sets, about 11 h 23 min. Techno, Chicago house, dub-techno and related styles. 723 reference tracks, 118 played from that pool. Ordered identities and approximate boundaries. | JKU links CC BY-NC-ND 3.0 for mixes. References are free or CC, with individual credits to check. Boundaries mark the previous fade-out. They cannot validate both audible sources during a transition. |
| **UnmixDB** · generated  [D3](https://doi.org/10.5281/zenodo.1422385) [D4](https://explore.openaire.eu/search/dataset?pid=10.5281%2Fzenodo.1422385) [34](https://zenodo.org/records/1422385/files/schwarz-fourer-ismir2018late-breaking-unmixdb.pdf?download=1) [12](https://arxiv.org/abs/2410.04198) **F**. Download six Zenodo sets, 4.2 GB. | Three EDM excerpts per mix, 12 intended variants per playlist. Start, end, cue, BPM and speed labels. Set 123 alone lists 444 mixes. André et al. report 1,931 renders in v1.1. | Deposit metadata lists CC BY-NC-ND, version unresolved. Verify the archive manifest before quoting a total. Source excerpts splice introductions and endings. Shares recordings with JKU. |
| **Raveform** · real  [D5](https://huggingface.co/datasets/taejunkim/raveform/tree/main) [37](https://doi.org/10.5334/tismir.288) **F**. 479 MB archive on Hugging Face. Obtain linked audio separately. | 4,902 mixes, 6,522 h, 56,873 unique tracks, 73,505 plays, 53,780 transitions. Techno, trance, DnB, house. Tracklists, beats, estimated alignments and 1,423 expert-annotated track structures. | CC BY 4.0 label for the dataset. External audio has separate rights. Only 342 mixes fully identified. Reported alignment statistics exclude match rates below 0.1. Manual checks needed for versions and brief plays. |
| **The DJ Mix Dataset** · real  [D6](https://huggingface.co/djmix/datasets) [D7](https://huggingface.co/datasets/djmix/transitions) [36](https://mac.kaist.ac.kr/pubs/KimYangNam-dafx2022.pdf) **F**. Download tabular data from the dataset pages. | Listings show about 5,040 beat records for mixes, 63k for tracks and 64.7k transition rows. Includes IDs, cue times and warp paths. The 2022 study analysed 52,910 unique tracks and 50,742 transitions. | No explicit reuse licence found on the inspected listings. Audio not supplied there. Row counts and analysis subsets differ. Check overlap with Raveform, also sourced from MixesDB. |
| **Mixotic DnB releases** · real  [D8](https://www.mixotic.net/dj-sets/drum-n-bass/180) [D9](https://www.mixotic.net/dj-sets/drum-n-bass-downtempo-breaks/238) [D10](https://www.mixotic.net/about.php) **F**. Open the two release pages and follow the track credits. | Basskaya, set 180, 70 min 20 s, 16 entries. Karel Craft, set 238, 47 min 56 s, 27 entries, DnB, breaks and downtempo. Ordered playlists. | Label advertises CC music. Check the individual mix and reference terms. Useful for hand labelling. No complete source-time or version annotations on the release pages. |

> **Selection**  Use JKU for historical comparability, UnmixDB for known transformations and a hand-checked DnB subset for the central claim. Keep all variants, overlapping releases and shared source recordings on one side of the split.

The private Disco set in [08](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf) is unavailable. The 1,557-set 1001Tracklists analysis in [11](https://program.ismir2020.net/static/final_papers/352.pdf) is described as nonpublic by [37](https://doi.org/10.5334/tismir.288). Neither should be presented as a downloadable benchmark.


---

# Data for difficult negatives and edits

*Data inventory  /  auxiliary resources · Public data  ·  2 / 2*

These resources help construct or check an evaluation. They do not supply a complete benchmark for open-set DJ identification. **F** = full record or relevant text read.

| Source and access | What is available | Terms, limits and recommended use |
|---|---|---|
| **JKU Jamendo** [D1](https://www.cp.jku.at/datasets/fingerprinting/) **F**. Fetch the reference and query ID lists. | 428,722 real full tracks in the thesis reference list. Broad genres. Separate query IDs. | ID list, no blanket audio licence. Recover available files under track terms. Preserve a dated manifest. Suitable for a heterogeneous distractor control. |
| **BAF** [D11](https://doi.org/10.5281/zenodo.6868083) [16](https://0110.be/files/publications/2022/2022.ISMIR.Cortes.BAF.pdf) **F**. Request from Zenodo with study details. | 3,425 real 60 s TV clips, 88 with no matches. 2,000 production tracks, 8 kHz mono. Three annotators per clip, identities and cross-timestamps. | Noncommercial research, attribution to Epidemic Sound and authors, no derivatives, generation or synthesis. Preselection by another matcher biases prevalence. External monitoring check only. |
| **WhoSampled-130k** [D12](https://doi.org/10.5281/zenodo.22679688) [31](https://arxiv.org/abs/2609.15465) **F**. Restricted Zenodo record. | 91,967 annotated sample relations, 131,539 tracks per deposit. Positions and YouTube IDs, no audio. | Internal noncommercial scientific use. Credit WhoSampled and paper. Restrictions on sharing and modification. Use as leads for shared material. Missing links cannot rule out reuse. |
| **Drum Breaks Dataset** [D15](https://www.audiolabs-erlangen.de/resources/MIR/DrumBreakDB) **F**. CSV list, links and contact route. | 287 source recordings, including The Winstons at ID 285. Page lists segment file links and asks users to contact authors for annotations. | Linked media described as educational only. No blanket redistribution licence stated. Check break provenance manually. A break in an original is not evidence that two DJ tracks sampled it. |
| **EDM-CUE** [D16](https://huggingface.co/datasets/disco-eth/edm-cue) **F**. Download the metadata tables. | 4,710 track rows. About 21,000 expert cue points, beat grids, keys, genre and Deezer IDs. | Dataset labelled MIT. Source audio separate. Plausible cue locations for designed jumps. A cue marker alone does not establish that a DJ used it. |
| **MixesDB** [D13](https://www.mixesdb.com/w/MixesDB:Legal_Stuff) [D14](https://www.mixesdb.com/w/MixesDB:About) **F**. Consult original mix listings. | Community tracklists and audio links. A changing catalogue of real sets, with incomplete IDs and approximate times. | Community content ordinarily CC BY-SA 3.0 US per legal page. Check exceptions and third-party media. Use to corroborate labels, never as exhaustive negative truth. |

> **A useful paired control**  Match UnmixDB renders against the supplied excerpts and then against the corresponding full tracks. The introduction-to-ending splice can create a forward jump only in the full-track alignment [34](https://zenodo.org/records/1422385/files/schwarz-fourer-ismir2018late-breaking-unmixdb.pdf?download=1). Verify each splice and both sides’ audibility first. This is a proposed experiment.


---

# Baselines that isolate the contribution

*Protocol  /  proposed comparisons · Evaluation design*

Compare complete systems and, separately, give both candidate generators the same downstream decision rule. That separates better retrieval from better evidence aggregation.

| Priority | Comparison | What it establishes |
|---|---|---|
| **Essential** | Single-speed Wang-style pairs [01](https://labrosa.ee.columbia.edu/~dpwe/papers/Wang03-shazam.pdf), then the same pairs with the full grid, refinement and multi-window rule. | Attribution of gains to speed coverage, later searches and acceptance. Include an ordinary single-offset vote and the half-hop baseline [02](https://perso.telecom-paristech.fr/grichard/Publications/ISMIR_2011_Fenet.pdf). |
| **Essential** | Triplet alignment as described in [04](https://archives.ismir.net/ismir2014/paper/000122.pdf) [05](https://biblio.ugent.be/publication/8726851/file/8726856.pdf), with and without your cross-window chaining. Compare both front ends under a common event scorer. | How much is explained by local invariance, longer temporal context and verification. State which 2014 or 2021 choices were reproduced. |
| **Strong** | Quad search plus verification [06](https://www.dafx14.fau.de/papers/dafx14_reinhard_sonnleitner_quad_based_audio_fingerpr.pdf) [07](https://doi.org/10.1109/TASLP.2015.2509248) [08](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf). For a matched historical panel also use 20 s queries and one label per block. | Most directly relevant historical DJ comparator. If unavailable, give a separate published-results table with exact protocol differences. |
| **Strong** | Contrastive neural baseline [19](https://arxiv.org/abs/2010.11910) or NMFP [21](https://arxiv.org/abs/2506.22661), plus a stretch-robust method such as PeakNetFP [20](https://arxiv.org/abs/2506.21086). | Test the modern alternative on key lock and control for training domain. Retain the same unknown periods, catalogue and event policy. |
| **Diagnostic** | Known-ID subsequence DTW [11](https://program.ismir2020.net/static/final_papers/352.pdf), constant line, two-line fit [15](https://www.dafx.de/paper-archive/2011/Papers/94_e.pdf), and NMF [12](https://arxiv.org/abs/2410.04198) on an aligned subset. | Separates retrieval errors from localization and source-time estimation. An oracle knows the answer upstream. |
| **Diagnostic** | Top-1 vs runner-up margin and a tie-break that discounts common material [P4](https://patents.google.com/patent/WO2016189307A1/en). Include a version-aware ranker if possible [23](https://arxiv.org/abs/2608.19919). | Tests whether a calibrated abstention rule or version-specific evidence removes a claimed fingerprint advantage. |

## A fair clean-room comparison

Use independent reproductions from papers for any executable baseline, or externally supplied predictions under a permitted protocol. Document the transform engine, sample rate, parameter deviations, index construction, training exposures, hardware and validation budget. Distinguish your systems from the authors’ named systems.

> **Scope limit**  A careful two-system experiment can support a mechanism claim. A claim of general superiority over current methods needs matched modern comparisons. Never put published top-1 scores from different query sets into a common ranking.


---

# Score plays, time and false names

*Protocol  /  proposed primary endpoints · Evaluation design*

Choose the exact recording as the primary target. A second table can give credit for a correct family. Preserve simultaneous labels and distinguish a correct detection from a correct time span.

## Freeze the reference policy

Give each play an event ID, a set of admissible master IDs, one or more audible intervals, optional source-time paths and an uncertainty mask. Collapse verified identical reissues. Record remasters, edits, VIPs and remixes as typed relationships with a predeclared strict and permissive scoring policy. A shared-break edge is separate. If the played portion is identical across editions, record that ambiguity and score both strict and admissible-set outcomes.

| Endpoint | Proposed counting rule |
|---|---|
| **Event precision, recall and F1** | One-to-one matching of predicted and annotated events with compatible ID. Maximize number matched then temporal intersection over union (IoU). Example primary IoU ≥ 0.30 with 0.10 and 0.50 sensitivity checks. Additional detections are false events. |
| **Time precision and recall** | Use the intersection of predicted and true (master, time) sets over predicted or true track-seconds. Union same-ID spans first. Two concurrent masters supply two track-seconds per second. Report onset and offset median and 90th percentile error. |
| **Wrong-version risk** | Fraction of family-present, master-absent opportunities with at least one reported family substitute. Also report substitutions when the master is available, and separate sample-donor credits per hour. |
| **Other errors** | Wrong unrelated events per fully audited unknown hour, all false events per reviewed mix hour, unknown-time specificity and incorrect known IDs. Use one fixed rule for grouping adjacent predictions. |
| **Retrieval and continuity** | Candidate recall at ranks 1, 5 and 20 before rejection. Show gate failures, splits per play, false merges and onset of first reliable ID. For known paths, report tempo, pitch, offset and jump errors. |
| **Cost** | Index bytes per audio hour, build speed, median and p95 search seconds per mix hour, peak RAM and device. Include extra passes. Report speedups for equal recall and risk. |

> **Denominators**  Publish micro totals and per-mix macro results. Separate observed, nominally unknown and unreviewed durations. Unreviewed audio supplies no true negatives. Provide counts alongside percentages, especially for rare short plays.


---

# Calibrate on the errors that matter

*Protocol  /  a testable version of claim 4 · Evaluation design*

A related-version rate is only comparable when both systems face the same opportunities to make that error. Use the same audio in counterfactual catalogues.

| Catalogue condition | Correct behaviour | Outcome to record |
|---|---|---|
| Master and relatives present | Return exact or admissible master. | Recall, family substitution and extra names. |
| Master removed, relatives remain | Abstain for this source. Other decks can still be correct. | Probability of naming any relative. Include a difficult remix or VIP in each eligible trial. |
| Entire family removed, break donors retained | Abstain unless a donor is itself played. | Wrong donor credits, distinguishing direct reuse from a common third source. |
| No related material known | Abstain on audited unknown time. | Unrelated false events per hour and fraction of time falsely labelled. |

## Operating points and uncertainty

**1. Split first.** Separate development and test by DJ, mix and master family where feasible. Audit large donor networks and report shared-break leakage separately [31](https://arxiv.org/abs/2609.15465). Keep the same transform draws and negative pools for A and B. Use the original score defaults as a separate comparison.

**2. Choose a policy on development data.** For each method maximize exact-play recall subject to two ceilings, related substitutions per eligible opportunity and unrelated calls per unknown hour. Predeclare a small range of usable budgets. Tune the complete cascade after all speeds, refinements, grids, chaining and deduplication.

**3. Freeze and report.** Show each achieved test rate, coverage, recall and confidence interval. A shared ceiling is not equality. For an equal-rate claim report the supported common points on recall-versus-risk curves, the empirical steps bracketing the target and a prespecified tolerance for residual imbalance. Flag unattainable rates. Do not select test thresholds for deployment.

**4. Quantify the difference.** Resample paired mixes, with a sensitivity analysis clustering repeated families or DJs. Repeat calibration inside resamples to propagate its uncertainty. For a claim of equivalence require the paired interval to fit inside the stated margin. Show the difference in method gaps before and after calibration.

> **Planning check**  Under independent Bernoulli opportunities, zero errors in 300 trials gives a one-sided 95% upper bound of 1 − 0.05^(1/300) ≈ 0.99%. Under a homogeneous Poisson model, zero events in 30 h gives roughly 0.10 per hour. Correlated mixes reduce the information. These are illustrations, not proposed acceptance targets.


---

# Experiments to add, in order

*Recommendations  /  highest value first · Research priorities*

The first four items form a coherent paper. Treat scaling and jump handling as secondary studies if the number of independent test mixes is limited.

## 1   Build a version-audited, partially missing catalogue

Use real sets plus controlled renders with exact deck histories. Have two listeners annotate a stratified subset independently, blind to system and confidence. Include predictions unique to either method and randomly sampled silent or unreported intervals. Resolve disagreements and report agreement and uncertainty. Use the four catalogue conditions on the previous page. This is the prerequisite for claims 2–6.

## 2   Randomize decision phase with the evidence frozen

Cross 10, 15, 20, 25, 30, 45, 60 and 90 s plays with origins 0–9 s in 1 s steps. Compare original, shifted-only, either independent grid, pooled half-hop, rolling support and separately relaxed total, per-cell and cell-count thresholds. Repeat once with raw audio shifted and extraction recomputed. The difference quantifies front-end sensitivity. Show recovered base misses, newly false names and net recall.

## 3   Compare risk curves, then audit the highest scores

Plot defaults, development-selected policies and held-out risk curves with common support. Inspect the top wrong candidate per eligible play even if rejected. Separately audit accepted false events. Sample across score bands using known inclusion probabilities and weight estimates back to the population. For a majority claim show a lower confidence bound above 50%, counting unresolved cases conservatively.

## 4   Pair the ablation with duration and transform tests

Run a crossed ablation of grid density, linked-only / key-lock-only / both, refinement and gate. Include unseen intermediate ratios, pitch-only shifts, independent pitch plus tempo, changing speeds, codecs, EQ, low-level decks and overlapping bass swaps. Use real playback or a second stretch engine for transfer. Plot recall by duration with the exact-track risk constraint held fixed.

## 5   Estimate a collection-size curve

Use nested sizes such as 300, 1k, 3k, 10k and 30k unique masters. Repeat across random orders and mix subsets. Hold probes fixed. Change unrelated density first, then add relatives, then compare mixed-genre additions. Report variation across orders, related exposure, runtime and index size. Avoid fitting a universal growth law from one ordering.

## 6   Test discontinuities against look-alike non-events

Induce forward and backward jumps of beats, bars and whole phrases. Compare against same-duration dropouts, two independent plays and a replay after another deck takes over. Report jump localization, incorrect fusions, false-filled seconds and recovered events. Validate on a hand-checked set of actual jumps before claiming field utility.


---

# A diagnostic panel for drum and bass

*Recommendations  /  experimental details · Research priorities*

A dense catalogue can expose two independent problems. Many recordings share sounds, and DJs may use a recording for only a phrase. Change those variables separately.

## Use phrase lengths as well as round seconds

Vande Veire and De Bie describe 16- and 32-bar transitions in DnB, including double drops [38](https://doi.org/10.1186/s13636-018-0134-8). Raveform’s annotated tracks have a second tempo concentration around 170–175 BPM [37](https://doi.org/10.5334/tismir.288). At an illustrative 174 BPM in 4/4, one bar is 240/174 seconds. This produces realistic stress points close to your proposed durations.

| Bars | Duration | Proposed test material |
|---|---|---|
| 8 | 11.0 s | A teased riff or loop played over another record. |
| 16 | 22.1 s | One phrase inside the short-play range. Move the decision origin independently of bar one. |
| 32 | 44.1 s | Two simultaneously audible drops or a long bass swap. Score both identities throughout their audible intervals. |
| 64 | 88.3 s | Longer exposure with a repeated phrase, drift or a source jump. Include continuous controls. |

## Record the cause of each miss

For every true play save the best exact candidate rank, estimated ratio and offset, total aligned hits, distinct anchor times, elapsed support, occupied cells by grid, largest gap and each gate outcome. Use the full-mix result as well as the crop. A missing candidate cannot be rescued by changing only the acceptance grid.

**Counterfactual attribution**  Count base misses that have a viable alignment and pass every non-coverage condition, then count how many become accepted under a shifted origin with unchanged hits. Report both fractions, their denominators and the fraction failing multiple conditions. A rise in total recall by itself does not establish why a miss occurred.

## Trace the shared signal

Label identical audio under multiple releases, alternate master, edit, remix, VIP, direct sampling, common source, low-information passage, unrelated and unresolved. Keep separate fields for metadata relationship and audible evidence. Compare aligned matches inside and outside the shared passage. Mask that passage and an equal-length control when rights permit.

> **Negative control**  Randomize alignment offsets within each candidate while preserving hit counts and the distribution of popular hashes. Compare score tails with unrelated real tracks. This tests chance coherence only under the chosen null. An unexplained error need not be random.


---

# Where to submit and what to claim

*Editorial assessment  /  recommended fit · Publication strategy*

**ISMIR is the first choice.** A compact paper on window placement and version-sensitive evaluation has a clear audience. Choose TISMIR for the full benchmark, statistical treatment and reusable annotations.

| Venue and official scope | Best version of this study | Main risk to address |
|---|---|---|
| **ISMIR** [V1](https://ismir2026.ismir.net/authors/call-for-papers) **F** | Real DJ mixes, a causal test of short-play failures, and a common protocol for exact-track risk. The call explicitly includes evaluation and datasets. | A parameter sweep needs a transferable finding. Lead with the frozen-hit control and version labels. |
| **TISMIR** [V2](https://ismir.net/) **F** | A longer reproducible evaluation with a documented collection, public annotations, negative controls and error audit. [29](https://doi.org/10.5334/tismir.4) and [37](https://doi.org/10.5334/tismir.288) are precedents. | Explain how others can reconstruct the evaluation when tracks cannot be redistributed. |
| **DAFx** [V3](https://dafx26.mit.edu/call-for-papers/) **F** | Detailed comparison of resampling, time stretching, DJ effects and discontinuous alignment. Include real and rendered effects. | A general benchmark is less distinctive here than an audio-processing result. |
| **ICASSP** [V4](https://cmsworkshops.com/ICASSP2026/papers/paper_topics.php) **F** | One focused contribution, such as a calibrated window decision or efficient two-stage speed search with runtime and robustness curves. | Include a strong modern comparator. Seven disconnected claims would dilute the signal-processing result. |
| **IEEE TASLP** [V5](https://signalprocessingsociety.org/index.php/publications-resources/ieee-transactions-audio-speech-and-language-processing) **F** | A general model for evidence across transformations and discontinuities, validated across catalogues and a non-DJ monitoring task. | Needs a substantial methodological advance beyond engineering and genre-specific observations. |

The official scope and past calls support these judgements. They are not announcements of open submission windows. **F** denotes full text read for the scope pages.

## Suggested framing before results are locked

> “We evaluate recording-level identification in DJ mixes when the reference catalogue is incomplete and contains related versions. We vary the placement of decision windows while holding aligned fingerprint evidence fixed, and compare retrieval methods under shared limits on false identifications.”

A result can still be useful if the original claims fail. If lower cell thresholds work equally well, publish the equivalence. If a method keeps its advantage at equal risk or at 90 s, report the range over which it holds.


---

# What counts as a related recording?

*Further reading  /  samples and remixes · Supporting literature*

**F** = full text read for the cited material. **A** = abstract only. Titles link to the source.

| Source and location | Reported evidence and limits |
|---|---|
| **25 · F** C. J. C. Burges, J. C. Platt & S. Jana · IEEE Trans. Speech Audio Process. 2003. [Distortion Discriminant Analysis for Audio Fingerprinting](https://doi.org/10.1109/TSA.2003.811538). §V.C, false positives. | On 3,444 songs searched against fingerprints from 239,369 pieces, the authors reported 12 false positives, ten in low-variation passages and two involving different languages. They also counted weak errors beneath correct matches. A useful counterexample to a universal version explanation. |
| **26 · F** M. Casey & M. Slaney · ICASSP 2007. [Fast Recognition of Remixed Music Audio](https://www.slaney.org/malcolm/yahoo/Casey2007-FastRecognitionRemixedAudioICASSP.pdf). §§3–5, Fig. 2. | Four-second log-chroma shingles retrieved related recordings in 306 Madonna tracks, with reported precision and recall around 75%. Adding 1,712 Miles Davis distractors increased errors. Here a remix can be correct. |
| **27 · F** J. Van Balen · master’s thesis, UPF 2011. [Automatic Recognition of Samples in Musical Audio](https://mtg.upf.edu/system/files/publications/Van-Balen-Jan-Master-thesis-2011_1.pdf). Task, hip-hop corpus, fingerprinting experiments. | Early thesis framing sample-origin retrieval as a separate task, building hip-hop ground truth and evaluating approaches from fingerprinting and remix recognition. Related to the later publications [03](https://vbn.aau.dk/ws/files/75169177/CMMR2012ProcceedingsFinal.pdf#page=561) [28](https://www.iiia.csic.es/media/filer_public/4f/fe/4ffe4c5b-f001-4a19-bcbb-d91030aa237a/5014.pdf). |
| **28 · F** J. Van Balen, J. Serrà & M. Haro · CMMR revised chapter 2013. [Sample Identification in Hip Hop Music](https://www.iiia.csic.es/media/filer_public/4f/fe/4ffe4c5b-f001-4a19-bcbb-d91030aa237a/5014.pdf). Table 4, pp. 9–10 of manuscript. | The expanded chapter explicitly combines nine repitched copies spaced half a semitone with local landmark rescaling. Reports ±2.5 semitones of search and MAP 0.390. This corroborates the CMMR result, not an independent experiment. |
| **29 · F** J. Six, F. Bressan & M. Leman · TISMIR 2018. [A Case for Reproducibility in MIR. Replication of “A Highly Robust Audio Fingerprinting System”](https://doi.org/10.5334/tismir.4). §3.2 before Table 4. | Replication on 10k Jamendo references with 3 s excerpts attributes a small number of apparent false positives to duplicates and sampled passages. Repeated sections can also create incorrect offsets despite a correct track ID. |
| **30 · F** A. Riou, J. Serrà & Y. Mitsufuji · ICASSP 2026 manuscript. [Automatic Music Sample Identification with Multi-Track Contrastive Learning](https://arxiv.org/abs/2510.11507). Figs. 2–3 and Sample100 results. | On SamplePairs, compares retrieval as up to 5,434 distractor songs are added. Hop sensitivity varies with the model. On Sample100 the method reports MAP 0.603, increasing to 0.622 with top-five aggregation. A directed sample relationship need not be transitive. |
| **31 · F** R. O. Araz, X. Lizarraga, X. Serra & D. Bogdanov · ISMIR late-breaking 2026. [Building a Dataset for Music Sample Identification](https://arxiv.org/abs/2609.15465). §§2–3, Tables 1–2. | The raw graph includes about 2,000 tracks sampling “Amen, Brother”. Across 100 random edge splits, about 54% of test nodes overlapped training or validation. Component trimming mitigates leakage at a coverage cost. Two users of one recording may sample different portions. |

**Implication**  Build equivalence groups only for defensible recording identities. Store version-family ties and directional sample edges separately. A common break can connect otherwise unrelated catalogue entries.


---

# From boundaries to mixer controls

*Further reading  /  DJ structure and alignment · Supporting literature*

**F** = full text read for the cited material. **A** = abstract only. Titles link to the source.

| Source and location | Reported evidence and limits |
|---|---|
| **32 · F** T. Scarfe, W. M. Koolen & Y. Kalnishkan · 2014. [Segmentation of Electronic Dance Music](https://pure.royalholloway.ac.uk/files/23415080/IJEIS2014.pdf). §§2–4, 7, timestamp agreement. | Self-similarity and dynamic programming on hundreds of EDM shows. A multi-annotator analysis reports 9.13 s standard deviation around the median after filtering. Preprocessing excludes many short tracks. Boundary uncertainty alone can rival a decision window. |
| **33 · F** D. Schwarz & D. Fourer · ISMIR late-breaking 2017. [Towards Extraction of Ground Truth Data from DJ Mixes](https://www.academia.edu/126209313/Towards_Extraction_of_Ground_Truth_Data_from_DJ_Mixes). §§3–4. | Presents a pipeline from playlist identification to alignment to unmixing. Given the playlist, uses MFCC-based DTW followed by waveform refinement. Tests include constructed material, lounge mixes and Mixotic. Sample-accurate recovery is easier without signal changes. |
| **34 · F** D. Schwarz & D. Fourer · ISMIR late-breaking 2018. [UnmixDB. A Dataset for DJ-Mix Information Retrieval](https://zenodo.org/records/1422385/files/schwarz-fourer-ismir2018late-breaking-unmixdb.pdf?download=1). §§2–3, Table 1, set 123. | Known placements in three-track mixes. Unscaled, resampled and pitch-preserving stretch modes are crossed with four effect conditions. The source excerpts concatenate roughly 20 s each of the beginning and end on musical boundaries. Table 1 covers only one set. |
| **35 · A** D. Schwarz & D. Fourer · CMMR chapter 2021. [Methods and Datasets for DJ-Mix Reverse Engineering](https://doi.org/10.1007/978-3-030-70210-6_2). Chapter abstract. | The abstract describes time-scale estimation, precise alignment and time-frequency estimation of cues and fades. This is adjacent work on reverse engineering. No quantitative result is inferred from this abstract. |
| **36 · F** T. Kim, Y.-H. Yang & J. Nam · DAFx 2022. [Joint Estimation of Fader and Equalizer Gains of DJ Mixers Using Convex Optimization](https://mac.kaist.ac.kr/pubs/KimYangNam-dafx2022.pdf). §4.2, Tables 1, 3. | Given aligned tracks, jointly estimates EQ and fader gains. On 1,000 synthetic transitions, CQT gain mean absolute error was 0.141 for the three-band model against 0.229 for fader alone. The real set includes 5,040 mixes. Version mismatches remain a concern. |
| **37 · F** T. Kim, J. Kim, H. Kim & J. Nam · TISMIR 9(1), 2026, 131–143. [Raveform. A Dataset of Metrical and Functional Structure Annotations for EDM Tracks in DJ Mixes](https://doi.org/10.5334/tismir.288). §§3–4, Table 3, Figs. 3–7. | Combines MixesDB tracklists, beats, estimated alignment and expert structural labels. Table 3 gives 53,780 transitions. The authors warn about alternate edits and incomplete IDs. Using only retained alignments could systematically miss short plays. The last point is review inference. |
| **38 · F** L. Vande Veire & T. De Bie · EURASIP J. Audio Speech Music Process. 2018. [From Raw Audio to a Seamless Mix. Creating an Automated DJ System for Drum and Bass](https://doi.org/10.1186/s13636-018-0134-8). §4.2.3, transition types. | Models DnB mix generation, including double drops and phrase-based fades. A held-out set of 220 songs is used for structural analysis, with a separate listener study. This supplies plausible test conditions, not identification accuracy. |

**Interpretation**  A playlist timestamp can correspond to the incoming cue, outgoing cue or a point in between [11](https://program.ismir2020.net/static/final_papers/352.pdf). Preserve both audible start and audible end when collecting new ground truth.


---

# False alarms and discontinuities

*Further reading  /  evaluation design · Supporting literature*

**F** = full text read for the cited material. **A** = abstract only. Titles link to the source.

| Source and location | Reported evidence and limits |
|---|---|
| **39 · F** M. Ramona, S. Fenet, R. Blouet, H. Bredin, T. Fillon & G. Peeters · Applied Artificial Intelligence 2012. [A Public Audio Identification Evaluation Framework for Broadcast Monitoring](https://doi.org/10.1080/08839514.2012.629840). pp. 129–131, Table 2. | The Quaero pilot uses five weeks of RTL radio including a held-out week. It distinguishes alarms inside and between occurrences and considers ways of collapsing repeated detections. The authors prefer untuned submissions for a stand-alone comparison. |
| **40 · F** A. Porter · master’s thesis, McGill 2012. [Evaluating Musical Fingerprinting Systems](https://porter.net.nz/~alastair/porter12thesis-initial.pdf). §§4.3–5.3, Table 5.2. | On 20,000 tests at 30 s, Table 5.2 separates wrong IDs on known tracks, false accepts on unknowns and misses. Landmark counts were 881, 75 and 61 respectively, versus 4, 61 and 655 for Echoprint. The apparent winner depends on the type of error penalized. |
| **41 · F** D. P. W. Ellis, B. Whitman & A. Porter · 2011. [Echoprint – An Open Music Identification Service](https://www.ee.columbia.edu/~dpwe/pubs/EllisWP11-echoprint.pdf). §§3–4. | 100,000 indexed and 2,000 outside tracks. Weighted error for 30 vs 60 s queries was 0.0109 vs 0.0030 for WAV, 0.0163 vs 0.0136 for recompressed MP3. Half-overlapping reference chunks were used. This is distinct from repeating a decision. |
| **42 · F** V. Chandrasekhar, M. Sharifi & D. A. Ross · ISMIR 2011. [Survey and Evaluation of Audio Fingerprinting Schemes for Mobile Query-by-Example Applications](https://www.cs.utoronto.ca/~dross/ChandrasekharSharifiRoss_ISMIR2011.pdf). §5.1, Figs. 4–5. | Over 1,000 short probes from 39 phone-recorded pop songs. Pairwise ROC analysis and 5/10/15 s comparisons. Wang catches up with wavelets by 15 s in indexing, while the temporal-alignment comparison still favours wavelets. The 60–90 s recordings were source captures. |
| **43 · F** N. Q. K. Duong & F. Thudor · ICASSP 2013. [Movie Synchronization by Audio Landmark Matching](https://dihana.cps.unizar.es/proceedings/ICASSP/2013/pdfs/0003632.pdf). §§3.2–4, Fig. 5, Table 1. | Multiple time-offset peaks support different diagonals. On 66 sequences from 11 films with 264 edited variants, the synchronized regions give F1 of 0.97 for cuts and 0.92 for reordering. Known file pairs constrain the search. |
| **44 · F** M. Maksimović, P. Aichroth & L. Cuccovillo · Multimedia Tools and Applications 80, 2021. [Detection and Localization of Partial Audio Matches in Various Application Scenarios](https://doi.org/10.1007/s11042-020-09912-4). §§4.2.2, 5.1.2–4, Figs. 12–13. | On 6,000 edited files from radio and TV, the method joins partial matches subject to a gap and minimum length on a common offset. Mean segment precision / recall 0.88 / 0.94 at ±1.7 s. A time jump needs a distinct offset. |
| **45 · F** A. Bhattacharjee, M. Pasini & E. Benetos · ICASSP 2026. [Scalable Evaluation for Audio Identification via Synthetic Latent Fingerprint Generation](https://arxiv.org/abs/2509.18620). Fig. 2 and Table 3. | Simulates distractor embeddings on FMA. With one million vs 100 million distractor vectors, NAFP top-1 falls from 59.45% to 37.77%, NMFP from 69.11% to 59.26%. Vector counts cannot be used directly as catalogue sizes or open-set alarm rates. |

**Interpretation**  A threshold on scores of random track pairs can understate risk when the system selects the best score across thousands of tracks, speeds, phases and possible joins. Use the complete procedure on every negative mix.


---

# Recent decisions and short queries

*Further reading  /  challengers and useful controls · Supporting literature*

**F** = full text read for the cited material. **A** = abstract only. Titles link to the source.

| Source and location | Reported evidence and limits |
|---|---|
| **46 · F** Z. Gong et al. · preprint 2026. [Segment Length Matters. A Study of Segment Lengths on Audio Fingerprinting Performance](https://arxiv.org/abs/2601.17690). Table II, Fig. 2. | FMA-derived 30 s recordings, fingerprint durations of 0.5, 1 or 2 s and queries of 1–10 s. Shorter segments help especially with very short inputs, with diminishing returns as the query grows. This changes feature context, not only the decision grid. |
| **47 · F** P.-T. Ly, N.-V. Truong, P.-T. Nguyen & D.-L. Vu · Engineering Proceedings 164, 2026. [A Reference-Based Audio Identification System Using Chromaprint and Random Forest Candidate Filtering](https://doi.org/10.3390/engproc2026164015). §§3.1–3.3, Table 1. | Uses approximately 2,100 overlapping 10 s clips from 50 songs at a 5 s step and explicitly invokes boundary effects. It does not isolate a phase shift or test open-set DJ recovery. The small known-song task limits external validity. |
| **48 · F** J. Li · preprint 2026. [POLARIS. Training-Free Audio Fingerprinting with Saliency-Based Landmarks and Delaunay Grouping](https://arxiv.org/abs/2609.14820). Adaptive query expansion and evaluation scope. | Saliency-based landmarks and Delaunay grouping. The adaptive variant adds query-side neighbourhood evidence on low-confidence cases. Authors report gains on re-recorded audio. The synthetic PEX subset excludes pitch or tempo shifts. |
| **49 · F** M. T. Haseeb, A. Hammoudeh & G. Xia · preprint 2026. [Turning Music Identification into a Neural Forward Pass](https://arxiv.org/abs/2606.17301). Tables 3–5, open-set calibration and curated version-shift set. | Direct ID prediction. On a clean open-set test with 1,000 enrolled tracks, six 1 s decisions yield F1 96.3% vs 94.5% for GraFPrint. The authors calibrate on known and unknown probes. Catalogue-size and version-shift tests are separate, with alternate versions counted as correct. |
| **50 · F** B. Agüera y Arcas et al. · 2017 manuscript. [Now Playing. Continuous Low-Power Music Recognition](https://arxiv.org/abs/1711.10958). §§4–6, Fig. 3. | Neural fingerprints with a second-stage sequence comparison. Acceptance depends on other similar sequences found. Evaluates 20,000 eight-second segments from 10,000 songs. A separate music-presence detector has a different false-alarm denominator. |
| **51 · F** A. Bhattacharjee, I. Meresman Higgs, M. Sandler & E. Benetos · ISMIR 2025. [Refining Music Sample Identification with a Self-Supervised Graph Neural Network](https://arxiv.org/abs/2506.14684). §§4.2, 6, Table 3. | Sample100, 75 hip-hop queries and 106 relationships. The graph-based approach improves sample retrieval over the compared refinement. Table 3 also provides a duration counterexample, with a larger recognition gap at 20 s than at 5 s. These are sample targets. |
| **52 · F** H. Kim, J. Kim, J. Park, S. Kim, C. Park & W. Yoo · ETRI Journal 46, 2024. [Background Music Monitoring Framework and Dataset for TV Broadcast Audio](https://doi.org/10.4218/etrij.2023-0249). §2.1, Table 3. | Cue-K-Drama, 60 TV episodes. Uses 3 s queries at a 1 s hop, merging aligned detections of the same identity. The reported identification F1 improves from 0.8873 to 0.9052 after separation. A useful masking control, distinct from a cue-jump test. |

**Protocol caution**  Sample100 evaluations use different counts across publications. Cite the subset and annotation revision for each result. A hit rate, a sample-ranking MAP and a time-localized F1 answer different questions.


---

# Patent disclosures that narrow priority

*Prior art  /  technical disclosures and examples · Supporting literature*

**F** = full text read for the cited material. **A** = abstract only. Titles link to the source.

| Source and location | Reported evidence and limits |
|---|---|
| **P1 · F** A. L.-C. Wang & D. Culbert · US7627477B2, 2009. [Robust and Invariant Audio Pattern Matching](https://patents.google.com/patent/US7627477B2/en). Background, transformation parameters, Figs. 4A–B. | Describes invariant and variant landmark components, relative scale estimates and compensated time offsets. Explicitly addresses pitch-corrected tempo changes used by DJs. The grant lists 25 April 2002 as priority. A foundational antecedent to [04](https://archives.ismir.net/ismir2014/paper/000122.pdf) [05](https://biblio.ugent.be/publication/8726851/file/8726856.pdf). |
| **P2 · F** M. Wells et al. · US7881931B2, 2011. [Automatic Identification of Sound Recordings](https://patents.google.com/patent/US7881931B2/en). Figs. 12–13B and claim 23. | Uses consecutive same-recording matches and discusses misses from demanding longer runs. Its half-overlap language for spectral frames must be distinguished from half-shifting a set of decision windows. |
| **P3 · F** A. L.-C. Wang & A. A. Revill · WO2011140269A1, 2011. [Methods and Systems for Processing a Sample of a Media Stream](https://patents.google.com/patent/WO2011140269A1). Figs. 1, 6. | The examples include resynchronizing after a skip and using more context or continuity to distinguish a radio mix, dance mix or mashup. Relevant to claims 3, 5 and 7. No controlled duration comparison is implied. |
| **P4 · F** T. Walther & M. D. Gould · WO2016189307A1, 2016. [Audio Identification Method](https://patents.google.com/patent/WO2016189307A1/en). Background, §6 tie-break and example embodiments. | Discusses hot cues, simultaneous sources and ambiguity between edits or remixes. A tie-break discounts keypoints shared by competing candidates. The 10-million-reference scenario is illustrative, not evidence for a measured false-positive fraction. |
| **P5 · F** V. Brenner, S. White, R. Wigley, M. Nenezic & J. J. Hung · US20190272834A1, 2019. [Media Content Processing Techniques Using Fingerprinting and Heuristics](https://patents.google.com/patent/US20190272834A1/en). ¶¶0039–0042, 0101, 0108–0110, 0242–0247. | Most direct DJ disclosure. Overlapping blocks, repeated-candidate weighting, differing pitch and timing tolerances, additional searches over unmatched regions and merging across blanks. The stated time thresholds are examples. No controlled 15–25 s recovery result is given. |
| **P6 · F** D. Anniballi · US10540395B2, 2020. [Unordered Matching of Audio Fingerprints](https://patents.google.com/patent/US10540395B2/en). Figs. 7–9 and claims 1, 2, 5. | Allows consecutive query portions to match nonconsecutive reference portions with a positional penalty. Also describes combining runs across weak evidence. This pre-empts a broad claim to jump-tolerant matching. |
| **P7 · F** R. Coover, M. J. Wilkinson, J. Scott & Y. Hong · US11748403B2, 2023. [Methods and Apparatus to Identify Media That Has Been Pitch Shifted, Time Shifted, and/or Resampled](https://patents.google.com/patent/US11748403B2/en). Figs. 1–2 and DJ example. | Describes evaluating lists of pitch, playback-time and resampling changes, in sequence or in parallel. The DJ example makes this a close precursor for the two transformation families. No comparison of the specific 82 settings was found. |

**Scope**  These are published descriptions, including examples outside the independent claims. Dates by the titles are publication or grant years. This review does not determine enforceability, claim coverage, patentability or freedom to operate.


---

# Search boundaries and evidence quality

*Search note  /  17 December 2026 · Review methods*

This is a targeted prior-art review for a publication. It deliberately looks for work that weakens the novelty claims. It supplies evidence for positioning a paper, without certifying a first-ever result.

## Where and how the search was run

Web and arXiv full-text searches covered ISMIR and DAFx proceedings, ICASSP papers, TASLP and TISMIR, CMMR, workshop and preprint records, institutional thesis archives, Google Patents, Zenodo, university dataset sites, Hugging Face dataset cards and official venue pages. Search terms appear on the seven claim pages, grouped and shortened for legibility. Searches included unrestricted historical results and late-2026 date filters through the review date.

Terms were varied across music identification, broadcast monitoring, copy detection, partial matches, setlist retrieval, edit synchronization, sample donors, remix confusion, key lock, scale hypotheses, resampling, staggered windows and alignment. The search followed references from the central papers to earlier methods and from later studies to benchmark revisions. Candidate pages outside the allowed source types were excluded. No fingerprinting implementation source code was opened or used.

## How to read the evidence

The register lists **52 scholarly works, seven patent documents, 16 data or terms pages and five venue pages**. Of these, 51 scholarly works were checked in full text for the relevant sections. Only [35](https://doi.org/10.1007/978-3-030-70210-6_2) relies on its abstract. The first 24 works form the comparison table. A source number identifies one work or record, not an independent experiment. Related papers, theses and data releases often reuse recordings. High confidence reflects direct evidence for the broad precedent. Moderate confidence reflects an unsuccessful search for a particular conjunction of tests. The verdicts, attribution tests, calculations and proposed protocol are the reviewer’s synthesis.

“Full text read” indicates direct reading of relevant full-text sections, including available author manuscripts and relevant patent descriptions. It does not imply a line-by-line reading of every thesis or legal file. Abstract-only items are marked A. Working primary records, DOIs or paper copies are linked. Access to an article, media files or restricted data can change independently of its record.

## What this cannot establish

Search coverage is strongest for English-language, publicly indexed sources. An unpublished industrial system, a differently named experiment or an unindexed local thesis could precede any narrow finding. No proprietary benchmark was reconstructed. No audio files were downloaded to test availability, and no new identification experiment was run.

> **Before submitting**  Freeze the literature cutoff in the manuscript, cite the matching task and exact evaluation unit for every result, and avoid treating system defaults or apparent catalogue absences as ground truth.
