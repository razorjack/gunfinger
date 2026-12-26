// Renders the repository's Markdown documents (the paper, the findings, the recipe) at build time.
// The documents stay where they are under docs/; nothing is copied into the site.
import { existsSync, readFileSync, statSync } from "node:fs";
import path from "node:path";
import { createSatteriMarkdownProcessor } from "@astrojs/markdown-satteri";
import { site } from "../data/site.ts";

function findRepositoryRoot(): string {
  let directory = process.cwd();
  for (;;) {
    if (existsSync(path.join(directory, "docs", "publication"))) return directory;
    const parent = path.dirname(directory);
    if (parent === directory) {
      throw new Error("docs/publication not found above the working directory");
    }
    directory = parent;
  }
}

export const repositoryRoot = findRepositoryRoot();

/** The absolute path of a file given by its path from the repository's root. */
export function repositoryPath(relative: string): string {
  return path.join(repositoryRoot, relative);
}

export function readRepositoryFile(relative: string): string {
  return readFileSync(repositoryPath(relative), "utf8");
}

/** A path of the repository as a link to the file or folder on GitHub. */
export function repositoryLink(relative: string): string {
  const isDirectory = statSync(repositoryPath(relative)).isDirectory();
  const clean = relative.replace(/\/$/, "");
  return `${site.repository}/${isDirectory ? "tree" : "blob"}/master/${clean}`;
}

/**
 * Removes every HTML comment. The documents' comments hold source notes for the project's own
 * checks (experiment numbers, internal names) and must not reach the built pages.
 */
export function stripComments(markdown: string): string {
  const stripped = markdown.replace(/<!--[\s\S]*?-->/g, "");
  if (stripped.includes("<!--")) throw new Error("an HTML comment is not closed");
  return stripped;
}

/** Takes the document's `# ` heading out of the text. */
export function splitTitle(markdown: string): { title: string; body: string } {
  const match = /^# +(.+?) *$/m.exec(markdown);
  if (!match || match[1] === undefined) throw new Error("the document has no `# ` heading");
  const body = markdown.slice(0, match.index) + markdown.slice(match.index + match[0].length);
  return { title: match[1], body };
}

/** The text of one `## ` section, without its heading, up to the next heading of that depth. */
export function extractSection(markdown: string, heading: string): string {
  const lines = markdown.split("\n");
  const start = lines.findIndex((line) => line.trim() === `## ${heading}`);
  if (start < 0) throw new Error(`no section "${heading}"`);
  let end = lines.findIndex((line, index) => index > start && /^## /.test(line));
  if (end < 0) end = lines.length;
  return lines.slice(start + 1, end).join("\n");
}

export interface Heading {
  depth: number;
  slug: string;
  text: string;
}

export interface FigureSlot {
  kind: "figure";
  /** The image's path as the document writes it, for example `figures/figure-1-phase.svg`. */
  source: string;
  label: string;
  /** The caption paragraph that follows the image in the document, rendered. */
  caption: string;
}

export type Part = { kind: "html"; html: string } | FigureSlot;

export interface Rendered {
  parts: Part[];
  headings: Heading[];
}

export interface RenderOptions {
  /** The document's path from the repository's root; relative paths in its text resolve here. */
  source: string;
  /** Paths that have a page on this site, by their path from the repository's root. */
  sitePages?: Record<string, string>;
  /** A prefix for heading ids, when two documents share a page. */
  idPrefix?: string;
}

const processor = await createSatteriMarkdownProcessor({
  syntaxHighlight: false,
  // The documents' punctuation is printed as written.
  features: { smartPunctuation: false },
});

async function toHtml(markdown: string): Promise<{ html: string; headings: Heading[] }> {
  const result = await processor.render(markdown);
  return { html: result.code, headings: result.metadata.headings };
}

function escapeAttribute(text: string): string {
  return text.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");
}

function stripTags(html: string): string {
  return html.replace(/<[^>]+>/g, "");
}

/** Tables scroll inside their own box, and cells take the alignment the shared styles read. */
function wrapTables(html: string): string {
  const aligned = html.replace(/<(t[dh]) style="text-align: ?(right|center)">/g, '<$1 align="$2">');
  return aligned.replace(
    /(?:<p>(<strong>Table (S?\d+)\.<\/strong>.*?)<\/p>\s*)?<table>([\s\S]*?)<\/table>/g,
    (_all, caption: string | undefined, number: string | undefined, cells: string) => {
      if (!caption) {
        return `<div class="table" tabindex="0" role="group" aria-label="Table"><table>${cells}</table></div>`;
      }
      const id = `table-${number}`;
      // Numbered tables use an unaligned first column for row labels.
      const rows = cells.replace(/<tr>\s*<td>(.*?)<\/td>/g, '<tr><th scope="row">$1</th>');
      return `<p id="${id}">${caption}</p><div class="table" tabindex="0" role="group" aria-labelledby="${id}"><table aria-labelledby="${id}">${rows}</table></div>`;
    },
  );
}

function anchorHeadings(html: string, prefix: string): string {
  return html.replace(
    /<h([2-4]) id="([^"]+)">([\s\S]*?)<\/h\1>/g,
    (_all, depth: string, id: string, inner: string) => {
      const label = escapeAttribute(`Link to the section "${stripTags(inner)}"`);
      return `<h${depth} id="${prefix}${id}">${inner} <a class="heading-anchor" href="#${prefix}${id}" aria-label="${label}">#</a></h${depth}>`;
    },
  );
}

/** A path named in `code` becomes a link when the file exists: to its page here, or to GitHub. */
function linkPaths(html: string, options: RenderOptions): string {
  const directory = path.posix.dirname(options.source);
  return html.replace(/(?<!<pre>)<code>([\w./-]+)<\/code>/g, (all, text: string) => {
    if (!text.includes("/") && !/\.\w+$/.test(text)) return all;
    const fromRoot = /^(docs|scripts|crates)\//.test(text) ? text : null;
    const fromHere = path.posix.normalize(path.posix.join(directory, text));
    for (const candidate of [fromRoot, fromHere]) {
      if (candidate === null || candidate.startsWith("..")) continue;
      const page = options.sitePages?.[candidate];
      if (page !== undefined) return `<a href="${page}">${all}</a>`;
      if (existsSync(repositoryPath(candidate))) {
        return `<a href="${repositoryLink(candidate)}">${all}</a>`;
      }
    }
    return all;
  });
}

/**
 * A paragraph of the form "**How sure:** ... **Rerun it:** ..." becomes a list of two terms, so
 * that a reader can scan for them. The words stay as written.
 */
function markAssessments(html: string): string {
  const text = "((?:(?!</p>)[\\s\\S])*?)";
  const paragraph = new RegExp(
    `<p><strong>How sure:</strong>${text}<strong>Rerun it:</strong>${text}</p>`,
    "g",
  );
  return html.replace(
    paragraph,
    (_all, sure: string, rerun: string) =>
      `<dl class="assessment"><div><dt>How sure:</dt><dd>${sure.trim()}</dd></div>` +
      `<div><dt>Rerun it:</dt><dd>${rerun.trim()}</dd></div></dl>`,
  );
}

function finish(html: string, options: RenderOptions): string {
  if (html.includes("<!--")) throw new Error(`${options.source}: a comment reached the output`);
  const anchored = anchorHeadings(wrapTables(html), options.idPrefix ?? "");
  return markAssessments(linkPaths(anchored, options));
}

const IMAGE = /^!\[([^\]]*)\]\(([^)\s]+)\)[ \t]*$/;

/**
 * Renders a document's body. An image on its own line is not embedded: it becomes a figure slot
 * with the caption paragraph that follows it, and the page draws the figure from its data.
 */
export async function renderMarkdown(markdown: string, options: RenderOptions): Promise<Rendered> {
  const blocks = stripComments(markdown).split(/\n{2,}/);
  const slots: FigureSlot[] = [];
  const kept: string[] = [];
  for (let index = 0; index < blocks.length; index += 1) {
    const block = blocks[index] ?? "";
    const image = IMAGE.exec(block.trim());
    if (!image) {
      kept.push(block);
      continue;
    }
    let caption = "";
    const next = blocks[index + 1];
    if (next !== undefined && /^\*\*Figure \d+\.\*\*/.test(next)) {
      caption = finish((await toHtml(next)).html, options);
      index += 1;
    }
    kept.push(`FIGURE-SLOT-${slots.length}`);
    slots.push({ kind: "figure", label: image[1] ?? "", source: image[2] ?? "", caption });
  }

  const { html, headings } = await toHtml(kept.join("\n\n"));
  const parts: Part[] = [];
  const pieces = finish(html, options).split(/<p>FIGURE-SLOT-(\d+)<\/p>/);
  pieces.forEach((piece, index) => {
    if (index % 2 === 0) {
      if (piece.trim() !== "") parts.push({ kind: "html", html: piece });
    } else {
      const slot = slots[Number(piece)];
      if (slot === undefined) throw new Error(`${options.source}: figure slot ${piece} is missing`);
      parts.push(slot);
    }
  });
  const prefix = options.idPrefix ?? "";
  return {
    parts,
    headings: headings.map((heading) => ({ ...heading, slug: prefix + heading.slug })),
  };
}

/** Renders a document that holds no figures and returns its HTML in one piece. */
export async function renderMarkdownHtml(
  markdown: string,
  options: RenderOptions,
): Promise<string> {
  const { parts } = await renderMarkdown(markdown, options);
  return parts
    .map((part) => {
      if (part.kind !== "html") throw new Error(`${options.source}: an unexpected figure`);
      return part.html;
    })
    .join("");
}
