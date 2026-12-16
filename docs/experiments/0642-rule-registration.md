# 0642: quota 40's re-derived rule, A40 or T3-36, registered for new recordings at NAS scale

**Question** (brief 122, step 4). Does quota 40 under A40 or T3-36 (0641) gain damaged answers over the union on recordings no session has used, with no confident unresolved detection the union does not make, no answer lost, and relatives within the range 0641 predicts?
**The frozen rule.** `query-dense+quota-40` is confident on a detection when its chain holds at least 3 windows whose hits sum to at least 80 (A40: 20 h / 40 >= 40), or at least 3 windows of at least 10 hits each (5 scaled) whose sum reaches 72 (T3-36). Version 1 keeps the union A58 or T3-44 (brief D5) and runs beside as the comparator. Scored from the chains (`--chain-windows`) by `rule_after_listening.py registered`, committed with this file; the runs use the union as their run rule, which the score does not read.
**The panel** (drawn before this file was committed, nothing searched): `nas_panel.py draw --design s122 --exposed work/night-2026-12-16/exposed-122.json --seed 2220 --present 150 --absent 600 --relatives 40`, `work/s122/panels/s122-panel-seed-2220.json`, SHA-256 `9559ccee4e40...`: present 150 clusters, absent 600 (removed whole), relatives 27 (all the draw found), 729 files left out; 7 queries per excerpt, 5,439 in all: control, high-pass at 1 kHz, clipping at 12 dB, beatmatched blends at 0 and -6 dB, pink noise at 0 dB SNR, each at -4%, and a clean play at +5% (`speed+5pct`). Broadcast is left out (brief D7). Both configurations search the same renders with build `work/bin/s114-final/` (master's crates).

| Bar (quota 40, the frozen rule against the union on the same renders) | Holds when |
|---|---|
| B1, no new unresolved detection | no chain of group (d), with or without a record, that the frozen rule makes confident and the union does not (compared chain by chain), on any arm; only on the relatives arm, a detection of one of the played cluster's relations at the draw goes to B4 instead |
| B2, no loss | no present answer of the union lost (a superset by construction; checked) |
| B3, the gain | at least 33 more present queries right than the union (half of the 66 predicted below) |
| B4, relatives | queries naming a relative (group (c), or group (d) with a record) on all arms at most 20 more than under the union |

- **The prediction behind B3**, from 0641's seen gains per condition at quota 40 (clipping 16 of 160, high-pass 15 of 160, beatmatched 0 dB 19 of 200, -6 dB 16 of 200; pink noise from version 1's 15 of 200, since quota 40 has no seen noise): 15 + 14 + 14 + 12 + 11 = **66** of the 750 damaged present queries; control and the +5% play: 0.
- **The prediction behind B4**: +28 relatives-arm queries of 642 seen (4.4%), so +8 of the 189 here, and +2 elsewhere: **+10**, allowance 20.
- **What would show the rule unsafe or not worth it**: a failure of any bar: B1 (a stranger or a relative without a draw-time relation made confident where the union is not), B2, B3 (a gain under 33) or B4 (more than 20 further queries naming a relative). Any failure leaves quota 40 on the union, and session 119 gets the result as it is. The relatives arm's new detections that go to B4 are still listed by name, since session 119 counts every new unresolved pair.
- **Scoring checks**: the pool refuses a report of another panel file (its SHA-256), another run rule or quota, a query list other than the panel's 5,439 in order, and any detection of a left-out file (the panel's `excluded` list); `registered` refuses a pool without those checks and two configurations that searched different renders.
- **Reported, no bar**: version 1's answers by condition beside quota 40's, every confident group (c) and (d) detection of both by name, and the strongest strangers with 3 counted windows per quota (brief D5's warning that version 1's T3-44 lies at its strangers).

Rests on the panel's 777 recordings (one excerpt each); results are read per cluster as well as per query.
