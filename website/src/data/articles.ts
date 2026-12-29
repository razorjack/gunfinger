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
    /** Which draft this is, for example "Seventh draft". */
    version: string;
    /** What is still weak, one sentence each. */
    weak: string[];
  };
}

const entries: ArticleEntry[] = [
  {
    slug: "which-record-played",
    kind: "notes",
    status: "draft",
    date: "2026-12-29",
    summary:
      "Play an edit or mix its parts on separate decks. The samples can be identical. See why one wrong recording passed at seven speeds and what happens when more versions enter the search.",
    source: "docs/publication/paper/which-record-played.md",
    contents: true,
    draft: {
      version: "Research note",
      weak: [
        "We constructed the plays from previously studied recordings.",
        "We couldn’t verify which layers differed or test a paired score on independent families.",
      ],
    },
  },
  {
    slug: "short-plays-and-window-placement",
    kind: "paper",
    status: "draft",
    date: "2026-12-27",
    summary:
      "A five-second recount recovered 94 of 96 gains from searching again, then 631 of 691 on new mixes of the same recordings. See how often both starts of the same blend passed.",
    source: "docs/publication/paper/draft.md",
    contents: true,
    draft: {
      version: "Seventh draft",
      weak: [
        "We measured the gain on generated plays. Its size in real mixes is unknown.",
        "The music in the shared-passage panels came from families already used for calibration.",
        "The counts use the original scoring labels. Later listening found both missed copies and wrong versions.",
      ],
    },
  },
  {
    slug: "comparing-fingerprints",
    kind: "paper",
    status: "draft",
    date: "2026-12-27",
    summary:
      "On one set of 30-second excerpts, triplets found more music at the usual thresholds. Change the share of interruptions to see when the ranking reverses at the historical thresholds.",
    source: "docs/publication/paper/engines.md",
    contents: true,
    draft: {
      version: "Revised standalone draft",
      weak: [
        "Both comparisons reuse recordings we had scored before.",
        "The result depends on how we classify related versions and how often each test condition occurs.",
      ],
    },
  },
  {
    slug: "findings",
    kind: "notes",
    status: "draft",
    date: "2026-12-27",
    summary:
      "Why can a track with hundreds of matching hits be missing from the list? Move the windows, follow the count and try the test on public recordings.",
    source: "docs/publication/findings.md",
    contents: false,
    draft: {
      version: "Written from the paper’s seventh draft",
      weak: [
        "We generated the short plays. Testing a DJ’s own cuts needs start and end times measured independently.",
        "We don’t know how often shared samples cause a wrong name in practice.",
      ],
    },
  },
  {
    slug: "shared-passages",
    kind: "notes",
    status: "draft",
    date: "2026-12-27",
    summary:
      "Move two seconds of silence from after a cue to before it. See why the tracklist can gain or lose an unplayed file while keeping the right one.",
    source: "docs/publication/paper/shared-passages.md",
    contents: true,
    draft: {
      version: "Research note",
      weak: [
        "The synthetic cues tell us exactly what the files share. We don’t know how often real records cause the same errors.",
        "The listening checks qualify the original counts. The scores still use the original labels.",
      ],
    },
  },
  {
    slug: "search-timing",
    kind: "notes",
    status: "draft",
    date: "2026-12-27",
    summary:
      "Start the same cue one window later and the record can disappear. Try keeping a weaker match and see how often an unplayed file gained a place on the list.",
    source: "docs/publication/paper/search-timing.md",
    contents: true,
    draft: {
      version: "Research note",
      weak: [
        "We reused synthetic sounds. These tests can’t tell us how often a delay changes a real tracklist.",
      ],
    },
  },
  {
    slug: "window-study-methods",
    kind: "notes",
    status: "draft",
    date: "2026-12-27",
    summary:
      "Follow a match from peaks to a confidence decision. Compare the original and corrected searches, paired starts and uncertainty.",
    source: "docs/publication/paper/methods.md",
    contents: true,
    draft: {
      version: "Supplement to the seventh draft",
      weak: [
        "Both public studies use the same recordings. Each target appears in several queries.",
        "The public recipe needs a compatible checkout. The private evidence remains withheld.",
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

/** "2026-12-26" as "26 December 2026". */
export function formatDate(iso: string): string {
  return new Date(`${iso}T00:00:00Z`).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  });
}
