// Damage for the "peaks survive" figure, applied to the excerpt's samples in the browser:
// pink noise at a chosen level and three equaliser settings modelled on the harness's
// (`robust.rs`: a low shelf of -26 dB at 225 Hz, two low-passes at 2 kHz, two high-passes at
// 1 kHz). The filters are standard biquads (R. Bristow-Johnson's cookbook), not FFmpeg's code.
import { PROFILE, type Pair, type Peak } from "./engine.ts";

/** SplitMix64's little brother: a small seeded generator, enough for noise. */
const mulberry32 = (seed: number): (() => number) => {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = state;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

/** Pink noise (Paul Kellet's filter of white noise), scaled to a mean square of 1. */
export const pinkNoise = (length: number, seed = 158): Float32Array => {
  const random = mulberry32(seed);
  const noise = new Float32Array(length);
  let [b0, b1, b2, b3, b4, b5, b6] = [0, 0, 0, 0, 0, 0, 0];
  let sum = 0;
  for (let n = 0; n < length; n++) {
    const white = random() * 2 - 1;
    b0 = 0.99886 * b0 + white * 0.0555179;
    b1 = 0.99332 * b1 + white * 0.0750759;
    b2 = 0.969 * b2 + white * 0.153852;
    b3 = 0.8665 * b3 + white * 0.3104856;
    b4 = 0.55 * b4 + white * 0.5329522;
    b5 = -0.7616 * b5 - white * 0.016898;
    const value = b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362;
    b6 = white * 0.115926;
    noise[n] = value;
    sum += value * value;
  }
  const scale = 1 / Math.sqrt(sum / length);
  for (let n = 0; n < length; n++) noise[n] = noise[n]! * scale;
  return noise;
};

export const meanSquare = (samples: Float32Array): number => {
  let sum = 0;
  for (const value of samples) sum += value * value;
  return sum / samples.length;
};

type Biquad = [b0: number, b1: number, b2: number, a1: number, a2: number];

const lowPass = (hz: number, q = Math.SQRT1_2): Biquad => {
  const w = (2 * Math.PI * hz) / PROFILE.sampleRate;
  const alpha = Math.sin(w) / (2 * q);
  const a0 = 1 + alpha;
  const c = Math.cos(w);
  return [(1 - c) / 2 / a0, (1 - c) / a0, (1 - c) / 2 / a0, (-2 * c) / a0, (1 - alpha) / a0];
};

const highPass = (hz: number, q = Math.SQRT1_2): Biquad => {
  const w = (2 * Math.PI * hz) / PROFILE.sampleRate;
  const alpha = Math.sin(w) / (2 * q);
  const a0 = 1 + alpha;
  const c = Math.cos(w);
  return [(1 + c) / 2 / a0, -(1 + c) / a0, (1 + c) / 2 / a0, (-2 * c) / a0, (1 - alpha) / a0];
};

const lowShelf = (hz: number, gainDb: number, slope = 1): Biquad => {
  const A = 10 ** (gainDb / 40);
  const w = (2 * Math.PI * hz) / PROFILE.sampleRate;
  const c = Math.cos(w);
  const alpha = (Math.sin(w) / 2) * Math.sqrt((A + 1 / A) * (1 / slope - 1) + 2);
  const root = 2 * Math.sqrt(A) * alpha;
  const a0 = A + 1 + (A - 1) * c + root;
  return [
    (A * (A + 1 - (A - 1) * c + root)) / a0,
    (2 * A * (A - 1 - (A + 1) * c)) / a0,
    (A * (A + 1 - (A - 1) * c - root)) / a0,
    (-2 * (A - 1 + (A + 1) * c)) / a0,
    (A + 1 + (A - 1) * c - root) / a0,
  ];
};

const filtered = (samples: Float32Array, [b0, b1, b2, a1, a2]: Biquad): Float32Array => {
  const out = new Float32Array(samples.length);
  let [x1, x2, y1, y2] = [0, 0, 0, 0];
  for (let n = 0; n < samples.length; n++) {
    const x = samples[n]!;
    const y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2;
    x2 = x1;
    x1 = x;
    y2 = y1;
    y1 = y;
    out[n] = y;
  }
  return out;
};

export const EQUALISERS = {
  none: { label: "No EQ", stages: [] as Biquad[] },
  "bass-cut": { label: "Bass cut, \u221226 dB", stages: [lowShelf(225, -26)] },
  "low-pass": { label: "Only below 2 kHz", stages: [lowPass(2000), lowPass(2000)] },
  "high-pass": { label: "Only above 1 kHz", stages: [highPass(1000), highPass(1000)] },
} as const;
export type Equaliser = keyof typeof EQUALISERS;

/**
 * `samples` through `equaliser`, then with pink noise `snrDb` below the music's own level
 * (`null` for no noise): at 0 dB the noise is as loud as the music.
 */
export const damaged = (
  samples: Float32Array,
  noise: Float32Array,
  equaliser: Equaliser,
  snrDb: number | null,
): Float32Array => {
  let out = samples;
  for (const stage of EQUALISERS[equaliser].stages) out = filtered(out, stage);
  if (snrDb === null) return out;
  const level = Math.sqrt(meanSquare(samples) / 10 ** (snrDb / 10));
  const mixed = new Float32Array(out.length);
  for (let n = 0; n < out.length; n++) mixed[n] = out[n]! + noise[n]! * level;
  return mixed;
};

/** Which of `reference` have a peak of `now` within a frame and a bin (the harness's test). */
export const peaksKept = (reference: Peak[], now: Peak[]): boolean[] => {
  let from = 0;
  return reference.map((peak) => {
    while (from < now.length && now[from]!.frame < peak.frame - 1) from++;
    for (let at = from; at < now.length && now[at]!.frame <= peak.frame + 1; at++)
      if (Math.abs(now[at]!.bin - peak.bin) <= 1) return true;
    return false;
  });
};

/** How many of `reference`'s pairs have a pair of `now` with the same hash within 2 frames. */
export const pairsKept = (
  reference: { peaks: Peak[]; pairs: Pair[] },
  now: { peaks: Peak[]; pairs: Pair[] },
): number => {
  const frames = new Map<number, number[]>();
  for (const pair of now.pairs) {
    const list = frames.get(pair.hash) ?? [];
    list.push(now.peaks[pair.anchor]!.frame);
    frames.set(pair.hash, list);
  }
  return reference.pairs.filter((pair) => {
    const frame = reference.peaks[pair.anchor]!.frame;
    return (frames.get(pair.hash) ?? []).some((other) => Math.abs(other - frame) <= 2);
  }).length;
};
