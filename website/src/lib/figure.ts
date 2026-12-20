// What the interactive figures share: the palette as the page's CSS gives it, canvases sized
// for the screen, data loaded once, and a few formats.
import { currentTheme, type Theme } from "./theme.ts";

export interface Palette {
  theme: Theme;
  surface: string;
  sunken: string;
  foreground: string;
  muted: string;
  faint: string;
  border: string;
  grid: string;
  axis: string;
  mix: string;
  track: string;
  agree: string;
  accent: string;
  critical: string;
  heat: string[];
}

const cssVar = (name: string): string =>
  getComputedStyle(document.documentElement).getPropertyValue(name).trim();

/** The figure colours of the current theme, read from tokens.css. */
export const palette = (): Palette => ({
  theme: currentTheme(),
  surface: cssVar("--surface"),
  sunken: cssVar("--sunken"),
  foreground: cssVar("--foreground"),
  muted: cssVar("--muted-foreground"),
  faint: cssVar("--faint-foreground"),
  border: cssVar("--border"),
  grid: cssVar("--grid"),
  axis: cssVar("--axis"),
  mix: cssVar("--mix"),
  track: cssVar("--track"),
  agree: cssVar("--agree"),
  accent: cssVar("--accent-strong"),
  critical: cssVar("--critical"),
  heat: [0, 1, 2, 3, 4].map((step) => cssVar(`--heat-${step}`)),
});

/** `#rgb` or `#rrggbb` (a build may shorten the palette's colours). */
const rgb = (hex: string): [number, number, number] => {
  const digits = hex.slice(1);
  const full = digits.length === 3 ? [...digits].map((digit) => digit + digit).join("") : digits;
  const value = Number.parseInt(full, 16);
  return [(value >> 16) & 255, (value >> 8) & 255, value & 255];
};

/** 256 colours from quiet to loud, as packed ABGR for an `ImageData` buffer. */
export const heatLut = (colours: string[]): Uint32Array => {
  const stops = colours.map(rgb);
  const lut = new Uint32Array(256);
  for (let i = 0; i < 256; i++) {
    const at = (i / 255) * (stops.length - 1);
    const low = Math.min(stops.length - 2, Math.floor(at));
    const t = at - low;
    const [r, g, b] = [0, 1, 2].map((c) =>
      Math.round(stops[low]![c]! * (1 - t) + stops[low + 1]![c]! * t),
    );
    lut[i] = (255 << 24) | (b! << 16) | (g! << 8) | r!;
  }
  return lut;
};

/**
 * Sizes `canvas` to its CSS box at the screen's pixel ratio and returns a context whose units
 * are CSS pixels, with the box's width and height.
 */
export const fitCanvas = (
  canvas: HTMLCanvasElement,
): { context: CanvasRenderingContext2D; width: number; height: number } => {
  const ratio = Math.min(window.devicePixelRatio || 1, 3);
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  if (canvas.width !== Math.round(width * ratio) || canvas.height !== Math.round(height * ratio)) {
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
  }
  const context = canvas.getContext("2d")!;
  context.setTransform(ratio, 0, 0, ratio, 0, 0);
  context.clearRect(0, 0, width, height);
  return { context, width, height };
};

const loaded = new Map<string, Promise<unknown>>();

/** A JSON file of the site, fetched once however many figures ask for it. */
export const loadJson = <T>(url: string): Promise<T> => {
  let request = loaded.get(url);
  if (!request) {
    request = fetch(url).then((response) => {
      if (!response.ok) throw new Error(`${url}: ${response.status}`);
      return response.json();
    });
    loaded.set(url, request);
  }
  return request as Promise<T>;
};

export const reducedMotion = (): boolean =>
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/** `75.4` as `1:15`. */
export const clock = (seconds: number): string => {
  const whole = Math.floor(seconds);
  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, "0")}`;
};

/** `1.0293` as `+2.9%`. */
export const percent = (speed: number, digits = 1): string => {
  const change = (speed - 1) * 100;
  return `${change >= 0 ? "+" : "\u2212"}${Math.abs(change).toFixed(digits)}%`;
};

export const count = (value: number): string => value.toLocaleString("en-GB");
