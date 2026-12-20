// Axes for the figures drawn on a canvas.
import { BIN_HZ, FRAMES_PER_SECOND } from "./engine.ts";
import type { Palette } from "./figure.ts";

/** The plot's rectangle in CSS pixels. */
export interface Plot {
  x: number;
  y: number;
  w: number;
  h: number;
}

export const FONT = '12px "IBM Plex Mono", ui-monospace, monospace';

/** Room for the frequency labels on the left and the time labels below. */
export const spectrogramPlot = (width: number, height: number): Plot => ({
  x: 58,
  y: 6,
  w: width - 58 - 16,
  h: height - 6 - 26,
});

export interface View {
  /** Frames shown, counted from the excerpt's start. */
  frame0: number;
  frame1: number;
  bin0: number;
  bin1: number;
}

export const WHOLE: View = { frame0: 0, frame1: 1250, bin0: 0, bin1: 512 };

export const frameX = (plot: Plot, view: View, frame: number): number =>
  plot.x + ((frame - view.frame0) / (view.frame1 - view.frame0)) * plot.w;
export const binY = (plot: Plot, view: View, bin: number): number =>
  plot.y + plot.h - ((bin - view.bin0) / (view.bin1 - view.bin0)) * plot.h;
export const xFrame = (plot: Plot, view: View, x: number): number =>
  view.frame0 + ((x - plot.x) / plot.w) * (view.frame1 - view.frame0);
export const yBin = (plot: Plot, view: View, y: number): number =>
  view.bin0 + ((plot.y + plot.h - y) / plot.h) * (view.bin1 - view.bin0);

const niceStep = (span: number, room: number, steps: number[]): number =>
  steps.find((step) => span / step <= room) ?? steps.at(-1)!;

/** Time below in seconds, frequency on the left in kHz, both in the excerpt's own units. */
export const drawSpectrogramAxes = (
  context: CanvasRenderingContext2D,
  plot: Plot,
  view: View,
  colours: Palette,
): void => {
  context.font = FONT;
  context.fillStyle = colours.muted;
  context.strokeStyle = colours.axis;
  context.lineWidth = 1;
  const seconds0 = view.frame0 / FRAMES_PER_SECOND;
  const seconds1 = view.frame1 / FRAMES_PER_SECOND;
  const timeStep = niceStep(seconds1 - seconds0, plot.w / 56, [0.1, 0.2, 0.5, 1, 2, 5, 10]);
  context.textAlign = "center";
  context.textBaseline = "top";
  for (let t = Math.ceil(seconds0 / timeStep) * timeStep; t <= seconds1 + 1e-9; t += timeStep) {
    const x = Math.round(frameX(plot, view, t * FRAMES_PER_SECOND)) + 0.5;
    context.beginPath();
    context.moveTo(x, plot.y + plot.h);
    context.lineTo(x, plot.y + plot.h + 4);
    context.stroke();
    context.fillText(`${Number(t.toFixed(1))} s`, x, plot.y + plot.h + 7);
  }
  const hz0 = view.bin0 * BIN_HZ;
  const hz1 = view.bin1 * BIN_HZ;
  const hzStep = niceStep(hz1 - hz0, plot.h / 28, [50, 100, 200, 500, 1000, 2000]);
  context.textAlign = "right";
  context.textBaseline = "middle";
  for (let hz = Math.ceil(hz0 / hzStep) * hzStep; hz <= hz1 + 1e-9; hz += hzStep) {
    const y = Math.round(binY(plot, view, hz / BIN_HZ)) + 0.5;
    context.beginPath();
    context.moveTo(plot.x - 4, y);
    context.lineTo(plot.x, y);
    context.stroke();
    const label = hz >= 1000 ? `${Number((hz / 1000).toFixed(1))} kHz` : `${hz} Hz`;
    context.fillText(label, plot.x - 7, y);
  }
};

/** The part of the spectrogram image that `view` shows, stretched over the plot. */
export const drawSpectrogram = (
  context: CanvasRenderingContext2D,
  image: HTMLCanvasElement,
  plot: Plot,
  view: View,
  alpha = 1,
): void => {
  context.save();
  context.globalAlpha = alpha;
  context.imageSmoothingEnabled = view.frame1 - view.frame0 > plot.w / 3;
  context.drawImage(
    image,
    view.frame0,
    image.height - view.bin1,
    view.frame1 - view.frame0,
    view.bin1 - view.bin0,
    plot.x,
    plot.y,
    plot.w,
    plot.h,
  );
  context.restore();
};
