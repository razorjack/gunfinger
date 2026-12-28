# 1504. An interrupted repeat can leave a zero exit line

The [registered](1500-research-packages.md) current run stopped during
control scoring after all six searches. The session was interrupted.
On resume the tmux job and children were gone. Each shell's exit trap
had printed zero. The timing record lacked a final status. There was
no control score, summary, statistics file or pin check. This attempt
does not count as a completed run.

Kept the failed attempt under S/interrupted. Start the entire corrected
command again with the same package and pins, a new output directory
and fresh archive checks. Require the complete resource record, output
digests and independent replays. Do not repeat the successful v2 search.
See [recovery](../session-228-checklist.md#interruption).
