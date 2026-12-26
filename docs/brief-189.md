# Session 189. Explain confidence on shifted windows

Start on `s189-explain-shifted` at local master
`031569aabe28a859db4f8a77651249f0bd4d181d`.
Show which counts decide each retained candidate in an excerpt.
Use the same fitted evidence and confidence rule as `identify`
([ADR 0028](adr/0028-windows-every-5-s-on-one-search.md)).
Distinguish first-pass lines, missing fits and differences from a
whole tracklist. Check the [CLI guide](cli.md), help, completions
and a synthetic rescue against segment JSON.

Only CLI diagnostics, their arguments, tests and documentation.
Generated fixtures and locked offline dependencies only. Keep the
detector, reports, defaults, decisions, publication holds, baselines
and reserved data unchanged. See the [checklist](session-189-checklist.md).

The [worked example](cli.md#explaining-a-short-play) shows why the
shifted placement alone passes. The trace exposes fitted totals on
both grids and individual lines only from the original first pass.
