// Serves the figure data from docs/publication/figures/data/ at build time; no copy is kept in
// the site's sources.
import { readFileSync } from "node:fs";
import path from "node:path";
import type { APIRoute, GetStaticPaths } from "astro";
import { contentType, figureDataFiles, figures } from "../../../data/material.ts";
import { repositoryPath } from "../../../lib/markdown.ts";

export const getStaticPaths: GetStaticPaths = () =>
  figureDataFiles().map((file) => ({ params: { path: file.path } }));

export const GET: APIRoute = ({ params }) => {
  const file = figureDataFiles().find((entry) => entry.path === params["path"]);
  if (!file) return new Response("Not found", { status: 404 });
  const bytes = readFileSync(path.join(repositoryPath(figures.dataDirectory), file.path));
  return new Response(bytes, { headers: { "Content-Type": contentType(file.path) } });
};
