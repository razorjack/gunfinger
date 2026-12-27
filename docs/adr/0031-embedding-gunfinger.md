# 0031. Embed the same identification path that the CLI uses

## Status

Accepted, 2026-12-27, under
[decision 24](../decisions-queue.md#24-embedding-gunfinger).
The CLI uses the shared operation as of session 220. The
[direct comparisons](../experiments/1424-shared-cli.md) and
[development reports](../experiments/1425-shared-regression.md)
matched the parent. Both NAS sweeps still failed on seven known errors.
The public interface remains open. The crate layout and earlier ADRs stand.

## Context

An app can already link the core. The [independent client](../experiments/1400-library-client.md)
has to pair the right index with the right search, select and combine
ladders, restore excerpt offsets and group files. The [older matcher](../experiments/1401-library-results.md)
gave different evidence on the same files. We tested two correctly
paired configurations. The risk of accidentally mixing settings follows
from the independent controls in the public functions.

## Decision

Add a small synchronous Rust module to `gunfinger-core` with the
CLI as its first client. Share the operation from a prepared index and
canonical samples through ordered plays with all matching files,
segment evidence and searched key-lock intervals. Keep the ordered
file list unranked. Distinguish possible from confident plays and
preserve both. Return the effective profile, hash and search designs,
grading rule and playback with the evidence. Keep the low-level search
available to the harness. Its regression runs do not exercise CLI wiring.

First extract the existing orchestration with a differential test.
Use the result of the ID watcher study to decide how to construct
and retain indexes. Reserve the embedding contract, cancellation and
resource controls for a later decision before offering it to an app.
See [the sketches, costs and acceptance tests](../research/2026-12-27-libgunfinger.md).
Leave configuration, directory policy, report reuse, optional masking,
gap estimates, names and rendering with the CLI. Keep
[0017](0017-fire-and-forget.md), [0019](0019-shared-material-leaves-the-tracklist.md)
and [0030](0030-tracklist-names.md). An app owns its catalogue, tags
and any state across runs. Gunfinger never chooses a title or a
persistent identity for a recording.

Treat finding shared audio as a separate question with a separate
result. A matching passage does not establish which version played.
Study an ID watcher first. Leave decisions 3, 4 and 7 open. The
[second engine](0026-a-second-engine-with-speed-invariant-hashes.md)
stays in the harness. Keep the ladder, thresholds, formats and defaults.
Defer streaming, foreign bindings and acceleration. Keep the prohibitions
on SIMD, GPU and unsafe code.

## Consequences

- Existing functions suffice for a controlled probe. Direct use exposes
  independent switches that the command always sets together. A helper
  private to the binary still leaves those choices to an app.
- A CLI subprocess and schema 3 JSON are simpler for occasional file
  queries and give process isolation. They require paths, decoding and
  report policy, and cannot reuse a resident index across invocations
  or accept borrowed samples. Keep that option for such workloads.
- A separate library crate could enforce a small import list and have
  its own release cycle. Today it would wrap the same public core,
  add a workspace member and still compile the research code. Reconsider
  if visibility, dependency isolation or independent versioning becomes
  a requirement. A documented module cannot enforce those boundaries.
- The module still needs the [full regression procedure](../evaluation.md#before-changing-detection)
  even for an intended extraction with identical answers. Stop adoption
  on any difference from the current parent in the promised results,
  including missing files. Require direct CLI comparisons too. An app
  also needs input validation, stable file keys, cancellation and tested
  resource limits. Start with a pinned revision and review compatibility
  separately before release.
  Neither this decision nor a successful fixture run grants data access.
