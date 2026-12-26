// The states of each interactive figure on the site, as steps a reader can take: the
// screenshots draw every one in both colour modes, and the site test takes every step.
import type { Locator } from "playwright";

export type Step =
  /** Presses the button with this text. */
  | { press: string; times?: number }
  /** Moves the figure's nth slider to this share of its range. */
  | { slide: number; to: number }
  /** Chooses the nth option of the figure's list. */
  | { choose: number }
  /** Ticks the figure's nth checkbox. */
  | { check: number };

export interface FigureStates {
  /** The start of the figure's title. */
  title: string;
  /**
   * `redrawsOnly`: the state changes the drawing and no text. `shows`: a button of this name
   * is there afterwards (a play button's name is not among the figure's text).
   */
  states: { name: string; steps: Step[]; redrawsOnly?: true; shows?: string }[];
}

export const PAGE = "/how-it-works/";

export const figures: FigureStates[] = [
  {
    title: "The beat in two pictures",
    states: [
      {
        name: "heard-by-gunfinger",
        steps: [{ press: "8 kHz mono" }],
        redrawsOnly: true,
      },
      { name: "moved", steps: [{ slide: 0, to: 0.6 }] },
      { name: "frequency", steps: [{ slide: 1, to: 0.6 }] },
      {
        name: "playing",
        steps: [{ press: "Play the excerpt" }],
        redrawsOnly: true,
        shows: "Pause the excerpt",
      },
    ],
  },
  {
    title: "Building one column",
    states: [
      { name: "later-column", steps: [{ slide: 0, to: 0.7 }] },
      { name: "sliding", steps: [{ press: "Slide the window" }], shows: "Stop" },
    ],
  },
  {
    title: "Finding the loudest point in a box",
    states: [
      { name: "all-20-seconds", steps: [{ press: "All 20 seconds" }], redrawsOnly: true },
      { name: "picture-faded", steps: [{ slide: 0, to: 0 }], redrawsOnly: true },
      { name: "small-box", steps: [{ slide: 1, to: 0 }] },
      { name: "large-box", steps: [{ slide: 1, to: 1 }] },
      { name: "a-peak-chosen", steps: [{ press: "Next peak", times: 4 }] },
    ],
  },
  {
    title: "Change the sound",
    states: [
      { name: "loud-noise", steps: [{ slide: 0, to: 0.85 }] },
      { name: "bass-cut", steps: [{ press: "Bass cut" }] },
      { name: "low-pass", steps: [{ press: "Only below 2 kHz" }] },
      {
        name: "high-pass-and-noise",
        steps: [{ press: "Only above 1 kHz" }, { slide: 0, to: 0.5 }],
      },
      {
        name: "playing",
        steps: [{ press: "Play the damaged excerpt" }],
        redrawsOnly: true,
        shows: "Pause the damaged excerpt",
      },
    ],
  },
  {
    title: "Two peaks, one hash",
    states: [
      { name: "another-anchor", steps: [{ press: "Next peak", times: 6 }] },
      { name: "stepping", steps: [{ press: "Step through the peaks" }], shows: "Stop" },
    ],
  },
  {
    title: "Ten seconds of the mix",
    states: [
      { name: "whole-track", steps: [{ press: "Whole track" }], redrawsOnly: true },
      { name: "another-file", steps: [{ choose: 3 }] },
      { name: "playing-track-left-out", steps: [{ check: 0 }] },
    ],
  },
  {
    title: "Which speed gives the most hits?",
    states: [
      { name: "faster", steps: [{ slide: 0, to: 0.8 }] },
      { name: "key-lock", steps: [{ press: "Key lock" }, { slide: 0, to: 0.25 }] },
      { name: "past-the-ladder", steps: [{ slide: 0, to: 1 }] },
      {
        name: "playing",
        steps: [{ press: "Play the excerpt at this speed" }],
        redrawsOnly: true,
        shows: "Pause the excerpt at this speed",
      },
    ],
  },
  {
    title: "One play, two ways to count",
    states: [
      {
        name: "windows-moved",
        steps: [{ press: "Moved by 5 s" }],
      },
      { name: "same-count", steps: [{ slide: 0, to: 1 / 19 }, { press: "Moved by 5 s" }] },
      { name: "play-at-the-start", steps: [{ slide: 0, to: 0 }] },
      { name: "play-late", steps: [{ slide: 0, to: 1 }] },
      { name: "sliding", steps: [{ press: "Slide the play" }], shows: "Stop" },
    ],
  },
];

/** Takes one step in a figure, with the keyboard where the control has one. */
export const take = async (figure: Locator, step: Step): Promise<void> => {
  if ("press" in step) {
    const button = figure.getByRole("button", { name: step.press }).first();
    for (let time = 0; time < (step.times ?? 1); time++) {
      await button.focus();
      await button.press("Enter");
    }
  } else if ("slide" in step) {
    const slider = figure.locator('input[type="range"]').nth(step.slide);
    await slider.focus();
    await slider.evaluate((input: HTMLInputElement, to) => {
      const min = Number(input.min || 0);
      const max = Number(input.max || 100);
      const size = Number(input.step || 1);
      input.value = String(min + Math.round(((max - min) * to) / size) * size);
      input.dispatchEvent(new Event("input", { bubbles: true }));
      input.dispatchEvent(new Event("change", { bubbles: true }));
    }, step.to);
  } else if ("check" in step) {
    const box = figure.locator('input[type="checkbox"]').nth(step.check);
    await box.focus();
    await box.press("Space");
  } else {
    const list = figure.locator("select").first();
    const value = await list.locator("option").nth(step.choose).getAttribute("value");
    await list.selectOption(value);
  }
};

export const cuePage = "/research/shared-passages/";
export const cue: FigureStates = {
  title: "Move the silence",
  states: [
    { name: "2s", steps: [] },
    { name: "4s", steps: [{ press: "4 s before" }] },
  ],
};
