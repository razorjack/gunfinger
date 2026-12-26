// The built site in Chromium, served from dist/ with no network: a request to any other host
// fails the run.
import { existsSync, statSync } from "node:fs";
import { resolve } from "node:path";
import { chromium, type Browser, type Page } from "playwright";

export const ORIGIN = "https://gunfinger.test";
const dist = resolve(import.meta.dirname, "..", "dist");

export interface Opened {
  page: Page;
  errors: string[];
  /** Requests that left the site. */
  foreign: string[];
}

export const launch = (): Promise<Browser> => chromium.launch();

export const open = async (
  browser: Browser,
  path: string,
  options: {
    width?: number;
    height?: number;
    dark?: boolean;
    reducedMotion?: boolean;
    touch?: boolean;
    javaScriptEnabled?: boolean;
  } = {},
): Promise<Opened> => {
  const context = await browser.newContext({
    viewport: { width: options.width ?? 1280, height: options.height ?? 900 },
    colorScheme: options.dark ? "dark" : "light",
    reducedMotion: options.reducedMotion ? "reduce" : "no-preference",
    deviceScaleFactor: 1,
    hasTouch: options.touch ?? false,
    javaScriptEnabled: options.javaScriptEnabled ?? true,
  });
  const page = await context.newPage();
  const errors: string[] = [];
  const foreign: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });
  await page.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (url.origin !== ORIGIN) {
      foreign.push(url.href);
      return route.abort();
    }
    let file = resolve(dist, "." + decodeURIComponent(url.pathname));
    if (existsSync(file) && statSync(file).isDirectory()) file = resolve(file, "index.html");
    if (!file.startsWith(dist) || !existsSync(file)) return route.fulfill({ status: 404 });
    return route.fulfill({ path: file });
  });
  await page.goto(ORIGIN + path);
  return { page, errors, foreign };
};
