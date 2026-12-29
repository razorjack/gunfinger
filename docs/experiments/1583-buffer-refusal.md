# 1583. Refusal before growth and complete retry

[Registration](1580-search-buffer-budget.md), [commands](../session-236-checklist.md#candidate).
Release tests on generated inputs. For four u32 values growing to eight,
47 bytes stopped before allocation. At 48 the allocator saw both charges.
Clearing retained the charge. Simulated allocation failure and excess
capacity preserved the original contents and charge. Invalid sizes failed
before allocation. A competing worker could not take the reservation
during disposal. Two scoped workers shared 16 bytes. Refusal discarded
the result. Start error took precedence over cancellation and cancellation
over refusal. Separate calls sharing the index and flag stayed independent.

Four hits for one file tested each discovery allocation in order and the
exact combined boundary. An empty query passed at zero. With only one
pair absent from the turntable ladder but present at key lock, zero bytes
failed on collection in recovery after all 41 callbacks. Retry reproduced
the full interval with no plays. On 90 s of noise the 128 KiB allowance
failed in fitting after full discovery. The 1 MiB retry reproduced the
single play. See [integration test](../../crates/gunfinger-core/tests/search_budget.rs).

On the generated inputs of 1571 the production operation refused normal
at zero bytes with one and three workers. At 1 MiB wide stopped at grouped
hits with one and collected hits with three. Skew at 32 MiB with one
stopped at fitted hits after 82 callbacks. With three at 1 MiB it stopped
at candidate ranges. All six retries with 1 GiB and the original unset
flag and index matched unlimited answers. Cancellation during normal
also returned an error at both worker counts. Sites can vary with the
schedule. No estimate of the smallest passing limit.
