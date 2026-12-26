# 1272. The strongest lines disagree on speed

[1270](1270-chain-discovery.md), [checks](../session-204-checklist.md).
The 28 and 39 shifted changes with one A chain span all 24 reused
families together. The successful chains contained 58 and 79 lines.
The weakest had 35 and 14 hits respectively. All had a counterpart
before merging at the other placement on the same rung and within
four frames at the translated centre. Distinct selection discarded
32 and 43 counterparts, including four and nine on unit rungs.

**Descriptive check after scoring.** Compare the strongest raw line
per successful chain window with the strongest in the corresponding
window at the miss. Break ties in ladder and cluster order. Every
successful line equalled its window maximum. On the missing member
the highest counts in successive chain windows always passed the
time and gap checks. Every such link failed on speed alone. Other
retained pairs could fail more checks. In 26/28 and 33/39 misses,
key-locked rungs 0.996 and 1.004 won successive windows of the
chain in either order. They differ by 0.008. The search permits 0.006.

At each displacement the window winner was within four frames at
the discarded line's centre. Its lead over the corresponding rung was
0–22 and 0–19 hits. Three and one were ties, eight and ten by one
hit. The displaced rung itself had fewer hits than on the successful
member in 23 and 27 cases, equal in four and ten, more in five and
six. A weaker line can lose even when it gains hits.

A minimal illustration uses adjacent windows centred at query frames
300 and 900. In each, a unit line of ten hits predicts the centre
itself. Give the first window an 11-hit line at 0.996 with intercept
1.2, the second an 11-hit line at 1.004 with intercept −3.6. Each
wins at its own centre and removes the unit line. At 900 the winners
differ by 2.4 frames, within 6.4, but cannot link. This follows the
implemented rules. No evidence of a coding defect. Check separately
how often timing changes which near-equal line wins before drawing
any conclusion about a different search.
