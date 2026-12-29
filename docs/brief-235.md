# Session 235. Temporary memory in prepared identification

On `s235-dense-memory` from `c535665fd180d5c29fcf5358022eb73ffb24cf83`,
test the 16 MiB worker estimate in [1542](experiments/1542-resource-drain.md).
Measure simultaneous capacity on generated signals and constructed
indexes. Which allocations dominate? Can a caller refuse growth and
retry on the same prepared index without changing successful answers?

Use only pinned disposable copies and a standalone research client.
Keep the ordinary fitted algorithm, decisions, workspace, dependencies,
product, data, scoring and public interface unchanged. No recordings,
sets, historical evidence, listening, network, publication or deployment.
[Checks](session-235-checklist.md) cover registration, controls,
independent repeats, cancellation, failure, review and handoff.

[Findings](research/2026-12-29-dense-memory.md). Discovery and fitting
each exceeded the estimate. The prototype checked five buffer families
and preserved successful answers. A whole-call bound remains open.
