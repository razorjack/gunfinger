# Session 226. Updating an index

Start at `ab21f06d623988c878e6eda185a9f25d304195b5` on
`s226-index-updates`. Under decision 24 and ADR 0031, can a separate
Rust client reuse unchanged postings across edits and match a clean
whole-query rebuild exactly? Check additions, removals, replacements,
order and ties, copy groups and repeated edits on generated nonmusical
fixtures alone. Measure the work and storage that remain.

Keep the matcher, public interface, workspace, profile, formats,
decisions and earlier studies unchanged. No real inputs, listening,
shared stores, historical scratch, network or publication.
See the [checklist](session-226-checklist.md) for the comparison,
controls, registration and replay.
