// One screenshot of one page: node tests/shot.ts /path out.png [width] [dark] [selector]
import { launch, open } from "./browser.ts";

const [path = "/", out = "shot.png", width = "1280", mode = "light", selector] =
  process.argv.slice(2);
const browser = await launch();
try {
  const { page, errors } = await open(browser, path, {
    width: Number(width),
    dark: mode === "dark",
  });
  await page.waitForTimeout(1200);
  if (selector) await page.locator(selector).first().screenshot({ path: out });
  else if (process.env["CLIP"]) {
    // CLIP=y,height: one part of the full page.
    const [y = 0, height = 1000] = process.env["CLIP"].split(",").map(Number);
    await page.screenshot({
      path: out,
      fullPage: true,
      clip: { x: 0, y, width: Number(width), height },
    });
  } else await page.screenshot({ path: out, fullPage: true });
  if (errors.length) console.log("errors:", errors);
} finally {
  await browser.close();
}
