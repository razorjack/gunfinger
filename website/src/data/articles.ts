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
    /** Which draft this is, for example "Third draft". */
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
      "Of 476 short plays recovered by searching again, 469 could be recovered by counting the original hits in different windows. We compare that decision with pooling evidence across windows and test the risk of naming a related version.",
    source: "docs/publication/paper/draft.md",
    contents: true,
    draft: {
      version: "Third draft",
      weak: [
        "We measured the gain on generated plays. Its size in real mixes is unknown.",
        "We looked for errors on shared passages in an exploratory test that reused recordings.",
        "Two files with different names can still share audio. We haven’t classified every match by ear.",
      ],
    },
  },
  {
    slug: "findings",
    kind: "notes",
    status: "draft",
    date: "2026-12-20",
    summary:
      "A DJ plays a record for 15 seconds. Will it make the tracklist? See why the start time matters, where the search can go wrong and how to repeat the test with public audio.",
    source: "docs/publication/findings.md",
    contents: false,
    draft: {
      version: "Written from the paper's third draft",
      weak: [
        "We generated the short plays. Testing a DJ’s own cuts needs start and end times measured independently.",
        "We don’t know how often shared samples cause a wrong name in practice.",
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
