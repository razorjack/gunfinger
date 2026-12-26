# Session 211. Development regression after a known sweep failure

On `s211-regression` from `422c821dde4ae9a911961af69ca584a20e815b47`,
implement [decision 5](decisions-queue.md#decided) on the frozen Linux
comparison. Keep 240 hits in three windows and every wrong answer.
Verify the inputs and individual errors before any development scan.
Compare the parent, then the exact [1321](experiments/1321-anchor-correction.md)
patch on both scales. Record strict differences and calibration.
Leave the correction outside Git. No other scans, listening, new draws,
shared writes, replacement snapshot, adoption or publication.
See [checks](session-211-checklist.md) for staging and review.

[Outcome](experiments/1334-development-scans.md). Complete at both
scales. The parent reproduced the frozen reports. The correction
changed evidence and failed strict comparison. The same seven NAS
errors remain. Keep the patch outside the product.
