<script lang="ts">
  import { onMount, untrack } from "svelte";
  import { PROFILE, powerFrames, type Pair, type Peak } from "../lib/engine.ts";
  import {
    EQUALISERS,
    damaged,
    pairsKept,
    peaksKept,
    pinkNoise,
    type Equaliser,
  } from "../lib/damage.ts";
  import {
    EXCERPT_SECONDS,
    MARGIN_SAMPLES,
    excerptPeaks,
    loadExcerpt,
    spectrogramImage,
    type Excerpt,
  } from "../lib/excerpt.ts";
  import { count, fitCanvas, heatLut, loadJson, palette, type Palette } from "../lib/figure.ts";
  import { SamplePlayer } from "../lib/player.svelte.ts";
  import {
    WHOLE,
    binY,
    drawSpectrogram,
    drawSpectrogramAxes,
    frameX,
    spectrogramPlot,
  } from "../lib/plot.ts";
  import { onTheme } from "../lib/theme.ts";
  import Frame from "./Frame.svelte";
  import PlayButton from "./PlayButton.svelte";

  interface Measured {
    conditions: {
      name: string;
      speed: number;
      playback: string;
      damage: string;
      peaksKeptCount: number;
      pairsKeptBest: number;
      detection: { hits: number; windows: number } | null;
    }[];
  }

  // Signal-to-noise ratios the slider steps through; the first position is no noise.
  const LEVELS = [null, 24, 18, 12, 6, 3, 0, -3, -6] as const;
  const DAMAGES: Record<string, string> = {
    none: "None (only the speed change)",
    "pink-noise-snr-6db": "Pink noise, 6 dB below the music",
    "pink-noise-snr-0db": "Pink noise as loud as the music",
    "pink-noise-snr--6db": "Pink noise, 6 dB above the music",
    "low-pass-2khz": "Only below 2 kHz",
    "high-pass-1khz": "Only above 1 kHz",
    "bass-kill-26db": "Bass cut, −26 dB",
  };

  let canvas = $state<HTMLCanvasElement>();
  let excerpt = $state<Excerpt>();
  let colours = $state<Palette>();
  let measured = $state<Measured>();
  let width = $state(0);
  let level = $state(0);
  let equaliser = $state<Equaliser>("none");
  let result = $state<{
    frames: Float32Array[];
    kept: boolean[];
    pairs: number;
    now: { peaks: Peak[]; pairs: Pair[] };
  }>();
  const player = new SamplePlayer();
  let noise: Float32Array | undefined;
  const snr = $derived(LEVELS[level]!);
  const image = $derived(
    result && colours ? spectrogramImage(result.frames, heatLut(colours.heat)) : undefined,
  );
  const keptCount = $derived(result ? result.kept.filter(Boolean).length : 0);
  const rows = $derived(
    measured
      ? measured.conditions.filter(
          (condition) => condition.playback === "turntable" && condition.speed === 1.03,
        )
      : [],
  );

  onMount(() => {
    const stopTheme = onTheme(() => (colours = palette()));
    void loadExcerpt().then((loaded) => (excerpt = loaded));
    void loadJson<Measured>("/data/speed.json").then((loaded) => (measured = loaded));
    const observer = new ResizeObserver(() => (width = canvas!.clientWidth));
    observer.observe(canvas!);
    return () => {
      stopTheme();
      observer.disconnect();
      player.pause();
    };
  });

  // The damaged samples go through the same front end as the clean ones.
  $effect(() => {
    if (!excerpt) return;
    const source = excerpt;
    const [ratio, eq] = [snr, equaliser];
    const timer = setTimeout(() => {
      noise ??= pinkNoise(source.samples.length);
      const samples = damaged(source.samples, noise, eq, ratio);
      const frames = powerFrames(samples);
      const now = excerptPeaks(frames);
      result = {
        frames,
        now,
        kept: peaksKept(source.peaks, now.peaks),
        pairs: pairsKept(source, now),
      };
      untrack(() =>
        player.load(
          samples.subarray(MARGIN_SAMPLES, MARGIN_SAMPLES + EXCERPT_SECONDS * PROFILE.sampleRate),
        ),
      );
    }, 30);
    return () => clearTimeout(timer);
  });

  $effect(() => {
    if (!canvas || !excerpt || !colours || !image || !result || !width) return;
    const { context, width: w, height: h } = fitCanvas(canvas);
    const plot = spectrogramPlot(w, h);
    drawSpectrogram(context, image, plot, WHOLE, 0.9);
    drawSpectrogramAxes(context, plot, WHOLE, colours);
    for (const [at, peak] of excerpt.peaks.entries()) {
      const x = frameX(plot, WHOLE, peak.frame);
      const y = binY(plot, WHOLE, peak.bin);
      context.beginPath();
      context.arc(x, y, 2.6, 0, 7);
      if (result.kept[at]) {
        context.fillStyle = colours.mix;
        context.fill();
        context.lineWidth = 1;
        context.strokeStyle = colours.surface;
      } else {
        context.lineWidth = 1.3;
        context.strokeStyle = colours.foreground;
      }
      context.stroke();
    }
    const x = Math.round(frameX(plot, WHOLE, player.time * 62.5)) + 0.5;
    if (player.playing || player.time > 0) {
      context.strokeStyle = colours.accent;
      context.lineWidth = 2;
      context.beginPath();
      context.moveTo(x, plot.y);
      context.lineTo(x, plot.y + plot.h);
      context.stroke();
    }
  });
</script>

<Frame title="Change the sound with EQ and noise" source="browser">
  <!-- svelte-ignore a11y_no_interactive_element_to_noninteractive_role (a drawn picture: the role gives it its description) -->
  <canvas
    bind:this={canvas}
    class="figure-canvas"
    role="img"
    aria-label={`The spectrogram after applying EQ and noise. Of the original ${excerpt?.peaks.length ?? 775} peaks, ${keptCount} are still found: those are filled dots, the lost ones are rings.`}
  ></canvas>
  <div class="controls">
    <PlayButton
      playing={player.playing}
      onclick={() => player.toggle()}
      label="the damaged excerpt"
    />
    <label class="noise">
      Noise
      <input
        type="range"
        min="0"
        max={LEVELS.length - 1}
        step="1"
        bind:value={level}
        aria-valuetext={snr === null
          ? "no noise"
          : `music ${Math.abs(snr)} decibels ${snr < 0 ? "below" : "above"} the noise`}
      />
      <span class="readout">
        <strong>
          {snr === null
            ? "none"
            : snr === 0
              ? "as loud as the music"
              : `${Math.abs(snr)} dB ${snr > 0 ? "below" : "above"} the music`}
        </strong>
      </span>
    </label>
    <div class="segmented" role="group" aria-label="Equaliser">
      {#each Object.entries(EQUALISERS) as [key, { label }] (key)}
        <button
          type="button"
          aria-pressed={equaliser === key}
          onclick={() => (equaliser = key as Equaliser)}
        >
          {label}
        </button>
      {/each}
    </div>
  </div>
  <dl class="stats" aria-live="polite">
    <div>
      <dt>
        <span class="key" style="--swatch: var(--mix)"><i></i>Peaks kept</span>
      </dt>
      <dd>
        {result ? count(keptCount) : "…"} of {count(excerpt?.peaks.length ?? 0)}
      </dd>
    </div>
    <div>
      <dt>
        <span class="key" style="--swatch: var(--foreground)"><i class="ring"></i>Peaks lost</span>
      </dt>
      <dd>{result && excerpt ? count(excerpt.peaks.length - keptCount) : "…"}</dd>
    </div>
    <div>
      <dt>Pairs that still match</dt>
      <dd>{result ? count(result.pairs) : "…"} of {count(excerpt?.pairs.length ?? 0)}</dd>
    </div>
  </dl>
  {#if rows.length}
    <div class="table">
      <table>
        <caption>
          For comparison, we ran Gunfinger with the turntable 3% fast. These results stay fixed.
          Each row starts with the same 775 peaks and 1,534 pairs. Hits count matches at the speed
          Gunfinger fitted.
        </caption>
        <thead>
          <tr>
            <th>Damage</th>
            <th align="right">Peaks kept</th>
            <th align="right">Pairs intact</th>
            <th align="right">Hits</th>
          </tr>
        </thead>
        <tbody>
          {#each rows as row (row.name)}
            <tr>
              <td>{DAMAGES[row.damage] ?? row.damage}</td>
              <td align="right">{row.peaksKeptCount}</td>
              <td align="right">{row.pairsKeptBest}</td>
              <td align="right">{row.detection ? count(row.detection.hits) : "none"}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
  {/if}
  {#snippet caption()}
    Playback and the dots follow your settings at normal speed. A solid dot means there’s still a
    peak within one row and one column of the original. A ring marks one we lost.
  {/snippet}
</Frame>

<style>
  canvas {
    height: clamp(260px, 36vw, 380px);
  }
  .noise {
    flex: 1 1 380px;
  }
  .noise input[type="range"] {
    flex: 1;
    width: auto;
  }
  @media (max-width: 620px) {
    th,
    td {
      padding-inline: 3px;
    }
    .noise {
      flex-basis: calc(100% - 62px);
      flex-wrap: wrap;
    }
    .noise .readout {
      width: 100%;
    }
    .segmented {
      width: 100%;
      display: grid;
      grid-template-columns: 1fr 1fr;
    }
  }
  .table {
    margin-top: 14px;
  }
  table {
    width: 100%;
  }
  caption {
    padding-bottom: 6px;
    color: var(--muted-foreground);
    font-size: 0.95em;
    text-align: left;
    caption-side: top;
  }
</style>
