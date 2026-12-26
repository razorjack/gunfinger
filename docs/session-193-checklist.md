# Session 193 checks

- [x] Clean `s193-listening-audit`, local master and HEAD
  `544b6d7065f75cdb00795f35827af1a3eb449947`. Read both assignments,
  session rules, December decisions, listening guide, handoffs,
  registrations, results and scorer definitions. Startup deviation below.
- [x] Primary scratch protected throughout. Use umask 077. In these commands
  D and S denote the assigned batch and primary session directories.
  `"$D/run-serial" taskset -pc 0` gave 0–31 (16 physical cores).
  `"$D/run-serial" python3 -B scripts/analysis/space.py 38 "$S"` passed.
  Allow 8 GiB additional storage with 30 GiB free and 5 GiB RAM.
  Short synchronous Python only. No builds, live scoring or full suite.
- [x] Synthetic tests and first independent read-only review.
- [ ] Commit 1160 and tests. Record full revision in REGISTERED.
- [ ] Verify prefix and correspondence, then run the saved-summary audit.
- [ ] Second independent read-only review, repeat checks and inspect diffs.
- [ ] Clean local commit and WORK-DONE. Keep ACTIVE for integration.

At startup the four-wildcard filename pattern for the newest experiment
also matched the closed test ledger. The command printed part of it.
Switched to four decimal digits and read 1151. No ledger information
enters the analysis. No evaluation ran or original file changed.

## Replay

Export M, D, S for the primary root, batch and scratch. Use the private
argument map in S. It supplies both question files, prefix record,
log, current and pending decisions, explicit December exception row,
sample, coverage, both producers as text and the four score summaries
to `python3 -B scripts/analysis/listening_audit.py`. Keep stdout and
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
