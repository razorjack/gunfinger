# Session 180 checks

[Scope](brief-180.md). In the original checkout D is
`work/day-2026-12-24` and S is `work/s180`. Use absolute paths from
the assigned checkout. Set `umask 077`. Prefix every command with
`"$D/run180" 180`, using `180-review` for sequential read-only reviews.

- [x] Verify branch, tracked status, base and decisions after 179.
  Affinity 0 and 1, nice 19, idle I/O.
- [x] Freeze refs, test on synthetic history and review exclusions.
- [x] Compare the graph with Git and inspect permitted material.
- [x] Check dependencies, document the hold and review the advice.
- [x] Check new text, links, status, both diffs and verdict diffs.

## Recovery and method

- `git status -uno -sb`, `git rev-parse HEAD master` and the last
  five commit IDs and parents agreed with the assignment. All audit
  jobs ran locally under the wrapper above with lazy fetch and object
  replacement disabled. No external diff, checkout, filters or execution
  of historical code.
- `python3 "$S/refs.py"` once before the audit commit. Keep
  `refs.json` fixed. It records namespaces, hashed ref names, symbolic
  status and object IDs from `git for-each-ref`. Exclude this worker
  branch, stashes and worktree-specific refs. No reflogs, dangling
  objects or host queries. Additional checkpoints can appear during
  work. The snapshot has 1,789 refs at 1,784 distinct commit tips.
  Five tips each have two refs. Ref names and tag annotations
  receive no content clearance.
- `python3 "$S/test.py"` passed before and after the method review.
  The synthetic Git fixture covers a deleted file, a merge, duplicates,
  restricted aliases on another branch and tag, a direct tree, link,
  gitlink, binary, unusual name, missing object, pointer and multiple
  candidate lines. A guard rejects reads of forbidden fixture blobs.
- Run the following sequentially with the wrapper above, under tmux
  for recovery. Each `bash "$S/job" NAME PROGRAM` writes `NAME.log`
  with an exit line and `NAME.resources` with GNU time. The sessions
  `gf180-inventory-a` through `-d` ran `first audit`, `second extra`,
  `confirm confirm` and `checked confirm` respectively. All exited 0.
  The last run replaced two inconclusive checks for the figure source
  and website privacy test with assertions on the actual bindings.
- `audit.py` compares raw Git commit parents and recursive trees with
  `git rev-list --objects --no-object-names --missing=error --stdin`
  and `git cat-file --batch-check`. Require a complete graph and
  `git rev-list --count` agreement. `extra.py` independently checks
  distinct root trees with `git ls-tree -rz --full-tree`, including
  deleted names and every mode. Results in `result.json` and
  `extra.json`. Run `python3 "$S/metadata.py"` for independent
  suffix, directory and repeated-path counts. Across all refs
  there are 3,573 commits, 9,688 trees, 10,360 blobs and 2,981 paths. Dates use UTC committer days.
- Classify all aliases before reading any blob. Admit only regular
  files up to 1 MiB in selected documentation, project configuration,
  source and test families. Veto a blob globally for any excluded
  alias. Keep T3-only files, unknown paths, suspected key files,
  research and archive records, experiment files, panels, judgements,
  sensitive test and harness paths, media and figure data closed.
  Name patterns are conservative. They also exclude musical key
  changes and keyboard controls. See `nameclass`, `labels` and
  `policy` in `audit.py` for exact predicates. Directory counts can
  exceed classifier counts because earlier exclusions take precedence.
- `git cat-file --batch` supplies permitted blobs and commit objects.
  Compare author and committer fields and scan all messages and
  permitted text. Test provider formats, private key markers, URL
  credentials, assignments, opaque strings, personal paths, contacts,
  network and media references. Run `python3 "$S/triage.py"` then
  `python3 "$S/classify.py"` for candidate categories. `confirm.py`
  checks identity matches, paths, function names and dependencies.
  Private location indexes in S use classes, IDs and line numbers.
  `edges.json` covers literal references only. No link fetched.
- No corpus, stores, listening data, evidence or reserved inputs
  opened. No extraction, real data runs, site build or Rust suite.
  Pattern checks cannot establish meaning, consent, binary content of
  closed files or whether hosted copies exist. [Findings and next
  checks](publication/audit-180.md).
- After final review, gave each of the branch, annotated tag and
  direct tree a separate alias of a different otherwise eligible blob.
  Repeated the fixture and classification checks. See `classified.log`
  for distinct opaque strings and `checked.log` for context checks.
- `python3 "$S/check.py"` checked the six documents and 23 local links
  against the pinned tree and new files. Reviewed the added text,
  working and staged diffs and `git diff --check`. Both verdict diffs
  were empty. [Handoff](session-notes.md#session-180).
