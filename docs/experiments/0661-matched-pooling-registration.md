# 0661: the same pooling for both engines, breaks placed at random: registration

**Registered before any scored query is searched** (brief 124, step 3). The panel, the scorer (`scripts/analysis/matched_pooling.py`, its rule, bars and panel digest as constants) and the harness are frozen in the commit that holds this file; a defect found afterwards is fixed, reviewed and rerun, and the record says so.
**Panel.** `work/s124/panels/s124-panel-seed-2240.json`, SHA-256 `77c09f3dd9212cb9fc601b86eaeb70b62a23a92f98e570e6a0d7b98e7820453b`: `nas_panel.py draw --design s124 --seed 2240 --present 100 --absent 100 --relatives 60 --exposed work/night-2026-12-16/exposed-118.json`: **100 present, 100 absent (removed whole), 24 relatives**, 148 files left out. Per excerpt, a needle skip of 2 s (sign at random) and a cue jump of 4-64 beats (forward or back at random), each at a place uniform in 4-26 s drawn with the panel (`drawn_breaks`; the rule never reads it). Queries: `control`, `skip2s-drawn`, `cue-drawn`, each at -3% and +3%: **1,344 queries**. Renders made beforehand (render stage of `work/s124/panel.sh`, build `s124-a`, whose rendering code this commit does not change).
**Runs**, each once on those renders, one NAS-scale run at a time (`work/s124/panel.sh`, build `s124-a`; this commit differs from it in comments and tests only): quota 40 (`query-dense+quota-40`) `--invariant-rule a40-or-t3-36 --pool-breaks --chain-windows --break-lines`, then the ladder's default matcher `--ladder-lines`.

| System | Read as | |
|---|---|---|
| L | the ladder's confident detections (240 hits in 3 windows) | base |
| L+pool | L, plus each file whose ladder lines pass the pooled rule (0660: lines of 20 hits, sides of 80, total 240, 3 windows; gap 5 s, slopes 0.004, jump 0.5-30 s), its confident spans left out | primary |
| I | quota 40 under "A40 or T3-36" | beside |
| I+pool | I, plus the harness's `pooled` (session 116's rule: sides 20, total 79 scaled hits) | beside |

**Primary comparison:** L+pool against L, query by query on the present arm's drawn breaks (400 queries), gains and losses with clusters. Groups (a)-(d) by `nas_panel.group_of` with the present verdicts, same titles and clusters.

| Bar (the ladder's pooling) | Holds when |
|---|---|
| M1 a gain | L+pool right on at least **30** more present-arm break queries than L (predicted 60-80: the seen midpoint gain of 90 of 150 on the places where both sides keep two windows, about 11-19 s of 4-26 s, where L misses about 60%) |
| M2 nothing lost | no query of any arm that L answers and L+pool does not (pooling only adds) |
| M3 no stranger | no recording-file pair of the absent arm, any group, that L+pool names and L names on no query of that recording |
| M4 no new unresolved relative | no group (d) recording-file pair of the relatives arm that L+pool names and L names on no query of that recording |

**Reported, no bar:** every system by arm, condition, speed and place of the cut (4-9, 9-13, 13-17, 17-21, 21-26 s); paired gains and losses for I+pool against I, I against L, I+pool against L and I+pool against L+pool; the gain of I+pool over L on the present arm's breaks split as pooling on the ladder (L+pool - L) plus the engine with pooling (I+pool - L+pool), and as the engine alone (I - L) plus pooling on the invariant engine (I+pool - I); where pooling stops the ladder on the played file on its misses, by place; (c) and (d) pairs of every system by arm, as query-file and recording-file pairs, and on the relatives arm the pairs each pooled system names that the other does not, both ways. Each pooled engine is excused only by its own base on the same recording. The ladder's pooling is the user's to adopt (decisions queue); nothing changes in the product.
