# 1462. The lost control play needs both sets of shifted bands

The two single-run commands and rejection controls passed after
[1461](1461-interval-format.md). In the two-run comparison the checker
had kept band sizes only on plays found by Recount alone. The 15 s fade
changed to a miss under both policies. The comparison stopped with a
KeyError before printing results. An invented pair of failed and
successful decisions reproduced the missing field.

S/verify-bands.py independently joined the pinned control figure rows
and selected the sole changed Recount credit. Group the first fit’s hits
within 24 frames by shifted window. For each sorted residual use binary
search for the last entry within two frames. Keep the largest run of at
least three entries per window. Counts were 60, 346 and 3 under v2
and 68 and 419 under v3. This agrees with 1354.

Keep band sizes on misses by both policies too. The new fixture
checks both sides. Repeat the [original protocol](1460-article-check.md)
on clean copies. The study inputs and outcome checks stand.
