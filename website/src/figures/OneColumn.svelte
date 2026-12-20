<script lang="ts">
  import { onMount } from "svelte";
  import { BIN_HZ, EXCERPT_MARGIN_FRAMES, PROFILE, hann } from "../lib/engine.ts";
  import { DB_HIGH, DB_LOW, loadExcerpt, type Excerpt } from "../lib/excerpt.ts";
  import { fitCanvas, heatLut, palette, reducedMotion, type Palette } from "../lib/figure.ts";
  import { FONT } from "../lib/plot.ts";
  import { onTheme } from "../lib/theme.ts";
  import Frame from "./Frame.svelte";

  const FRAMES = 1250;
  const window = hann(PROFILE.fftSize);
  let canvas = $state<HTMLCanvasElement>();
  let excerpt = $state<Excerpt>();
  let colours = $state<Palette>();
  let width = $state(0);
  let frame = $state(322);
  let sliding = $state(false);
  let timer = 0;

  onMount(() => {
    const stopTheme = onTheme(() => (colours = palette()));
    void loadExcerpt().then((loaded) => (excerpt = loaded));
    const observer = new ResizeObserver(() => (width = canvas!.clientWidth));
    observer.observe(canvas!);
    return () => {
      stopTheme();
      observer.disconnect();
      cancelAnimationFrame(timer);
    };
  });

  const slide = (): void => {
    if (sliding) {
      sliding = false;
      cancelAnimationFrame(timer);
      return;
    }
    sliding = true;
    // One hop a screen frame is close to real time; with reduced motion, a hop every 150 ms.
    const pause = reducedMotion() ? 150 : 0;
    let last = 0;
    const step = (now: number): void => {
      if (!sliding) return;
      if (now - last >= pause) {
        frame = frame + 1 >= FRAMES ? 0 : frame + 1;
        last = now;
      }
      timer = requestAnimationFrame(step);
    };
    timer = requestAnimationFrame(step);
  };

  $effect(() => {
    if (!canvas || !excerpt || !colours || !width) return;
    const { context, width: w, height: h } = fitCanvas(canvas);
    const stacked = w < 560;
    const wave = stacked
      ? { x: 8, y: 20, w: w - 16, h: h * 0.36 }
      : { x: 8, y: 20, w: w * 0.56 - 16, h: h - 48 };
    const spectrum = stacked
      ? { x: 58, y: wave.y + wave.h + 40, w: w - 58 - 40, h: h - wave.h - 86 }
      : { x: w * 0.56 + 58, y: 20, w: w * 0.44 - 58 - 40, h: h - 48 };
    context.font = FONT;

    // The waveform around the window: 0.4 s, the window's 128 ms in the middle.
    const start = (frame + EXCERPT_MARGIN_FRAMES) * PROFILE.hop;
    const shown = 3200;
    const first = start - (shown - PROFILE.fftSize) / 2;
    const x = (n: number): number => wave.x + ((n - first) / shown) * wave.w;
    const middle = wave.y + wave.h / 2;
    const scale = wave.h / 2 / 1.5;
    context.fillStyle = colours.sunken;
    context.fillRect(wave.x, wave.y, wave.w, wave.h);
    context.fillStyle = colours.theme === "dark" ? "#ffffff14" : "#00000010";
    context.fillRect(x(start), wave.y, x(start + PROFILE.fftSize) - x(start), wave.h);
    context.strokeStyle = colours.faint;
    context.lineWidth = 1;
    context.beginPath();
    for (let n = Math.max(0, first); n < first + shown; n++) {
      const y = middle - excerpt.samples[n]! * scale;
      if (n === Math.max(0, first)) context.moveTo(x(n), y);
      else context.lineTo(x(n), y);
    }
    context.stroke();
    // The same samples weighted by the Hann window: what the transform receives.
    context.strokeStyle = colours.mix;
    context.lineWidth = 1.5;
    context.beginPath();
    for (let n = 0; n < PROFILE.fftSize; n++) {
      const y = middle - excerpt.samples[start + n]! * window[n]! * scale;
      if (n === 0) context.moveTo(x(start + n), y);
      else context.lineTo(x(start + n), y);
    }
    context.stroke();
    context.strokeStyle = colours.foreground;
    context.setLineDash([4, 3]);
    context.beginPath();
    for (let n = 0; n < PROFILE.fftSize; n += 8) {
      const y = wave.y + wave.h - window[n]! * wave.h;
      if (n === 0) context.moveTo(x(start + n), y);
      else context.lineTo(x(start + n), y);
    }
    context.stroke();
    context.setLineDash([]);
    context.fillStyle = colours.muted;
    context.textAlign = "left";
    context.textBaseline = "bottom";
    context.fillText("0.4 s of the waveform; the window is 128 ms", wave.x, wave.y - 5);

    // Its spectrum, frequency upwards as in the picture, and the column it becomes.
    const powers = excerpt.frames[frame + EXCERPT_MARGIN_FRAMES]!;
    const lut = heatLut(colours.heat);
    const bins = PROFILE.fftSize / 2;
    const y = (bin: number): number => spectrum.y + spectrum.h - (bin / bins) * spectrum.h;
    context.fillStyle = colours.track;
    context.globalAlpha = 0.85;
    for (let row = 0; row < spectrum.h; row++) {
      const bin = Math.floor(((spectrum.h - 1 - row) / spectrum.h) * bins);
      const level = 10 * Math.log10(powers[bin]!);
      const share = Math.max(0, Math.min(1, (level - DB_LOW) / (DB_HIGH - DB_LOW)));
      context.fillRect(spectrum.x, spectrum.y + row, share * spectrum.w, 1);
    }
    context.globalAlpha = 1;
    for (let row = 0; row < spectrum.h; row++) {
      const bin = Math.floor(((spectrum.h - 1 - row) / spectrum.h) * bins);
      const level = 10 * Math.log10(powers[bin]!);
      const value = Math.round(
        Math.max(0, Math.min(255, ((level - DB_LOW) / (DB_HIGH - DB_LOW)) * 255)),
      );
      const colour = lut[value]!;
      context.fillStyle = `rgb(${colour & 255},${(colour >> 8) & 255},${(colour >> 16) & 255})`;
      context.fillRect(spectrum.x + spectrum.w + 12, spectrum.y + row, 16, 1);
    }
    context.strokeStyle = colours.axis;
    context.fillStyle = colours.muted;
    context.textAlign = "right";
    context.textBaseline = "middle";
    for (let hz = 0; hz <= 4000; hz += 1000) {
      const at = Math.round(y(hz / BIN_HZ)) + 0.5;
      context.beginPath();
      context.moveTo(spectrum.x - 4, at);
      context.lineTo(spectrum.x, at);
      context.stroke();
      context.fillText(hz === 0 ? "0 Hz" : `${hz / 1000} kHz`, spectrum.x - 7, at);
    }
    context.textAlign = "left";
    context.textBaseline = "bottom";
    context.fillText("its spectrum, and the column", spectrum.x, spectrum.y - 5);
    context.textBaseline = "top";
    context.fillText("quiet", spectrum.x, spectrum.y + spectrum.h + 6);
    context.textAlign = "right";
    context.fillText("loud", spectrum.x + spectrum.w, spectrum.y + spectrum.h + 6);
  });
</script>

<Frame title="One column of the picture" source="browser">
  <!-- svelte-ignore a11y_no_interactive_element_to_noninteractive_role (a drawn picture: the role gives it its description) -->
  <canvas
    bind:this={canvas}
    class="figure-canvas"
    role="img"
    aria-label="Left: a short stretch of the waveform with a window of 128 milliseconds marked, and the same samples faded in and out by the window. Right: how loud each frequency is inside that window, which is one column of the spectrogram."
  ></canvas>
  <div class="controls">
    <button type="button" class="button" onclick={slide} aria-pressed={sliding}>
      {sliding ? "Stop" : "Slide the window"}
    </button>
    <label class="grow">
      Window at
      <input
        type="range"
        min="0"
        max={FRAMES - 1}
        step="1"
        bind:value={frame}
        aria-valuetext={`${(frame / 62.5).toFixed(2)} seconds`}
      />
    </label>
    <span class="readout">
      <strong>{(frame / 62.5).toFixed(3)} s</strong> · column {frame + 1} of {FRAMES.toLocaleString(
        "en-GB",
      )}
    </span>
  </div>
  {#snippet caption()}
    Gunfinger cuts 1,024 samples (128 ms at 8 kHz), fades them in and out with a Hann window (the
    dashed curve) so that the cut edges add no false frequencies, and measures how loud each of 513
    frequencies is in that piece. That is one column. Then it moves 128 samples (16 ms) to the right
    and does it again: 62.5 columns for each second of sound.
  {/snippet}
</Frame>

<style>
  canvas {
    height: clamp(260px, 30vw, 320px);
  }
  @media (max-width: 600px) {
    canvas {
      height: 460px;
    }
  }
</style>
