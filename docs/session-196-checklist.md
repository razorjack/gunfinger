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
- [x] Obtain independent final review of the text and renders. Record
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

## Final review and replay

A fresh read-only Sol review of `630eadd2` found an ambiguous counting
unit and two gaps in the gain checks. See the [corrections](publication/paper/check.md#final-review-of-the-shared-passage-note).
A restricted set label appeared in the reviewer’s startup output.
No data from that set was accessed. The two reviews used high effort
and ran one at a time. Neither changed any files.

After the corrections we ran `"$S/test" final`, then, once the build
finished, `"$S/screens" final`. The browser tests and full-page captures
stopped with exit 143. Keep S/site-interrupted.log and
S/screens-interrupted.log. We repeated those two commands on the
same build in separate tmux sessions `s196-final-site` and
`s196-final-screens` with `"$S/browser-repeat" site` and
`"$S/browser-repeat" screens`. The final logs end in `-final.log`.
S/screens-final/pages has 52 page captures. S/details has the 60
current focused captures. Inspect the note’s two tables and the
intact-excerpt paragraph, the engine sample and the research links.

For the integration audit run the following from the session checkout.
The script uses S/dist after the local build outputs are removed.
It verifies S/dist.sha256 and checks source numbers, arithmetic,
internal documentation links, rendered pages, captions,
screenshots, logs, the recipe and unchanged protected paths. It needs
Python with Beautiful Soup. The final run is in S/verification-final.log.

```sh
export M=/home/razorjack/Projects/opensource/gunfinger
export D="$M/work/day-2026-12-26" S="$M/work/s196"
"$D/run-serial" "$S/verify" final
```

S/inspect records both diffs and checks the protected verdict and title
paths before each commit. Keep S/ACTIVE for the integrator.
