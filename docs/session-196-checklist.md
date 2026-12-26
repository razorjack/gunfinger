# Session 196 checks

- [x] Clean `s196-research-revision` at the [assigned base](brief-196.md).
  Primary `work/s196/ACTIVE` in place. S below is that primary session
  directory. Use umask 077 and primary `work/day-2026-12-26/run-serial`
  from this checkout. Affinity 0–31 (16 cores), 16 GiB RAM, 25 GiB disk
  plus 30 GiB headroom. Both paths passed `scripts/analysis/space.py 55`.
- [x] Read startup records and check the starting papers and companion
  pages with `python3 -B docs/publication/paper/check_numbers.py --list`
  (1,168 numbers, no missing sources, S/before.log). No private bundle.
- [x] Check the aggregate studies and registrations. How often do file
  and query counts diverge? Which omissions failed? What can the
  strongest candidate alone tell us?
- [x] Revise and link the drafts. Check the arithmetic, order and signs.
- [x] Verify offline build, tests, privacy, links, draft marks, table
  access and captures in both themes. Obtain the first review and retest.
- [ ] Obtain independent final review of the text and renders. Record
  fixes, repeat checks, retain dist, complete the handoff and sign off.

## Replay from this checkout

Use the primary paths above. Prefix each command with `"$D/run-serial"`
and export S. Node 24.18.0 matches `website/.node-version`. S/web
uses the installed Node directory, locked npm cache and cached Chromium
with a temporary home and no network. Run `"$S/web" npm ci --offline`
(ci.log), then `"$S/test" reviewed`. The latter runs the source checker,
its unit tests and the figure test, then npm run check, build and test.
Use a fresh suffix to keep existing evidence. The first run used
`first` and the run after the first review used `reviewed`.

After the build run `"$S/screens" reviewed` for focused captures in
S/details at 320, 390 and 1,280 px, then the project page screenshots
in S/screens-reviewed/pages. Both modes use the project browser helper.
The interactive figures are unchanged. Run `python3 -IB "$S/verify.py"`
with Beautiful Soup for rendered headings and rows, local links, external
source destinations against the base, draft and output checks and
independent arithmetic. This also works with S/dist after cleanup.
Logs use the step name and suffix, for example S/site-reviewed.log.
No real searches, listening inputs, distribution checks or release.

## First review

The read-only Sol review identified four issues addressed in the
[audit](publication/paper/check.md#first-review-and-corrections).
The reviewer reported that one identifying example from a historical
decision passed the filter into the review transcript. We have not
reproduced it here or in the site. Use only the current decision
summaries for final review.
