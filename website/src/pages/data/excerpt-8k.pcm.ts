// The excerpt's samples as the core decodes them: 8 kHz mono, 16-bit, half scale
// (docs/publication/figures/README.md, "The audio excerpt").
import { readFileSync } from "node:fs";
import type { APIRoute } from "astro";
import { docsPath } from "../../lib/docs.ts";

export const GET: APIRoute = () =>
  new Response(readFileSync(docsPath("publication/figures/audio/fig1-excerpt-8k.s16le")), {
    headers: { "Content-Type": "application/octet-stream" },
  });
