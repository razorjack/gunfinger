# 0029: Key lock searched only over the gaps (`identify --playback gaps`)

## Status

Accepted as an option, off by default (the user, 2026-12-20; proposed
by session 144 the same day). Whether it becomes the default is not
decided. Built behind
`identify --playback gaps`, off by default: `--playback` keeps its
default, `both`, which the user chose on 2026-10-06 so that a key-locked
play is never missed, and that decision stands until the user changes
it (decisions queue item 9). Without the option the outputs of
`identify` on the development mixes are byte-identical to the build
before it, and both regressions equal their baselines apart from timing
(experiment 0861).

## Context

`identify` searches 82 speed settings by default: the turntable ladder's
41 rungs (pitch and tempo together, ±8% in steps of 0.4%) and the same
41 tempos with key lock (CDJ master tempo: tempo only). Both ladders
cost 1.57 times the turntable ladder's user CPU (experiment 0018) and
1.78-1.80 times its process CPU on the development scans at NAS scale
(0293), and no play of the three development mixes uses key lock.
Session 84 searched the key-locked rungs only over the stretches where
the turntable ladder found nothing confident, in the harness
(`--ladder turntable --gap-key-lock`, experiment 0293): 0.56-0.58 times
both ladders' CPU on the development scans at NAS scale, their
confident plays kept, no wrong confident answer added, 97 and 94 of 109
key-locked plays in generated mixes against 99. It passed its
registration but was not in the product, and its join once dropped a
confident detection for a stronger possible one.

## Decision

**What is searched.** The turntable ladder over the whole recording;
then the key-locked rungs at the same 41 tempos over each stretch of at
least 10 s that no segment of a confident play covers, widened by 10 s
on either side and merged where they overlap
(`gunfinger_core::gap_search::stretches`, ADR 0023's covered time:
every segment of a play that `plays::group` makes confident, its
possible segments included). The stretches are taken from the
turntable search's final detections, after its second pass (and, with
`--shifted-windows` up to `bba93940`, after its two grids were merged),
and before any stretch is searched. Session 84's function moved from the harness to
the core unchanged, so the harness's `--gap-key-lock` and the product
run one implementation.

**The join.** Both searches' detections pass the search's last
suppression together (ADR 0021's second suppression with the default
matcher), with confident detections first and hits deciding within each
tier (`GapJoin::ConfidentFirst`); the kept detections are returned by
hits, ties in the order they came in. Only detections of one file at
overlapping times (with the default matcher, at speeds within 0.6%) can
drop each other, so the order decides which of one file's detections
survives and never adds a file. Session 84's join ordered by hits
alone and lost a key-locked play whose confident turntable detection
(3 windows) was dropped for a stronger possible key-locked one cut to 2
windows by the edge of its stretch (0293); the confident-first join
keeps it (0862). The harness keeps session 84's join as its default
(`--gap-join hits`) and runs this one with `--gap-join
confident-first`.

**With `--shifted-windows`** (ADR 0027; removed from the product in
session 156, so this paragraph describes builds up to `bba93940`) both
searches run on both grids.
"Confident" for the stretches is the turntable search's output's: a
play that either grid makes confident covers its time. Each grid's
key-locked detections are joined with the same grid's turntable
detections, and the two joined grids are merged by `merged_grids`, so
that no play holds hits of both grids, as ADR 0027 requires.

**With `--window-rule`** (ADR 0028, session 148, merged after this
option was measured): the rule levels every detection of both searches
(`Options::window_rule`, read by `Evidence::confidence`), so with
`--window-rule shifted` a play that rule makes confident covers its
time, and the stretches, the confident-first join and the plays all
follow that rule. None of the measurements of session 144 used
`--window-rule`. A play that `shifted` makes confident covers its time,
so a key-locked play under it, in a stretch that is then shorter than
`MIN_STRETCH_SECONDS`, is not searched; the default rule would have
searched that stretch.

**With `--under`** (ADR 0025) the audio left under each confident entry
is searched by the same rule on one grid, as `--under` always is.
Turntable detections that `--under` drops anyway (the taken-out file's
remains, a file named nearby) are left out before the stretches are
taken, so they cover no time. Shared material with the taken-out file
is judged on both ladders, as with `both`.

**Names and reports.** The value is `gaps`, beside `turntable`,
`key-lock` and `both`: "gaps" already names time without a confident
match in the product (ADR 0023, 0024), and the option searches key lock
there. `explain` searches both ladders for it, since it lists every
candidate. Reports record `query.playback = "gaps"` and
`search.key_lock_over_gaps` (`key-lock-over-gaps-v1 first=turntable
over=key-lock min=10s padding=10s covered=confident-plays
join=confident-first`), absent for the other playbacks; `--save-dir`
searches a recording again when either differs. `--verbose` prints the
stretches' number and length.

## What was measured (session 144, experiments 0861-0864)

- **Off is inert** (0861): `identify` on the three development mixes
  gives byte-identical outputs to the base build (19 files at 262
  tracks, 3 at NAS scale), and both regressions give reports equal to
  their baselines' apart from timing.
- **Generated key-locked mixes** (0862, 24 mixes per seed, every second
  play key-locked within ±6%): on the fresh seed 1441 the option finds
  110 and 109 of 117 key-locked plays at 262 tracks and NAS scale,
  both ladders 113; on 0293's seed 98 and 95 of 109 against 99 (session
  84's join: 97 and 94). Every turntable play both ladders find is
  found, plus 2 more per condition (1 on seed 2026 at 262 tracks); no
  wrong confident answer is new.
- **Robust and the protocol** (0863): both ladders' confident answers
  query for query on robust's 2,600 indexed queries (200 of 200 in the
  key-lock conditions) and on the sweep's 720; every confident scan
  play kept; no wrong confident answer added.
- **The development mixes at NAS scale** (0864): every confident play
  kept, gaps unchanged; 0.57-0.59 times both ladders' CPU and 0.60-0.63
  times their wall time, 0.14-0.19 GiB less peak memory, on a shared
  machine.

## What it misses

A key-locked play under the time of a confident play is not searched
with key lock, except within the 10 s of padding at the edge of a
neighbouring stretch. In generated mixes this happens in two ways
(0293, 0862; inferred from the final detections): a returning play, whose weak turntable detection joins the same
file's confident play earlier in the mix (within 90 s, `plays::group`),
so its time counts as covered; and a play that a neighbouring confident
play partly covers, where the stretch ends 10 s into the neighbour and
the key-locked detection keeps 2 windows instead of 3. In a real mix the
same is expected for a key-locked track played under a louder turntable
one; no real key-locked mix has been searched.

## What would have to hold for it to become the default

The user's decision of 2026-10-06 stands until the user changes it. A
default would need, at least: a real key-locked mix (a CDJ set with
master tempo) searched with both and with gaps, with every confident
play of both kept; generated mixes on new recordings, not only new
draws of the 262 tracks; the losses under covered time reduced or
accepted by name (a covered time from confident segments only, or a
wider padding, registered on new mixes); and both regressions run with
the option on.

## Consequences

- Off by default, nothing changes. On, a user whose mixes are mostly
  turntable plays pays about the turntable ladder's cost.
- The cost grows with the share of a mix left without a confident play:
  on a mix the turntable ladder cannot cover (a key-locked set) the
  option searches key lock over nearly all of it, and its cost
  approaches that of both.
- Session 148's change to the confidence rule, if adopted, changes the
  covered time through `Evidence::is_confident` and `plays::group`,
  which this option only calls.
