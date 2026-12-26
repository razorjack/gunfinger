# Session 205. Checking the search timing note

- [x] Clean branch and [base](brief-205.md), latest numbered note 1274,
  primary `work/s205/ACTIVE` in place. Filtered startup and assignment
  under primary `work/day-2026-12-26` (D). Private scratch in primary
  `work/s205` (S), umask 077. Prefix commands with `"$D/run-serial"`.
  Affinity 0–31, 16 physical cores, 16 GiB RAM. `"$S/space"` checks
  both destinations for 25 GiB plus 30 GiB headroom.
- [x] `"$S/numbers" before` checked 1,288 number references against
  written sources and ran the existing tests. No bundle access.
- [x] Check the two stages and the illustrative arithmetic against source.
- [x] Write the note, links, claims, checks and maintenance instructions.
- [x] Check the built site offline, including narrow and script-free views.
- [x] Independent read-only scientific and presentation review. Resolve
  findings, repeat checks and commit the content.
- [x] Fresh read-only review of the final text and build. Resolve findings,
  verify again, retain build, record handoff and commit.
- [x] Check protected diffs, clean checkout and sign off for integration.

## Repeating the checks

From the checkout root export M as the primary checkout, D as
`$M/work/day-2026-12-26`, S as `$M/work/s205`. Use the same serial
wrapper for each command. S/run saves combined output to NAME.log,
appends the exit status and propagates failures. S/web checks Node
24.18.0, sets temporary paths under S, uses the local caches, disables
telemetry and runs in an isolated network namespace. The browser
harness serves local files and rejects other hosts.

```sh
"$D/run-serial" "$S/space"
"$D/run-serial" "$S/run" ci-repeat "$S/web" npm ci --offline --no-audit --no-fund
"$D/run-serial" "$S/numbers" repeat
"$D/run-serial" "$S/site" repeat
"$D/run-serial" "$S/run" verify-repeat python3 -IB "$S/verify.py" website/dist
```

S/site runs npm run check, build, test and screenshots with
`FIGURES=cues`, then S/capture.mjs via the project browser helper.
S/verify.py checks arithmetic, changed links, heading levels, draft
metadata and output inventory. S/numbers runs the source checker with
`--list` and its unit tests. Use new log names for a repeat.

## Draft checks

The initial install, checks, build and all 26 site tests passed.
S/screens-draft has the project captures before adding the table
connectors. The separate crop failed outside the viewport. Using the
full page fixed it. The initial local inventory check flagged the
existing public figure link from the methods and the .woff fonts.
After checking both, we allowed that exact link and font format.
S/screens-review/timing includes the styled table, full pages at
320, 390 and 1280 px in both themes and the script-free 320 px view.
S/numbers-review, unit-review, check-review, build-review,
capture-review and verify-review logs passed. No evidence runs.
Some source excerpts included identifying examples and restricted
labels in local tool output. We narrowed subsequent reads and gave
both reviews explicit filtering instructions. No individual evidence
or private inputs were opened. No new identifying material on the site.

## First review

The styled build passed all 26 site checks (S/test-review.log).
S/numbers-checked.log and S/unit-checked.log include the cross-check
against the source-present answer breakdown. The read-only Sol high
review confirmed the results. Clarified three [controls](publication/paper/check.md#first-review-of-the-timing-note)
and added mutations for all three. `"$S/numbers" final` passed on
1,337 references and seven tests. `"$S/site" final` repeats the
offline commands above using the same locked installation.

S/check-final.log, build-final.log, test-final.log, screenshots-final.log,
capture-final.log and verify-final.log all ended exit=0. Astro and
Svelte found no errors or warnings. Formatting, five site unit tests
and 26 site checks passed. Inspected the research index, the two cue
states and the timing example at phone and desktop widths. The 145
files in S/dist match the local build. Use `"$S/recheck" audit`
under the same wrapper for verification from S/dist.

## Final review and cleanup

A fresh read-only Sol high review of `b06a4fb1` and S/dist confirmed
the claims and presentation. One excerpt in that review also showed
a track name in local output. No change to the article or site was
needed. See the [audit](publication/paper/check.md#final-review-of-the-timing-note).

`"$S/recheck" reviewed` passed. Compared S/dist byte for byte with
website/dist. Removed only this checkout’s generated website/dist,
website/node_modules and website/.astro. `"$S/recheck" clean` passed
without them. See S/recheck-clean.log, numbers-clean.log,
unit-clean.log and verify-clean.log. The last includes checksums for
all 145 files. Both working and staged diffs of both protected files
were empty. Leave ACTIVE in place for integration.
