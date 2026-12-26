# Taking over and integrating work

After [startup](session-rules.md#start-or-resume), read the [active
queue](roadmap.md#the-active-queue-2026-11-05), [open and settled
decision index](decisions-queue.md), latest integrated [handoff](session-notes.md#index)
and [log entry](status.md). Check later local commits and the current
batch plan for outstanding branches, decisions and jobs. Read each
outstanding assignment, brief, checklist and handoff in its own checkout.
A branch's results can precede integration. Use the actual commit and
its ancestry to tell what reached local `master`.

## Planning and audit

- Report what is integrated, what failed, what waits for the user and
  the proposed next work. Launch only authorised sessions. Reserve
  distinct session, experiment and decision numbers, branches, bases,
  owned files, scratch paths, time and worker budgets. Limit concurrent
  inference-heavy threads to three. State review requirements and
  access in each assignment. Keep private coordination under `work/`.
  Before launching, [protect the session and budget disk space](session-storage.md#start-and-resume).
- Recover running jobs from the checklist and logs. In batches using
  markers, `work/sN/REGISTERED` records registration and
  `work/sN/WORK-DONE` holds the final commit. A notification alone
  cannot establish completion. Check registration before scoring.
  At completion verify the head against the branch, reviews and exit lines.
- Audit from the assigned base. Inspect authors, messages, scope,
  protected paths and both verdict diffs. Compare the work with its
  brief and decisions. Check [platform tests](../AGENTS.md#platforms)
  and applicable task checks. For detection require the full
  [staged comparison](evaluation.md#before-changing-detection).
  Prior comparisons never waive the sweep requirement.
- After audit and before merging, follow [worker retirement](session-storage.md#integrate-a-worker).
  Release `ACTIVE` and run `python3 -B scripts/session-storage.py ready "$branch" "$audited_head"`
  only when the checkout and scratch are idle. Verify the hook result
  after the merge. Use [scoped cleanup](session-storage.md#review-previous-sessions)
  for a deferred retirement or existing custom hooks.
- Integrate locally in the assigned checkout. Resolve common logs by
  preserving both records, checking IDs and links and reconciling
  conflicting decisions with the user. Recheck the combined tree
  whenever the tested inputs differ. Record integration revision,
  checks, outstanding decisions and any new baseline in the handoff
  and update the working state. Never rewrite a worker's history.

For example, if the website branch finishes while a grouping branch
is compacted mid-run, audit the website head and record its integration
separately. The grouping worker reads its own registration, checklist
and sweep log. If the log lacks an exit line, check the job
before considering a restart. Check the completed sweep before any scan. At integration
keep both dated entries even if their order differs from their numbers.

## Maintaining the record

- Keep [working state](status.md#working-state) to one short section.
  Replace changed facts only. Link the source of each new default,
  restriction or snapshot. Record the previous state in the dated log.
- Give new questions permanent numbers. On an answer record the date,
  scope, remaining conditions and evidence under [Decided](decisions-queue.md#decided)
  and a pointer in status. Paraphrase. Keep unresolved parts open.
  Move a fully settled item with its number and heading intact and update
  the roadmap. Keep approval separate from implementation. Follow the
  [ADR procedure](../AGENTS.md#before-changing-a-decision) when applicable.
- After about ten integrated sessions, move completed handoffs with
  their index lines and the corresponding log entries to dated or
  numbered files under [history](history/). Keep the latest integrated
  entry and unfinished branches live. Replace the moved index lines
  with one range link per file. Group older settled outcomes by date
  with subject links. Move extended evidence out of open items before
  it turns into a running log.
- Preserve headings and text, rebasing relative links for the new
  depth. Check against the pre-move revision with `git show`. Search
  for incoming links, quoted headings and script references, update
  live callers and leave a pointer at any cited old anchor. Verify
  each moved section and index row exactly once and test the links.

For a contiguous batch like sessions 162–199, replay the comparison
from the repository root at the rotation, before further edits to the
live summaries.

```sh
python3 -B docs/history/check-rotation.py 16f81b3c5a0097d2eb08c60803ac9eacece437aa 162 199
```

Use the pre-move commit and inclusive session numbers. The check expects
the same two archive names with the new range, simple inline links,
comma-separated dated headings and a later live record. It compares
the moved text in file order, including intervening decisions, and
checks the range links and old anchor names. Check incoming references,
rendered links and the records left live separately. See the
[rotation checklist](session-201-checklist.md).
