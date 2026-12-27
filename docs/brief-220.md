# Session 220. Share identification with the CLI

Base `a1cb0b601d525d3fbf60030cf2500db75961e536`,
branch `s220-shared-identification`. Implement the first step of
[ADR 0031](adr/0031-embedding-gunfinger.md). Follow [decision 24](decisions-queue.md#24-embedding-gunfinger)
and the [design](research/2026-12-27-libgunfinger.md).

Give the core ownership of matcher preparation, playback selection,
gap recovery, grading settings and grouping through ordered copies.
Use the same settings for report reuse before loading an index. Keep
the CLI responsible for file selection, decoding, paths, tags, offsets,
reports, masking, gap estimates, rendering and policy. Keep all existing
harness calls, algorithms, cache formats, thresholds and defaults.

Test the unchanged release CLI first. Establish both development scales
before editing production. Require exact agreement with that parent
on both the CLI examples and the development reports. Check the new
operation against explicit Rust calls as well. If a difference remains,
keep the patch outside Git. Keep every failure visible.

Use only the frozen development protocol, standard fixture suite and
generated inputs. No new draws, evaluation roles, labels, library writes
or network access. The watcher study, index lifetime, stable interface,
concurrency and resource controls remain open. See [checks](session-220-checklist.md).

[CLI results](experiments/1424-shared-cli.md) and
[regression](experiments/1425-shared-regression.md) support sharing
the operation on the checked inputs. Timing now includes grouping.
The NAS accuracy failure and the frozen report differences remain.
