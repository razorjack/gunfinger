# Session 162. Shorter startup and recovery

Start from local master `ecbd78dd` on `s162-session-context`. The user
approved separating operating instructions from history. Keep the
product, website, research, decisions, brief and access rules intact.
One writer, one read-only review before the local commit. Master audits
and merges. No data access, experiments, publication or deployment.

Measure documentation needed before work starts, including after
compaction. Aim for 60–80% less on ordinary tasks. Use fixed assignments
and section boundaries, then archive the originals, route each task and
verify the moves, references and decisions. Scratch and the completion
marker belong in the main checkout under `work/s162/`.

## Scope fixed before editing

The four cases in [the counter](history/context-162.py) cover phone
navigation spacing, a configuration diagnostic, planning an exact ladder
grouping experiment for masking cost, and taking over an idle project to
propose a batch. None changes a decision. Count the assignment once,
create a new brief and checklist on cold start and read both on resume.
Use 161's actual pair as a fixed size allowance for the latter. Repeat
task reading on resume before editing, with no credit for memory.

At `ecbd78dd` the common reading was 28,650 words. [Measurements](context-162.md)
give the sources, limitations, results and independent walkthroughs.

## Verification

The four snapshots preserve whole documents including their historical
indexes. Only the archive notice and relative link depth differ. To
compare one from the repository root, for example, run

```sh
git show ecbd78dd:docs/session-notes.md |
  diff -u - <(sed -n '/^# Session notes$/,$p' docs/history/session-notes-70-161.md |
    sed 's|](\.\./|](|g')
```

Use Bash or Zsh for process substitution. The same comparison starts
at the original title of each other archive. The existing earlier
archives stay in place. Session 70's log belongs to October and its
handoff to the next range. The 171 index rows match the headings
across all three handoff files, including unnumbered sections. All
20 older decision pointers match dated headings.

A scratch rehearsal moved ten completed sessions and kept a late
integration and an unfinished branch live. All twelve log entries,
index rows and handoffs were accounted for once. The links resolved
after rebasing, including a pointer at an old heading. No build or
detection path changed. The full suite uses inputs outside this
assignment.
