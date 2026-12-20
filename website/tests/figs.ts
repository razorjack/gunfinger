// Screenshots of each figure of a page: node tests/figs.ts /path outprefix [width] [dark]
import { launch, open } from "./browser.ts";

const [path = "/", out = "fig", width = "1280", mode = "light"] = process.argv.slice(2);
const browser = await launch();
try {
  const { page, errors } = await open(browser, path, {
    width: Number(width),
    dark: mode === "dark",
  });
  const height = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < height; y += 600) {
    await page.mouse.wheel(0, 600);
    await page.waitForTimeout(150);
  }
  await page.waitForTimeout(1500);
  const figures = page.locator("figure.frame");
  const only = process.env["ONLY"]?.split(",").map(Number);
  for (let at = 0; at < (await figures.count()); at++) {
    if (only && !only.includes(at)) continue;
    await figures.nth(at).scrollIntoViewIfNeeded();
    await page.waitForTimeout(300);
    await figures.nth(at).screenshot({ path: `${out}-${at}.png` });
  }
  if (errors.length) console.log("errors:", errors);
} finally {
  await browser.close();
}
