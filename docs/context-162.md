# Session 162 reading measurements

These are whitespace-separated words of required project documentation
before work starts. They measure reading volume, not elapsed time or
model tokens. The [counter](history/context-162.py) contains the four
assignments and exact inclusive line ranges. From the repository root
with Python 3.9 or later and the local history, replay the recorded
comparison even after subsequent edits with

```sh
rev=$(git log -1 --diff-filter=A --format=%H -- docs/history/context-162.py)
git show "$rev:docs/history/context-162.py" | python3 -B - "$rev"
```

With no argument the script reads the working tree for the new counts.
Its ranges describe these two revisions only. Update the ranges
before measuring future changes. Each call reads a named tracked text
or a section of it. Links, Markdown and code blocks count as written.

| Assignment | Cold at ecbd78dd | Cold after | Less | Resume at ecbd78dd | Resume after | Less |
|---|---:|---:|---:|---:|---:|---:|
| Phone navigation spacing | 30,726 | 8,700 | 71.7% | 31,140 | 9,114 | 70.7% |
| Malformed configuration diagnostic | 28,900 | 7,363 | 74.5% | 29,314 | 7,777 | 73.5% |
| Exact grouping experiment plan | 65,249 | 44,471 | 31.8% | 65,663 | 44,885 | 31.6% |
| Idle master takeover | 28,667 | 9,929 | 65.4% | 29,081 | 10,343 | 64.4% |

## What counts

Common startup fell from 28,650 to 7,088 words (75.3%). Both readings
include all of AGENTS.md, the immutable brief, session rules, the
reading guide introduction and 0981, the newest numbered experiment.
Under 161's actual instructions count the entire decision queue, just
the roadmap's active queue, the handoff index and last handoff, and
the last two short log entries. Afterward count the entire bounded
status file. The assignment adds 14, 15, 24 or 17 words respectively.
Read overlapping sections once per start.

Assume new work, no running jobs and no pending integration beyond the
last integrated record (161). A cold start creates its own brief and
checklist. Resume immediately after planning reads both, modelled by
the same 414 words of [brief 161](brief-161.md) and its
[checklist](session-161-checklist.md) for all four cases. No separate
job log or own handoff yet. Repeat task reading from scratch. Longer
assignments, registrations, work in progress or branches under audit
cost their actual additional records. Exclude source and test inspection,
Git output, private coordination, data and execution on both sides.
No personal handoff or old batch plan is a standing requirement.

## Walking the routes from AGENTS.md

- **Site, 2,062 to 1,598 task words.** For a spacing change the old
  route includes the site paragraph of the public datasets item and
  only the design sections of briefs 158 (D1–D13) and 159. The new
  [website row](reading.md#routine-changes) leads to 159's layout
  decisions and the publication entries including the settled index.
  Both read [website maintenance](website.md) in full. Find the mobile
  navigation, command before timeline, draft marks, local checks in
  both modes and privacy exclusions there and in 159. No figure,
  architecture, article, release or worked example changes.
  The table takes the conservative reading of the old guide, which
  assigns the figure sources and notes only for worked examples.
  If they applied to all site work, the figure README and 0980 add
  4,492 words to the old route (0981 already counts once). That gives
  35,218 to 8,700 cold (75.3% less) and 35,632 to 9,114 on resume
  (74.4% less).
- **CLI, 235 to 260.** The configuration diagnostic needs
  [Configuration](cli.md#configuration) in both cases. The new CLI row
  names it. AGENTS.md locates config, console and tests and warns about
  panel access. No report, platform, detection or decision change.
- **Matching, 36,575 to 37,359.** Plan grouping only, with identical
  detections. Masking cost is the reason to reopen speed work.
  Neither masking itself nor a memory-bandwidth limit is under study.
  Both routes include “Where search time goes”, the matching row,
  proposals, sessions 19–22 (briefs, checklists and just those handoffs),
  grouping results 0171–0173, 0200, 0202, 0214 and 0243–0244 and all
  of [evaluation](evaluation.md). The new route adds the detection row,
  the settled index and the summaries of decisions 2 and 5. It includes
  both archived decisions in full (previously in common reading) and
  the November 2 answers linked from decision 2. For a bandwidth limit
  also read the search note and all of 0167–0174. Development scanning
  and NAS collection work have separate rows. This assignment ends
  before data access or edits.
  For implementation register before scoring, check both scales, the
  identical-binary and unchanged-store start exception, the sweep before
  scans and final `--no-rerun --strict` comparisons. Stop on sweep failure.
- **Master, 0 to 2,824.** The old common reading already covered this
  inventory. The new [integration route](integration.md) adds the active
  queue with its key, decision index, handoff lookup and last integrated
  handoff and log (161). Check later local changes, pending listening,
  validation, licensing and release against status before proposing
  work. No batch launch, new scientific decision or review of a
  particular branch. The simultaneous-branch example shows where
  additional reading begins.
