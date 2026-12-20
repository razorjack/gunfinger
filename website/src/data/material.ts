// What is published along with the articles, and where the material page reads it from.
// Build-time only: this module reads docs/ from disk.
import { createHash } from "node:crypto";
import { readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";
import { repositoryPath } from "../lib/markdown.ts";
import { site } from "./site.ts";

/**
 * THE SWITCH for the three data files of the evidence bundle's public part
 * (`material.jsonl`, `opportunity.jsonl.gz`, `evidence.jsonl.gz`).
 *
 * The open conflict: the three files are computed from UnmixDB, which is listed under
 * CC BY-NC-ND. Whether evidence computed from its audio counts as a derivative work, which a
 * no-derivatives licence does not allow sharing, is not settled. Until it is, this stays `false`.
 *
 * `false` (the committed state): the material page shows the manifest, the digests and the
 * recipe that regenerates the files, says that the files are not published yet, and links to
 * none of them.
 * `true`: the page shows a download link for each file, with its size and digest, under
 * `UNMIXDB_EVIDENCE_BASE_URL`. Upload the files there first; the site itself never holds them.
 */
export const PUBLISH_UNMIXDB_EVIDENCE = false;

/**
 * Where the three files are served from once the switch is on. Recommended: the assets of one
 * GitHub release of the repository (the files are immutable there and the repository does not
 * grow; about 9.7 MB). The alternative is to serve them from the site, which adds about 9.7 MB
 * to the repository for good; then point this at a path of the site.
 */
export const UNMIXDB_EVIDENCE_BASE_URL = `${site.repository}/releases/download/evidence-2026-12-20-b-public/`;

/** The public part of the evidence bundle; only its manifest is in the repository. */
export const bundle = {
  name: "2026-12-20-b-public",
  manifest: "docs/publication/release/2026-12-20-b-public/manifest.json",
  schemaDocument: "docs/publication/evidence-schema.md",
  checkProgram: "scripts/analysis/evidence_bundle.py",
} as const;

interface ManifestTable {
  bytes: number;
  file: string;
  rows: number;
  sha256: string;
}

interface Manifest {
  schema: string;
  tables: Record<string, ManifestTable>;
  runs: Record<string, Record<string, number>>;
  floors: Record<string, Record<string, number>>;
  configs: Record<string, { engine: string; grid_offset_seconds: number; meaning: string }>;
}

export interface BundleFile {
  file: string;
  /** Null for the manifest, which is not a table. */
  rows: number | null;
  bytes: number;
  sha256: string;
  /** Null while the file is not published. */
  href: string | null;
}

export function readBundle() {
  const manifestBytes = readFileSync(repositoryPath(bundle.manifest));
  const manifest = JSON.parse(manifestBytes.toString("utf8")) as Manifest;
  const manifestFile: BundleFile = {
    file: "manifest.json",
    rows: null,
    bytes: manifestBytes.length,
    sha256: createHash("sha256").update(manifestBytes).digest("hex"),
    href: null,
  };
  const tables: BundleFile[] = ["material", "opportunity", "evidence"].map((name) => {
    const table = manifest.tables[name];
    if (table === undefined) throw new Error(`the manifest has no table "${name}"`);
    return {
      file: table.file,
      rows: table.rows,
      bytes: table.bytes,
      sha256: table.sha256,
      href: PUBLISH_UNMIXDB_EVIDENCE ? UNMIXDB_EVIDENCE_BASE_URL + table.file : null,
    };
  });
  const runs = Object.entries(manifest.runs).flatMap(([run, configs]) =>
    Object.entries(configs).map(([config, queries]) => {
      const floor = manifest.floors[run]?.[config];
      const meaning = manifest.configs[config]?.meaning;
      if (floor === undefined || meaning === undefined) {
        throw new Error(`the manifest does not describe ${run} ${config}`);
      }
      return { run, config, queries, floor, meaning };
    }),
  );
  return { schema: manifest.schema, manifestFile, tables, runs };
}

/** The figure data and the audio, served from docs/ by the endpoints under src/pages/. */
export const figures = {
  readme: "docs/publication/figures/README.md",
  dataDirectory: "docs/publication/figures/data",
  dataRoute: "/material/figures/",
  audioDirectory: "docs/publication/figures/audio",
  audioRoute: "/audio/",
} as const;

export interface ServedFile {
  /** The path below its directory, with forward slashes. */
  path: string;
  bytes: number;
  href: string;
}

function walk(directory: string, prefix = ""): string[] {
  return readdirSync(directory, { withFileTypes: true })
    .sort((a, b) => a.name.localeCompare(b.name))
    .flatMap((entry) => {
      if (entry.name.startsWith(".")) return [];
      const relative = prefix + entry.name;
      return entry.isDirectory()
        ? walk(path.join(directory, entry.name), `${relative}/`)
        : [relative];
    });
}

function served(directory: string, route: string): ServedFile[] {
  const root = repositoryPath(directory);
  return walk(root).map((file) => ({
    path: file,
    bytes: statSync(path.join(root, file)).size,
    href: route + file,
  }));
}

/** Every file under the figure data directory. */
export function figureDataFiles(): ServedFile[] {
  return served(figures.dataDirectory, figures.dataRoute);
}

/** The files beside the audio excerpt: the excerpt in each encoding and its attribution. */
export function audioFiles(): ServedFile[] {
  return served(figures.audioDirectory, figures.audioRoute);
}

const contentTypes: Record<string, string> = {
  ".json": "application/json",
  ".txt": "text/plain; charset=utf-8",
  ".opus": "audio/ogg; codecs=opus",
  ".m4a": "audio/mp4",
  ".s16le": "application/octet-stream",
};

export function contentType(file: string): string {
  return contentTypes[path.extname(file).toLowerCase()] ?? "application/octet-stream";
}

/** A count of bytes with thousands separators, as the documents print them. */
export function formatBytes(bytes: number): string {
  return bytes.toLocaleString("en-US");
}
