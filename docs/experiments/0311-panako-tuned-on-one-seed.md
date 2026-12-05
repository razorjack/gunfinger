# 0311: Panako tuned on one sweep seed, confirmed on the others

**Question.** Session 90 (`docs/brief-90.md`; ADR 0026): with Panako 2.1's
settings chosen on sweep seed 2026 and frozen, how much of 0150's gap to
Gunfinger was settings?

**Pre-registration** (brief, "The pre-registration", committed before
any tuned count), in short:

- Tuned on seed 2026 only (265-file library, 212 indexed, 720 renders),
  scored with A1-A11 unchanged. Per setting, S* = 1 + the highest wrong
  score (1 if none); the choice is the highest recall at its own S*,
  ties to the setting nearer the defaults.
- Group A first (acceptance and matching, no new prints): one key at a
  time, `PANAKO_QUERY_RANGE` 1, 3, 4, 6; `PANAKO_HIT_PART_DIVIDER` 3, 10;
  `PANAKO_MIN_SEC_WITH_MATCH` 0; `PANAKO_MIN_MATCH_DURATION` 1;
  `PANAKO_MIN_HITS_UNFILTERED` 5 with `PANAKO_MIN_HITS_FILTERED` 2; then
  at most 3 combinations. Group B (the library fingerprinted again):
  `PANAKO_TIME_MAX_FILTER_SIZE` 15, 10; `PANAKO_FREQ_MAX_FILTER_SIZE` 51;
  `PANAKO_TRANSF_TIME_RESOLUTION` 64; at most 2 combinations.
- Frozen T at S*_T, then: seeds 2027 and 2028, the three development
  mixes with `monitor`, seed 2026's 16 generated mixes. Side by side:
  defaults, defaults at 0150's S* = 13, T, Gunfinger.

**Result.** Pending.
