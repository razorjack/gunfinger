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
  second_pass: [number, number][];
}
interface Source {
  made: Record<string, string | number>;
  seconds: number;
  window_seconds: number;
  line_span_frames: number;
  tracks: { artist: string | null; title: string | null }[];
  detections: Detection[];
  weaker: {
    detections: number;
    files: number;
    strongest_hits: number;
    strongest_windows: number;
  };
  lines: [number, number, number, number, number][];
  other_lines: number[];
  windows: {
    window: number;
    start_seconds: number;
    rungs: {
      speed: number;
      pairs: number;
      hits: number;
      named: [number, number][];
      strongest_other: number;
    }[];
    shown: {
      speed: number;
      hits: [number, number, number, number][];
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
    // The search's detections below "possible", which no figure shows.
    weaker: {
      detections: mix.weaker.detections,
      files: mix.weaker.files,
      strongestHits: mix.weaker.strongest_hits,
      strongestWindows: mix.weaker.strongest_windows,
    },
    // Detections that are at least possible, and their files: an entry shows one file's.
    detections: mix.detections.length,
    detectedFiles: mix.tracks.length,
    entries: entries.map((entry, at) => {
      // An entry is drawn from one file throughout: the one with the most hits.
      const lines = new Map<number, number>();
      for (const [file, window, hits] of mix.lines)
        if (file === strongestFile[at]) lines.set(window, hits);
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
            // [window, hits] of each window the second pass counted.
            secondPass: d.second_pass,
          })),
        // [window, hits] of the file's strongest first-pass line in each window.
        lines: [...lines].sort((a, b) => a[0] - b[0]),
      };
    }),
    otherLines: mix.other_lines,
    windows: mix.windows.map((window) => {
      const best = window.shown[0]!;
      const named = mix.tracks.length;
      // `line`: the most hits of the file whose offsets agree; a line of the search from 3.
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
      // [mix seconds, file seconds, 1 when the hit is one of the file's agreeing hits].
      const hits: Record<number, [number, number, number][]> = {};
      for (const [seconds, file, fileSeconds, agrees] of best.hits)
        if (withHits.has(file)) (hits[file] ??= []).push([seconds, fileSeconds, agrees]);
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
            // [entry, line hits]: the line of the entry's file (the one with the most hits),
            // and the strongest line of any of its files.
            named: rung.named
              .filter(([file]) => file === strongestFile[entryOf[file]!])
              .map(([file, line]) => [entryOf[file]!, line] as [number, number]),
            namedAnyFile: [...byEntry],
            // The strongest line of a file without a detection that is at least possible.
            strongestOther: rung.strongest_other,
          };
        }),
        best: { speed: round(best.speed, 3), totalHits: best.hits.length, files, hits },
        // The second pass's count in this window for each entry it counted one for.
        secondPass: entries.flatMap((_, entry) =>
          mix.detections
            .filter((detection) => detection.track === strongestFile[entry])
            .flatMap((detection) => detection.second_pass)
            .filter(([counted]) => counted === window.window)
            .map(([, hits]) => ({ entry, hits })),
        ),
      };
    }),
  };
};

export type MixData = ReturnType<typeof mixData>;
export type MixWindow = MixData["windows"][number];
export type MixEntry = MixData["entries"][number];
