# Session 193 checks

- [x] Clean `s193-listening-audit`, local master and HEAD
  `544b6d7065f75cdb00795f35827af1a3eb449947`. Read both assignments,
  session rules, December decisions, listening guide, handoffs,
  registrations, results and scorer definitions. Access incidents below.
- [x] Primary scratch protected throughout. Use umask 077. In these commands
  D and S denote the assigned batch and primary session directories.
  `"$D/run-serial" taskset -pc 0` gave 0–31 (16 physical cores).
  `"$D/run-serial" python3 -B scripts/analysis/space.py 38 "$S"` passed.
  Allow 8 GiB additional storage with 30 GiB free and 5 GiB RAM.
  Short synchronous Python only. No builds, live scoring or full suite.
- [x] Synthetic tests and first independent read-only review.
- [x] Commit 1160 and tests. Record full revision in REGISTERED.
- [x] Verify prefix and correspondence, then run the saved-summary audit.
- [x] Second independent read-only review, repeat checks and inspect diffs.
- [x] Check the final diff and protected files. After committing, verify
  a clean checkout before writing WORK-DONE. Keep ACTIVE for integration.

At startup the four-wildcard filename pattern for the newest experiment
also matched the closed test ledger. The command printed part of it.
Switched to four decimal digits and read 1151. No ledger information
enters the analysis. Tool results during preparation and the second
review also displayed identifying text from historical notes. An early
prefix inspection printed question numbers from the preliminary checks.
The private approval list stays in scratch. No original file changed
and no evaluation ran.

## Replay

Export M, D, S for the primary root, batch and scratch. Use the private
argument map in S. It supplies both question files, prefix record,
log, current and pending decisions, explicit December exception row,
private case markers, sample, coverage, both producers as text and
the four score summaries to
`python3 -B scripts/analysis/listening_audit.py`. Keep stdout and
diagnostics private. No default inputs.

```sh
umask 077
"$D/run-serial" python3 -B -m unittest discover -s scripts/analysis -p test_listening_audit.py
"$D/run-serial" sh "$S/replay.sh" > "$S/audit.json" 2> "$S/audit.err"
```

The first read-only review prompted checks of additions on previously
affected queries, recording sets and the five-recording floor, post-cut
undos and the explicit no-credit row. Verify the original positions
and delivery order at the two original seeds only. Record full input
digests privately. Compare 0921 and 0941 with their published digest
prefixes, 0794 with the panel prefix and primary counts and 0802 with
the snapshot flag, side size and strict B4 levels. The last two have
no original full score digest in the notes. Never reopen panel files.

## Results and verification

- Registration `1f24f13608b54af9bcd743d1d7bd2aa85f027a4f`. The first run
  exited 1 before log or scores (first.err, first.time). Reader correction
  `596be4b2` passed all 15 tests, then the run exited 0 (registered.time,
  registered.json). The private log prefix and all identity checks passed.
- The additional cross-checks in [the analysis](research/2026-12-26-listening-audit.md)
  passed all 17 synthetic tests. The saved-summary run exited 0
  (run.time, audit.json, audit.err). No registered count changed.
- The second independent read-only review reproduced the aggregates.
  We moved the case locator to the private argument map and clarified
  file additions versus plays with no correct source match. The explicit
  no-credit check now excludes title credit without assigning a reason.
  All 18 synthetic tests passed, including this distinction. The repeated
  output matched byte for byte. All 31 relative links resolved.
  Keep these commands and all output in private scratch.

```sh
"$D/run-serial" python3 -B "$S/compare.py" > "$S/compare.log" 2> "$S/compare.err"
"$D/run-serial" python3 -B "$S/verify.py" > "$S/crosscheck.log" 2> "$S/verify.err"
"$D/run-serial" python3 -B "$S/approval.py" > "$S/approval.md"
"$D/run-serial" sh "$S/replay.sh" > "$S/repeat.json" 2> "$S/repeat.err"
"$D/run-serial" cmp "$S/audit.json" "$S/repeat.json"
"$D/run-serial" python3 -B "$S/links.py"
"$D/run-serial" sh "$S/check-change.sh"
```
