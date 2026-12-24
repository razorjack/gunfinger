# Session 183 checks

[Scope and base](brief-183.md). Primary work/s183, ACTIVE for integration.
12 GiB space check passed. Run through day-2026-12-24/run182-183 183
(CPUs 6-11), 183-review alone during reviews.

1. Compare file metadata and source offers. Record unresolved rights.
2. Check credits and download lineage. Build and test offline.
3. Review findings and final checks, commit locally and leave WORK-DONE.

## Results, 24–25 December 2026

- Clean assigned branch at the base. Primary scratch holds the private
  inventory, logs and reference pages. No detached jobs or builds of Rust.
  Ran `python3 -B scripts/analysis/space.py 12 work/s183` in the primary
  checkout with the absolute destination. All local jobs used the wrapper.
- `python3 $S/audit.py` from the worker compared five files with the
  filtered manifest and read headers, archive digests and ID3v2 tags.
  In scratch, `python3 rights.py` and `python3 verify.py` compared licence
  metadata and joined the three development lists by normalised basename.
  Checked saved API SHA-1, pages, player tags, AAC edit list and PCM size.
  See `tags`, `web.log`, `more.log`, `extra.log`, DataCite response and the
  [findings](publication/sources-183.md). Public page requests only.
- Node 24.18.0, scratch copy of website with docs, scripts and README
  linked to this checkout. `npm ci --no-audit --no-fund --prefer-offline`
  (ci.log). Initial build lacked the scripts link. After linking it,
  `npm run check`, `npm run build` and `npm run test` passed twice
  (site.log, final.log). Four unit tests, 11 pages and 21 site checks.
  The scratch script `check` substitutes inert Audio and AudioContext
  in the browser fixture after build and blocks Opus/AAC requests.
  This checks control state only. No playback, decoding or new media.
- Compared 61 figure downloads and four audio-directory files byte for
  byte with their sources and matched source and sample links to rendered
  anchors. Scratch `node inspect.ts` in the site copy checked both themes
  at 390 and 1280 px. Scrolled the lazy figure into view and disabled
  smooth scrolling for the final captures (inspect.log, PNGs).
  Verified withholding, draft marks, noindex and the unchanged manual
  workflow. No checks against private data, full suite or publication.
- Both independent reviews finished. Checked the mono slice against
  SoundPicture and excerpt constants, and the index scope against the
  Figure 2 recipe. Final corrections affect internal documentation only.
  Retained the static output, inspection script, logs and evidence.
- Integration on 25 December used a fresh scratch copy under
  `work/s183/integration/`, Node 24, offline npm ci and the same playback
  stubs. After formatting, all four unit tests and 21 site checks passed
  (`integration-site.log`). Rechecked the rendered credit spacing and
  compared all 65 downloads with the merged sources.
