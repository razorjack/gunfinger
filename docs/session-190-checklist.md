# Session 190 checks

- [x] Confirm clean `s190-sixth-draft` at `05f649bd19917f1d45f42d50fd02cf2f668b7424`
  and primary `work/s190/ACTIVE`. Run through `run190-192 190` (0-2,16-18)
  or `190-review` (0,16). Budget 3 cores, 9 GiB RAM and 20 GiB disk
  plus 30 GiB headroom. Both destinations passed the 50 GiB check.
- [x] Read the evidence and prior reviews. Verify the starting numbers.
- [x] Revise the paper, methods, guide, linked pages and claim checks.
  How far can the paired evidence support a generalisation?
- [x] Review the science and proposed changes before committing content.
- [x] Check the locked build offline, browser and unit tests, links, draft
  and privacy checks, rendered tables, screenshots and number audit.
- [x] Obtain independent final review, resolve findings, retest and record
  the handoff. Inspect both diffs and verify verdict diffs are empty.
  Leave ACTIVE in place and sign off locally in primary work/s190.

## Replaying the checks

S is primary `work/s190`. All commands use the assignment wrapper.
The initial `python3 -B docs/publication/paper/check_numbers.py --list`
passed on 716 tokens in two papers (`before.log`). The earlier checker
did not cover methods or the companion pages. Checked their groups
separately. The methods lacked source comments and the guide’s 648
plotted points needed the browser assertion alongside 0882.

Use Node 24.18.0. In `website/`, run `npm ci --offline`, `npm run check`,
`npm run build` and `npm run test`. The local `$S/web` script changes
to that directory and runs its arguments in a network namespace with
offline npm, a temporary home and the cached Node and Chromium tools.
The first attempt under a temporary home resolved a tool shim that
required trust. Used the installed Node directory on PATH directly
without changing configuration. See `ci.log`. From the root,
`"$S/test" first` ran check, build and test in order. Logs end in
`-first.log`. No skipped unit tests.

In `docs/publication/paper/` run `python3 -B -m unittest test_check_numbers`
and `python3 -B check_numbers.py --list`. In its `figures/` run
`python3 -B -m unittest test_draw`. No bundle or private check output.
From the root use `python3 -IB "$S/counts.py"` for independent arithmetic
and `python3 -IB "$S/rendered.py"` for the built HTML and file checks.
The latter checks all table rows, recipe blocks, both sets of plotted
values, repository destinations locally and the credited downloads.

## First review and phone checks

The first independent review confirmed the counts and identified
two missing checks and ambiguous descriptions. See the [audit](publication/paper/check.md#first-review).
After corrections, `"$S/test" reviewed` passed. The first captures
showed that wide tables lost their row labels while scrolling. Pinned
the labels and replaced the programme table with a list. A new browser
assertion caught overlap with the last column of S6 at 320 px on the
`mobile` run. Reduced the minimum width of the smaller tables on phones
and kept the two thresholds with the row label in S4.

The corrected run uses `"$S/test" narrow`. See `numbers-narrow.log`,
`check-narrow.log`, `build-narrow.log`, `test-narrow.log` and
`rendered-narrow.log`. For focused captures run
`"$S/web" node "$S/capture.mjs"` and check `details/`. For full captures
run `"$S/web" npm run screenshots -- "$S/screens-narrow"` against a
completed build. An initial capture overlapped a rebuild and logged
missing resources for one state. Discard that render and keep the
fresh run in `screens-narrow/` with `screenshots-narrow.log`.

## Final site checks

After `eab57fcd`, opening Figure 2’s data revealed a separate width
problem. See `disclosures.log` and `disclosures-final.log`. Kept overflow
within the table and added a regression check. Also clarified that the
label restriction comes after fitting. Repeated the number and Python
checks, `"$S/web" npm run check`, build and site tests (`"$S/final"`),
then checked the output with `"$S/details-final"` from the root after
the build. Logs use the suffix `-final.log`. The latter script runs the
arithmetic and HTML checks, `boundaries.py`, `disclosures.mjs` and
`capture.mjs`. External source links were compared locally with the base.
No release, network request, test on real data or private suite.

The full screenshot run produced 216 captures in `screens-narrow/`.
After the figure fix recaptured all pages with
`FIGURES=0 "$S/web" npm run screenshots -- "$S/screens-final"`.
For final review use `screens-final/pages/`, `screens-narrow/figures/`
and `details/` (184 focused captures at 320, 390 and 1,280 px in
both themes). Run `python3 -IB "$S/verify-pages.py"` for counts,
dimensions and logs. Inspect the figures, expanded values, article,
mobile table edges, guide and recipe.

From this checkout before integration, `"$S/verify"` repeats the number,
link, rendering and log checks, using `website/dist` or the retained
`$S/dist` if the build has been removed. See `verification.log`.
Use the branch from this session for the comparison with the original
base. It checks that the detector, scripts, records and input files
are unchanged. The HTML checks use Beautiful Soup. The project tests
and source checker do not depend on it.

The second review led to four endpoint mutations and clarifications in
the methods and questions. Repeated the Python checks, `"$S/test" final`,
`"$S/details-final"` and the page screenshots. For the two changed
sections run `"$S/web" node "$S/edits.mjs"` to reproduce the 12
captures in `review-edits/`. See `edits.log`. The current `-final.log`
files cover these changes. The guide figures did not change.
A page recapture stopped after five images (exit 143). The complete
repeat ended normally with all 48 pages and no browser errors.
