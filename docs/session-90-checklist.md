# Session 90 checklist: Panako tuned, as an outside benchmark

The brief is `docs/brief-90.md`. Tick each item when it is done.

- [x] 0. Reading (CLAUDE.md's list as far as it bears; brief-24b, 0130,
      0131, 0150, the 24b notes, the scripts); `docs/brief-90.md`, this
      checklist; commit (`5ef7da2`)
- [x] 1. UnmixDB downloaded into `work/datasets/unmixdb/`, sizes and
      MD5s checked, layouts (`unzip -l`) in the brief; nothing extracted
- [x] 2. Panako cloned (`f1248f7`), built under Java 11 with its wrapper,
      `work/panako/run/` laid out, Preferences redirected, smoke test passed
- [x] 3. Library lists (262 and 265) checked against the clusters file;
      library fingerprinted at the defaults; seed 2026's sweep at both
      sizes; scored; difference from 0150's 339/1 explained; experiment
      0310
- [x] 4a. Pre-registration (tuning, confirmation, formats, Gunfinger's
      side) in the brief and, in short, in the experiment files;
      committed before any tuned count (`d5f0a14`)
- [x] 4b. Tuning on seed 2026: group A (12 runs), then group B (4 runs,
      no combination); T frozen (`89e4599`); after D11 group A's
      registered path and group B again, T' frozen (`4654ad2`)
- [x] 4c. Confirmation, settings frozen: seeds 2027, 2028 (and 2029,
      added: D10), the three development mixes (`monitor`), seed 2026's 16
      generated mixes; defaults, S* and tuned side by side; Gunfinger's
      side (sweeps 2027-2029 run into `work/s90/gf/`) (0311)
- [x] 5. Formats: WAV, MP3 192k, MP3 128k, WAV delayed; defaults and tuned
      (0312)
- [x] 6. Cost: fingerprinting per second of audio on one processor, index
      size, a sweep's wall, CPU and memory, with the load (0310; T's in
      the brief)
- [x] 7. Experiment files 0310-0313 (at most 40 lines; recordings beside
      queries); 0313 exploratory
- [x] 8. First review of the code (Codex `gpt-6.2-sol`, high): 5 findings
      fixed; commit `07e32cc`
- [x] 8b. Final review of the code (`misses`), the experiment files and
      the shared entries (Codex `gpt-6.2-sol`, high; the second on Claude
      Opus 5.5, high, after Codex's usage limit); fixes; commits
- [x] 9a. `docs/session-90-shared-entries.md`; run scripts in the brief's
      appendix
- [x] 9b. Home directory checked (`~/.panako`, `~/.gradle`, `~/.m2`,
      `~/.java`); no Panako process; scratch trimmed; final commit
