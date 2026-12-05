# Session 90 checklist: Panako tuned, as an outside benchmark

The brief is `docs/brief-90.md`. Tick each item when it is done.

- [ ] 0. Reading (CLAUDE.md's list as far as it bears; brief-24b, 0130,
      0131, 0150, the 24b notes, the scripts); `docs/brief-90.md`, this
      checklist; commit
- [ ] 1. UnmixDB downloaded into `work/datasets/unmixdb/`, sizes and
      MD5s checked, layouts (`unzip -l`) in the brief; nothing extracted
- [ ] 2. Panako cloned (commit recorded), built under Java 11 with its
      wrapper, `work/panako/run/` laid out, Preferences redirected,
      smoke test passed
- [ ] 3. Library lists (262 and 265) checked against the clusters file;
      library fingerprinted at the defaults; seed 2026's sweep at both
      sizes; scored; difference from 0150's 339/1 explained; experiment
      0310
- [ ] 4a. Pre-registration (tuning, confirmation, formats, Gunfinger's
      side) in the brief and, in short, in the experiment file;
      committed before any tuned count
- [ ] 4b. Tuning on seed 2026: acceptance group, then extraction group
- [ ] 4c. Confirmation, settings frozen: seeds 2027, 2028, the three
      development mixes (`monitor`), seed 2026's generated mixes; defaults,
      S* and tuned side by side; Gunfinger's side (missing reports run
      into `work/s90/`)
- [ ] 5. Formats: WAV, MP3 192k, MP3 128k, WAV delayed; defaults and tuned
- [ ] 6. Cost: fingerprinting per second of audio on one processor, index
      size, a sweep's wall, CPU and memory, with the load
- [ ] 7. Experiment files from 0310 (at most 40 lines; recordings beside
      queries)
- [ ] 8. Review of the code (Codex `gpt-6.2-sol`, high; fallback Claude
      Opus 5.5 high); fixes; commit
- [ ] 9. `docs/session-90-shared-entries.md`; run scripts in the brief's
      appendix; home directory checked (`~/.panako`, `~/.gradle`, `~/.m2`,
      `~/.java`); no Panako process; last review; final commit
