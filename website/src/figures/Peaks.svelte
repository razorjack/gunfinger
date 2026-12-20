<script lang="ts">
  import { onMount } from "svelte";
  import { BIN_HZ, FRAMES_PER_SECOND, PROFILE, type Peak } from "../lib/engine.ts";
  import {
    EXCERPT_SECONDS,
    excerptPeaks,
    loadExcerpt,
    spectrogramImage,
    type Excerpt,
  } from "../lib/excerpt.ts";
  import { count, fitCanvas, heatLut, palette, type Palette } from "../lib/figure.ts";
  import {
    WHOLE,
    binY,
    drawSpectrogram,
    drawSpectrogramAxes,
    frameX,
    spectrogramPlot,
    type View,
  } from "../lib/plot.ts";
  import { onTheme } from "../lib/theme.ts";
  import Frame from "./Frame.svelte";

  const CLOSE: View = { frame0: 300, frame1: 550, bin0: 0, bin1: 192 };
  let canvas = $state<HTMLCanvasElement>();
  let excerpt = $state<Excerpt>();
  let colours = $state<Palette>();
  let width = $state(0);
  let picture = $state(100);
  let size = $state(PROFILE.neighbourhoodFrames);
  let close = $state(true);
  let selected = $state<number | null>(null);
  const view = $derived(close ? CLOSE : WHOLE);
  const image = $derived(
    excerpt && colours ? spectrogramImage(excerpt.frames, heatLut(colours.heat)) : undefined,
  );
  const peaks = $derived.by((): Peak[] => {
    if (!excerpt) return [];
    if (size === PROFILE.neighbourhoodFrames) return excerpt.peaks;
    return excerptPeaks(excerpt.frames, {
      ...PROFILE,
      neighbourhoodFrames: size,
      neighbourhoodBins: size,
    }).peaks;
  });
  const visible = $derived(
    peaks
      .map((peak, at) => ({ peak, at }))
      .filter(
        ({ peak }) =>
          peak.frame >= view.frame0 &&
          peak.frame < view.frame1 &&
          peak.bin >= view.bin0 &&
          peak.bin < view.bin1,
      ),
  );
  const chosen = $derived(selected === null ? undefined : peaks[selected]);

  onMount(() => {
    const stopTheme = onTheme(() => (colours = palette()));
    void loadExcerpt().then((loaded) => (excerpt = loaded));
    const observer = new ResizeObserver(() => (width = canvas!.clientWidth));
    observer.observe(canvas!);
    return () => {
      stopTheme();
      observer.disconnect();
    };
  });

  $effect(() => {
    if (!canvas || !excerpt || !colours || !image || !width) return;
    const { context, width: w, height: h } = fitCanvas(canvas);
    const plot = spectrogramPlot(w, h);
    context.fillStyle = colours.heat[0]!;
    context.fillRect(plot.x, plot.y, plot.w, plot.h);
    drawSpectrogram(context, image, plot, view, picture / 100);
    drawSpectrogramAxes(context, plot, view, colours);
    context.save();
    context.beginPath();
    context.rect(plot.x, plot.y, plot.w, plot.h);
    context.clip();
    if (chosen) {
      // The neighbourhood the chosen peak is the loudest point of.
      const x0 = frameX(plot, view, chosen.frame - size);
      const x1 = frameX(plot, view, chosen.frame + size);
      const y0 = binY(plot, view, chosen.bin + size);
      const y1 = binY(plot, view, chosen.bin - size);
      context.fillStyle = colours.theme === "dark" ? "#ffffff1c" : "#ffffffb0";
      context.fillRect(x0, y0, x1 - x0, y1 - y0);
      context.strokeStyle = colours.foreground;
      context.lineWidth = 1.5;
      context.strokeRect(x0, y0, x1 - x0, y1 - y0);
    }
    const radius = close ? 4 : 2.4;
    for (const { peak, at } of visible) {
      context.beginPath();
      context.arc(frameX(plot, view, peak.frame), binY(plot, view, peak.bin), radius, 0, 7);
      context.fillStyle = colours.mix;
      context.fill();
      context.lineWidth = at === selected ? 2.5 : 1;
      context.strokeStyle = at === selected ? colours.foreground : colours.surface;
      context.stroke();
    }
    context.restore();
  });

  const nearest = (event: PointerEvent): number | null => {
    const box = canvas!.getBoundingClientRect();
    const plot = spectrogramPlot(box.width, box.height);
    let best: number | null = null;
    let distance = 18;
    for (const { peak, at } of visible) {
      const d = Math.hypot(
        frameX(plot, view, peak.frame) - (event.clientX - box.left),
        binY(plot, view, peak.bin) - (event.clientY - box.top),
      );
      if (d < distance) {
        distance = d;
        best = at;
      }
    }
    return best;
  };
  const step = (by: number): void => {
    if (!visible.length) return;
    const now = visible.findIndex(({ at }) => at === selected);
    const next = now < 0 ? 0 : (now + by + visible.length) % visible.length;
    selected = visible[next]!.at;
  };
</script>

<Frame title="Keep the peaks, drop the rest" source="browser">
  <!-- svelte-ignore a11y_no_interactive_element_to_noninteractive_role (a drawn picture: the role gives it its description) -->
  <canvas
    bind:this={canvas}
    class="figure-canvas"
    role="img"
    aria-label={`The spectrogram with its ${peaks.length} peaks marked as dots. A peak is a point louder than everything in a box around it.`}
    onpointermove={(event) => {
      const at = nearest(event);
      if (at !== null) selected = at;
    }}
    onpointerdown={(event) => (selected = nearest(event))}
  ></canvas>
  <div class="controls">
    <label>
      Opacity
      <input
        type="range"
        min="0"
        max="100"
        bind:value={picture}
        aria-valuetext={`${picture}% visible`}
      />
      <span class="value">{picture}%</span>
    </label>
    <label>
      Box size
      <input
        type="range"
        min="4"
        max="30"
        step="1"
        bind:value={size}
        aria-valuetext={`plus or minus ${size} columns and rows`}
        oninput={() => (selected = null)}
      />
      <span class="value">±{size}</span>
    </label>
    <div class="segmented" role="group" aria-label="How much is shown">
      <button
        type="button"
        aria-pressed={close}
        onclick={() => ((close = true), (selected = null))}
      >
        4 seconds
      </button>
      <button
        type="button"
        aria-pressed={!close}
        onclick={() => ((close = false), (selected = null))}
      >
        All 20 seconds
      </button>
    </div>
    <div class="segmented" role="group" aria-label="Choose a peak">
      <button type="button" onclick={() => step(-1)} aria-label="Previous peak">←</button>
      <button type="button" onclick={() => step(1)} aria-label="Next peak">→</button>
    </div>
  </div>
  <p class="readout" aria-live="polite">
    <strong>{count(peaks.length)} peaks</strong> in 20 s ·
    <strong>{(peaks.length / EXCERPT_SECONDS).toFixed(1)} per second</strong>
    <span>
      {#if chosen}
        Selected peak &nbsp; <strong>{(chosen.frame / FRAMES_PER_SECOND).toFixed(2)} s</strong> ·
        <strong>{Math.round(chosen.bin * BIN_HZ).toLocaleString("en-GB")} Hz</strong> ·
        <strong>{chosen.magnitude.toFixed(1)} dB</strong>
      {:else}
        Choose a dot or use the arrows to inspect a peak.
      {/if}
    </span>
  </p>
  {#snippet caption()}
    Gunfinger keeps a point if it reaches −10 dB on its scale and is the loudest in a box extending
    12 rows and 12 columns each way (94 Hz and 0.19 s). The current box extends ±{(
      size / FRAMES_PER_SECOND
    ).toFixed(2)} s and ±{Math.round(size * BIN_HZ)} Hz. A smaller box leaves more peaks to store and
    match. Too large a box can leave too few to recognise a short play. With the usual settings, the peaks
    take about 180 bytes per second.
  {/snippet}
</Frame>

<style>
  canvas {
    height: clamp(266px, 36vw, 390px);
    cursor: crosshair;
  }
  .controls label {
    flex: 1 1 260px;
    display: grid;
    grid-template-columns: 4.6em minmax(0, 1fr) 4ch;
  }
  .controls input[type="range"] {
    width: 100%;
  }
  .value {
    color: var(--foreground);
    font: 500 0.9em var(--mono);
    text-align: right;
  }
  button[aria-label] {
    min-width: 36px;
    font-size: 1.04em;
  }
  .readout {
    display: flex;
    flex-wrap: wrap;
    gap: 2px 0.55em;
    margin-top: 10px;
  }
  .readout span {
    margin-left: auto;
    font-family: var(--sans);
    font-size: 1.1em;
  }
  .readout span strong {
    font-family: var(--mono);
    font-size: 0.91em;
  }
  @media (max-width: 800px) {
    .readout span {
      width: 100%;
    }
    .controls label {
      flex-basis: 100%;
    }
    .controls {
      gap: 6px 10px;
    }
  }
</style>
