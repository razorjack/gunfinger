// The excerpt as the Rust core sees it (docs/publication/figures/README.md, "Figure 1"):
// its span, its peaks and its pair hashes. The page's own port recomputes the peaks from the
// samples; these are what it is checked against.
import type { APIRoute } from "astro";
import { jsonResponse, readDocsJson } from "../../lib/docs.ts";

interface Source {
  made: { credit: Record<string, string>; ladder_profile: string; ladder_hash_design: string };
  reference: {
    span: { start_seconds: number; seconds: number; first_frame: number; frames: number };
    peaks: [number, number, number][];
    pairs: [number, number, number][];
    file_peaks: number;
  };
}

export const GET: APIRoute = () => {
  const { made, reference } = readDocsJson<Source>(
    "publication/figures/data/fig1-speed/reference.json",
  );
  return jsonResponse({
    credit: made.credit,
    profile: made.ladder_profile,
    hashDesign: made.ladder_hash_design,
    span: reference.span,
    peaks: reference.peaks,
    pairs: reference.pairs,
    filePeaks: reference.file_peaks,
  });
};
