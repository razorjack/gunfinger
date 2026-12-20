/**
 * Gunfinger's front end, ported from the Rust core so that the page can run it: the STFT
 * (`spectrogram.rs`), the peak picker (`peaks.rs`) and the pair hashes (`hash.rs`), with the
 * parameters of `Profile::CURRENT` (`profile.rs`). `tests/unit/engine.test.ts` runs it on the
 * excerpt's samples and compares the peaks and hashes with those the Rust code exported.
 *
 * The search (the ladder, lines, chains, the second pass) is not ported: the figures that show
 * it draw data exported from the real search.
 */

export interface Profile {
  sampleRate: number;
  fftSize: number;
  hop: number;
  minBin: number;
  maxBin: number;
  neighbourhoodFrames: number;
  neighbourhoodBins: number;
  floorDb: number;
}

/** `Profile::CURRENT`: 8 kHz, a Hann window of 1024 samples every 128, bins 5 to 499. */
export const PROFILE: Profile = {
  sampleRate: 8000,
  fftSize: 1024,
  hop: 128,
  minBin: 5,
  maxBin: 500,
  neighbourhoodFrames: 12,
  neighbourhoodBins: 12,
  floorDb: -10,
};

export const FRAMES_PER_SECOND = PROFILE.sampleRate / PROFILE.hop;
export const BIN_HZ = PROFILE.sampleRate / PROFILE.fftSize;

/** `hash.rs`: pairs per anchor, and the target zone. */
export const FAN_OUT = 2;
export const MAX_DELTA_FRAMES = 63;
export const MAX_DELTA_BINS = 63;
export const ANCHOR_BITS = 8;
export const DELTA_BIN_BITS = 7;
export const DELTA_FRAME_BITS = 6;
const ANCHOR_KNEE_BINS = 50;
const ANCHOR_RELATIVE_STEP = 0.02;

export interface Peak {
  /** Time in STFT frames, refined between frames to 1/64. */
  frame: number;
  /** Frequency in bins, refined between bins to 1/64. */
  bin: number;
  /** Log power in dB, to half a decibel. */
  magnitude: number;
}

export interface Pair {
  anchor: number;
  target: number;
  hash: number;
}

/** The periodic Hann window, `w[n] = 0.5 - 0.5 cos(2 pi n / N)`. */
export const hann = (size: number): Float32Array => {
  const window = new Float32Array(size);
  for (let n = 0; n < size; n++) window[n] = 0.5 - 0.5 * Math.cos((2 * Math.PI * n) / size);
  return window;
};

/** An in-place radix-2 FFT of `size` complex values; `size` is a power of two. */
const makeFft = (size: number): ((re: Float64Array, im: Float64Array) => void) => {
  const levels = Math.log2(size);
  if (!Number.isInteger(levels)) throw new Error("the FFT size must be a power of two");
  const reversed = new Uint32Array(size);
  for (let i = 0; i < size; i++) {
    let r = 0;
    for (let bit = 0; bit < levels; bit++) r |= ((i >> bit) & 1) << (levels - 1 - bit);
    reversed[i] = r;
  }
  const cos = new Float64Array(size / 2);
  const sin = new Float64Array(size / 2);
  for (let i = 0; i < size / 2; i++) {
    cos[i] = Math.cos((2 * Math.PI * i) / size);
    sin[i] = Math.sin((2 * Math.PI * i) / size);
  }
  return (re, im) => {
    for (let i = 0; i < size; i++) {
      const j = reversed[i]!;
      if (j > i) {
        const r = re[i]!;
        re[i] = re[j]!;
        re[j] = r;
        const m = im[i]!;
        im[i] = im[j]!;
        im[j] = m;
      }
    }
    for (let half = 1; half < size; half *= 2) {
      const step = size / (2 * half);
      for (let start = 0; start < size; start += 2 * half) {
        for (let k = 0; k < half; k++) {
          const c = cos[k * step]!;
          const s = sin[k * step]!;
          const a = start + k;
          const b = a + half;
          const tr = re[b]! * c + im[b]! * s;
          const ti = im[b]! * c - re[b]! * s;
          re[b] = re[a]! - tr;
          im[b] = im[a]! - ti;
          re[a] = re[a]! + tr;
          im[a] = im[a]! + ti;
        }
      }
    }
  };
};

/** A bin's power in decibels (`spectrogram::decibels`). */
export const decibels = (power: number): number => Math.fround(10 * Math.log10(power));

/**
 * The power spectrum of each STFT frame of `samples`, as `for_each_power_frame` gives it: frame
 * `i` covers samples `i * hop .. i * hop + fftSize`, a trailing partial frame is dropped, and
 * each bin holds `|X|^2 + 1e-20`. Returns one `Float32Array` of `fftSize / 2 + 1` bins a frame.
 */
export const powerFrames = (samples: Float32Array, profile: Profile = PROFILE): Float32Array[] => {
  const size = profile.fftSize;
  const window = hann(size);
  const fft = makeFft(size);
  const re = new Float64Array(size);
  const im = new Float64Array(size);
  const frames: Float32Array[] = [];
  for (let start = 0; start + size <= samples.length; start += profile.hop) {
    for (let n = 0; n < size; n++) {
      re[n] = Math.fround(samples[start + n]! * window[n]!);
      im[n] = 0;
    }
    fft(re, im);
    const powers = new Float32Array(size / 2 + 1);
    for (let bin = 0; bin <= size / 2; bin++)
      powers[bin] = re[bin]! * re[bin]! + im[bin]! * im[bin]! + 1e-20;
    frames.push(powers);
  }
  return frames;
};

/** `f32::round` and `f64::round`: halves away from zero. */
const round = (value: number): number =>
  value < 0 ? -Math.floor(-value + 0.5) : Math.floor(value + 0.5);

const quantise = (value: number, stepsPerUnit: number): number =>
  round(value * stepsPerUnit) / stepsPerUnit;

/**
 * Offset of the vertex of the parabola through three equally spaced points, relative to the
 * middle one (`peaks::vertex_offset`; Smith & Serra 1987).
 */
const vertexOffset = (left: number, middle: number, right: number): number => {
  const curvature = Math.fround(Math.fround(left - Math.fround(2 * middle)) + right);
  if (curvature === 0) return 0;
  return Math.fround((0.5 * Math.fround(left - right)) / curvature);
};

const FRAME_STEPS = 64;
const BIN_STEPS = 64;
const MAX_FRAME_OFFSET = 31 / FRAME_STEPS;
const MAGNITUDE_STEPS_PER_DB = 2;

/**
 * The peaks of a run of power frames, ordered by frame and then by bin (`peaks.rs`). A peak
 * reaches the floor, has more power than its four nearest neighbours, and is strictly louder
 * than every other point within the neighbourhood, among the frames that exist.
 */
export const pickPeaks = (frames: Float32Array[], profile: Profile = PROFILE): Peak[] => {
  const peaks: Peak[] = [];
  const bins = profile.fftSize / 2 + 1;
  const silence = new Float32Array(bins);
  const { neighbourhoodFrames, neighbourhoodBins } = profile;
  for (let centre = 0; centre < frames.length; centre++) {
    const row = frames[centre]!;
    const before = centre > 0 ? frames[centre - 1]! : undefined;
    const after = centre + 1 < frames.length ? frames[centre + 1]! : undefined;
    const above = before ?? silence;
    const below = after ?? silence;
    for (let bin = profile.minBin; bin < profile.maxBin; bin++) {
      const value = row[bin]!;
      if (
        decibels(value) < profile.floorDb ||
        value <= row[bin - 1]! ||
        value <= row[bin + 1]! ||
        value <= above[bin]! ||
        value <= below[bin]!
      )
        continue;
      const firstBin = Math.max(0, bin - neighbourhoodBins);
      const lastBin = Math.min(bins - 1, bin + neighbourhoodBins);
      const firstFrame = Math.max(0, centre - neighbourhoodFrames);
      const lastFrame = Math.min(frames.length - 1, centre + neighbourhoodFrames);
      let loudest = 0;
      for (let frame = firstFrame; frame <= lastFrame; frame++) {
        const other = frames[frame]!;
        for (let b = firstBin; b <= lastBin; b++) {
          if (frame === centre && b === bin) continue;
          if (other[b]! > loudest) loudest = other[b]!;
        }
      }
      // Strictly louder in decibels, as the core decides ties of rounded levels.
      const level = decibels(value);
      if (loudest >= value || !(decibels(loudest) < level)) continue;
      const frameOffset =
        before && after
          ? Math.min(
              MAX_FRAME_OFFSET,
              Math.max(
                -MAX_FRAME_OFFSET,
                vertexOffset(decibels(before[bin]!), level, decibels(after[bin]!)),
              ),
            )
          : 0;
      const binOffset = vertexOffset(decibels(row[bin - 1]!), level, decibels(row[bin + 1]!));
      peaks.push({
        frame: centre + quantise(frameOffset, FRAME_STEPS),
        bin: bin + quantise(binOffset, BIN_STEPS),
        magnitude: quantise(level, MAGNITUDE_STEPS_PER_DB),
      });
    }
  }
  return peaks;
};

/**
 * Whole bins below the knee; above it, the knee plus the number of 2% steps from the knee to
 * `bin` (`hash::anchor_level`).
 */
export const anchorLevel = (bin: number): number =>
  bin < ANCHOR_KNEE_BINS
    ? bin
    : Math.fround(
        ANCHOR_KNEE_BINS +
          Math.fround(
            Math.fround(Math.log(Math.fround(bin / ANCHOR_KNEE_BINS))) /
              Math.fround(Math.log1p(Math.fround(ANCHOR_RELATIVE_STEP))),
          ),
      );

export interface HashFields {
  anchor: number;
  deltaBins: number;
  deltaFrames: number;
}

/** The three fields of a pair's hash, before packing. */
export const hashFields = (anchor: Peak, target: Peak): HashFields => ({
  anchor: Math.min(round(anchorLevel(anchor.bin)), (1 << ANCHOR_BITS) - 1),
  deltaBins: round(target.bin - anchor.bin),
  deltaFrames: round(target.frame - anchor.frame),
});

/** `anchor level | bin delta | frame delta`, 21 bits (`hash::pack`). */
export const packHash = ({ anchor, deltaBins, deltaFrames }: HashFields): number =>
  (anchor << (DELTA_BIN_BITS + DELTA_FRAME_BITS)) |
  ((deltaBins + MAX_DELTA_BINS) << DELTA_FRAME_BITS) |
  deltaFrames;

/** The points in the target zone of `peaks[anchor]`, nearest in time first (`hash::targets`). */
export const targetsOf = (peaks: Peak[], anchor: number): number[] => {
  const a = peaks[anchor]!;
  const targets: number[] = [];
  for (let target = anchor + 1; target < peaks.length; target++) {
    const b = peaks[target]!;
    const deltaFrames = round(b.frame - a.frame);
    if (deltaFrames > MAX_DELTA_FRAMES) break;
    if (deltaFrames >= 1 && Math.abs(round(b.bin - a.bin)) <= MAX_DELTA_BINS) targets.push(target);
  }
  return targets;
};

/** Every pair of `peaks`: each peak with the next `FAN_OUT` peaks of its target zone. */
export const pairsOf = (peaks: Peak[]): Pair[] => {
  const pairs: Pair[] = [];
  for (let anchor = 0; anchor < peaks.length; anchor++)
    for (const target of targetsOf(peaks, anchor).slice(0, FAN_OUT))
      pairs.push({ anchor, target, hash: packHash(hashFields(peaks[anchor]!, peaks[target]!)) });
  return pairs;
};

/**
 * The excerpt's samples as the site ships them: 16-bit little-endian at 8 kHz, mono, at half
 * scale (the decoded file exceeds full scale), so a sample is `value / 16384`.
 */
export const samplesFromPcm = (bytes: ArrayBuffer): Float32Array => {
  const view = new DataView(bytes);
  const samples = new Float32Array(bytes.byteLength >> 1);
  for (let i = 0; i < samples.length; i++) samples[i] = view.getInt16(2 * i, true) / 16384;
  return samples;
};

/** The shipped samples start this many frames before the excerpt, and run as long after it. */
export const EXCERPT_MARGIN_FRAMES = 24;
export const EXCERPT_FRAMES = 1250;
