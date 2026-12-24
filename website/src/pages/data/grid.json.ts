// A 20 s play slid across the 10 s windows (docs/publication/figures/README.md, "Figure 2"):
// the true play's evidence at each phase, and the seen panel's shares by onset.
import type { APIRoute } from "astro";
import { jsonResponse, readDocsJson } from "../../lib/docs.ts";

import type { Selection } from "../../lib/grid.ts";

interface Found {
  hits: number;
  windows: number;
  confident: boolean;
}
interface Counted {
  window: number;
  hits: number;
}
interface Play {
  play_seconds: number;
  speed: number;
  true_asset: string;
  credits: Record<string, { page_url: string }>;
  phases: {
    phase: number;
    play_from_seconds: number;
    play_to_seconds: number;
    true_file: {
      first: Found | null;
      second: Found | null;
      first_evidence: {
        hit_seconds: number[];
        hit_deviations: number[];
        counted: Selection[];
        counted_replayed_at_5: Selection[];
      } | null;
      second_evidence: { counted: Counted[] } | null;
    };
  }[];
}
interface Index {
  window_seconds: number;
  query_seconds: number;
  note: string;
  population: {
    series: {
      rule: string;
      label: string;
      seconds: number;
      edge: string;
      points: { onset_second: number; plays: number; found: number; share: number }[];
    }[];
  };
}

const base = "publication/figures/data/fig2-grid/";

export const GET: APIRoute = () => {
  const index = readDocsJson<Index>(base + "index.json");
  const play = readDocsJson<Play>(base + "true-play.json");
  const { sources } = readDocsJson<{ sources: { page: string }[] }>(base + "credits.json");
  const pairs = (counted: Counted[] | undefined): [number, number][] =>
    (counted ?? []).map(({ window, hits }) => [window, hits]);
  return jsonResponse({
    windowSeconds: index.window_seconds,
    querySeconds: index.query_seconds,
    note: index.note,
    playSeconds: play.play_seconds,
    speed: play.speed,
    credits: Object.values(play.credits).map(({ page_url }) => {
      const credit = sources.find((source) => source.page === page_url);
      if (!credit) throw new Error(`Missing Figure 2 credit for ${page_url}`);
      return credit;
    }),
    phases: play.phases.map((phase) => ({
      phase: phase.phase,
      from: phase.play_from_seconds,
      to: phase.play_to_seconds,
      first: phase.true_file.first,
      second: phase.true_file.second,
      // Hit times in hundredths of a second of query time.
      hits: (phase.true_file.first_evidence?.hit_seconds ?? []).map((s) => Math.round(s * 100)),
      deviations: phase.true_file.first_evidence?.hit_deviations ?? [],
      counted: phase.true_file.first_evidence?.counted ?? [],
      shifted: phase.true_file.first_evidence?.counted_replayed_at_5 ?? [],
      secondCounted: pairs(phase.true_file.second_evidence?.counted),
    })),
    population: index.population.series.map((series) => ({
      rule: series.rule,
      label: series.label,
      seconds: series.seconds,
      edge: series.edge,
      points: series.points.map((p) => [p.onset_second, p.plays, p.found]),
    })),
  });
};
