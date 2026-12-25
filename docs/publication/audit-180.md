# Sharing the repository, 24 December 2026

**Keep the repository private.** Even a snapshot of local master
`9786c5a6` would give readers the evaluation record, personal details
and source inputs outside the [website review](audit-179.md). Deleting
files in a new commit would leave their earlier versions accessible.
Keep the complete original. Plan a separate, reviewed history that
retains the work and its merges. No release or rewriting authorised.

## Follow-up, 25 December 2026

The [author accepts](../decisions-queue.md#decided) references to YouTube
channel downloads and `-sour` releases, and the linkage of the 702 study
results to recordings. Preserve these references. The pattern counts
below identify material to inspect. They do not count required redactions.

All eight Rust matches left unclassified below are the standard Base64
alphabet. We compared the byte strings in four versions of
[`figure_data.rs`](../../crates/gunfinger-eval/src/figure_data.rs).
This resolves that finding only. The original scan excluded entire
classes of material from content inspection.

At `6c9adae0`, the site and runner no longer need the named 0851 rows
or 0854 digest list. Both files are still tracked at that revision
and in the local remote-tracking snapshot `f04595d6`. The author wants
them omitted from distribution. Preserve the private original and
identify the specific exclusions before preparing any public copy.
No live host check was made.

## What a reader could obtain

The [checks](../session-180-checklist.md) pin local refs before the
audit commit. Counts below are disjoint. A blob is one distinct file
content, even if it has several names. Closed blobs received metadata
checks only. Text counts cover an offline pattern scan, without a
clearance decision.

| Reachable material | Blobs | Text scanned | Closed | Bytes before compression |
|---|---:|---:|---:|---:|
| Master tip | 2,087 | 775 | 1,312 | 50,013,606 |
| Earlier master versions only | 6,677 | 4,989 | 1,688 | 364,811,273 |
| Other branch only | 3 | 3 | 0 | 34,428 |
| Local T3 refs only | 1,593 | 0 | 1,593 | 482,154,862 |

- **Master alone** reaches 1,872 commits (98 merges), 7,895 trees
  and 8,764 blobs from 5 October to 24 December. Across every parent
  there are 8,765 distinct path, mode and blob combinations, 2,109
  paths and one blob with two names. Of those paths 22 have disappeared.
  Old contents under surviving names account for much of the exposure.
- **Other branches** add one 21 October commit (`a010f417`), four trees
  and three Rust versions at existing paths. Of 84 local branches
  including master, 83 tips are already reachable from master. No tags,
  notes or replacement refs in the snapshot.
- **A mirror** could also send 1,703 T3 refs at 1,699 distinct tips.
  Together they reach all of master and add 1,700 commits, 1,789 trees,
  872 additional path names and the closed blobs above. These include
  148 artifact-like paths, a log and five additional panel paths.
  Across all refs 23 blobs occur at multiple paths.
  The largest blob is 69,559,124 bytes. Exclude these refs entirely.
- **Changing visibility** could expose material already on the host. Two
  local remote-tracking refs (one symbolic) point to `f04595d6`.
  They already record 1,869 master commits and 8,737 blobs, including
  2,997 closed blobs and 2,066 blobs at the audited tip. Check existing
  access and retention first. Local records cannot establish current
  visibility, host-only refs, reviews, forks, caches, artifacts or copies.
- **A tip archive** can omit parents and commit messages, but still
  carries the selected files, names and embedded provenance. Check its
  actual contents and any revision metadata. A shallow clone does not
  control what the host exposes.

## What needs review first

1. **Keep evaluation material private by default.** The root already
   contains collection references. Experiment extracts occur from
   5 October and panels from 6 October. The tip has 353 paths under
   `docs/experiments/data/` (422 blobs through history) and 12 under
   `docs/panels/`. Across master, names alone flag 90 blobs for
   listening, judgements or answers,
   167 for panels, validation, labels or the ledger and 43 for manifests
   or tracklists. These overlapping counts include code and discussion.
   Withhold the underlying records and audit their copies in prose,
   tables, tests and commit messages. Review what identifiers, timings,
   small counts and links could reveal in combination. Require an
   approved list of aggregates and verify every retained version against it.
2. **Agree on attribution and redact local detail.** One name and
   address appear as author and committer throughout master. The address
   also occurs in 57 current documents and 322 earlier blobs from
   18 October. Home or mount patterns start on 7 October and match 160
   current and 1,485 earlier blobs. Audio filename patterns match 216 and
   2,785 respectively, including examples. The site test itself contains
   five privacy filter rows. Two master messages mention
   audio filenames and 17 match local references. Music and file host
   URL patterns match two current and two earlier blobs. Check personal prose,
   network locations, source URLs, collection names and test fixtures
   separately from approved credits. Substitute synthetic examples and
   rescan text, filenames, ref names, identities and messages together.
3. **Check media and rights separately.** Three audio paths appear
   from 20 December, all in the publication material alongside 60 figure
   data paths (110 figure data blobs through history). Their extensions
   and sizes fit the credited excerpt and analysis input reviewed in
   [179](audit-179.md). No audio inspected here. [D22](../decisions-queue.md#publication)
   covers the site's credited 20 s playback and 20.88 s input.
   The Knowledge Magazine example covers the tracklist and output only.
   No permission to distribute mix audio. Keep the three kit files
   withheld and resolve D21 separately for play rows, timed evidence
   and the guide's second figure. Check provenance and credits in the
   actual distribution. Gunfinger stays free. No legal conclusion.

No symbolic links or gitlinks, conventional archive suffixes, standard
LFS control files or exact kit filenames were found in the pinned
inventory. Nine master blobs exceed 1 MiB, all under experiment or
figure data. No LFS pointer, binary signature or embedded media flag
in the text scanned. These checks miss disguised, encoded or excluded
payloads.

Provider-like matches occurred inside Rust function names. Assignment
matches included ordinary words and identifiers. Outside package
integrity checks, 61 distinct opaque strings in documents resembled
paths or appeared on lines mentioning files. The 1,699 distinct
message strings occurred in checkpoint history and resembled paths.
One distinct Rust string at eight locations remains unclassified.
Context alone cannot clear these strings or distinguish all secrets
from hex digests. No credible credential emerged from the permitted scan.
Treat any later credible finding as an incident. Restrict access,
revoke or rotate first and assess copies before relying on redaction.

## Preserving the record

- Retain the complete original privately with restricted backups.
  Exact IDs survive only for unchanged commit objects with unchanged
  trees and parent IDs. Redacting the root brief or changing the author
  throughout would change every master ID. A later first edit preserves
  unaffected ancestry. A new tip alone can repair links or add tests.
  It cannot withdraw an ancestor.
- With separate approval, prepare a public history in isolation. Keep
  one commit per step, parent order, merges, failed approaches and
  dates where approved. Keep empty steps with safe explanations.
  Replace sensitive paths and text throughout, including messages and
  metadata. Keep a private revision map. Check parent correspondence,
  retained source and counts against the original. Reissue provenance
  references, tags or signatures as needed. Map paper citations and
  recipe revisions to verified public equivalents, preserving which
  measurements came from private originals.
- Populate an isolated object store from approved refs only, without
  shared objects or alternates. Check its complete object inventory
  against approved reachability. Verify a fresh clone, repeat the alias
  and disclosure checks and compare against the private exclusion list.
  Resolve every unknown. Separately verify the destination's retained
  refs, objects, artifacts and copies before granting access. Use a new
  destination if separation from the private original is uncertain.
  If safe history cannot yet be prepared, keep it private and consider
  a reviewed snapshot while the history work continues.

## What omission would break

The README has five relative file links to closed targets, including
three study notes. The publication documents also link to research and
experiment records. Review linked targets and fragments, including
references embedded in the articles. The site's own privacy tests carry
patterns for material the build excludes. Replace revealing fixtures and
run the original checks privately against the resulting output.

- Check workspace builds, embedded resources and the harness separately.
  Panel inputs enter test compilation and judgement files enter the full
  suite. Supply synthetic public fixtures and retain private regressions
  separately. Test the CLI install and archive instructions from scratch.
- The [runner](../../scripts/analysis/reproduce_public.py) reads Git
  metadata and a digest list under experiment data. Retain the reviewed
  list, locked workspace, imports and replay scripts or revise the
  [recipe](unmixdb-window-test.md). Repeat the public comparisons from
  that exact checkout. A source archive without Git needs a tested way
  to identify its revision.
- The [figure loader](../../website/src/lib/research-figures.ts) reads
  0794 and 0851. The [phase table](../../website/src/components/research/FigurePhase.astro)
  also links to 0851. If only bins are approved, replace both the input
  and the link. Verify the manifest, recursive downloads, article
  sources, credits and repository URLs from a clean build. Keep draft
  marks and the personal page hold from 179.
