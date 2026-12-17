# 0735: the pair, R and the ladder on every test of the night: one table and the judgment

**Question** (0730, brief 131 step 6). Over everything measured tonight, does the new front end change what the invariant engine is good for? What is the strongest fair claim, and what still speaks against it?
**Sources.** 0731 (session 127's panel), 0732 (session 130's pieces), 0733 (whole mixes), 0734 (UnmixDB); outputs in `work/s131/score/`. CPU seconds (user + system, `/usr/bin/time -v`) are indicative: a shared machine at load 18-37, and the job counts differ where noted.

| Material (unit) | Kind of audio | P2 | R | Ladder | Confident other files, P2 / R / L | CPU s, P2 / R / L |
|---|---|--:|--:|--:|---|--:|
| Panel, 9 conditions, 30 s (1,080 queries, 120 new recordings) | excerpts | **792** | 739 | 621 | 0 / 0 / 0 | 7,957 / 7,359 / 19,580 (30 and 60 s) |
| the same, 60 s | excerpts | **951** | 919 | 924 | 0 / 0 / 0 | |
| the same, 90 s; absent arm (540 queries) | excerpts | **1,009** | 996 | 968 | (d) 1 pair on 4 / 3 / 0 queries; absent 0 | 9,497 / 9,386 / 28,437 |
| Real pieces, `one` track, 30 s (196 pieces, 37 tracks) | real mixing, cut | 182 | **185** | 163 | (d) 0; (c) 7 / 3 / 0 pieces, all lengths | 6,133 / 6,600 / 17,556 (all 2,317 pieces) |
| the same, 60 s (161 pieces) | real mixing, cut | 161 | 161 | 160 | | |
| Development mixes whole (40 tracks) | real mixes | 40 | 40 | 40 | (c) 1 / 0 / 0 | 2,840 / 2,273 / 1,604 |
| Generated mixes 2272-2274, 2283 (809 plays) | whole mixes | 758 | 753 | **774** | 0 / 0 / 0 | 2,011 (4 jobs) / 989 (6) / 4,817 (2272-2274) |
| of which plays under 31 s (176) | whole mixes | 127 | 122 | **141** | | |
| UnmixDB open half (3,542 audible plays, 1,212 mixes) | 40 s excerpts in mixes | **2,835** | 2,795 | 2,368 | 0 / 0 / 0 | 3,325 (4 jobs) / 1,628 / 4,343 |

**The primary answer** (0731): at 60 s P2 leads the ladder on 1 of 6 conditions, heavy noise (+33 points); the front end does not change the 60 s picture. The high-pass deficit is closed (118 against 120, R 101), the broadcast deficit is not (108 against 119, R 104).

**Errors.** No system names an unrelated recording anywhere tonight. The confident detections of other files are all of related versions: the Jah Jah Man VIP for Andy Skopes - Jah Jah Man at 90 s (P2 and R; unresolved, no record, for the user's ear), and documented relations of a track playing in the real mixes (P2: Star Trails (Synergy Remix) on 3 pieces and in the Stakka scan, Mampi Swift - 2000 on 4 pieces; R: Klute - We R The Ones (Klute Remix) on 3 pieces). The ladder names none. P2 adds no unresolved pair against R.

**Judgment.** The front end does not change what the invariant engine is good for; it makes R a little better at the same things. Against R it gains most under the high-pass (+39 recordings at 30 s, +17 at 60 s) and a little elsewhere (+40 UnmixDB plays, +5 short generated plays), and is level on real pieces (-1.5 points at 30 s, interval [-4.4, +0.9]) and real mixes. Against the ladder the picture is R's: ahead on short damaged audio (30 s excerpts under rides, noise, clipping and blends; real pieces of 30 s, +9.7 points; UnmixDB's 40 s excerpts, 80.0% against 66.9%), ahead under heavy noise at any length tried, level from about a minute of play, behind under broadcast and on short plays inside whole generated mixes (127 against 141 of 176).
- **The strongest fair claim:** for queries of about 30-40 s of damaged audio (a short recording, a snippet, a mix cut into pieces), the invariant engine with the pair's front end identifies more than the ladder, on synthetic damage, public generated mixes and three real mixes, with no wrong file; under a 1 kHz high-pass it now matches the ladder from 60 s, which R did not.
- **What still speaks against it:** past a minute of play, and over whole mixes, the ladder answers as often or more (noise excepted), so for the product's task, scanning whole mixes, the second engine adds nothing measured tonight; broadcast processing still costs it about 9 points at 60 s; it names documented relatives the ladder does not; its index takes about twice the ladder's memory (10.1-10.5 GiB against 4.8-5.1 GiB) and it used about twice R's CPU where whole mixes are analysed as queries (generated mixes, UnmixDB; job counts differ); the real-mix evidence is three seen mixes of one style, and most damage is synthetic.
