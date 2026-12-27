// Screenshots of the built site for a person to look at: every page and every state of every
// interactive figure, in both colour modes, at a desktop and a phone width.
//
//   node tests/screenshots.ts [directory]     (default test-results/screens)
//
// PAGES=0 leaves the pages out, FIGURES=0 the figures.
import { mkdirSync, readdirSync, statSync } from "node:fs";
import { join, resolve } from "node:path";
import type { Browser, Page } from "playwright";
import { launch, open } from "./browser.ts";
import { researchFigures } from "./research.ts";
import { PAGE, figures, take, cue, cuePage } from "./states.ts";

const out = resolve(process.argv[2] ?? "test-results/screens");
const dist = resolve(import.meta.dirname, "..", "dist");
const MODES = ["light", "dark"] as const;
const WIDTHS = { desktop: 1280, phone: 390 } as const;
// Taller than any figure, so that the page's fixed header never lies over one.
const TALL = 2000;

const pages = (directory = dist, path = "/"): string[] =>
  readdirSync(directory).flatMap((name) => {
    const file = join(directory, name);
    if (statSync(file).isDirectory()) return pages(file, `${path}${name}/`);
    return name === "index.html" ? [path] : [];
  });

// Scrolls through the page so that every figure loads and draws.
const settle = async (page: Page): Promise<void> => {
  await page.evaluate(() => document.fonts.ready);
  const height = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < height; y += 700) {
    await page.evaluate((top) => scrollTo({ top, behavior: "instant" }), y);
    await page.waitForTimeout(65);
  }
  // A busy browser can skip a frame while scrolling past a lazy figure.
  for (const island of await page.locator("astro-island").all()) {
    if ((await island.getAttribute("ssr")) === null) continue;
    await island
      .locator("figure")
      .evaluate((element) => element.scrollIntoView({ block: "center", behavior: "instant" }));
    await island.locator("figure").waitFor();
    await page.waitForFunction(
      (element) => !element.hasAttribute("ssr"),
      await island.elementHandle(),
    );
  }
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(350);
  await page.evaluate(() => scrollTo({ top: 0, behavior: "instant" }));
};

const shootPages = async (browser: Browser): Promise<void> => {
  for (const path of pages().sort())
    for (const mode of MODES)
      for (const [device, width] of Object.entries(WIDTHS)) {
        const { page, errors } = await open(browser, path, { width, dark: mode === "dark" });
        await settle(page);
        const name = path === "/" ? "start" : path.slice(1, -1).replaceAll("/", "--");
        await page.screenshot({
          path: join(out, "pages", `${name}.${device}.${mode}.png`),
          fullPage: true,
        });
        if (errors.length) console.log(path, mode, device, "errors:", errors);
        await page.context().close();
      }
};

const shootFigures = async (browser: Browser): Promise<void> => {
  for (const mode of MODES)
    for (const [device, width] of Object.entries(WIDTHS)) {
      // Every figure of the page as it loads, the drawn ones included.
      const { page, errors } = await open(browser, PAGE, {
        width,
        height: TALL,
        dark: mode === "dark",
      });
      await settle(page);
      const all = page.locator("figure.frame");
      for (let at = 0; at < (await all.count()); at++) {
        await all.nth(at).scrollIntoViewIfNeeded();
        await page.waitForTimeout(120);
        const number = String(at + 1).padStart(2, "0");
        await all
          .nth(at)
          .screenshot({ path: join(out, "figures", `${number}.${device}.${mode}.png`) });
      }
      if (errors.length) console.log(PAGE, mode, device, "errors:", errors);
      await page.context().close();

      // Each state from a page newly loaded, so that no state depends on the one before it.
      for (const figure of figures)
        for (const state of figure.states) {
          const opened = await open(browser, PAGE, { width, height: TALL, dark: mode === "dark" });

          const frame = opened.page.locator("figure.frame", { hasText: figure.title }).first();
          await frame.evaluate((element) =>
            element.scrollIntoView({ block: "center", behavior: "instant" }),
          );
          await opened.page
            .locator("astro-island:not([ssr]) figure.frame", { hasText: figure.title })
            .first()
            .waitFor();
          await frame.locator("canvas,svg").first().waitFor();
          await opened.page.evaluate(() => document.fonts.ready);
          await opened.page.waitForTimeout(350);
          for (const step of state.steps) await take(frame, step);
          await opened.page.waitForTimeout(state.shows === "Stop" ? 900 : 350);
          const at = String(
            (await opened.page
              .locator("figure.frame")
              .evaluateAll(
                (frames, title) =>
                  frames.findIndex((element) => element.textContent?.includes(title)),
                figure.title,
              )) + 1,
          ).padStart(2, "0");
          await frame.screenshot({
            path: join(out, "figures", `${at}.${state.name}.${device}.${mode}.png`),
          });
          if (opened.errors.length) console.log(figure.title, state.name, mode, opened.errors);
          await opened.page.context().close();
        }
    }
};

const shootCues = async (browser: Browser): Promise<void> => {
  for (const mode of MODES)
    for (const width of [320, WIDTHS.phone, WIDTHS.desktop]) {
      const { page, errors, foreign } = await open(browser, cuePage, {
        width,
        height: TALL,
        dark: mode === "dark",
      });
      await settle(page);
      const frame = page.locator("figure.frame", { hasText: cue.title });
      for (const state of cue.states) {
        for (const step of state.steps) await take(frame, step);
        await frame.screenshot({
          path: join(out, "figures", `cue.${state.name}.${width}.${mode}.png`),
        });
      }
      if (errors.length || foreign.length) throw new Error([...errors, ...foreign].join(", "));
      await page.context().close();
    }
};

mkdirSync(join(out, "pages"), { recursive: true });
mkdirSync(join(out, "figures"), { recursive: true });
const browser = await launch();
try {
  const selected = process.env["FIGURES"];
  if (selected !== "0" && selected !== "cues") await researchFigures(browser, join(out, "figures"));
  if (selected !== "0" && selected !== "research") await shootCues(browser);
  if (process.env["PAGES"] !== "0") await shootPages(browser);
  if (selected !== "0" && selected !== "cues" && selected !== "research")
    await shootFigures(browser);
} finally {
  await browser.close();
}
console.log(`screenshots in ${out}`);
