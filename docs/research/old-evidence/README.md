# Does a change in first-pass scanning explain stale evidence?

Standalone client of the unchanged Rust core. Reuse the
[221 source and design](../id-watcher/README.md) directly. No tuning.
Use one search worker, the current profile, combined ladder, fitted
240 hits in three windows and one grid. The same slice feeds every
arm per trial. All policy exchanges call `skipping_hashes` exactly once
on a fresh raw build. No second preparation. Use `trace_with` for the
same fitted search with observable lines and chain indices. Check
against the original whole-query diagnostic calls and shared groups.

## Matrix and planned comparisons

First replay 221 unchanged. Require both SHA-256 values from
[1432](../../experiments/1432-watcher-index.md). The retrospective
matrix uses its 22 updates in order, two families, 18 distinct mixes.
Cases sharing a mix, files, copies and repeats are dependent. Baseline
expectations are 30 changed old files of 44 in 18 updates, six split
copy groups of twelve and four exact stale regroupings. Require all
old and full results and the controlled additions and stale unions
to reproduce. Preserve failures and investigate before continuing
on any integrity or execution error. No results before registration.

Build old and full normally. Compare each nonempty list against the
observed `scanned_postings` slice and verify the actual skip IDs by
length class. Keep all ties at zero-based rank floor((N+50)/100)
in descending length among N nonempty lists. Report the cutoff,
number above and number tied, including ties crossing the nominal cut.
Check exact raw frames and order against the peak pairs per file,
including all slices returned by the >64 posting path. Capture
[hash, old length, full length, old holder bit mask] on the full domain.
For additions the common domain is every nonempty old list.

| Arm | Raw records | Skip policy | Reference on compared keys |
|---|---|---|---|
| old | old | normal old | full on old, historical difference |
| full | sorted union | normal full | clean rebuild |
| forward | old | full | full on old |
| reverse | sorted union | old on common, full on novel | old |
| open | sorted union | old on common, admit every novel hash | old |
| new | additions | full | full on additions |

Also compare open and reverse on additions. Novel hashes have no old
postings. Compare each arm by key after resolving its local IDs.
Compare every ordered detection of each file, including empty lists,
weak and possible, both endpoints on both clocks, speed, playback,
windows, hits, pass and grade. Assert neither optional count is set.
Record any confident membership change separately. Use exact numeric
equality, no tolerance. Give maximum absolute differences by field
for paired positions. Separately compare the global sequence filtered
to those keys, first-pass distinct lines and selected chain contents.
Do not require the raw old-then-new concatenation to recover global
strength order. Record that comparison. Require exact ordered plays,
copy lists and segments after remapping and regrouping with the core.
Check independently with the 221 Python grouping logic.

The primary hypothesis requires forward to reproduce full and reverse
to reproduce old for every old key, including order. Either failure
rejects this explanation as complete. Check line and chain agreement
separately. A failure there rules out an unchanged path even if the
final result agrees. Require old parity also under open. With the full
policy require exact additions and exact regrouping of forward plus
new. Contrast stale old plus new. Record every mismatch, even with
equal confident files. An observed reversal concerns this joint
intervention only. It cannot prove each changed hash necessary.

On 22101 copies additionally reverse the entire input order and use
normal full preparation. Compare within each key, reporting global
tie order separately. Take the first changed aligned m posting in
query pair order on the unity turntable rung in window zero (same
rounded frame). Check that hash alone flipped on old. Report a missing
witness or a null result. Relate the observable first-pass lines,
selected chain and fitted detection for m to exact copy merging.
Do not infer a unique cause or assume internal hit membership from
a line summary.

## Retention and separate fixtures

Mark every old holder of any common hash whose scan decision changes,
in either direction. A changed old result outside this set refutes
the rule. Report marked unchanged and unmarked empty files separately.
Regroup using old unmarked, forward marked and controlled additions.
This is selection after searching, with no speed or API claim. An
empty retained set tests nothing about reuse. Distinguish exact
per-file reuse from reassembling the ordered answer.

Run the same six arms on two separate fresh fixtures. For 22501
start with negative, move z to old, add 64 artificial two-peak records
repeating the first singleton m hash in its first 10 s in pair order.
Expect one changed list (1 to 65), m marked, n retained positive and
z retained absent. Report failure if this does not discriminate.
These are constructed records, not independent recordings. For
22551 start with copies and zero the query outside [8,12) and
[109.65,110.35) s. Check whether possible and weak results actually
occur. Absence of a grade leaves its comparison untested. Do not
adjust the spans. Keep results apart from 221 and make no inference
about music, other modes or adoption.

## Replay

From the checkout use cached stable Rust and Python 3.11+ with an
empty private directory S. Check free space first. Use the same
locked release flags for both packages. Check every exit.

```sh
set -e
umask 077
export CARGO_TARGET_DIR="$S/target" CARGO_NET_OFFLINE=true RUST_TEST_THREADS=1
P=docs/research/old-evidence
W=docs/research/id-watcher
for p in "$W" "$P"; do
  cargo fmt --manifest-path "$p/Cargo.toml" --check
  cargo clippy --manifest-path "$p/Cargo.toml" --release --locked --offline --all-targets -- -D warnings
  cargo test --manifest-path "$p/Cargo.toml" --release --locked --offline
  cargo build --manifest-path "$p/Cargo.toml" --release --locked --offline
done
python3 -B "$W/test_verify.py"
python3 -B "$W/test_tables.py"
python3 -B "$P/test_check.py"
"$S/target/release/watcher-probe" > "$S/base.jsonl"
python3 -B "$W/verify.py" "$S/base.jsonl" > "$S/base.json"
"$S/target/release/old-evidence" > "$S/run.jsonl"
python3 -B "$P/check.py" "$S/base.jsonl" "$S/run.jsonl" > "$S/score.json"
python3 -B "$P/accept.py" "$S/score.json"
```

Check the base hashes before running the interventions. Repeat the
last three commands with fresh output names and the second capture
as input. Require identical bytes on this host. Recount from the raw
files separately. Record calls, samples, wall time and maximum RSS
with `/usr/bin/time -v` on Linux or `/usr/bin/time -l` on macOS.
Keep timing out of product comparisons.

## Additional checks after method review

Compare old to forward and reverse to full directly at fixed index,
and reverse to open on old files. Compare the single flip with both
forward and full, including its regrouping with new. A changed row
alone need not restore the full result. A list crossing 64 checks the
lookup implementation without establishing a visit in refinement.
Verify the pass from each surviving chain (below ten hits a ladder
result keeps the original hits and windows). Allow coincident endpoints.
Report raw retained violations, retained confident and absent keys,
and marked unchanged keys separately, even if groups agree.

Use `python3 -B "$P/recount.py" "$S/run.jsonl"` to check the 44 old
and 50 added comparisons and expand all copies independently in the
22 historical updates. The last two rows count separately. Fields
1–10 follow the raw row after ID, with pass before grade.

## Checking the saved score

After final review we added `accept.py` as a separate exit check.
The registered `check.py` validates the capture and writes all
differences even on a failed contrast. Run both commands on each
capture. Keep the score on failure. The exit check requires historical
counts, ordered raw and trace agreement for the exchanges and new
files, per-file agreement under permutation, exact updated and hybrid
groups, no retained violations and a discriminating isolated fixture.
It allows global tie changes under permutation and does not require
the diagnostic single flip or stale union to recover the rebuild.
Inspect missing grades or a missing witness separately.

The [tabulation](summary.py) reads the score and corresponding capture.
Run `python3 -B "$P/summary.py" "$S/score.json" "$S/run.jsonl"`.
It reconstructs the representative slopes from public line summaries
in seconds for explanation only. The trace clamps negative source
starts to zero and includes chains only for surviving detections.
