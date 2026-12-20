# 0981: figure 4, one real mix searched in full: what its data show

**Question** (session 158, the website). What a reader of the website's figures of a real mix sees in their data (`docs/publication/figures/data/fig4-mix/`), and what they must not be read as.

**Material.** The first development mix, Stakka & Skynet's Knowledge Magazine mix (2000; 56:10), which the README already shows, against the corpus library's peak store (265 files, 7,927,686 postings). The user allowed this mix's title, tracklist and output on the website on 2026-12-20; no audio of it is published. Only files with a detection are named, by their tags; every other file is a number.

**Method.** `gunfinger-eval --jobs 8 figure-data mix --audio <the mix> --library corpus/library --peaks-dir work/peaks --windows 200,189` (build of this commit; the mix given through a link named as the README names it, so that the recorded command holds no upload name). The mix is searched by `search::trace_with` on all 82 rungs with the default matcher; for the two windows, each turntable rung's query pairs are looked up as the first pass does (every posting list but the fullest 1%) and lines are counted as `lines.rs` counts them (offsets within 2 frames). `tracklist.txt` is `gunfinger identify` on the same build.

**Result.**

- 20 detections of 19 files: 19 confident (315 to 6,425 hits, 9 to 43 windows, all turntable, speeds 1.0034 to 1.0449) and one possible (94 hits in 3 windows: a remix inside its original's play). `identify` prints the README's 11 entries.
- In each of the mix's 337 windows a file of the mix holds the strongest first-pass line: median 97 hits, at most 250. The strongest line of any other file: median 4, at most 14 (window 76); 10 or more in 2 windows.
- Window 200 (33:20-33:30): on the rung at 1.028, 843 query pairs meet 19,887 postings, in all 265 files. The playing file has 2,793 of them and 159 on its line; no other file has more than 3 on a line. At the fitted speed 1.0293 with every posting list, 852 pairs give that file 5,043 hits and 183 on the line.
- Window 189 (31:30-31:40), a blend: the outgoing record has a line of 22 hits on the rung at 1.012 (19 at 1.016), the incoming record 36 at 1.032; every other file at most 4 on any turntable rung.

**What a reader should see.** A hash of 21 bits hits every file of the library; what names the track is that its hits share one offset. Two records in a blend each keep a line, on different rungs. The margin between a played track and the rest is wide at this library's size.

**What the figures must not be read as.** One mix against 265 files is the easy case: the thresholds were set at this size, and at the collection's size chance reaches the possible tier (README). The lines shown are first-pass lines on one rung; the rule counts second-pass hits over a chain. The mix is development material that the search was tuned on.
