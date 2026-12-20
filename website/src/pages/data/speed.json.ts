// What the ladder computes for the excerpt at each playback of `figure-data speed`
// (docs/publication/figures/README.md, "Figure 1"), without the second engine's part.
import type { APIRoute } from "astro";
import { jsonResponse, readDocsJson } from "../../lib/docs.ts";

interface Listed {
  name: string;
  playback: string;
  speed: number;
  damage: string;
  file: string;
}
interface Rung {
  playback: string;
  speed: number;
  pairs: number;
  hash_hits: number;
  aligned: number;
  line_hits: number;
}
interface Condition {
  ladder: {
    query_peaks: number;
    best_rung: number;
    rungs: Rung[];
    pairs_kept_best_rung: string;
    pairs_kept_native_rung: string;
    peaks_kept: string;
    detection: { playback: string; speed: number; hits: number; windows: number } | null;
  };
}

const ones = (bits: string): number => bits.split("1").length - 1;
/** A string of 0 and 1 as hexadecimal digits, four bits each, the first bit highest. */
const hex = (bits: string): string => {
  let out = "";
  for (let at = 0; at < bits.length; at += 4)
    out += Number.parseInt(bits.slice(at, at + 4).padEnd(4, "0"), 2).toString(16);
  return out;
};

export const GET: APIRoute = () => {
  const base = "publication/figures/data/fig1-speed/";
  const listed = readDocsJson<Listed[]>(base + "conditions.json");
  let rungs: { playback: string; speed: number }[] = [];
  const conditions = listed.map(({ name, playback, speed, damage, file }) => {
    const { ladder } = readDocsJson<Condition>(base + file);
    rungs = ladder.rungs.map((rung) => ({
      playback: rung.playback,
      speed: Math.round(rung.speed * 1000) / 1000,
    }));
    const detection = ladder.detection;
    return {
      name,
      playback,
      speed,
      damage,
      queryPeaks: ladder.query_peaks,
      bestRung: ladder.best_rung,
      // [query pairs, hashes the index holds, of those at the alignment, hits on lines]
      rungs: ladder.rungs.map((rung) => [rung.pairs, rung.hash_hits, rung.aligned, rung.line_hits]),
      peaksKept: hex(ladder.peaks_kept),
      peaksKeptCount: ones(ladder.peaks_kept),
      pairsKeptBest: ones(ladder.pairs_kept_best_rung),
      pairsKeptNative: ones(ladder.pairs_kept_native_rung),
      detection: detection && {
        playback: detection.playback,
        speed: detection.speed,
        hits: detection.hits,
        windows: detection.windows,
      },
    };
  });
  return jsonResponse({ rungs, conditions });
};
