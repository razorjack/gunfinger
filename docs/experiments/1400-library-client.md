# 1400. Can an independent Rust client reproduce grouped plays?

Register before running. At the [session base](../brief-218.md), test
the [standalone package](../research/libgunfinger-probe/README.md)
against the release CLI. Run `compare.py run` once and repeat in a
fresh directory. Require identical scored rows within and across runs.
No existing recordings or scores. No tuning on failure.

One generated 48 s noise signal (seed 17), two identical files.
Prepend 18 s of other noise (39) and start the query at 2 s.
The negative is 64 s of independent noise (61). Use the current profile,
one worker and the same integer samples converted directly to floats
or decoded from WAV. Require bit equality including the excerpt.
Build records in memory independently of the CLI store.

Primary comparison on both queries with default playback and fitting.
Also test turntable, key lock, gaps and the single-pass switch with both.
Require one confident play with both ordered paths on the positive and
no reported plays on the negative in every pair.
Require positive play endpoints within 1 s of 18 and 66 s in the mix,
0 and 48 s in the file, and speed within 0.01 of unity.
Compare every play and segment in order, both clocks, speed (exact
parsed doubles), playback,
confidence, windows and hits. Check schema, query bounds, playback,
profile, matcher, confidence, gap mode and first-pass callback counts.
Count failures out
of ten pairs. Report differences even when names agree. Contrast the
two default-playback matchers separately. A difference between them
is diagnostic. No test of music accuracy, speed, tag presentation,
complete JSON equality or general equivalence.
Native speed tests dispatch only. No claim of key-lock recovery in gaps.
Count per-report errors as failures. A failed process or malformed client
matrix stops the run and must be recorded before any retry.
