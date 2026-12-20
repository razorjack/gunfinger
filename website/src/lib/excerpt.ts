// The 20 s excerpt every figure of "How it works" starts from: its samples, and what the
// page's port of the front end computes from them.
import {
  EXCERPT_FRAMES,
  EXCERPT_MARGIN_FRAMES,
  PROFILE,
  pairsOf,
  pickPeaks,
  powerFrames,
  samplesFromPcm,
  type Pair,
  type Peak,
} from "./engine.ts";
import { loadJson } from "./figure.ts";

export interface Credit {
  artist: string;
  title: string;
  licence: string;
  licence_url: string;
  release_page: string;
  page_attribution: string;
  excerpt: string;
}

export interface ExcerptReference {
  credit: Credit;
  profile: string;
  hashDesign: string;
  span: { start_seconds: number; seconds: number; first_frame: number; frames: number };
  peaks: [number, number, number][];
  pairs: [number, number, number][];
  filePeaks: number;
}

export interface Excerpt {
  /** 8 kHz mono, from `EXCERPT_MARGIN_FRAMES` frames before the excerpt. */
  samples: Float32Array;
  /** The power of every STFT frame of `samples`. */
  frames: Float32Array[];
  /** The peaks inside the excerpt, frames counted from its start. */
  peaks: Peak[];
  /** Their pairs, as positions in `peaks`, both ends inside the excerpt. */
  pairs: Pair[];
  reference: ExcerptReference;
}

export const EXCERPT_SECONDS = 20;
export const MARGIN_SAMPLES = EXCERPT_MARGIN_FRAMES * PROFILE.hop;

/** The peaks of `frames` that lie in the excerpt, and the pairs among them. */
export const excerptPeaks = (
  frames: Float32Array[],
  profile = PROFILE,
): { peaks: Peak[]; pairs: Pair[] } => {
  const all = pickPeaks(frames, profile);
  const position = new Map<number, number>();
  const peaks: Peak[] = [];
  for (const [at, peak] of all.entries()) {
    const frame = peak.frame - EXCERPT_MARGIN_FRAMES;
    if (frame < 0 || frame >= EXCERPT_FRAMES) continue;
    position.set(at, peaks.length);
    peaks.push({ ...peak, frame });
  }
  const pairs = pairsOf(all).flatMap(({ anchor, target, hash }) => {
    const from = position.get(anchor);
    const to = position.get(target);
    return from === undefined || to === undefined ? [] : [{ anchor: from, target: to, hash }];
  });
  return { peaks, pairs };
};

let loading: Promise<Excerpt> | undefined;

export const loadExcerpt = (): Promise<Excerpt> =>
  (loading ??= (async () => {
    const [reference, bytes] = await Promise.all([
      loadJson<ExcerptReference>("/data/excerpt.json"),
      fetch("/audio/fig1-excerpt-8k.s16le").then((response) => response.arrayBuffer()),
    ]);
    const samples = samplesFromPcm(bytes);
    const frames = powerFrames(samples);
    return { samples, frames, ...excerptPeaks(frames), reference };
  })());

/** The level range the spectrogram's colours span, in dB of STFT power. */
export const DB_LOW = -30;
export const DB_HIGH = 50;

/**
 * The excerpt's spectrogram as an image: one column a frame, one row a bin, the lowest bin at
 * the bottom, coloured by `lut`.
 */
export const spectrogramImage = (
  frames: Float32Array[],
  lut: Uint32Array,
  bins = PROFILE.fftSize / 2,
): HTMLCanvasElement => {
  const canvas = document.createElement("canvas");
  canvas.width = EXCERPT_FRAMES;
  canvas.height = bins;
  const context = canvas.getContext("2d")!;
  const image = context.createImageData(EXCERPT_FRAMES, bins);
  const pixels = new Uint32Array(image.data.buffer);
  for (let column = 0; column < EXCERPT_FRAMES; column++) {
    const frame = frames[column + EXCERPT_MARGIN_FRAMES]!;
    for (let bin = 0; bin < bins; bin++) {
      const level = 10 * Math.log10(frame[bin]!);
      const value = Math.max(0, Math.min(255, ((level - DB_LOW) / (DB_HIGH - DB_LOW)) * 255));
      pixels[(bins - 1 - bin) * EXCERPT_FRAMES + column] = lut[Math.round(value)]!;
    }
  }
  context.putImageData(image, 0, 0);
  return canvas;
};
