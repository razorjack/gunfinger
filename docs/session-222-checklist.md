# Session 222 checks

- [x] Check [scope and base](brief-222.md), clean checkout, branch,
  active marker, two CPUs, 8 GiB RAM and 30 GiB scratch with 30 GiB
  headroom. Keep the primary marker for integration.
- [x] Verify the retained manifest and compute input digests before
  replay. Test the checker on invented records.
- [x] Review the implementation and method independently. Commit
  [1440](experiments/1440-paired-check.md) and record its full revision
  in S/REGISTERED before scoring.
- [ ] Check one version at a time. Compare all cells with 1361 and
  the paired study. Try both wrong matcher selections.
- [ ] Update the recipe and articles. Check numbers, sources, links,
  draft marks and release limits. Leave site and distribution checks
  for a separate run.
- [ ] Get an independent final review, retest, check retained evidence,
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
