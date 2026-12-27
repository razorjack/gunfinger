# Session 218. Embedding the matcher

Base `8f188aa033dd90a7edf0456e7f5c7b8a97722660` on
`s218-library-design`. Under [decision 24](decisions-queue.md#24-embedding-gunfinger),
find the smallest Rust interface that can serve the CLI and an app.
Which parts can a separate package use today? Where does it need CLI
knowledge? Can it reproduce grouped evidence from canonical samples?

Trace the command, propose ADR 0031 and try an independent package
against generated noise. Review the method and draft separately.
Register the comparison before running it. Check the report projection,
describe failure cases and give a staged route to an ID watcher.
See the [checklist](session-218-checklist.md).

Keep the workspace, product, decisions, prior records and site unchanged.
No collection, evaluation inputs, labels, shared stores, external sources,
downloads, publication or change to detection. Use private scratch,
offline builds and invented fixtures only. Leave adoption to the author.

[1401](experiments/1401-library-results.md) records the comparison
and its limits. [ADR 0031](adr/0031-embedding-gunfinger.md) remains
proposed. The first implementation would extract the grouped operation.
