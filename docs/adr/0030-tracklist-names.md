# 0030. Names within a tracklist entry

## Status

Accepted, 2026-12-21. Supersedes only the displayed spelling, alternate
names and title warnings in [ADR 0017](0017-fire-and-forget.md).
ADRs 0019, 0022 and 0025 still apply. [D7](../decisions-queue.md)
remains open.

## Context

Two copies can spell an artist credit differently. Printing both often
adds nothing. Comparing the finished line can also hide a disagreement.
For example, the boundary in `Alpha - Beta - Song` can fall on either
side of Beta. Dropping an artist repeated in a title loses evidence too.
The tag comparison that groups plays also affects which possible matches
leave the list and what we search for under a louder track (0095, 0107).

## Decision

Compare names inside each visible entry of the plain tracklist only.
Take each play's saved fields and each titled copy in path order.
A field containing only Unicode whitespace is absent. Show an untitled
primary by file name and use the path beside alternatives. Untitled
copies stay in the detailed report. A missing snapshot can still use
live tags, marked as such. Neither file names nor live tags establish
agreement or disagreement.

Compare artist and title separately using NFC, whole-string lowercase
and NFC again. Collapse and trim runs of space, tab, no-break space
and narrow no-break space. A present title and equal artist fields
(including two missing artists) suffice to print one spelling.
`unicode-normalization` supplies canonical composition absent from
the standard library. The only new transitive dependency is `tinyvec`.

For further comparisons require complete fields without disruptive
characters, confident plays, explicit file positions with positive spans,
direct alignment by `same_recording` and positive overlap of confident
segments. The overlapping segments must themselves place the start of
each file within five seconds of the other after accounting for speed.
The play can start with an earlier, possible segment. Apply these checks
to a copy using its own play. A gap or a chain supplies no support.
Old reports default missing positions to zero. The reader records which
positions were present. Re-exporting legacy JSON still writes those
defaults and loses that distinction.

- Compare a single ordered `&` or `and` join with at least three alphabetic
  characters on each side and no competing separators or roles.
- Compare one explicit guest, including a move between artist and terminal
  title annotation, only when main artist, guest and base agree.
- Compare a single recognised version in parentheses, brackets or after
  a spaced hyphen. Keep the exact base and treatment. `Rmx`, `Remix` and
  `Remixed by` can agree only with the same remixer, including the
  distinction between named and unnamed. A number before `Remix` can
  be a year or edition, so it cannot confirm a remixer.
  See the [grammar](../../crates/gunfinger/src/export/credits/grammar.rs).

Collapse a connected group only if every pair qualifies. Otherwise
keep every distinct field pair. Keep the strongest play's group first.
Within each group prefer higher confidence, no disruptive characters,
ordinary spacing and fewer uniformly cased fields of eight or more
cased characters. Break ties in play order, primary then copies. Print
one complete observation. This preference can favour odd capitalisation.

Check every original pair for unresolved confident title differences.
If representatives would hide one, retain distinct field pairs for that
entry. Distinguish alternate credits, possible alternatives, different
versions and a version specified on only one file. Escape controls and soft
hyphens. Show field boundaries where flattening could hide a difference.
If only one name remains and its title already starts with the exact
artist followed by ` - `, print the complete title once. Compare the
original fields before applying this display rule.

## Consequences

The [CLI examples](../cli.md#reading-a-report) apply to identify and
show. Saved evidence and exports keep their previous meaning. In
particular, `other_titles` can differ from a tracklist warning and CUE
still gives the strongest primary alone. Disclose that in help and the
guide. A separate export warning would change command diagnostics.

The [310 cases](../../crates/gunfinger/src/export/credits/cases.jsonl)
are authored comparisons with assumed audio. Keep spaced plus and glyph
substitutions separate pending independent evidence. The suggested
strict grouping diagnostic and any changes to entry membership belong
to a separate decision. An aligned pair can still share only a passage.
