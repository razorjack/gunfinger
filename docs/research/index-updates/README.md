# Updating the packed index

Standalone research client for [1490](../../experiments/1490-index-updates.md).
Build **only in scratch**. The private fields and posting constructor
are unavailable to ordinary callers. `prepare.py` exports the base core
at `ab21f06d`, narrows the disposable workspace to that crate and appends
[three accessors](adapter.rs) to its index module. The mutable accessor
also resets the skip policy. The script inserts counters at entry to
the three list accessors in this module only. No returned slice or
search branch depends on the counters. All search code, the generator
and 225 diagnostic functions are byte copies. The verifier checks the
entire disposable tree including the client and both Python oracles. Keep the target outside it.

## Matrix

Use the generator and the two specialised fixtures from
[225](../old-evidence/README.md). Each query is 144 s of generated
samples at 8 kHz. Start from the sorted old files and add the entire
batch in reverse order. Then apply the following edits to the same index.

- Copies (22101). Remove both first representatives. Replace the
  surviving new copy with unrelated content under its original key,
  preserving size and timestamp. Restore it. Drop the partial version
  and unrelated file while restoring the first new copy. Remove both
  new copies. Repeat the full addition and undo it.
- Short excerpts (22551). Remove the old original and keep its new
  copy. Restore the original and remove all additions together.
- Isolated hash (22501). From 65 postings remove one to reach 64.
  Reinsert with a duplicated target, yielding 66. Remove all additions.
  Require one changed hash at every step and an extra identical posting.

The initial state and every edit get an independent clean build in
sorted key order. The client receives only removals and changed records.
The caller supplies unique sorted starting keys and distinct, explicit
edits to valid current-profile records. No file discovery or cache
validation. Same-key puts always replace. No concurrent reader, failed
edit recovery or persisted update.

## Checks

1. Require equal asset order, duration, every raw and scanned slice
   across the full domain and exact long-list lookups above 64.
   Independently regenerate pairs per file on both sides with 225.
   Reconstruct all skip decisions by length class with its Python
   checker and require actual ties across the rank, switches on
   surviving hashes, new and vanished hashes across the matrix.
   For each isolated state run one additional whole-query search with
   counters enabled on the changed hash only. Require identical raw
   and grouped results, first-pass visits with that hash both admitted
   and skipped over the sequence, and refinement visits with narrowing
   exactly above 64. Each scan or narrowed lookup calls the raw accessor
   once. Subtract those calls to recover the direct refinement reads.
2. Run `trace_with` on both sides, current profile, fitted, combined
   ladder, one grid, one worker, whole query. Compare serialized cells
   including ordered lines, chains, raw detections and grouped plays.
   The 225 writer checks both optional evidence fields are absent.
   Its checker validates every ID, grade and pass and regroups all
   segments with 221. Require weak, possible, confident and absent
   cases, raw ties and both old/new and new/new groups. Check every
   repeated state. Count exact changes to ordered raw detections of
   unchanged files from the previous state. Require a stale result.
3. Independently count retained and changed records and postings and
   renumbering from successive file inventories. Report logical writes
   to surviving postings by pass, posting capacities, incoming allocation,
   packed bytes including offsets and process memory. Count a second
   move separately. Count slot initialisation before merging, offsets
   updated in both passes and the separate full traversal for ranking. Exclude fixture, reference and validation work
   from the update counters. The process measurement includes them.
4. Require the exact matrix in `audit.py`. Any unequal comparison or
   missing required case stops acceptance. Unit controls cover order,
   multiplicity, IDs, scan decisions, clocks, absences and accounting.
   Change a weak source endpoint by one floating-point step in a
   separate capture. Require failure specifically at ordered search.

## Replay

From the checkout use cached stable Rust, Python 3.11+ and a private
scratch directory S on a volume with checked space. Keep stderr and
each exit status. Use OS resource timing for the two runs.
The Python controls and audits use the same verified scratch modules.
The separate `--changes` report counts each differing field once per
retained file per edit, comparing ordered rows by stable key. It reports
unequal row counts separately and leaves the registered score unchanged.

```sh
set -eu
umask 077
export CARGO_NET_OFFLINE=true CARGO_TARGET_DIR="$S/target" TMPDIR="$S"
P=docs/research/index-updates
python3 -B "$P/prepare.py" "$S/src" > "$S/before"
manifest=$S/src/$P/Cargo.toml
cargo fmt --manifest-path "$manifest" --check
cargo clippy --locked --offline --release --all-targets --manifest-path "$manifest" -- -D warnings
cargo test --locked --offline --release --manifest-path "$manifest" -- --test-threads=2
cargo build --locked --offline --release --manifest-path "$manifest"
python3 -B "$S/src/$P/test_audit.py"
python3 -B -m unittest discover -s "$S/src/docs/research/id-watcher" -p 'test_*.py'
python3 -B "$S/src/docs/research/old-evidence/test_check.py"
python3 -B "$P/prepare.py" "$S/src" --verify > "$S/after"
cmp "$S/before" "$S/after"
record() {
  name=$1
  shift
  rc=0
  "$@" > "$S/$name.out" 2> "$S/$name.log" || rc=$?
  echo "exit=$rc" >> "$S/$name.log"
  return "$rc"
}
audit=$S/src/$P/audit.py
for run in first repeat; do
  record "$run" "$S/target/release/index-updates"
  record "$run-score" python3 -B "$audit" "$S/$run.out"
  record "$run-changes" python3 -B "$audit" "$S/$run.out" --changes
done
cmp "$S/first.out" "$S/repeat.out"
cmp "$S/first-score.out" "$S/repeat-score.out"
cmp "$S/first-changes.out" "$S/repeat-changes.out"
record fault python3 -B "$P/fault.py" "$S/first.out"
status=0
record reject python3 -B "$audit" "$S/fault.out" || status=$?
test "$status" = 1
grep -qx 'ValueError: ordered search' "$S/reject.log"
```
