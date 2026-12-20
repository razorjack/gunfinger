// Serves the audio excerpt in each of its encodings, and its attribution, from
// docs/publication/figures/audio/ at build time. The address /audio/fig1-excerpt.opus is stable.
import { readFileSync } from "node:fs";
import path from "node:path";
import type { APIRoute, GetStaticPaths } from "astro";
import { audioFiles, contentType, figures } from "../../data/material.ts";
import { repositoryPath } from "../../lib/markdown.ts";

export const getStaticPaths: GetStaticPaths = () =>
  audioFiles().map((file) => ({ params: { file: file.path } }));

export const GET: APIRoute = ({ params }) => {
  const file = audioFiles().find((entry) => entry.path === params["file"]);
  if (!file) return new Response("Not found", { status: 404 });
  const bytes = readFileSync(path.join(repositoryPath(figures.audioDirectory), file.path));
  return new Response(bytes, { headers: { "Content-Type": contentType(file.path) } });
};
