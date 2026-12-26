# 1150. Can synthetic passages expose wrong relatives beyond identical input?

Freeze [generation](../../scripts/analysis/shared_signals.py),
[search](../../scripts/analysis/shared_search.py), [scoring](../../scripts/analysis/shared_score.py)
and this plan before calibration. [Commands](../session-192-checklist.md).
No source selected by the detector. No other material or prior renders.
Use seeds 192000–192023 only. Leave 192100–192123 untouched for a
separately authorised frozen comparison. Each range balances three
frequency bands. Independent seed and role streams within each split,
no shared library, context or passage across seeds. Family is the unit.

Per seed generate four 84 s mono signals at 8 kHz, two swept frequencies
per 40–72 ms pulse. Copy 30 s from A at 36 s to B at 40.5 and C at 44.752.
D is unrelated. Play A for 15 or 24 s, with 3 or 6 s respectively unique
before or after the common part, or entirely inside or outside it. Also
play unrelated N. Cross all five cues with cuts, isolated linear 3 s
edge fades and the same fades against an absent signal, after 16,000
or 55,936 silent samples. Pad to length plus 8 s. Verify substitution
on both relatives after rendering. Within a family reuse all material,
including nested cues and the competing signal. No exclusion or redraw.

Search each WAV on ABCD and BCD using release identify, playback both,
default and shifted separately. Check hashes, membership, durations,
settings, levels and first-grid evidence from 60 hits. Stop on mismatch.
Count each confident file once per query and index, expanding copies.
Only indexed A on A queries earns credit. Count its misses, B/C beside
or replacing A, B/C on omission, other wrong files and blank results.
On identical cues report compatible files, queries and blanks separately.
No title or cluster credits. No score for unindexed context.

Require ≥46/48 clean 24 s unshared positives per rule and no confident
unrelated names anywhere, including B/C on private cues. Else stop.
Primary on partial cues, require default B/C errors in ≥8 of 24 families
on each arm or stop as uninformative. Report paired credit gains/losses,
wrong file additions/drops and newly affected queries. Split by duration,
side, placement, spectrum and join. Compare paired changes on omission,
placement and fades. Summarise maximum original hits per reported file
and separately per confident relative (median and maximum across files).
Keep both grid counts and fitted positions for the strongest partial errors.
Fixed census, no field inference, tuning, threshold change or validation.
