# The website

`website/` holds the project's website, `gunfinger.razorjack.net`: a
static site built with Astro, with Svelte for the interactive figures.
It was written in session 158 (`docs/brief-158.md`). Nothing publishes
it automatically.

## What is on it

| Page | Source |
|---|---|
| `/` start | `src/pages/index.astro`; the tracklist and the timeline come from `docs/publication/figures/data/fig4-mix/` |
| `/how-it-works/` | `src/pages/how-it-works/index.astro`, the figures in `src/figures/` (Svelte) and `src/components/mix/` (drawn at build time) |
| `/research/` and its articles | `src/data/articles.ts` lists the articles; each page is rendered from its Markdown file in `docs/publication/` |
| `/material/` | `src/pages/material/`, from `docs/publication/` (README, recipe, figure data, the bundle's manifest) |
| `/use/` | `src/pages/use/index.astro`, condensed by hand from `README.md` |
| `/why/` | `src/pages/why/index.astro` |

The site copies nothing out of `docs/`. Pages and the endpoints under
`src/pages/data/`, `src/pages/audio/` and `src/pages/material/figures/`
read `docs/` when the site is built, so a change to the paper, the
findings or the figure data shows after the next build. Two texts are
written by hand and have to follow their sources: the use page (the
README) and the text of "How it works" (the code and the ADRs).

## Build and check

Node 24 (`website/.node-version`). In `website/`:

    npm ci
    npm run dev          # the site at http://localhost:4321, rebuilt as files change
    npm run build        # the site in website/dist/
    npm run check        # types (astro check), formatting (prettier), the unit test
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
  addresses; the three files withheld from the site are absent; nothing
  of the private collection is named in any built file; no page asks
  another host for anything; every link within the site resolves; every
  draft carries its marks; every page at four widths in both colour
  modes has no error and no sideways scroll; the theme switch and every
  state listed in `tests/states.ts` work from the keyboard, also with
  reduced motion: the sliders, lists, buttons, the checkbox, the play
  buttons and the buttons that start an animation. One thing has no
  keyboard equivalent: the sound picture's readout of time, frequency
  and level under the pointer ("One column of the picture" gives a
  column's levels from its slider).
- **The screenshots** are not compared with anything. A person looks at
  them: both colour modes of every page and of every state listed in
  `tests/states.ts`, at desktop and phone width.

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
  20 s of a CC BY 4.0 track, with its credit.
- **The three files derived from UnmixDB** (`material.jsonl`,
  `opportunity.jsonl.gz`, `evidence.jsonl.gz` of the bundle's public
  part) are not in the site. The material page gives their sizes and
  digests and the recipe that rebuilds them. One switch publishes links
  to them: `PUBLISH_UNMIXDB_EVIDENCE` in `src/data/material.ts`, with
  the address they are served from beside it. The proposed place is the
  assets of a GitHub release (9.7 MB, nothing added to the repository);
  serving them from the site would add 9.7 MB to the repository for good.
- **No other host.** Fonts are installed from npm and served by the
  site. There is no analytics script and no embedded content.
- **Both colour modes.** Colours are CSS variables in
  `src/styles/tokens.css`; the class `dark` on `<html>` selects the dark
  set. Canvases read the variables and draw again on the `themechange`
  event (`src/lib/theme.ts`, `src/lib/figure.ts`).

## Figures of "How it works"

Each figure's frame says where its content comes from. "Measured": data
written by gunfinger's code, in `docs/publication/figures/data/`
(its README describes every file). "Computed here": the browser's copy of
the front end, on `audio/fig1-excerpt-8k.s16le`. The search itself is not
run in the browser. A new interactive figure is a Svelte component in
`src/figures/` wrapped in `Frame.svelte`, loaded with `client:visible`,
with its states added to `tests/states.ts`.

## Publishing

`.github/workflows/website.yml` builds the site, runs `npm run check`
and deploys `website/dist` to GitHub Pages. It runs only when someone
starts it (`workflow_dispatch`): on GitHub, Actions, "Website", "Run
workflow", or `gh workflow run website.yml`. A push publishes nothing.
The custom domain is in `website/public/CNAME`, and the site is served
from the domain's root.

## The why page

The text of `/why/` is a first-person draft written from the facts the
author gave. It is the author's to rewrite before the site is published.
