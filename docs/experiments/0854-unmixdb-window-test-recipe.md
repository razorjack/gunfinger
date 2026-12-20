# 0854: UnmixDB window test: the recipe, and a clean regeneration bit for bit

**Question** (brief 141, step 4). Can a reader with UnmixDB's public download rebuild the 702 queries of 0850-0852 exactly, and from them the counts?
**The recipe.** `docs/publication/unmixdb-window-test.md`: the three open archives with their sizes and SHA-256 (Zenodo record 1422385), extraction, the generator's command and seed (`unmixdb_window_plays.py generate --seed 2410`; folds from seed 2411), the libraries and ladder stores, the six searches, the scorer, and the expected counts; and 0853's rescoring of UnmixDB's own mixes from session 128's saved reports. Every play, splice, draw and digest is in the generator's `plays.json`. The digests of the 702 queries and of the 141 excerpts as decoded at -3% are committed as `docs/experiments/data/0854-unmixdb-window-digests.txt` (843 lines); `unmixdb_window_plays.py compare` compares a reader's list with it.
**Method.** The generator, committed in `7eea7db` and unchanged since, was run three times into empty folders on this machine (FFmpeg 9.0.3, Python 3, x86-64 Linux): the registered run at 6 jobs, a check at 3 jobs before the registration, and a final check at 4 jobs after the scored run.

| Run | Jobs | Digests equal to the committed list | `plays.json` SHA-256 |
|---|--:|--:|---|
| registered (`work/s141/plays/`) | 6 | 843 of 843 | `32a59ce8...` |
| before registration | 3 | 843 of 843 | `32a59ce8...` |
| final, committed code | 4 | 843 of 843 | `32a59ce8...` |

- **Bit for bit.** Every query WAV, every decoded excerpt and the design file are identical across the three runs (6, 3 and 4 jobs); the harness's truth files differ only in the absolute folder they name. The output does not depend on the order of work (draws are made in the targets' sorted order before any rendering; queries are written by name).
- **What can differ for a reader.** The generator decodes MP3 and resamples with FFmpeg. One FFmpeg build gives the same samples on every run; another build or platform may differ in the last bits, which changes digests and could change a count near a threshold. The list holds the decoded excerpts' digests so that a reader can see whether a difference begins at the decoder. The search itself is deterministic for a given build (session 97's reproduction note); the searches were not run a second time here.
- **Nothing private.** The generator reads only the three open sets and refuses sets 123, 230 and 275 by name; the libraries hold only the 117 targets; the scorer's thresholds are written in it (0790's), with the private cost file only checked when given.

**Conclusion.** The 702 queries regenerated bit for bit from the public archives with the committed generator at 6, 3 and 4 jobs on this machine (the code makes every draw before rendering, so the job count should not matter). A reader with the same FFmpeg build should obtain identical queries; with another build, the digest list shows where a difference starts. Limits: regeneration was tested on one machine and one FFmpeg build; the six searches and the score were run once.
