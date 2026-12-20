// The Stakka & Skynet Knowledge Magazine mix searched against the corpus library, as
// `gunfinger-eval figure-data mix` wrote it (docs/publication/figures/README.md, "Figure 4"),
// arranged by tracklist entry. Only the mix's own found tracks are named; every other file of
// the library is a number.
import { readDocsJson, readDocsText } from "./docs.ts";

interface Detection {
  track: number;
  level: string;
  start_seconds: number;
  end_seconds: number;
  track_start_seconds: number;
  track_end_seconds: number;
  speed: number;
  playback: string;
  hits: number;
  windows: number;
}
interface Source {
  made: Record<string, string | number>;
  seconds: number;
  window_seconds: number;
  line_span_frames: number;
  tracks: { artist: string | null; title: string | null }[];
  detections: Detection[];
  lines: [number, number, number, number, number][];
  other_lines: number[];
  windows: {
    window: number;
    start_seconds: number;
    fitted: {
      track: number;
      speed: number;
      pairs: number;
      hits: [number, number][];
      line_hits: number;
      line_offset_seconds: number;
    }[];
    rungs: {
      speed: number;
      pairs: number;
      hits: number;
      named: [number, number][];
      strongest_other: number;
    }[];
    shown: {
      speed: number;
      hits: [number, number, number][];
      files: [number, number, number, number][];
    }[];
  }[];
}

const base = "publication/figures/data/fig4-mix/";
const OTHER_FILES_WITH_HITS = 8;

export const mixData = () => {
  const mix = readDocsJson<Source>(base + "mix.json");
  const tracklist = readDocsText(base + "tracklist.txt");

  // The tracklist's lines: " 7.   25:20  Kraken+Arkane - Dominion  (also: KRAKEN - dominion)".
  const listed = tracklist
    .split("\n")
    .map((line) =>
      /^\s*(\d+)\.\s+(\S+)\s+(.*?)(?:\s+\((also|titles disagree): (.*)\))?$/.exec(line),
    )
    .filter((match) => match !== null)
    .map((match) => ({
      position: Number(match[1]),
      start: match[2]!,
      name: match[3]!.trim(),
      also: match[5] ?? null,
    }));
  const nameOf = ({ artist, title }: Source["tracks"][number]): string[] => [
    `${artist} - ${title}`,
    `${title}`,
  ];
  // A file belongs to the entry that prints its name; a file without one (a possible match)
  // gets an entry of its own after the tracklist's.
  const entries = listed.map((entry) => ({ ...entry, level: "confident", files: [] as number[] }));
  const entryOf = mix.tracks.map((track, file) => {
    const names = nameOf(track);
    let at = entries.findIndex(
      (entry) => names.includes(entry.name) || (entry.also !== null && names.includes(entry.also)),
    );
    if (at < 0) {
      at = entries.length;
      entries.push({
        position: 0,
        start: "",
        name: names[0]!,
        also: null,
        level: "possible",
        files: [],
      });
    }
    entries[at]!.files.push(file);
    return at;
  });

  const strongestFile = entries.map(({ files }) => {
    const hits = (file: number): number =>
      Math.max(...mix.detections.filter((d) => d.track === file).map((d) => d.hits));
    return files.reduce((best, file) => (hits(file) > hits(best) ? file : best));
  });
  const round = (value: number, digits: number): number => Number(value.toFixed(digits));

  return {
    made: {
      libraryFiles: mix.made["library_files"],
      libraryPostings: mix.made["library_postings"],
      profile: mix.made["ladder_profile"],
      hashDesign: mix.made["ladder_hash_design"],
      searchDesign: mix.made["ladder_search_design"],
    },
    seconds: round(mix.seconds, 2),
    windowSeconds: mix.window_seconds,
    tracklist,
    entries: entries.map((entry, at) => {
      const lines = new Map<number, number>();
      for (const [file, window, hits] of mix.lines)
        if (entryOf[file] === at) lines.set(window, Math.max(lines.get(window) ?? 0, hits));
      return {
        position: entry.position,
        start: entry.start,
        name: entry.name,
        also: entry.also,
        level: entry.level,
        files: entry.files.length,
        detections: mix.detections
          .filter((detection) => detection.track === strongestFile[at])
          .map((d) => ({
            start: round(d.start_seconds, 1),
            end: round(d.end_seconds, 1),
            trackStart: round(d.track_start_seconds, 1),
            trackEnd: round(d.track_end_seconds, 1),
            speed: round(d.speed, 4),
            hits: d.hits,
            windows: d.windows,
            level: d.level,
          })),
        // [window, hits] of the strongest first-pass line of any of its files.
        lines: [...lines].sort((a, b) => a[0] - b[0]),
      };
    }),
    otherLines: mix.other_lines,
    windows: mix.windows.map((window) => {
      const best = window.shown[0]!;
      const named = mix.tracks.length;
      const files = best.files
        .map(([file, hits, line, offset]) => ({
          file,
          hits,
          line,
          offset,
          entry: file < named ? entryOf[file]! : -1,
        }))
        .sort((a, b) => b.line - a.line || b.hits - a.hits);
      const others = files
        .filter((file) => file.entry < 0)
        .sort((a, b) => b.hits - a.hits)
        .slice(0, OTHER_FILES_WITH_HITS)
        .map(({ file }) => file);
      const withHits = new Set([
        ...files.filter((file) => file.entry >= 0 && file.line >= 3).map(({ file }) => file),
        ...others,
      ]);
      const hits: Record<number, [number, number][]> = {};
      for (const [seconds, file, fileSeconds] of best.hits)
        if (withHits.has(file)) (hits[file] ??= []).push([seconds, fileSeconds]);
      return {
        window: window.window,
        startSeconds: window.start_seconds,
        rungs: window.rungs.map((rung) => {
          const byEntry = new Map<number, number>();
          for (const [file, line] of rung.named)
            byEntry.set(entryOf[file]!, Math.max(byEntry.get(entryOf[file]!) ?? 0, line));
          return {
            speed: round(rung.speed, 3),
            pairs: rung.pairs,
            hits: rung.hits,
            named: [...byEntry],
            strongestOther: rung.strongest_other,
          };
        }),
        best: { speed: round(best.speed, 3), totalHits: best.hits.length, files, hits },
        fitted: window.fitted
          .filter((fitted) => fitted.track === strongestFile[entryOf[fitted.track]!])
          .map((fitted) => ({
            entry: entryOf[fitted.track]!,
            speed: round(fitted.speed, 4),
            pairs: fitted.pairs,
            hits: fitted.hits,
            lineHits: fitted.line_hits,
            lineOffset: fitted.line_offset_seconds,
          })),
      };
    }),
  };
};

export type MixData = ReturnType<typeof mixData>;
export type MixWindow = MixData["windows"][number];
export type MixEntry = MixData["entries"][number];
