# 0830: 0148's shared passages at every grid offset, rebuilt and reproduced at 262 tracks

**Question** (brief 142, step 1; **seen**, no bar). Session 29's code for 0146-0148 is lost (it ran on the Mac, branch `s29-span`, never merged). Rebuilt from 0146's description, do the shared panels' brief passages after 0-9 s of silence give 0148's counts under today's rule (240 hits in 3 windows) on this machine and at 262 tracks?

**Material.** Both shared panels' development halves (16 + 10 scenarios; 22 recordings in 9 families); the validation halves were not searched. Each `alone` cut (10, 20 and 30 s, no longer than the passage: 46 + 29 cuts) after o = 0, 1, ..., 9 s of digital silence: 750 queries, each against up to three indexes (everything; the played recording left out; the played file alone left out where another rip is indexed).

**Method.** New opt-in `gunfinger-eval shared --silence-offsets` (`shared.rs`, `silence_led`): queries `<scenario>-silence-<o>s-alone-<L>s`, rendered as 0146 describes (the cut by `render_samples` at native speed, `o` s of zeros in front, MP3 at 128 kbps; offset 0 rendered the same way). Build `work/bin/s142-a/` (the base's core and product crates; the harness before review 1, whose fixes do not touch this path). `work/s142/repro.sh`: `--other-peaks-dir work/s85/stores/other` (262 tracks and the other library's 109 files the panels name, as sessions 91 and 134), 2 jobs, 23:33-23:48, both logs `exit 0` (8:31 and 5:40 wall clock on a shared machine, indicative). Counted by `span_offsets.py` unchanged, with the frozen NAS clusters (`4c2c8d4f...`), output `work/s142/scoring/repro-{1,2}.json`: 0 reproduction problems (every stored level is today's rule).

| Today's rule | 0148 (Mac, corpus + NAS store, 40,126 records) | 0830 (Linux, 262 tracks + 109 files) |
|---|--:|--:|
| First panel: results; passages | 1,120; 112 | 1,120; 112 |
| First panel: wrong answers, 10 offsets (offset 0) | 168 (11) | **169** (11) |
| wrong by offset 0-9 | 11 20 17 17 15 20 17 17 17 17 | 11 20 17 17 **16** 20 17 17 17 17 |
| wrong by index: everything; played left out; source left out | 78; 78; 12 | 79; 78; 12 |
| First panel: right confident | 388 | 388 (equal at every offset) |
| Second panel: results; passages; wrong | 760; 76; 0 | 760; 76; 0 |
| Second panel: right confident | 287 | **286** (offset 2: 29 against 30) |
| A(10); A(15); A(20) wrong, first panel (offline rules, beside) | 177; 174; 110 | 178; 175; 110 |

- **The passages match in number** though the index differs: 112 + 76, so as many scenarios have the positive control (200 + 180 results of "source left out"; 0148's file does not list which). Every wrong file of 0148 is named at the same offsets of the same passages (all 18 passages of `grid_dependence` compared; 0148 kept base names, this run full paths), but one.
- **The one more wrong answer**: pyro-2's 20 s cut at offset 4 in the index with everything names A. Pyro - Time Is Broken with 275 hits in 3 windows, confident. 0148 had that passage wrong at offsets 1-3 and 5-9 only; the same query with the played recording left out gives 238 hits here (possible). The file sits at the rule on this passage (238-309 hits at offsets 3-5).
- **The one fewer right answer**: phantom-force-1's 20 s cut at offset 2 in the index "source left out": the played recording reaches 239 hits in 3 windows (258 and 275 at offsets 1 and 3).
- Both differences are single detections within 35 hits of the threshold, consistent with what differs: another machine and FFmpeg build (the MP3 renders and their decoding), and an index of at most 374 records (265 of the corpus, 109 of the other library, fewer with files left out) in place of the corpus and 40,126 NAS records, whose fullest lists differ (ADR 0014's set-aside cut). Which of the two moved these detections was not separated.

**Conclusion.** The rebuilt queries reproduce 0148 under today's rule: the same results, passages and wrong files at the same offsets, 169 wrong answers against 168 and 388 + 286 right against 388 + 287, each difference one detection at the rule. 0831 uses these renders and this index, and 169 as today's count. The adviser's arithmetic (an offset or its partner 5 s away) gives 182 on 0148's rows and 182 on this run's (`shifted_safety.py adviser`, and its `shared` on this report with no second grid). Limits: seen panels, 22 recordings in 9 families; passages after digital silence, not plays in mixes.
