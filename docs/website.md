# The website

`website/` holds the project's website, `gunfinger.razorjack.net`: a
static site built with Astro, with Svelte for the interactive figures.
Session 158 built it and session 159 revised the design and the guide
(`docs/brief-158.md`, `docs/brief-159.md`). Nothing publishes it automatically.

## What is on it

| Page | Source |
|---|---|
| `/` start | `src/pages/index.astro`; the tracklist and the timeline come from `docs/publication/figures/data/fig4-mix/` |
| `/how-it-works/` | `src/pages/how-it-works/index.astro`, the figures in `src/figures/` (Svelte) and `src/components/mix/` (drawn at build time) |
| `/research/` and its articles | `src/data/articles.ts` lists the articles; each page is rendered from its Markdown file in `docs/publication/` |
| `/material/` | `src/pages/material/`, from `docs/publication/` (README, recipe, figure data, the bundle's manifest) |
| `/use/` | `src/pages/use/index.astro`, maintained alongside `README.md` and `docs/cli.md` |
| `/why/` | `src/pages/why/index.astro` |

Edit the sources, never the generated files in `website/dist/`. Pages and the endpoints under
`src/pages/data/`, `src/pages/audio/` and `src/pages/material/figures/`
read `docs/` when the site is built, so a change to the paper, the
findings or the figure data shows after the next build. Two texts are
written by hand and have to follow their sources: the use page (the
README and CLI guide) and the text of "How it works" (the code and the ADRs).

Read `docs/publication/paper/claims.md` before editing the paper. Keep
the source comments, evidence and registered distinctions intact. Run
the number check in `docs/publication/paper/check.md` before and after.
The check covers both articles, the [methods](publication/paper/methods.md),
[shared-passage note](publication/paper/shared-passages.md),
[search timing note](publication/paper/search-timing.md), findings and
open questions. Keep the kit and licence section headings
stable in the publication and figure READMEs. The material page extracts them by name.

## Build and check

Node 24 (`website/.node-version`). In `website/`:

    npm ci
    npm run dev          # the site at http://localhost:4321, rebuilt as files change
    npm run build        # the site in website/dist/
    npm run check        # Astro and Svelte checks, formatting and unit tests
    npm run test         # the built site in a browser: needs `npm run build` first
    npm run screenshots  # every page and every state of every figure, for a person to look at

`npm run test` and `npm run screenshots` use Playwright's Chromium
(`npx playwright install chromium`, once). They serve `dist/` to the
browser themselves and cut every other host off, so a request to
another host fails the run.

What the checks cover:

- **The unit test** (`tests/unit/engine.test.ts`) runs the site's
  TypeScript copy of the STFT, the peak picker and the pair hashes
  (`src/lib/engine.ts`) on the excerpt's samples and compares the result
  with what the Rust core wrote for the same audio
  (`fig1-speed/reference.json`). "How it works" says the copy finds the
  same 775 peaks, each within a 64th of a row and a column, and makes the
  same 1,534 hashes; this test is what the sentence rests on (it fails
  on one hash that differs). The copy reads 16-bit samples and computes
  in double precision, so 8 peaks differ in their last digits. A change to `Profile::CURRENT` or to the hash design needs
  the figure data exported again and the copy changed with it.
- **The site test** (`tests/site.ts`): the domain and canonical
  addresses, local files and section links, draft metadata and marks.
  It checks for the three withheld files, source maps, unexpected audio,
  known private names and requests to other hosts. Review the actual
  files before publishing. The browser checks each page at four widths
  in both colour modes for errors and sideways scroll. The home page must show
  the command and the full text of `fig4-mix/tracklist.txt` before
  the timeline, with long lines wrapping at phone widths. The test
  checks that the first two paper tables, both shared-passage tables and the
  timing example fit without scrolling. For a numbered table keep its
  caption (for example `**Table 1.**`) immediately above the table and
  leave the text label column unaligned. The renderer links the caption
  to the table and marks the labels as row headers. The test also
  exercises the theme switch and the states in `tests/states.ts`,
  including playback and animations, with and without reduced motion.
  On the sound picture, the arrow keys move the time and frequency
  sliders even with the pointer resting on the plot.
- **The screenshots** are for visual inspection. After a build, run
  `npm run screenshots -- /path/to/directory` to choose where to write
  them (default `test-results/screens/`). Under `pages/` are the full
  pages, under `figures/` the twelve frames in reading order and each
  state in `tests/states.ts`. Both sets include light and dark at
  1280 and 390 CSS pixels. Set `PAGES=0` or `FIGURES=0` to skip a set.

## Rules the site keeps

- **Drafts.** An article with `status: "draft"` in `src/data/articles.ts`
  gets a banner on its page, "Draft:" in its title, `noindex` and
  `publication-status` in its metadata, and a mark in every list that
  links to it. Any page that links to a draft puts
  `<span class="draft-mark">Draft</span>` after the link; the site test
  fails when one is missing.
- **Private material.** No file name, path, channel or upload of the
  private collection appears on the site. One recording is named, by the
  user's decision of 2026-12-20: the Stakka & Skynet Knowledge Magazine
  mix, with its tracklist and gunfinger's output on it, as the README
  shows them. No audio of it is published. The only audio on the site is
  a credited 20 s CC BY 4.0 excerpt and its PCM input (20.88 s including margins).
- **The three files derived from UnmixDB** (`material.jsonl`,
  `opportunity.jsonl.gz`, `evidence.jsonl.gz` of the bundle's public
  part) are not in the site. The material page gives their sizes and
  digests and the recipe that rebuilds them. One switch publishes links
  to them: `PUBLISH_UNMIXDB_EVIDENCE` in `src/data/material.ts`, with
  the address they are served from beside it. The proposed place is the
  assets of a GitHub release (9.7 MB, nothing added to the repository);
  serving them from the site would add 9.7 MB to the repository for good.
- **The window paper's Figure 1** reads and links to [aggregate counts](publication/paper/figures/figure-1-bins.json)
  for its public panels. Keep the original named 0851 play rows and
  0854 digest list off the site. The recipe verifies the entire local
  list with one checksum. For the planned 702 results and reduced
  [study tables](publication/study-tables.md) follow [D21](decisions-queue.md#publication).
- **No other host.** Fonts are installed from npm and served by the
  site. There is no analytics script and no embedded content.
- **Both colour modes.** Colours are CSS variables in
  `src/styles/tokens.css`; the class `dark` on `<html>` selects the dark
  set. Canvases read the variables and draw again on the `themechange`
  event (`src/lib/theme.ts`, `src/lib/figure.ts`).

## The shared-passage figure

The [note](publication/paper/shared-passages.md) uses the same Markdown
image and caption convention as the paper. [CuePlacement.svelte](../website/src/figures/CuePlacement.svelte)
reads [the measured states](publication/paper/figures/cue-placement.json).
The initial view and both results in the caption work without scripting.
Run `python3 -B docs/publication/paper/figures/cues.py` from the root to
redraw the Markdown image. The [number check](publication/paper/check.md#11-session-200-moving-silence-before-a-cue)
compares both states with the aggregate tables.

From `website/`, `PAGES=0 FIGURES=cues npm run screenshots -- /path/to/directory`
captures both starts in both themes at 320, 390 and 1280 px. The
[site tests](../website/tests/cue.ts) check the positions, counts,
keyboard, focus, touch, reduced motion and script-free view.

The [search timing example](publication/paper/search-timing.md) is a
numbered Markdown table. Its row headers say which lines would link.
`Rendered.astro` draws a solid or broken connector using the
`would-link` and `cannot-link` spans. Keep the labels and counts useful
without CSS or scripts. The [audit](publication/paper/check.md#12-session-205-search-timing)
gives the arithmetic and the test for the two different comparisons.

## Research comparisons

The timing article also uses [SearchLinks](../website/src/figures/SearchLinks.svelte)
to compare the illustration with measured outcomes. [EngineWeights](../website/src/figures/EngineWeights.svelte)
reweights historical counts. The [claim map](publication/paper/claims.md)
identifies their sources. Keep only the attributed totals in the two
[figure inputs](publication/paper/figures/). Regenerate the Markdown SVGs
with `python3 -B docs/publication/paper/figures/comparisons.py` and run
the [aggregate checks](publication/paper/check.md#13-session-217-two-comparisons).
The site renders both figures from the totals even without scripts.

After building, run `PAGES=0 FIGURES=research npm run screenshots -- /path/to/directory`
from `website/`. The [figure tests](../website/tests/research.ts)
check both interactive themes and the script-free fallback at 320,
390 and 1280 px. At narrow widths Table 3 of the main paper scrolls
horizontally inside its labelled region. The first column stays visible.

## Figures of "How it works"

The opening plot (`src/components/mix/MatchPreview.astro`) shows a
close-up of the same ten seconds as the offsets figure. Both use the
first pass's rung and highlight the hits marked as agreeing in the
export. The first section and timeline use the speed fitted to
the play.

Each figure's frame says where its content comes from. "Measured": data
written by gunfinger's code, in `docs/publication/figures/data/`
(its README describes every file). "Computed here": the browser's copy of
the front end, on `audio/fig1-excerpt-8k.s16le`. The search itself is not
run in the browser. A new interactive figure is a Svelte component in
`src/figures/` wrapped in `Frame.svelte`, loaded with `client:visible`,
with its states added to `tests/states.ts`.

## Publishing

Only the user decides when to publish. Do not trigger deployment.
`.github/workflows/website.yml` builds the site, runs `npm run check`
and deploys `website/dist` to GitHub Pages. It runs only when someone
starts it (`workflow_dispatch`): on GitHub, Actions, "Website", "Run
workflow", or `gh workflow run website.yml`. A push publishes nothing.
The custom domain is in `website/public/CNAME`, and the site is served
from the domain's root.

## The why page

The text of `/why/` is a first-person draft written from the facts the
author gave. It carries a draft mark and `noindex`. It is the author's to rewrite before the site is published.
