import assert from "node:assert/strict";
import { join } from "node:path";
import type { Browser, Locator } from "playwright";
import { open } from "./browser.ts";

async function checkLinks(frame: Locator, touch: boolean) {
  const restore = frame.getByRole("button", { name: "Restore a line" });
  const winners = frame.getByRole("button", { name: "Winners only" });
  const counts = frame.locator(".metric b");
  assert.deepEqual(await counts.allTextContents(), ["425", "39", "43"]);
  if (touch) await restore.tap();
  else await restore.press("Enter");
  assert.equal(await restore.getAttribute("aria-pressed"), "true");
  assert.match(await frame.getByRole("status").innerText(), /Link at 0\.004/);
  assert.equal(await frame.locator(".winner").count(), 2);
  assert.equal(await frame.locator(".lines path").count(), 2);
  assert.deepEqual(await counts.allTextContents(), ["469", "46", "50"]);
  if (!touch) assert.ok(await restore.evaluate((b) => b === document.activeElement));
  await winners.press("Space");
  assert.equal(await frame.locator(".lines path").count(), 1);
  assert.deepEqual(await counts.allTextContents(), ["425", "39", "43"]);
}

async function checkWeights(frame: Locator, touch: boolean) {
  const scores = frame.locator(".scores b");
  const expect = async (...values: string[]) =>
    assert.deepEqual(await scores.allTextContents(), values);
  const slider = frame.getByRole("slider");
  const tie = frame.getByRole("button", { name: "Exact tie" });
  const observed = frame.getByRole("button", { name: /Observed/ });
  await expect("82.95%", "73.41%", "−9.55 pt");
  if (touch) await tie.tap();
  else await tie.press("Space");
  await expect("87.43%", "87.43%", "0.00 pt");
  assert.equal(await frame.locator(".plot i").count(), 2);
  for (const dot of await frame.locator(".plot i").all()) {
    assert.ok(
      await dot.evaluate((el) => {
        const dot = el.getBoundingClientRect();
        const axis = el.parentElement!.querySelector(".zero")!.getBoundingClientRect();
        return Math.abs(dot.y + dot.height / 2 - axis.y) < 1;
      }),
    );
  }
  await slider.press("End");
  await expect("66.60%", "22.20%", "−44.40 pt");
  await slider.press("Home");
  await expect("88.22%", "89.90%", "+1.68 pt");
  await slider.press("ArrowRight");
  assert.notEqual(await slider.getAttribute("aria-valuetext"), "0.00%");
  await observed.click();
  await frame.getByRole("checkbox").press("Space");
  assert.equal(await tie.count(), 0);
  await expect("84.83%", "72.72%", "−12.11 pt");
  await observed.click();
  await expect("84.43%", "71.63%", "−12.80 pt");
  assert.match(await frame.getByRole("status").innerText(), /536 of 2,062/);
  await frame.getByRole("button", { name: "None" }).click();
  await expect("90.69%", "88.99%", "−1.70 pt");
  await frame.getByRole("button", { name: "All", exact: true }).click();
  await expect("66.60%", "22.20%", "−44.40 pt");
}

export async function researchFigures(browser: Browser, directory?: string) {
  for (const [slug, short] of [
    ["search-timing", "links"],
    ["comparing-fingerprints", "weights"],
  ] as const) {
    for (const width of [320, 390, 1280])
      for (const dark of [false, true])
        for (const scripted of [true, false]) {
          const touch = width === 390;
          const { page, errors, foreign } = await open(browser, "/research/" + slug + "/", {
            width,
            height: 2000,
            dark,
            touch,
            reducedMotion: true,
            javaScriptEnabled: scripted,
          });
          const frame = page.locator("figure.frame");
          await frame.scrollIntoViewIfNeeded();
          if (scripted) await frame.getByRole("button").first().waitFor();
          await page.evaluate(() => document.fonts.ready);
          const capture = async (state: string) => {
            assert.ok(
              await frame.evaluate((f) => f.scrollWidth <= f.clientWidth),
              short + " " + width,
            );
            if (directory)
              await frame.screenshot({
                path: join(
                  directory,
                  short + "." + state + "." + width + "." + (dark ? "dark" : "light") + ".png",
                ),
              });
          };
          await capture(scripted ? "initial" : "static");
          if (!scripted) {
            assert.equal(await frame.getByRole("button").count(), 0);
            if (short === "links") {
              assert.deepEqual(await frame.locator(".metric b").allTextContents(), [
                "425",
                "39",
                "43",
              ]);
              assert.match(
                await frame.innerText(),
                /469 clean answers, 46 affected reports and 50 wrong names/,
              );
            } else {
              assert.deepEqual(await frame.locator("tbody tr").allTextContents(), [
                "0.00%88.22%89.90%+1.68",
                "3.65%87.43%87.43%0.00",
                "5.00%87.14%86.52%−0.62",
                "10.00%86.06%83.13%−2.93",
                "24.36%82.95%73.41%−9.55",
                "100.00%66.60%22.20%−44.40",
              ]);
            }
          } else if (short === "links") {
            await checkLinks(frame, touch);
            await frame.getByRole("button", { name: "Restore a line" }).click();
            await capture("restored");
          } else {
            await checkWeights(frame, touch);
            await frame.getByRole("button", { name: "None" }).click();
            await capture("omitted");
            await frame.getByRole("checkbox").uncheck();
            await frame.getByRole("button", { name: "Exact tie" }).click();
            await capture("tie");
          }
          assert.deepEqual([...errors, ...foreign], []);
          await page.context().close();
        }
  }
}
