// Build-time access to the repository's documents: the site is built from them, not from copies.
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

/** `website/` is the working directory of every build and check. */
export const docsPath = (relative: string): string =>
  resolve(process.cwd(), "..", "docs", relative);

export const readDocsText = (relative: string): string => readFileSync(docsPath(relative), "utf8");

export const readDocsJson = <T>(relative: string): T => JSON.parse(readDocsText(relative)) as T;

export const jsonResponse = (value: unknown): Response =>
  new Response(JSON.stringify(value), { headers: { "Content-Type": "application/json" } });
