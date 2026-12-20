// The research section's articles. One entry per article: the index, the start page and every
// other list read this file, so a new article is one more entry here and one page under
// src/pages/research/. Titles are not written here; they come from each document's `# ` heading.
// Build-time only: this module reads docs/ from disk.
import { readRepositoryFile, splitTitle, stripComments } from "../lib/markdown.ts";

export type ArticleStatus = "draft" | "published";

interface ArticleEntry {
  /** The page is /research/<slug>/. */
  slug: string;
  kind: "paper" | "notes";
  status: ArticleStatus;
  /** The date of the version on the site, ISO 8601. */
  date: string;
  /** One paragraph for lists. */
  summary: string;
  /** The Markdown document the page is built from, by its path from the repository's root. */
  source: string;
  /** Whether the page shows a table of contents. */
  contents: boolean;
  /** Required while the status is "draft": what the draft marks on the page say. */
  draft?: {
    /** Which draft this is, for example "Second draft". */
    version: string;
    /** What is still weak, one sentence each. */
    weak: string[];
  };
}

const entries: ArticleEntry[] = [
  {
    slug: "short-plays-and-window-placement",
    kind: "paper",
    status: "draft",
    date: "2026-12-20",
    summary:
      "An identifier that counts matching hits in fixed windows of 10 s loses most of its missed short plays to where the windows fall. A second decision on the same hits makes most of the rescues of a second search, and window rules matched on one count of errors turn out not to carry equal risk elsewhere.",
    source: "docs/publication/paper/draft.md",
    contents: true,
    draft: {
      version: "Second draft",
      weak: [
        "Every short play in the main results is generated; whether the effect matters in real mixes is not shown.",
        "The errors on short shared passages come from an exploratory test on panels we had already used.",
        "The class of wrong names without a name link is a rule on file names; a blind listening sample is prepared but not yet answered.",
        "Three sources of the related work are not yet checked against the originals.",
      ],
    },
  },
  {
    slug: "findings",
    kind: "notes",
    status: "draft",
    date: "2026-12-20",
    summary:
      "The paper's findings in plain language, for a reader who knows DJ mixes and audio fingerprints and nothing about this project. Each finding states how sure we are (registered, public or exploratory) and how to rerun it.",
    source: "docs/publication/findings.md",
    contents: false,
    draft: {
      version: "Written from the paper's second draft",
      weak: [
        "Every number comes from the paper's second draft and changes with it.",
        "Every short play is generated; real mixes with short plays marked by ear are still needed.",
        "The errors on short shared passages are exploratory.",
      ],
    },
  },
];

export interface Article extends ArticleEntry {
  title: string;
  href: string;
  isDraft: boolean;
}

/** The page of the paper's open questions; every draft mark links to it. */
export const openQuestions = {
  href: "/research/short-plays-and-window-placement/open-questions/",
  source: "docs/publication/paper/open-questions.md",
} as const;

export const kindLabels: Record<ArticleEntry["kind"], string> = {
  paper: "Paper",
  notes: "Notes",
};

/** Every article, newest first, with its title, its address and whether it is a draft. */
export const articles: Article[] = entries
  .map((entry) => {
    if (entry.status === "draft" && entry.draft === undefined) {
      throw new Error(`${entry.slug}: a draft needs its draft notes`);
    }
    const { title } = splitTitle(stripComments(readRepositoryFile(entry.source)));
    return {
      ...entry,
      title,
      href: `/research/${entry.slug}/`,
      isDraft: entry.status === "draft",
    };
  })
  .sort((a, b) => b.date.localeCompare(a.date));

export function article(slug: string): Article {
  const found = articles.find((entry) => entry.slug === slug);
  if (!found) throw new Error(`no article "${slug}"`);
  return found;
}

/** "2026-12-20" as "20 December 2026". */
export function formatDate(iso: string): string {
  return new Date(`${iso}T00:00:00Z`).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  });
}
