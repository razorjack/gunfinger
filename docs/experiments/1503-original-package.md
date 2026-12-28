# 1503. Original runner and reader

[Plan](1500-research-packages.md), [reader](1501-reader-sources.md)
and [commands](../session-228-checklist.md#running-and-recovery).
The current runner passed the public fixtures after allowing writes to
the separate fixture directory. No source changes. The first corrected
v3 package built offline with the locked release command.

On the same 117 targets, the v2 runner with eight workers verified all
three assigned archives, 843 digests and four designs. The 34 control
comparisons and both studies passed. S/validate.py v2 compared the
manifest recorded in the run, control score, control check, combined
result and statistics with the expected v2 pins. The original command
itself does not enforce the statistics pin. The sufficiency replay passed.

From the 104 retained files the repaired reader reproduced the original
paper tables. Recount retained 94 of 96 gains on 702 plays, 631 of
691 on the 5,616 extension plays and 291 of 317 on the 2,808 long
fades. Recount minus Search was +0.57, −0.55 and −0.21 percentage
points respectively. The registered extension test remains unresolved.
The Table 3 check separated 611 completed pairs from 49 first credits.
Both checks rejected v3 selection with exit 1 and empty standard output.

These are replays on the original recordings. To check for exchanged
credits, compare the two sets of decisions after the corrected run.
