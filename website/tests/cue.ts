import assert from "node:assert/strict";
import type { Browser, Locator } from "playwright";
import { open } from "./browser.ts";
import { cue, cuePage, take } from "./states.ts";

async function checkDrawing(frame: Locator, onset: 2 | 4) {
  const early = onset === 2;
  const results = frame.getByRole("status");
  assert.equal(await results.getAttribute("aria-atomic"), "true");
  assert.match((await results.textContent()) ?? "", new RegExp(`starting at ${onset} seconds`));
  assert.ok(await frame.getByText(`${8 - onset} s after`, { exact: true }).isVisible());
  assert.deepEqual(
    await results.locator(".outcome b").allTextContents(),
    early ? ["47 of 72", "0 of 72"] : ["0 of 72", "53 of 72"],
  );
  assert.deepEqual(
    await results.locator("strong").allTextContents(),
    early
      ? ["Shared last · 14–26 s", "Shared first · 2–14 s"]
      : ["Shared last · 16–28 s", "Shared first · 4–16 s"],
  );
  assert.deepEqual(
    await results.locator(".row > span").allInnerTexts(),
    (early ? [3, 2] : [2, 3]).map((n) => `Touches ${n} windows`),
  );

  // Measure the rendered intervals in query seconds, independently of their labels.
  const geometry = await frame.evaluate((root) => {
    const axis = root.querySelector(".ruler")!.getBoundingClientRect();
    const seconds = (x: number) => Math.round((((x - axis.left) * 32) / axis.width) * 100) / 100;
    const intervals = (selector: string) =>
      [...root.querySelectorAll(selector)].map((item) => {
        const box = item.getBoundingClientRect();
        return [seconds(box.left), seconds(box.right)];
      });
    const centres = (selector: string) =>
      [...root.querySelectorAll(selector)].map((item) => {
        const box = item.getBoundingClientRect();
        return seconds((box.left + box.right) / 2);
      });
    return {
      original: centres(".ruler:not(.second) span"),
      second: centres(".second span"),
      lines: centres(".strip i"),
      cue: intervals(".cue"),
      copy: intervals(".copy"),
      overflow: [
        ...root.querySelectorAll(
          ".stage, .strip, .row, .timing, .explanation, .outcome, figcaption",
        ),
      ].some((el) => el.scrollWidth > el.clientWidth),
    };
  });
  assert.deepEqual(geometry, {
    original: [0, 10, 20, 30],
    second: [0, 5, 15, 25, 32],
    lines: [5, 15, 25, 5, 15, 25],
    cue: [
      [onset, onset + 24],
      [onset, onset + 24],
    ],
    copy: [
      [onset + 12, onset + 24],
      [onset, onset + 12],
    ],
    overflow: false,
  });
}

export async function cuePlacement(browser: Browser) {
  for (const width of [320, 390, 1280]) {
    const touch = width === 390;
    const { page, errors, foreign } = await open(browser, cuePage, {
      width,
      touch,
      dark: touch,
      reducedMotion: width !== 1280,
    });
    const frame = page.locator("figure.frame", { hasText: cue.title });
    await frame.scrollIntoViewIfNeeded();
    const group = frame.getByRole("group", { name: "Silence before the cue" });
    await group.waitFor();
    await page.evaluate(() => document.fonts.ready);
    const before = group.getByRole("button", { name: "2 s before" });
    const after = group.getByRole("button", { name: "4 s before" });
    for (const button of [before, after]) {
      const box = await button.boundingBox();
      assert.ok(box && box.width >= 44 && box.height >= 44);
    }
    const selected = async (onset: 2 | 4) => {
      assert.equal(await before.getAttribute("aria-pressed"), String(onset === 2));
      assert.equal(await after.getAttribute("aria-pressed"), String(onset === 4));
      await checkDrawing(frame, onset);
    };
    await selected(2);
    if (touch) await after.tap();
    else {
      await before.focus();
      await page.keyboard.press("Tab");
      assert.ok(
        await after.evaluate(
          (el) => el.matches(":focus-visible") && getComputedStyle(el).outlineStyle !== "none",
        ),
      );
      for (const step of cue.states[1]!.steps) await take(frame, step);
      assert.ok(await after.evaluate((el) => document.activeElement === el));
    }
    await selected(4);
    if (touch) await before.tap();
    else {
      await page.keyboard.press("Shift+Tab");
      await page.keyboard.press("Space");
    }
    await selected(2);
    assert.deepEqual([...errors, ...foreign], []);
    await page.context().close();
  }
}

export async function cueWithoutScript(browser: Browser) {
  const { page, errors, foreign } = await open(browser, cuePage, {
    width: 320,
    javaScriptEnabled: false,
  });
  const frame = page.locator("figure.frame", { hasText: cue.title });
  assert.equal(await frame.getByRole("button").count(), 0);
  await checkDrawing(frame, 2);
  assert.deepEqual(await frame.locator("figcaption strong").allTextContents(), [
    "Figure 1.",
    "47 to 0",
    "0 to 53",
  ]);
  assert.deepEqual([...errors, ...foreign], []);
  await page.context().close();
}
