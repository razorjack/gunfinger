# Session 201 checklist

Base `16f81b3c5a0097d2eb08c60803ac9eacece437aa`, branch
`s201-session-archives`. See the [brief](brief-201.md) for scope.
Scratch and logs live in the primary checkout under `work/s201/`.
Budget 8 GiB RAM and 10 GiB storage with 30 GiB free afterward.
Use one process at a time. No build or long job is planned.

- [x] Verify startup, base, clean checkout, active marker and affinity.
  The newest numbered note is 1221. The 40 GiB space check passed
  for both scratch and the checkout.
- [x] Check references and decide which anchors need pointers.
- [x] Move records and verify against the base, including negative tests.
- [x] Measure both startup changes, including navigation.
- [x] Review the rotation, resolve findings and commit locally.
- [x] Review final changes, retest and inspect both diffs and protected paths.

## Verification

Run at the rotation, from the repository root. Set `S` to the absolute
path of the primary checkout's `work/s201`. The supplementary audit
uses Python 3.11 and Pandoc with GitHub Flavored Markdown.

```sh
base=16f81b3c5a0097d2eb08c60803ac9eacece437aa
python3 -B docs/history/check-rotation.py "$base" 162 199
python3 -B "$S/audit.py"
git diff --check "$base"
git diff --cached --check
git diff --exit-code "$base" -- docs/pair-verdicts.txt docs/same-titles.txt
git diff --cached --exit-code -- docs/pair-verdicts.txt docs/same-titles.txt
```

All 38 handoffs, 38 rows and 40 dated entries match the base in order
after reversing relative link changes and restoring the blank separator
at the end of each batch. The supplementary audit compares the remaining
live records and all 397 moved links, checks paths and rendered anchors,
and rejects 17 mutations of a synthetic out-of-order rotation.

The incoming search covers named guides, summaries, numbered briefs
and checklists and relevant documentation and storage tools. The roadmap
now links straight to 166. Eight older brief and checklist citations
still resolve. Keep all 78 old fragments by the two range links because
the search excludes protected inputs and individual research records.
Earlier archive pointers remain identical. Their destination files were
checked by path only. The session 162 counter and its pinned replay
instructions are unchanged. Its old line ranges do not describe this
rotation. No full suite or historical replay ran under this access.

## Startup words

Count whitespace-separated words including markup, from the title to
EOF for status and from `## Index` to just before the next level-two
heading for the handoff index. Count each section once, separately.

| Section | Base | Moved out | Range link and anchors added | Session 201 added | Live | Saved |
|---|---:|---:|---:|---:|---:|---:|
| Status | 3,580 | 2,975 | 92 | 27 | 724 | 2,856 |
| Handoff index | 362 | 281 | 81 | 6 | 168 | 194 |

The two archive introductions add 31 and 17 words respectively when
consulted. The index comparison excludes the handoff bodies and the
integration guide. Neither row measures the whole takeover procedure.

## Review

The first review confirmed the move and found that edited duplicates
could escape the reusable check. It now checks session numbers in live
rows and headings and counts each old pointer across the whole file.
Four added mutations cover changed descriptions and titles and an
extra anchor outside the index. All 17 were rejected.

The independent final review passed at `6d70215f`. The reusable check
expects literal anchor markup. Following review, the supplementary
audit also counts rendered targets in each document. All 78 occur
once in the live indexes and once in their respective archives.
Two synthetic duplicates using alternative HTML spellings failed
that check. See `precommit.log` and `final.log` in the session scratch.
