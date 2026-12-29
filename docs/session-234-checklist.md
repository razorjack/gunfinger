# Session 234 checks

- [x] Check [assignment](brief-234.md), base, branch, filtered startup,
  primary ACTIVE and 210 GiB space check. No earlier work here.
- [x] Independent method review. [1560](experiments/1560-version-article.md)
  includes both playbacks, family concentration, controls and static
  site checks requested in review.
- [x] Register before implementation. Check the worked example and
  study counts. Build and audit the draft offline.
- [x] Review independently, resolve findings, replay, check protected
  diffs and hand off locally.

From this checkout use the primary checkout's `work/s234` as S and
`work/day-2026-12-29/batch-233` as D, both absolute. Prefix every job
with `"$D/run" 234`, reviews with `"$D/run" 234-review`. See S/start.log.
Serial jobs on CPUs 10–11 with 8 GiB memory and 20 GiB scratch. Allow
150 GiB for the other worker and 40 GiB free. Leave ACTIVE in place.

## Replay

Registration `ca6f9438` is in S/REGISTERED. From the branch root set
`M="$HOME/Projects/opensource/gunfinger"` and export
`S="$M/work/s234" D="$M/work/day-2026-12-29/batch-233"`. Use a fresh
suffix N and umask 077. All writes outside the branch go under S.

```sh
"$D/run" 234 bash "$S/job" ciN bash "$S/site" ci
"$D/run" 234 bash "$S/replay" N
"$D/run" 234 bash "$S/summary" N
```

S/job repeats the space and affinity checks and logs resource figures
and exit status. S/site uses a network namespace without external access,
a tracked website copy, approved build inputs mounted read-only and the
read-only local npm cache. ci1 installed with scripts disabled. The
static job extracts the checks before the browser section of
`website/tests/site.ts` in the copy and omits the browser imports.
S/render.py compares the HTML with the article, checks internal links
and counts draft pages. S/fixtures runs the six article tests, an
isolated number parser fixture, thirteen paper fixtures and S/mutations.py.

## Corrections before review

- check1 found formatting in the new table assertions. check2 passed.
  build1 needed the two existing home page images mounted. build2 passed.
- static1 and static2 found the original paper already links to the
  offline recipe's section. Require that exact anchor instead of the
  page root. static4 passed.
- article1 assumed identical wording for the two single-play counts.
  Parse the sentence as a pair. article2 passed. fixtures1 missed two
  changed denominators in the omission paragraph. Check those separately.
  fixtures3 and fixtures4 rejected all 76 changes.
- check3 found the temporary static test still in the copy. Remove it
  before each type check. check4 passed. render4 inserted a space at
  the end of inline emphasis. Compare actual text nodes. render5 passed.
  Repeat with the fuller definition of an anchor.

Run 6 passed all 20 Python tests, 79 mutations, five website unit
tests, type checks, formatting, build and 13 static site checks.
S/render6.log counts 15 pages, 682 internal targets including 279
fragment links, nine draft pages, two marked links to the new article
and 13 rows in three tables. S/dist6.sha records the build.

## Final review

The second independent review at `339854d2` found no issues. Both
reviews were read-only. See S/reviews.md. The fresh offline install
and [run 7](experiments/1561-version-article-checks.md) repeated run 6
after review. All six jobs exited 0 on CPUs 10–11 with no test skips.
Peak reported RSS was 729,372 KiB for check7. Both digest lists and
the two builds compared byte for byte (S/compare.log). S/dist7 holds
the retained build. Check it with
`"$D/run" 234 bash -c 'cd "$S/dist7" && sha256sum --quiet -c "$S/dist7.sha"'`.
Removed the duplicate build, install and temporary directories.
No browser run. Visual fit and keyboard interaction remain unchecked.

An early local history filter printed private timing and a recording
name in tool output. Keep the session private. The draft, commits and
review requests contain none of those details.
