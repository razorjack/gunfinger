# What stands between the draft and a submission

Session 150, 2026-12-20. Ranked by how much each item changes what the
paper may claim. Rows of `claims.md` are named in brackets.

## Experiments

1. **A fresh, registered test of the one-search rules on short shared passages and on a larger absent panel** [B2, B3]. The paper's second point rests on seen panels: the shared-passage result (0905: 35 added wrong pairs, two 10 s cuts in two indexes each, at ten whole-second offsets; the rules at 240 and 242, not the matched overlapping-window rule at 200, which was never run on that test) uses the development halves of 9 families, and the negative margins on 3,000 absent recordings (0793) are on recordings exposed by session 135. Needed: (a) passages of 10, 15 and 20 s shared between new related pairs, placed at a continuous phase, searched at the collection's size with the evidence saved; (b) 3,000 or more new absent recordings with the evidence saved, every rule of Table 2 scored once; (c) every rule of Table 2 at its matched threshold on the shared-passage test at a continuous phase, so that each error is measured at the threshold where the plays were counted. Material: the NAS collection and the ledger (new clusters exist; session 137 drew 600). Cost: about one session for each part, 2-3 h of NAS search each at 16 jobs, indicative. Relatives for (a) are the scarce part: 0711 had to reuse relatives, so a pilot must first count how many new related pairs with a measured shared passage the ledger leaves. Agents can do this without the user. Session 151 ran (b) on 3,000 new absent recordings, registered (0920-0923): the overlapping-window rule at 200 names files beyond the three-window rule on 3 recordings against the second search's 2, the shifted decision on none; (a) and (c) remain, and session 86's saved alignments hold 79 candidate pairs new to the ledger for (a) (brief-151, D1).
2. **Real mixes with short plays, marked by ear before any search** [N1]. Neither the two public development mixes (no detected span under 30 s, 0872) nor the three private development mixes (40 of 40 lines found, 0713) can show the window effect in a real set. Without this the paper speaks of generated plays only, which a referee will press on first. Material only the user can provide: two or more real mixes with tracklists where plays of 25 s or less are known to occur, ideally drum and bass with tracks in the collection, and the listening to mark those plays before search (about 3-5 h per two mixes by 0874's estimate; a second listener doubles it). The kept public drum and bass mixes ("Break the Mixter" volumes 2 and 3) may hold some, but they are reserved for the final test and must not be opened before it is registered.
3. **The fresh panel's evidence in the bundle** [D3]. The bundle (0841) regenerates the earlier second-search test (0712, 0761) and the engine comparison (0802-0803), but not the registered fresh panel of 0794 that carries Sections 5.1-5.3, nor the public window test (which has its own recipe, 0854). An export of session 137's fresh and seen evidence and session 141's public evidence in `gunfinger-evidence/1` (planned as session 151) makes the headline checkable offline. Agents can do it; no search needed.
4. **The listening pack of 0804** [B2, C2, X2]. 58 blind questions on the strongest wrong names of both engines, ready to play (`gunfinger-eval audition work/s138/listening/questions/13-pack-s138.json`). Until it is heard, "unrelated" is a name rule and the related-version classes (f) and (d1) are inferences. The user's listening, about 1-2 h. The approval of the verdict lines of 2026-12-17 (13 pairs) belongs here too.
5. **A prospective reading of the engine comparison** [C2]. Every arm of 0802 was scored before. Either a fresh NAS panel with both engines (the recipes of 0800, new clusters by the ledger; about 4 h of search for both engines) or the comparison moves out of this paper into the benchmark paper. My recommendation: move it, and keep Section 5.4 as a paragraph that shows the dependence on how risk is measured.
6. **The JKU Mixotic set and the final test** [N3]. The user cannot download the archives at present (decisions queue, 2026-12-19). When they are available: mixes 044, 222 and 281 as development material, then one registered final test with everything frozen on the other seven mixes, UnmixDB's kept half (sets 123, 230, 275) and the kept public mixes. The decision when to register that test, and with which frozen rules, is the user's. It belongs to the benchmark paper rather than this one, unless the real-mix question (item 2) can only be answered there.
7. **The ablation** [D4, B5]. Session 146's registered ablation (0890-0893) merged at 06:05 and is in Sections 3.1 and 5.3. Its block 3 was not run (D11 there), so it rests on 120 recordings; its absent arm (80 recordings) is too small to show any rule's protection.
8. **The shifted decision on fresh material** [N2]. If the paper recommends the shifted decision as the practical answer, it needs its own registered fresh panel (ADR 0027's missing steps). The draft currently reports it as a finding about the mechanism, which needs no recommendation. Session 151 registered its absent arm (0921: no file beyond the three-window rule on 3,000 new absent recordings, bound 0.10%; the product's count checked, 0922); its shared-passage and plays arms on new material remain.

## Text

- **Related work.** Read before citing: UnmixDB's paper (Schwarz and Fourer 2018), Sonnleitner and Widmer's quad papers (2014, 2016), and any further work the review lists. Check each of the six checked sources' exact claims against the sentence that cites them.
- **Length.** The draft runs to about 4,500 words of text with two tables; an ISMIR paper of 6 pages holds about 4,000 words with two tables and two figures. Cut Section 5.4 to one paragraph (item 5) and the related work by a third.
- **Figures.** Three are named with their data; none is drawn. Figure 1 (recall against phase) carries the first point; Figure 2 (plays found against the related-version count and the margin) the second.
- **Anonymity.** ISMIR reviews double-blind. The repository, the website and the evidence bundle identify the author; the submission needs an anonymised supplement (the claims table, the check program, the public recipe) and no link to the project.
- **Names of private recordings in the experiment files** (decisions queue item 21). The paper names none, but a supplement that links to the repository exposes them beside their strengths; the bundle's release condition applies.
- **A project-neutral account of the error classes and the ledger.** The draft states them in a paragraph each; a referee may ask for the cluster and family construction in detail (0801 and the duplicate-cluster method).

## Rights (0821)

- **UnmixDB** is listed under CC BY-NC-ND (the review's source D4; the licence version is unresolved). The paper distributes no generated audio: the recipe regenerates the 702 queries locally from the reader's own download, and only digests are committed (0854). Whether a released bundle of evidence derived from UnmixDB queries counts as an adaptation is a question for the user.
- **The two public mixes** are CC BY-NC 3.0; their tracks carry CC BY, BY-NC and the retired NC Sampling+ 1.0 (0821, Q1). The paper publishes counts, positions found and proposed times, no audio. Toucan asks for a link wherever credits are listed (Q5); the paper's citation of the mix should carry it. Which file is the reference at three positions of the 2010 mix (Q6) matters for the proposed annotations, not for the counts.
- **Figure data** (decisions queue item 22): figure 2's illustration uses tracks under non-commercial licences (no audio); the website's audio excerpt is CC BY 4.0 with attribution. Not needed by the paper.

## The venue

**Recommendation: one ISMIR full paper (6 pages) on the mechanism and the comparison lesson, then a TISMIR paper with the benchmark.**

The adviser proposed a short ISMIR paper on the mechanism and a later TISMIR benchmark paper, and advised against making equal risk a co-headline. Tonight's results change the first part and confirm the second:

- The mechanism now holds on three materials (seen, fresh and registered, public and registered), with a decision-level test that meets its registered bar (0.985 [0.974, 0.996]). That is enough for a mechanism paper.
- The remedy the adviser expected the paper to carry (a second grid of windows) is superseded: a second decision on the same hits does the same with one search, and the relaxed rules that find more plays failed on other errors. The failure is the more interesting result for MIR readers, because it is about how identification rules are compared, and it needs the space of a full paper to state with its evidence. A short paper would have to drop either the mechanism's controls or the comparison lesson.
- The adviser's caution about equal risk holds for the engine comparison: it is retrospective, so it stays a secondary paragraph here and becomes a registered result only in the benchmark paper.
- If item 1 cannot be run before the deadline, the comparison lesson rests on seen panels; then the paper should be a short ISMIR paper on the mechanism alone, with the comparison as a limitation, as the adviser proposed.

The TISMIR paper would carry the benchmark: the public recipe, the evidence bundle, the Mixotic and UnmixDB final test, annotated real mixes and the engine comparison read prospectively.

## What only the user can provide or decide

1. Real mixes with tracklists and known short plays, and the listening to mark them (item 2).
2. The listening of the 58-question pack and the approval of the verdict lines of 2026-12-17 (item 4).
3. The Mixotic download, and when to register the final test on the kept sets (item 6).
4. The bundle's release form (decisions queue item 21) and the rights questions of 0821.
5. The venue, the authorship and whether the project's repository may be linked after review.
