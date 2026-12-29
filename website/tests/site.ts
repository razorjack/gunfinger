// The built site, checked: `npm run build`, then `node tests/site.ts`.
//
// The files of dist/ are read first (what is published and what must not be), then every page
// is opened in Chromium with the network cut off (tests/browser.ts).
import assert from "node:assert/strict";
import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { join, relative, resolve } from "node:path";
import type { Browser } from "playwright";
import { launch, open } from "./browser.ts";
import { researchFigures } from "./research.ts";
import { PAGE, figures, take } from "./states.ts";
import { cuePlacement, cueWithoutScript } from "./cue.ts";

const dist = resolve(import.meta.dirname, "..", "dist");
const SITE = "gunfinger.razorjack.net";

const walk = (directory: string): string[] =>
  readdirSync(directory).flatMap((name) => {
    const file = join(directory, name);
    return statSync(file).isDirectory() ? walk(file) : [file];
  });
const files = walk(dist);
const pages = files
  .filter((file) => file.endsWith("index.html"))
  .map((file) => "/" + relative(dist, file).replace(/index\.html$/, ""))
  .sort();
const html = (path: string): string => readFileSync(join(dist, path, "index.html"), "utf8");
const text = files.filter((file) => /\.(html|json|js|css|txt|svg)$/.test(file));

// The three files derived from UnmixDB stay out of the site until the licence question is
// settled (src/data/material.ts, PUBLISH_UNMIXDB_EVIDENCE).
const WITHHELD = ["material.jsonl", "opportunity.jsonl.gz", "evidence.jsonl.gz"];

// Nothing of the private collection is named. The mix that the site demonstrates is named by its
// title only; the other recordings the project works with are not named at all.
const PRIVATE: [name: string, pattern: RegExp][] = [
  ["a path of the collection or of a home directory", /\/mnt\/|\/home\/|\/Users\/|corpus\//],
  ["an address of a video or of a channel", /youtube\.com|youtu\.be/i],
  ["an upload's name", /dnbclassics|\[[a-z0-9]+_[a-z0-9-]+\]/],
  ["another recording of the project's sets", /nocny|dj vertical|essential mix|ed rush/i],
  ["a folder of the collection", /dangerous drums|the creeps/i],
];
// Audio files that may be named: the excerpt, the demonstrated mix by its title, the README's
// example, and the files of the public mixes, which the figure data credits.
const AUDIO_NAMES =
  /fig1-excerpt[\w-]*\.(opus|m4a|s16le)|Knowledge Magazine Mix \(2000\)\.m4a|\bmix\.m4a|\*\.m4a|World_Of_Fantasy_\(Beat_Doctor_remix\)\.mp3|queries\/[^"\s]*\.wav|\*\.wav/g;

// Only the five source files credited in the two published grid examples.
const publicFiles = [
  "B1/tracks/5/qpec_-_Day_Night.mp3",
  "B1/tracks/9/williamberry_-_Water_is_Bad_(bill_berry_mix).mp3",
  "T10/tracks/2/You_Make_Me_(Beat_Doctor_remix).mp3",
  "T10/tracks/2-mixpage/You_Make_Me_(BD_remix_-_BB2).mp3",
  "T10/tracks/4/World_Of_Fantasy_(Beat_Doctor_remix).mp3",
];

const results: string[] = [];
const check = async (name: string, body: () => void | Promise<void>): Promise<void> => {
  try {
    await body();
    results.push(`ok    ${name}`);
  } catch (error) {
    results.push(`FAIL  ${name}\n      ${(error as Error).message.split("\n").join("\n      ")}`);
    process.exitCode = 1;
  }
};

await check("the site is served from the root of its own domain", () => {
  assert.equal(readFileSync(join(dist, "CNAME"), "utf8").trim(), SITE);
  for (const path of pages)
    assert.ok(html(path).includes(`rel="canonical" href="https://${SITE}${path}"`), path);
});

await check("the three files derived from UnmixDB are not in the site", () => {
  const found = files.filter((file) => WITHHELD.some((name) => file.endsWith(name)));
  assert.deepEqual(found, []);
  for (const path of pages)
    for (const name of WITHHELD)
      assert.doesNotMatch(html(path), new RegExp(`href="[^"]*${name.replaceAll(".", "\\.")}"`));
});

await check("only the credited excerpt ships as audio and no source maps ship", () => {
  const audio = files
    .filter((file) => /\.(aac|mp3|flac|m4a|wav|aiff?|ogg|opus|s16le)$/i.test(file))
    .map((file) => relative(dist, file))
    .sort();
  assert.deepEqual(audio, [
    "audio/fig1-excerpt-8k.s16le",
    "audio/fig1-excerpt.m4a",
    "audio/fig1-excerpt.opus",
  ]);
  assert.deepEqual(
    files.filter((file) => file.endsWith(".map")),
    [],
  );
  for (const file of text.filter((file) => /\.(js|css)$/.test(file)))
    assert.doesNotMatch(readFileSync(file, "utf8"), /sourceMappingURL=/, relative(dist, file));
});

await check("the examples credit their sources without linking the wider manifest", () => {
  const page = html("/material/");
  assert.doesNotMatch(page, /0820-public-mixes-manifest/);
  for (const example of ["true-play", "shared-passage", "credits"]) {
    assert.ok(page.includes(`href="/material/figures/fig2-grid/${example}.json"`));
  }
});

await check("the guide credits the played versions and distinguishes the alternate", () => {
  const page = html("/material/");
  const guide = html("/how-it-works/");
  const credits = page.replace(/<[^>]+>/g, "");
  assert.match(credits, /281 of UnmixDB v1/);
  assert.match(credits, /Retrieval \(ISMIR, 2018\), based on the Mixotic collection described by/);
  assert.match(credits, /Zenodo lists CC BY-NC-ND 4\.0 for the deposit/);
  assert.match(credits, /Keep the five source credits/);
  assert.match(guide.replace(/<[^>]+>/g, ""), /margins\. Changes, credits and downloads/);
  const read = (file: string) => JSON.parse(readFileSync(join(dist, file), "utf8"));
  const grid = read("data/grid.json");
  const base = "material/figures/fig2-grid/";
  const { sources } = read(base + "credits.json");
  assert.equal(sources.length, 5);
  for (const name of ["true-play", "shared-passage"]) {
    const play = read(base + name + ".json");
    for (const [file, credit] of Object.entries<{ page_url: string }>(play.credits)) {
      const source = sources.find((entry: { page: string }) => entry.page === credit.page_url);
      assert.ok(source, file);
      assert.ok(page.includes(`href="${source.page}"`));
      assert.ok(page.includes(`href="${source.licenceUrl}"`));
      if (name === "true-play")
        assert.ok(grid.credits.some((c: { page: string }) => c.page === source.page));
      if (file === play.related_asset) {
        assert.equal(source.licenceUrl, "https://creativecommons.org/licenses/by-nc/3.0/");
        assert.equal(source.album, "https://www.toucanmusic.com/albums/toulp6");
      }
    }
  }
  assert.equal(grid.credits.length, 3);
  assert.equal(
    grid.credits[0].attribution,
    "World of Fantasy (Beat Doctor remix) by Psychadelik Pedestrian",
  );
  assert.ok(guide.includes('href="/material/#audio"'));
});

await check("nothing of the private collection is named", () => {
  const found: string[] = [];
  for (const file of text) {
    const content = readFileSync(file, "utf8");
    for (const [name, pattern] of PRIVATE) {
      const match = pattern.exec(content);
      if (match) found.push(`${relative(dist, file)}: ${name}: "${match[0]}"`);
    }
    let rest = content.replace(AUDIO_NAMES, "");
    for (const name of publicFiles) rest = rest.replaceAll(name, "");
    const audio = rest.match(/[\w()&' -]{0,40}\.(mp3|flac|m4a|wav|aiff?|ogg)\b/gi);
    if (audio) found.push(`${relative(dist, file)}: an audio file's name: "${audio[0]}"`);
  }
  assert.deepEqual(found, []);
});

await check("no page asks another host for anything", () => {
  const found: string[] = [];
  for (const file of text.filter((name) => /\.(html|css)$/.test(name))) {
    const content = readFileSync(file, "utf8");
    for (const match of content.matchAll(
      /(?:src|srcset)="(https?:)?\/\/[^"]+"|url\((["']?)https?:[^)]+\)|<link[^>]+href="https?:\/\/(?!gunfinger\.razorjack\.net)[^"]+"/g,
    ))
      found.push(`${relative(dist, file)}: ${match[0].slice(0, 90)}`);
  }
  assert.deepEqual(found, []);
});

await check("every link within the site leads to a file", () => {
  const missing: string[] = [];
  for (const path of pages)
    for (const [, href] of html(path).matchAll(/(?:href|src)="(\/[^"#?]*)/g)) {
      const target = join(dist, decodeURIComponent(href!));
      const found =
        existsSync(target) && (statSync(target).isFile() || existsSync(join(target, "index.html")));
      if (!found) missing.push(`${path} -> ${href}`);
    }
  assert.deepEqual(missing, []);
});

await check("a draft says so on its page, in its metadata and in every list", () => {
  const drafts = pages.filter((path) => /^\/research\/.+/.test(path));
  assert.ok(drafts.length >= 2, "the paper and the findings are pages");
  for (const path of [...drafts, "/why/"]) {
    const page = html(path);
    assert.match(page, /<title>Draft: /, `${path}: the title`);
    assert.match(page, /<meta name="robots" content="noindex">/, `${path}: robots`);
    assert.match(page, /<meta name="publication-status" content="draft">/, `${path}: status`);
    assert.match(page, /class="draft-mark"/, `${path}: the mark`);
  }
  // Wherever a page links to a draft that is another page, the mark follows the link: on the
  // drafts' own pages too.
  const articles = drafts.filter((path) => path.split("/").length === 4);
  for (const path of pages)
    for (const article of articles.filter((candidate) => candidate !== path))
      for (const match of html(path).matchAll(
        new RegExp(`<a href="${article}"[^>]*>.*?</a>(.{0,160})`, "gs"),
      ))
        assert.match(match[1]!, /class="draft-mark"/, `${path}: the link to ${article}`);
});

await check("both papers link to each other and to the relevant material", () => {
  const windows = "/research/short-plays-and-window-placement/";
  const engines = "/research/comparing-fingerprints/";
  const methods = "/research/window-study-methods/";
  const recipe = "/material/unmixdb-window-test/";
  const shared = "/research/shared-passages/";
  const timing = "/research/search-timing/";
  for (const [from, to] of [
    ["/research/", "/research/which-record-played/"],
    [shared, "/research/which-record-played/"],
    ["/research/which-record-played/", shared],
    ["/research/", timing],
    [shared, timing],
    [methods, timing],
    [timing, shared],
    [timing, recipe],
    [windows, shared],
    [engines, shared + "#what-listening-changed"],
    [methods, shared + "#was-the-source-really-absent"],
    ["/research/", shared],
    ["/research/findings/", shared],
    [windows, engines],
    [engines, windows],
    [windows, recipe + "#repeat-both-studies-offline"],
    [windows, methods],
    [methods, windows],
    [methods, recipe],
  ] as const) {
    assert.ok(html(from).includes(`href="${to}"`), `${from} -> ${to}`);
  }
});

await check("the seventh draft includes the paired counts and the extended recipe", () => {
  const paper = html("/research/short-plays-and-window-placement/");
  const methods = html("/research/window-study-methods/");
  const recipe = html("/material/unmixdb-window-test/");
  assert.match(paper, /Seventh draft/);
  assert.match(paper, /id="figure-1"/);
  assert.match(methods, /id="figure-2"/);
  assert.match(
    recipe,
    /python3 -IB scripts\/analysis\/reproduce_mixing\.py --archives-dir work\/archives --out work\/repeat --jobs 5/,
  );
  assert.match(recipe, /python3 -I scripts\/analysis\/reproduce_public\.py/);
  for (const [page, count] of [
    [paper, 3],
    [html("/research/comparing-fingerprints/"), 3],
    [methods, 7],
    [html("/research/shared-passages/"), 2],
    [html("/research/search-timing/"), 1],
    [html("/research/which-record-played/"), 3],
  ] as const) {
    assert.equal(
      (
        page.match(
          /<div class="table" tabindex="0" role="group" aria-labelledby="table-S?\d+">/g,
        ) ?? []
      ).length,
      count,
    );
  }
});

await check("the phase plot links to counts and leaves the inventories out", () => {
  assert.match(html("/research/short-plays-and-window-placement/"), /figure-1-bins\.json/);
  const excluded = /0851-unmixdb-window-plays|0854-unmixdb-window-digests|study-.*\.jsonl/;
  for (const file of files) assert.doesNotMatch(file, excluded);
  for (const file of text) assert.doesNotMatch(readFileSync(file, "utf8"), excluded);
});

await check("links to sections lead to an id on the destination page", () => {
  for (const path of pages) {
    for (const match of html(path).matchAll(/href="(\/[^"#]*)?#([^"]+)"/g)) {
      assert.ok(
        html(match[1] ?? path).includes(`id="${decodeURIComponent(match[2]!)}"`),
        `${path} -> ${match[0]}`,
      );
    }
  }
});

const compactTables = new Map([
  ["/research/short-plays-and-window-placement/", { tables: 3, headings: 12, rows: 16 }],
  ["/research/shared-passages/", { tables: 2, headings: 6, rows: 8 }],
  ["/research/search-timing/", { tables: 1, headings: 3, rows: 2 }],
  ["/research/which-record-played/", { tables: 3, headings: 9, rows: 13 }],
]);

const eachPage = async (browser: Browser): Promise<void> => {
  for (const path of pages)
    for (const dark of [false, true])
      for (const width of [320, 390, 768, 1280]) {
        const { page, errors, foreign } = await open(browser, path, { width, dark });
        await page.waitForTimeout(250);
        const where = `${path} at ${width} px, ${dark ? "dark" : "light"}`;
        assert.deepEqual(errors, [], where);
        assert.deepEqual(foreign, [], where);
        const dimensions = compactTables.get(path);
        if (dimensions) {
          const tables = page.locator(".md > .table");
          assert.equal(await tables.count(), dimensions.tables, where);
          assert.equal(await tables.locator("thead th").count(), dimensions.headings, where);
          assert.ok(
            await tables.evaluateAll((items) =>
              items.every((group, i) => {
                const table = group.querySelector("table")!;
                const caption = group.previousElementSibling;
                const id = group.getAttribute("aria-labelledby");
                return (
                  caption?.id === id &&
                  caption.textContent.startsWith(`Table ${i + 1}.`) &&
                  table.getAttribute("aria-labelledby") === id &&
                  [...table.tBodies[0]!.rows].every((row) =>
                    row.cells[0]?.matches('th[scope="row"]'),
                  )
                );
              }),
            ),
            where + ": tables and scroll regions have captions and rows have headers",
          );
          assert.equal(await tables.locator("tbody tr").count(), dimensions.rows, where);
          assert.ok(
            await tables.evaluateAll((items) =>
              items.every(
                (t) =>
                  (location.pathname === "/research/short-plays-and-window-placement/" &&
                    t.getAttribute("aria-labelledby") === "table-3") ||
                  t.scrollWidth <= t.clientWidth,
              ),
            ),
            where + ": compact tables fit without scrolling",
          );
        }
        if (
          [
            "/research/window-study-methods/",
            "/research/short-plays-and-window-placement/",
          ].includes(path) &&
          width <= 390
        ) {
          const wide = page.locator(".md > .table:has(th:nth-child(4))");
          assert.equal(await wide.count(), path === "/research/window-study-methods/" ? 6 : 1);
          assert.ok(
            await wide.evaluateAll((tables) =>
              tables.every((table) => {
                table.scrollLeft = table.scrollWidth;
                const label = table.querySelector("tbody th[scope=row]")!.getBoundingClientRect();
                const end = table.querySelector("tbody td:last-child")!.getBoundingClientRect();
                return (
                  table.scrollLeft > 0 &&
                  label.left >= table.getBoundingClientRect().left - 1 &&
                  end.left >= label.right
                );
              }),
            ),
            where + ": keep row labels visible beside the last column",
          );
        }
        assert.equal(await page.locator("h1").count(), 1, `${where}: one h1`);
        for (const summary of await page.locator(".rfig-values summary").all()) {
          await summary.click();
        }
        const overflow = await page.evaluate(
          () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
        );
        assert.ok(overflow <= 0, `${where}: the page is ${overflow} px wider than the screen`);
        assert.equal(
          await page.evaluate(() => document.documentElement.classList.contains("dark")),
          dark,
          `${where}: the mode follows the system`,
        );
        await page.context().close();
      }
};

const opening = async (browser: Browser): Promise<void> => {
  for (const [width, height] of [
    [320, 640],
    [390, 844],
    [1280, 900],
  ] as const) {
    const { page } = await open(browser, "/", { width, height });
    await page.evaluate(() => document.fonts.ready);
    const intro = page.locator(".hero").getByText("Rust CLI");
    for (const element of [
      intro,
      page.locator('.hero a[href="/use/"]'),
      page.locator('.hero a[href="/how-it-works/"]'),
      page.locator(".terminal .command"),
    ]) {
      const box = await element.boundingBox();
      assert.ok(box && box.y >= 0 && box.y + box.height <= height, `${element} at ${width}px`);
    }
    await page.context().close();
  }
};

const tracklist = async (browser: Browser): Promise<void> => {
  const output = readFileSync(
    resolve(dist, "../../docs/publication/figures/data/fig4-mix/tracklist.txt"),
    "utf8",
  ).trimEnd();
  const command = "$ gunfinger identify mix.m4a";
  for (const width of [320, 390, 1280]) {
    const { page } = await open(browser, "/", { width });
    await page.evaluate(() => document.fonts.ready);
    const example = page.locator("pre.terminal");
    assert.ok(await example.isVisible());
    assert.equal(await example.innerText(), command + "\n" + output);
    assert.ok(await example.evaluate((element) => element.scrollWidth <= element.clientWidth));
    const timeline = page.locator("pre.terminal ~ figure.mix-result");
    assert.equal(await timeline.count(), 1);
    const ticks = await timeline.locator(".axis span:visible").evaluateAll((labels) =>
      labels.map((label) => {
        const { left, right } = label.getBoundingClientRect();
        return { left, right };
      }),
    );
    assert.ok(ticks.length >= 3);
    for (const [i, tick] of ticks.entries()) {
      if (i > 0) assert.ok(tick.left - ticks[i - 1]!.right >= 4, `timeline spacing at ${width}px`);
    }
    const names = output.split("\n").map((line) => line.replace(/^\s*\d+\.\s+\S+\s+/, ""));
    assert.deepEqual(await timeline.locator(".name").allInnerTexts(), names);
    assert.equal(await timeline.locator(".possible").count(), 1);
    await page.context().close();
  }
};

const theme = async (browser: Browser): Promise<void> => {
  const { page, errors } = await open(browser, PAGE, { width: 1280, height: 1400 });
  const canvas = page.locator("figure.frame canvas").first();
  await canvas.scrollIntoViewIfNeeded();
  await page.waitForTimeout(1500);
  const corner = (): Promise<string> =>
    canvas.evaluate((element: HTMLCanvasElement) => {
      const context = element.getContext("2d")!;
      const at = Math.floor(element.width / 2);
      return context.getImageData(at, Math.floor(element.height / 2), 1, 1).data.join(",");
    });
  const light = await corner();
  // The switch is worked with the keyboard.
  const dark = page.getByRole("button", { name: "Dark theme" });
  await dark.focus();
  await page.keyboard.press("Enter");
  await page.waitForTimeout(600);
  assert.ok(await page.evaluate(() => document.documentElement.classList.contains("dark")));
  assert.equal(await dark.getAttribute("aria-pressed"), "true");
  assert.notEqual(await corner(), light, "the spectrogram is drawn again in the dark colours");
  await page.reload();
  assert.ok(
    await page.evaluate(() => document.documentElement.classList.contains("dark")),
    "the choice is kept",
  );
  assert.deepEqual(errors, []);
  await page.context().close();
};

const figureStates = async (browser: Browser, reducedMotion: boolean): Promise<void> => {
  for (const figure of figures)
    for (const state of figure.states) {
      const { page, errors } = await open(browser, PAGE, {
        width: 1280,
        height: 1400,
        reducedMotion,
      });
      const frame = page.locator("figure.frame", { hasText: figure.title }).first();
      await frame.scrollIntoViewIfNeeded();
      await frame.locator("canvas, svg").first().waitFor();
      await page.waitForTimeout(700);
      const before = await frame.innerText();
      for (const step of state.steps) await take(frame, step);
      await page.waitForTimeout(500);
      assert.deepEqual(errors, [], `${figure.title}: ${state.name}`);
      // A state that changes a number or a label shows it; the others only redraw.
      if (!state.redrawsOnly)
        assert.notEqual(
          await frame.innerText(),
          before,
          `${figure.title}: ${state.name} changes what is read`,
        );
      if (state.shows)
        await frame.getByRole("button", { name: state.shows, exact: true }).waitFor({
          timeout: 3000,
        });
      await page.context().close();
    }
};

const windows = async (browser: Browser): Promise<void> => {
  // The page's last point, as a reader meets it: 20 s over 600 hits in two windows, then three.
  const { page } = await open(browser, PAGE, { width: 1280, height: 1400 });
  const frame = page.locator("figure.frame", { hasText: "One play, two ways to count" });
  await frame.scrollIntoViewIfNeeded();
  await frame.locator("svg").first().waitFor();
  const verdict = async (): Promise<string> =>
    ((await frame.locator(".verdict").textContent()) ?? "").replace(/\s+/g, " ");
  assert.match(await verdict(), /633 hits in 2 windows: not confident/);
  const dots = frame.locator("circle");
  const positions = () =>
    dots.evaluateAll((nodes) => nodes.map((n) => [n.getAttribute("cx"), n.getAttribute("cy")]));
  const before = await positions();
  assert.equal(before.length, 648);
  assert.equal(await frame.locator("circle.selected.changes").count(), 4);
  const moved = frame.getByRole("button", { name: "Moved by 5 s" });
  await moved.press("Space");
  assert.deepEqual(await positions(), before);
  assert.match(await verdict(), /644 hits in 3 windows: confident/);
  assert.equal(await frame.locator("circle.selected.changes").count(), 15);
  assert.equal(await frame.locator(".band").count(), 3);
  await frame.getByRole("button", { name: "Windows at 0" }).press("Enter");
  assert.match(await verdict(), /633 hits in 2 windows/);
  const slider = frame.locator('input[type="range"]');
  await slider.focus();
  await page.keyboard.press("ArrowRight");
  assert.match(await frame.innerText(), /10\.5 s/, "the arrow keys move the play");
  await frame.getByRole("button", { name: "Moved by 5 s" }).press("Space");
  assert.match(await verdict(), /in 3 windows: confident/);
  await slider.press("Home");
  assert.match(await frame.innerText(), /5\.0 s/);
  assert.match(await verdict(), /in 2 windows: not confident on this grid/);
  await frame.getByRole("button", { name: "Windows at 0" }).press("Enter");
  assert.match(await verdict(), /in 3 windows: confident on this grid/);
  await page.context().close();
};

const touchWindows = async (browser: Browser): Promise<void> => {
  const { page, errors } = await open(browser, PAGE, {
    width: 390,
    touch: true,
    dark: true,
    reducedMotion: true,
  });
  const frame = page.locator("figure.frame", { hasText: "One play, two ways to count" });
  await frame.scrollIntoViewIfNeeded();
  const moved = frame.getByRole("button", { name: "Moved by 5 s" });
  const plot = frame.locator("svg").last();
  const top = () => plot.evaluate((el) => el.getBoundingClientRect().top + window.scrollY);
  const original = await top();
  await moved.tap();
  assert.equal(await top(), original);
  assert.ok(await frame.locator(".band-key").evaluate((el) => el.scrollWidth <= el.clientWidth));
  assert.equal(await moved.getAttribute("aria-pressed"), "true");
  assert.match(await frame.innerText(), /644 of 648/);
  await frame.getByRole("button", { name: "Windows at 0" }).tap();
  assert.match(await frame.innerText(), /633 of 648/);
  assert.deepEqual(errors, []);
  await page.context().close();
};

const keyboard = async (browser: Browser): Promise<void> => {
  const { page } = await open(browser, PAGE, { width: 1280 });
  await page.keyboard.press("Tab");
  assert.equal(
    await page.evaluate(() => document.activeElement?.textContent),
    "Skip to main content",
    "the first stop is the skip link",
  );
  const sound = page.locator("figure.frame", { hasText: "The beat in two pictures" });
  await sound.scrollIntoViewIfNeeded();
  await sound.locator(".credit a").first().waitFor();
  for (const href of [
    "https://www.toucanmusic.com/releases/tou272",
    "https://creativecommons.org/licenses/by/4.0/",
  ])
    assert.equal(await sound.locator(`.credit a[href="${href}"]`).count(), 1);
  const position = sound.getByRole("slider", { name: "Position in the excerpt" });
  const frequency = sound.getByRole("slider", { name: "Frequency" });
  const canvas = sound.locator("canvas");
  const readout = sound.locator(".readout");
  await canvas.hover();
  assert.match((await position.getAttribute("aria-valuetext"))!, /^0\.000 seconds, .* at 1,000 Hz/);
  await position.focus();
  assert.match(await readout.innerText(), /^0\.000 s.*1,000 Hz/);
  await canvas.hover({ position: { x: 120, y: 150 } });
  assert.doesNotMatch(await readout.innerText(), /^0\.000 s/);
  await position.press("Home");
  assert.match(await readout.innerText(), /^0\.000 s.*1,000 Hz/);
  await position.press("ArrowRight");
  assert.match(await readout.innerText(), /0\.016 s.*1,000 Hz/);
  await canvas.hover({ position: { x: 200, y: 150 } });
  assert.match(
    (await frequency.getAttribute("aria-valuetext"))!,
    /^1,000 Hz, .* at 0\.016 seconds/,
  );
  await frequency.press("ArrowRight");
  assert.match(await readout.innerText(), /0\.016 s.*1,008 Hz/);
  // Every control of every figure can be reached and has a name.
  const unnamed = await page
    .locator("figure.frame")
    .locator("button, input, select")
    .evaluateAll((controls) =>
      controls
        .filter((control) => {
          const element = control as HTMLInputElement;
          const named =
            element.getAttribute("aria-label") ??
            element.labels?.[0]?.textContent ??
            element.textContent;
          return element.tabIndex < 0 || !named?.trim();
        })
        .map((control) => control.outerHTML.slice(0, 80)),
    );
  assert.deepEqual(unnamed, []);
  await page.context().close();
};

const stillness = async (browser: Browser): Promise<void> => {
  const { page, errors } = await open(browser, PAGE, { width: 1280, reducedMotion: true });
  const height = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < height; y += 800) {
    await page.mouse.wheel(0, 800);
    await page.waitForTimeout(100);
  }
  await page.waitForTimeout(800);
  const moving = await page.evaluate(
    () => document.getAnimations().filter((animation) => animation.playState === "running").length,
  );
  assert.equal(moving, 0, "nothing moves until the reader asks");
  assert.deepEqual(errors, []);
  await page.context().close();
};

const browser = await launch();
try {
  await check(
    `${pages.length} pages at four widths in both modes: no error, no other host, no sideways scroll`,
    () => eachPage(browser),
  );
  await check("the first screen shows Rust CLI, installation, the guide and the command", () =>
    opening(browser),
  );
  await check("the CLI example precedes the timeline and wraps without changing the output", () =>
    tracklist(browser),
  );
  await check("the theme switch works from the keyboard and the figures follow it", () =>
    theme(browser),
  );
  await check("every state of every figure is reached from the keyboard", () =>
    figureStates(browser, false),
  );
  await check("the same with reduced motion", () => figureStates(browser, true));
  await check("cue placements, grid boundaries and extra names by keyboard and touch", () =>
    cuePlacement(browser),
  );
  await check("both measured outcomes are readable without scripts", () =>
    cueWithoutScript(browser),
  );
  await check(
    "the two window winners and the discarded pair are readable without scripts",
    async () => {
      const { page, errors, foreign } = await open(browser, "/research/search-timing/", {
        width: 320,
        javaScriptEnabled: false,
      });
      const table = page.getByRole("table", { name: /Illustrative example/ });
      assert.deepEqual(await table.getByRole("columnheader").allInnerTexts(), [
        "Lines",
        "First window",
        "Next window",
      ]);
      assert.deepEqual(await table.getByRole("rowheader").allInnerTexts(), [
        "Dropped\nWould link",
        "Kept\nCannot link",
      ]);
      assert.deepEqual(await table.getByRole("cell").allInnerTexts(), [
        "1.000\n10 hits",
        "1.000\n10 hits",
        "0.996\n11 hits",
        "1.004\n11 hits",
      ]);
      assert.deepEqual([...errors, ...foreign], []);
      await page.context().close();
    },
  );
  await check("research figures, exact states and static alternatives", () =>
    researchFigures(browser),
  );
  await check("window controls by touch with reduced motion", () => touchWindows(browser));
  await check("moving the windows turns two windows into three", () => windows(browser));
  await check("the skip link comes first and every control has a name", () => keyboard(browser));
  await check("with reduced motion nothing moves on its own", () => stillness(browser));
} finally {
  await browser.close();
}
console.log(results.join("\n"));
