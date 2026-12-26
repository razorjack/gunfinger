# Session 200 checks

- [x] Clean branch at the [assigned base](brief-200.md), primary
  `work/s200/ACTIVE` in place. S is that directory, D is primary
  `work/day-2026-12-26`. Use umask 077 and `"$D/run-serial"` throughout.
  Affinity 0–31 (16 cores), 16 GiB RAM and 25 GiB additional storage
  plus 30 GiB headroom. Both destinations passed `space.py 55`.
- [x] Check the original numbers, sources, arithmetic and design.
- [x] Connect both measured states to the aggregate tables. Test units,
  signs, geometry, controls and fallback.
- [x] Check offline build, links, draft marks, privacy, tables and captures.
- [x] Review the science, presentation and tests, correct and commit.
- [x] Review final text and renders independently. Retest, retain the
  build and evidence, finish the handoff and sign off.

## Replay

From this checkout export M as the primary root, S and D as above. Prefix
each script below with `"$D/run-serial"`. Use a fresh suffix in place of
`review` to keep prior logs. S/web enters website with the installed
Node 24.18.0, locked npm cache, Chromium cache, temporary home and
network namespace isolated with `unshare -Urn`.

1. `"$S/web" npm ci --offline` (ci.log). S/space checks both destinations.
2. `"$S/numbers" review` runs the six-document number check with
   `--list`, arithmetic and mutation tests and both drawing tests.
   The original number check is in S/before.log.
3. `"$S/check" review` runs npm run check, build and test in order.
   `"$S/screens" review` captures the two measured states with the
   project screenshot script in S/screens-review/figures.
   S/log appends the exit status to each step’s log.

## Development checks

A first 320 px render exposed a no-wrap style on the legend. We
removed that class and checked internal overflow. The first Svelte
check rejected deprecated template constants. The first browser
assertion missed the additional accessible description. After including
it, the geometry test caught a one-frame delay from the global reduced
motion rule. Disabled transitions on the strips and checked both states
again by keyboard and touch. The initial site run overlapped a rebuild.
Use only the complete repeats below.

The startup filter missed identifying examples in the required historical
summaries and source excerpts. We tightened the filter for subsequent
reads. No individual evidence or recordings were opened for this work.

## First review and verification

The first read-only Sol high review checked the two placements, the
boundary example and all 12 captures. See the [two changes](publication/paper/check.md#first-review-of-the-cue-figure).
The updated check matches 1,288 number references. All six Python
number tests and both drawing tests passed. Astro and Svelte reported
no errors or warnings. Formatting and all five site unit tests passed.

S/check reviewed completed the check and build, then the wrapper
stopped with exit 143 during the browser run (S/site-interrupted.log).
The first retained-build checks stopped on the unfinished log.
We repeated the site command on the same build with
`"$S/browser-repeat" reviewed` in tmux session `s200-reviewed-browser`
on S/tmux.sock. See S/site-reviewed.log and S/repeat-wrapper.log.
S/focused exercises the new browser tests separately.

S/screens-reviewed/figures holds 12 captures. `"$S/details" reviewed`
uses the same offline browser helper for the Markdown SVG, tables
in both themes and the script-free figure at 320 px. Without scripting
the site uses the default light theme. The first pair of script-free
captures therefore looked identical. We repeated the table captures
with the theme script enabled and verified the applied theme.

All 25 browser checks passed on the repeat. The research listing now
locates the silence outside the cue. We repeated all checks after
that wording change with S/final-run in tmux session
`s200-final-build` on S/tmux.sock. S/complete.log records the steps.
Only the two summaries in the rendered research index and note changed.
The 18 captures in S/screens-final are byte-identical to the inspected
S/screens-reviewed captures. The numbered tables retain their captions
and row headers. The figure fits at 320, 390 and 1280 px in both themes.

## Final review and integration audit

The second independent read-only Sol high review of `e9038a72`
found no further issues. The reviews ran sequentially. The final
browser log ends with 25 passing checks and exit zero. The retained
build matches the checkout build byte for byte. We removed only
`website/dist`, `website/node_modules` and `website/.astro` here.

From this checkout, with M, D and S exported as above, run
`"$D/run-serial" "$S/verify" final` with Python and Beautiful Soup.
It repeats the number and drawing checks, verifies S/dist against
S/dist.sha256 and checks links, headings, tables, draft marks, the
figure caption, screenshot inventory, logs and unchanged protected
paths. See S/after-cleanup.log. S/inspect records working and staged
diffs and checks both protected files before each commit. Keep
S/ACTIVE through integration.
