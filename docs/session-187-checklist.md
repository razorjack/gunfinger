# Session 187 checks

Clean [base and scope](brief-187.md). S is primary work/s187. Keep
ACTIVE for integration. Batch wrapper run187-189 with argument 187
(187-review for independent reviews), umask 077, CPUs 0–4 and 16–20,
five jobs, 17 GiB RAM and 90 GiB additional disk. Allow 30 GiB headroom.
Run `python3 -B scripts/analysis/space.py 120 "$S"` before large jobs.

- [x] Verify branch, head, status, affinity, access and storage.
- [x] Design the offline repeat and retrospective checks. Can both
  studies run from the reduced sources without archived inventories?
- [x] Run synthetic checks and obtain independent review. Commit
  registration and write the full revision to S/REGISTERED.
- [x] Repeat from empty scratch, compare the pinned results and
  audit the paired gains, losses and hit selections under both scores.
- [x] Check the historical denominators from documents alone.
- [x] Review results independently, recheck, commit and hand off.

## Registered command and recovery

Set ARCHIVES to the directory holding only the three pinned ZIPs and
OUT to an absent directory under S. From the reduced Git checkout run

```sh
python3 -IB scripts/analysis/reproduce_mixing.py --archives-dir "$ARCHIVES" --out "$OUT" --jobs 5
```

[1100](experiments/1100-window-audit.md) uses the [186 source list](session-186-checklist.md#building-the-test-tree)
plus mixing_conditions, mixing_score, hit_sufficiency, reproduce_mixing,
window_statistics and their synthetic tests. Use cached locked dependencies
and a network namespace without external access. Preserve source hashes,
fixture revision, resources and logs under S. Run detached as gf187-repeat-a
on a dedicated socket under S. Inspect S/run.log for the last stage and
exit line, S/resources.log and S/out/repeat/control/run.log before recovery.
Never overwrite a partial run. Compare the three generated plays.json
digests and both score file digests with the permitted 184 outputs.
Keep reports, evidence, comparisons and logs. After verification remove
only the fresh build, redundant sources of audio and generated WAV copies.

Use the synthetic Python suite from scripts/analysis with TMPDIR under S

```sh
python3 -ESB -m unittest test_window_statistics test_hit_sufficiency test_mixing_conditions test_reproduce_public test_unmixdb_window test_public_rescues test_fixed_hit_replay
```

All 80 passed in S/tests1.log. Keep scripts/check.sh for authorised
private integration. No detection change or set scan.

Independent high-effort Sol review before registration prompted checks
of both selections against the surviving IDs, restored entries, separate
hit and window sufficiency, both primary interval populations and a
reference environment in the [recipe](research/2026-12-26-repeat-mixing.md).
All 82 synthetic tests passed after review (S/tests2.log).

## Offline repeat and independent checks

Registration `fdc117ce125a8c5d907a4333ccdfe8e9a039b95f` matched S/REGISTERED
before launch. S/export.py copied 232 files, applying the three 186
fixture substitutions only. S/export.sha256 has digest
`2a9f13f3cdb18159adff95a6dfe59c01785005405a262d4e56e4953e79585173`.
S/fixture-head is `0c76c7c950da8bb960bfd88b5bd8ea042ecf59cc`.
S/locked.py checked cached crate archives against Cargo.lock and copied
the needed index entries. Missing packages listed in S/locked.log
were unnecessary for this host.

S/isolate used Bubblewrap with a new network namespace, an empty home,
the cached dependencies, installed toolchain and read-only source tree.
The repeat alone saw the three read-only local ZIPs from work/s176/input.
The fixture needed an empty directory for the writable synthetic work
mount. Fixed the preliminary mount before running the isolated tests.
S/isolated.log records all 82 tests before the repeat. S/job verified
clean registration, affinity, source hashes and storage at launch.
S/run.log ended EXIT=0 after 1:04:11 on a shared host. S/resources.log
measured the outer wrapper only. Its RSS omits the inner processes.
Scratch occupied 44 GiB before the separate fixture suite.

S/check-record.py matched all 34 comparisons, the two control replays,
control and study scores and manifests against the allowed 184 outputs.
It also checked the block sums, context omissions and probability of
perfect retention (S/verification.log). S/direct.py independently
replayed the native spans and vector selections using sorted residuals
and binary searches. Both scores, all three populations, target
distributions and the placement intersection agreed (S/direct.log).
S/summary.py formats the aggregate tables. The local statistics.json
digest is `90f70b189bc4e6afaa8845fc5ad651eca5c2e896d1156e985a91fae81cd34b91`.

S/run-fixtures used the same exported sources without the ZIP mounts.
S/fixtures.log ended EXIT=0. Formatting, both Clippy checks, 1,145 Rust,
14 Node and 45 Python tests passed without skips. All 82 targeted
Python tests including those 45 passed again.
S/intervals.py accumulated numerator and denominator sums as separate
integers and verified both tail inequalities for all 26 empirical laws
(S/intervals.log). All endpoints agreed.

S/check-doc.py checked local links, experiment lengths and the seven
analysis tables. S/final-check repeats those checks, the saved
comparisons, source digests, verdict diffs and the 82 targeted tests.

## Retained evidence

After verification, removed only this session's extracted and generated
audio, library copies, stores, build targets, dependency cache, trial
tree and temporary fixtures. S/cleanup.log records the large directories.
Kept S/export, S/out/repeat with both designs, all 24 sets of reports
and evidence, checks, scores and logs. S/after-cleanup.log records a
fresh comparison with 184. S occupied 222 MiB after cleanup. The saved
searches suffice for the retrospective analysis. Repeat the command
in a new directory to repeat audio and library checks.

Final independent Sol high review confirmed the score and manifest
digests, both primary populations, partitions, context omissions and
nine fixed-denominator interval checks. Ten synthetic statistics and
witness tests also passed in review. No change to the registration,
material or analysis. No private suite or macOS run.

S/recheck.py reproduced the complete statistics.json from retained
evidence after cleanup (S/recheck.log). S/final.log records the last
checks. Leave ACTIVE in place for integration.
