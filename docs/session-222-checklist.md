# Session 222 checks

- [x] Check [scope and base](brief-222.md), clean checkout, branch,
  active marker, two CPUs, 8 GiB RAM and 30 GiB scratch with 30 GiB
  headroom. Keep the primary marker for integration.
- [x] Verify the retained manifest and compute input digests before
  replay. Test the checker on invented records.
- [x] Review the implementation and method independently. Commit
  [1440](experiments/1440-paired-check.md) and record its full revision
  in S/REGISTERED before scoring.
- [x] Check one version at a time. Compare all cells with 1361 and
  the paired study. Try both wrong matcher selections.
- [x] Update the recipe and articles. Check numbers, sources, links,
  draft marks and release limits. Leave site and distribution checks
  for a separate run.
- [x] Get an independent final review, retest, check retained evidence,
  inspect diffs and commit. Record the full head in S/WORK-DONE.

## Local checks

S is primary `work/s222`. Use the assigned CPU wrapper and umask 077.
The initial 60 GiB check passed. S/job records the command, affinity,
resources and exit in S/NAME.log. No build or long job. S/inputs.py
checked the manifest digest, relative paths, types, uniqueness, absence
of links and all 174 hashes (inventory). S/fingerprint.py hashed the
extension evidence for each version separately (fingerprints), without
parsing or scoring it. The digests bind batch and library order but
ignore line order within a library. S/test ran 63 focused tests
(tests-first, no skips). All three commands exited 0.

The method review found that private evidence byte checks would reject
equivalent JSON from readers and that malformed CLI arguments could
disclose paths. Keep the two evidence digests in S/retained.py only.
The command checks the pinned fit counts and replays the records.
Argument errors now omit user input. Equivalent JSON passed the reader
fixture and failed the private byte check (format). All 65 tests passed
(tests-method). No skips.

## Replay and editorial checks

S/REGISTERED holds the full revision of `e3778f15`. From
the root use S/replay with a fresh log suffix and S set to the absolute
session directory. The script runs the following sequence for N = 2,
then N = 3. The first run used these commands directly.

```sh
python3 -B scripts/analysis/space.py 31 "$S"
"$S/job" "copy$N" python3 -B "$S/inputs.py" "v$N"
"$S/job" "retained$N" python3 -B "$S/retained.py" "v$N"
"$S/job" "check$N" python3 -IB scripts/analysis/check_paired_starts.py --matcher "v$N" "$S/v$N"
"$S/finish" "$N"
```

Each copy contains six control and summary inputs, three extension
designs and 18 sets of truth, report and evidence. No pair archive,
other version or markers. S/finish checks stdout against 1361 and
the aggregate CSV (compareN), requests the wrong version (wrongN,
exit 1 required), checks input digests again (afterN) and removes
only those copies before the next run. Both sequences passed, including
the two expected failures. See [1441](experiments/1441-paired-results.md).

```sh
python3 -B docs/publication/paper/check_numbers.py
python3 -B docs/publication/paper/test_check_numbers.py
python3 -B "$S/links.py"
```

The first two number checks lacked a recognised source for the new
mention of 660. Recorded the sum in 1441 and added 1441 to the source
pattern and tests. All 1,506 references and eight paper tests passed
(numbers3, paper3). The link check covers added Markdown links and
draft marks in source. No site build, browser, distribution test,
private bundle check or real-data suite. Check the rendered links,
draft status and both recipes on the proposed distribution before
release.

## Final review

Deeply nested JSON could trigger a traceback containing local paths.
The checker now handles recursion errors. The first regression test
(tests-final) expected this exception on every interpreter. Our decoder
accepted the nested array and the metadata check rejected its type.
Test the sanitised CLI failure for either case and exercise the
recursion exception directly. All 66 focused tests passed without
skips (tests-final2), as did the eight paper tests, all 1,506 number
references and the 44 links on added lines (paper-final, numbers-final,
links-complete). S/replay final reproduced both outputs and expected
failures. The final inventory passed all 174 hashes. Both temporary
copies are gone. Keep S/ACTIVE through integration.
