// The data of the paper's two figures, read at build time from the files that
// docs/publication/paper/figures/draw.py reads and writes. The series, the pooling and the
// labels follow that script, so the figures on the site and the committed SVGs show the same
// values.
import { readRepositoryFile } from "./markdown.ts";

const FRESH = "docs/experiments/data/0794-window-rules-figure.json";
const PUBLIC = "docs/publication/paper/figures/figure-1-bins.json";
const POINTS = "docs/publication/paper/figures/figure-2-points.json";

export const figureSources = { fresh: FRESH, public: PUBLIC, points: POINTS } as const;

interface FreshRow {
  edge: string;
  found: number;
  onset_in_window: number;
  plays: number;
  rule: string;
  seconds: number;
}

interface PublicBin {
  length_seconds: number;
  second: number;
  plays: number;
  found: Record<string, number>;
}

export interface PhaseRule {
  key: string;
  label: string;
  /** The class that gives the series its colour, dash and marker. */
  style: "three-window" | "second-search" | "shifted-decision" | "overlapping-window";
}

/** The four rules of Figure 1, in the script's order. */
export const phaseRules: PhaseRule[] = [
  { key: "L@240", label: "three-window, 240", style: "three-window" },
  { key: "L+S@240", label: "second search, 240", style: "second-search" },
  { key: "L2r@240", label: "shifted decision, 240", style: "shifted-decision" },
  { key: "V3@200", label: "overlapping-window, 200", style: "overlapping-window" },
];

export interface PhasePoint {
  /** The play's start within the first grid's 10 s window, in whole seconds. */
  second: number;
  found: number;
  plays: number;
}

export interface PhaseSeries {
  rule: PhaseRule;
  points: PhasePoint[];
}

export interface PhasePanel {
  material: "private" | "public";
  title: string;
  seconds: number;
  /** The fewest and the most plays in one second of phase. */
  playsPerSecond: [number, number];
  series: PhaseSeries[];
}

function pool(entries: Iterable<[number, number, number]>): PhasePoint[] {
  const bins = new Map<number, PhasePoint>();
  for (const [second, found, plays] of entries) {
    const bin = bins.get(second) ?? { second, found: 0, plays: 0 };
    bin.found += found;
    bin.plays += plays;
    bins.set(second, bin);
  }
  return [...bins.values()].sort((a, b) => a.second - b.second);
}

function panel(
  material: PhasePanel["material"],
  title: string,
  seconds: number,
  points: (rule: string) => PhasePoint[],
): PhasePanel {
  const series = phaseRules.map((rule) => ({ rule, points: points(rule.key) }));
  const counts = series.flatMap((entry) => entry.points.map((point) => point.plays));
  if (counts.length !== 10 * phaseRules.length) throw new Error(`${title}: a second has no plays`);
  return {
    material,
    title,
    seconds,
    playsPerSecond: [Math.min(...counts), Math.max(...counts)],
    series,
  };
}

function exactFields(value: object, fields: string[]) {
  if (Object.keys(value).length !== fields.length || fields.some((k) => !Object.hasOwn(value, k)))
    throw new Error("Unexpected phase fields");
}

export function publicBins(source: string): PublicBin[] {
  const data = JSON.parse(source) as { bins: PublicBin[] };
  exactFields(data, ["bins"]);
  const { bins } = data;
  if (!Array.isArray(bins) || bins.length !== 20) throw new Error("Expected 20 phase bins");
  const seen = new Set<string>();
  for (const bin of bins) {
    exactFields(bin, ["length_seconds", "second", "plays", "found"]);
    exactFields(
      bin.found,
      phaseRules.map((rule) => rule.key),
    );
    const { length_seconds, second, plays } = bin;
    const key = `${length_seconds}/${second}`;
    if (
      ![15, 20].includes(length_seconds) ||
      !Number.isInteger(second) ||
      second < 0 ||
      second > 9 ||
      !Number.isInteger(plays) ||
      plays < 1 ||
      seen.has(key)
    )
      throw new Error(`Invalid phase bin ${key}`);
    seen.add(key);
  }
  return bins;
}

/** Figure 1: plays found by the play's start within the window; cut and faded plays pooled. */
export function phasePanels(): PhasePanel[] {
  const fresh = (JSON.parse(readRepositoryFile(FRESH)) as { fresh: { rows: FreshRow[] } }).fresh
    .rows;
  const bins = publicBins(readRepositoryFile(PUBLIC));
  return [15, 20].flatMap((seconds) => [
    panel("private", "Private collection, new recordings", seconds, (rule) =>
      pool(
        fresh
          .filter((row) => row.rule === rule && row.seconds === seconds)
          .map((row) => [row.onset_in_window, row.found, row.plays]),
      ),
    ),
    panel("public", "Public (UnmixDB open half)", seconds, (rule) =>
      pool(
        bins
          .filter((bin) => bin.length_seconds === seconds)
          .map((bin) => {
            const found = bin.found[rule];
            if (found === undefined || !Number.isInteger(found) || found < 0 || found > bin.plays)
              throw new Error(`invalid count for ${rule}`);
            return [bin.second, found, bin.plays];
          }),
      ),
    ),
  ]);
}

export interface RiskPoint {
  rule: string;
  data_key: string;
  plays_found_of_4000: number;
  strongest_unresolved_without_name_link: number;
  threshold: number;
  margin: number;
}

/**
 * Figure 2: the points the script wrote beside its SVG. The plays found are summed again from
 * the fresh panel's rows, and the build stops when a point disagrees with them.
 */
export function riskPoints(): RiskPoint[] {
  const { points } = JSON.parse(readRepositoryFile(POINTS)) as { points: RiskPoint[] };
  const fresh = (JSON.parse(readRepositoryFile(FRESH)) as { fresh: { rows: FreshRow[] } }).fresh
    .rows;
  for (const point of points) {
    const found = fresh
      .filter((row) => row.rule === point.data_key && row.seconds >= 11 && row.seconds <= 25)
      .reduce((sum, row) => sum + row.found, 0);
    if (found !== point.plays_found_of_4000) {
      throw new Error(`${point.rule}: ${found} plays in the rows, ${point.plays_found_of_4000}`);
    }
    if (point.margin !== point.threshold - point.strongest_unresolved_without_name_link) {
      throw new Error(`${point.rule}: the margin is not the threshold minus the strongest file`);
    }
  }
  return points;
}
