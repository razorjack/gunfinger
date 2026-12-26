# 1161. Reading producer assignments

The [1160](1160-listening-protocol.md) command at `1f24f136` stopped
before reading the answer log or scores. The pack 14 producer includes
an assignment to an attribute before its list of question checks.
The text reader expected a simple variable name on every assignment.
Ignore assignments to other targets in both producers. Never execute
either. Added an attribute to the synthetic test. All 15 tests pass.

Use the same [commands](../session-193-checklist.md) and 1160 criteria.
Keep the original registration and first failure log.
