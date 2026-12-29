# 1573. Refusing growth without an incomplete answer

[Protocol](1570-dense-memory.md), [client](../research/dense-memory/main.rs),
[tests](../research/dense-memory/meter.rs). Check five buffer families
against a single request allowance. Test four u32 elements growing to
eight. The two allocations need 48 bytes together. At 47 the allocation
function did not run. At 48 it observed both charges. On injected
failure or excess capacity the old contents and charge survived.
The competing worker could not allocate during disposal. Overflow
and error precedence passed, including a simulated start error and
cancellation concurrent with refusal. Five focused release tests.

With three workers and 1 MiB, the first wide refusal requested 524,288
bytes with 920,576 already charged. Peak reservations reached 985,088.
The full measured request reached 1,284,828 including unchecked data.
Both the refusal and stopping normal after progress returned errors.
After all joins the meter read zero. Retry with 1 GiB and a fresh flag
on the same indexes matched [the clean answers](1571-dense-parity.md).

At one worker the successful wide search reserved up to 39,442,432
bytes and skew 37,748,736. With three, the first peaks were 124,553,728
and 75,497,472. On skew two replacements can overlap, each with a
12 MiB old vector and a 24 MiB new one. The [native estimate](1572-dense-capacity.md)
for one moving vector would miss that overlap. Admission limits only
the named reservations. No inference about the smallest passing limit.

On repeat the first refusal requested 262,144 with the same 920,576
charged. Both retries and the dense reservation peaks repeated.
The largest observed simultaneous payload outside the checks in the
budget runs rose from 935,948 to 1,030,476 bytes, on long with three
workers. This excludes the borrowed inputs and recorder.
