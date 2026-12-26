# 1302. Start the scorer from its module directory

[1300](1300-frame-support.md), [archive verification](1301-frame-input.md).
Both selections finished all 13,632 music exposures. The search
verified the input ledger again and froze all 96 traces. The separate
scoring command stopped on import with
`ModuleNotFoundError: No module named 'recount'`. Python's isolated
mode removed the script directory from the module path. No outcome
was read by that command and no result file was created.

Use the fixture runner's module path. From scripts/frame_support
run `python3 -ESB -m score` with the original manifest digest and a
fresh output name. Keep the scorer, inputs and all traces unchanged.
No search or decision change. [Commands](../session-208-checklist.md).
