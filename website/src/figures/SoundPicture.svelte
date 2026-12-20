<script lang="ts">
  import { onMount } from "svelte";
  import {
    BIN_HZ,
    EXCERPT_FRAMES,
    EXCERPT_MARGIN_FRAMES,
    FRAMES_PER_SECOND,
    PROFILE,
  } from "../lib/engine.ts";
  import {
    EXCERPT_SECONDS,
    MARGIN_SAMPLES,
    loadExcerpt,
    spectrogramImage,
    type Excerpt,
  } from "../lib/excerpt.ts";
  import { fitCanvas, heatLut, palette, type Palette } from "../lib/figure.ts";
  import { FilePlayer, SamplePlayer } from "../lib/player.svelte.ts";
  import {
    FONT,
    binY,
    WHOLE,
    drawSpectrogram,
    drawSpectrogramAxes,
    frameX,
    spectrogramPlot,
    xFrame,
    yBin,
    type Plot,
  } from "../lib/plot.ts";
  import { onTheme } from "../lib/theme.ts";
  import Frame from "./Frame.svelte";
  import PlayButton from "./PlayButton.svelte";

  const WAVE = 64;
  let canvas = $state<HTMLCanvasElement>();
  let excerpt = $state<Excerpt>();
  let colours = $state<Palette>();
  let width = $state(0);
  let hover = $state<{ column: number; row: number } | null>(null);
  let row = $state(128);
  let heard = $state<"released" | "engine">("released");
  const released = new FilePlayer();
  const engine = new SamplePlayer();
  const player = $derived(heard === "released" ? released : engine);
  const column = $derived(
    Math.min(EXCERPT_FRAMES - 1, Math.floor(player.time * FRAMES_PER_SECOND + 1e-9)),
  );
  const cursor = $derived(hover ?? { column, row });
  const frequency = (bin: number) => Math.round(bin * BIN_HZ).toLocaleString("en-GB");
  const decibels = (frame: number, bin: number) =>
    excerpt && (10 * Math.log10(excerpt.frames[frame + EXCERPT_MARGIN_FRAMES]![bin]!)).toFixed(0);
  const reading = $derived(excerpt ? `, ${decibels(column, row)} dB` : "");
  const image = $derived(
    excerpt && colours ? spectrogramImage(excerpt.frames, heatLut(colours.heat)) : undefined,
  );

  onMount(() => {
    const stopTheme = onTheme(() => (colours = palette()));
    void loadExcerpt().then((loaded) => {
      excerpt = loaded;
      engine.load(
        loaded.samples.subarray(
          MARGIN_SAMPLES,
          MARGIN_SAMPLES + EXCERPT_SECONDS * PROFILE.sampleRate,
        ),
      );
    });
    const observer = new ResizeObserver(() => (width = canvas!.clientWidth));
    observer.observe(canvas!);
    return () => {
      stopTheme();
      observer.disconnect();
      released.pause();
      engine.pause();
    };
  });

  const plots = (w: number, h: number): { wave: Plot; picture: Plot } => {
    const picture = spectrogramPlot(w, h - WAVE - 8);
    picture.y += WAVE + 8;
    return { wave: { x: picture.x, y: 4, w: picture.w, h: WAVE }, picture };
  };

  $effect(() => {
    if (!canvas || !excerpt || !colours || !image || !width) return;
    const { context, width: w, height: h } = fitCanvas(canvas);
    const { wave, picture } = plots(w, h);
    // The waveform: the lowest and highest sample under each pixel.
    const first = MARGIN_SAMPLES;
    const per = (EXCERPT_SECONDS * PROFILE.sampleRate) / wave.w;
    context.fillStyle = colours.sunken;
    context.fillRect(wave.x, wave.y, wave.w, wave.h);
    const played = (player.time * wave.w) / EXCERPT_SECONDS;
    for (let x = 0; x < wave.w; x++) {
      let low = 0;
      let high = 0;
      const end = Math.floor(first + (x + 1) * per);
      for (let n = Math.floor(first + x * per); n < end; n++) {
        const value = excerpt.samples[n]!;
        if (value < low) low = value;
        if (value > high) high = value;
      }
      const middle = wave.y + wave.h / 2;
      const scale = wave.h / 2 / 1.5;
      context.fillStyle = x < played ? colours.accent : colours.foreground;
      context.fillRect(wave.x + x, middle - high * scale, 1, Math.max(1, (high - low) * scale));
    }
    drawSpectrogram(context, image, picture, WHOLE);
    drawSpectrogramAxes(context, picture, WHOLE, colours);
    context.font = FONT;
    context.fillStyle = colours.muted;
    context.textAlign = "right";
    context.textBaseline = "middle";
    context.fillText("wave", wave.x - 7, wave.y + wave.h / 2);
    const px = frameX(picture, WHOLE, cursor.column);
    const py = binY(picture, WHOLE, cursor.row);
    context.save();
    context.setLineDash([3, 3]);
    context.strokeStyle = colours.foreground;
    context.beginPath();
    context.moveTo(picture.x, py);
    context.lineTo(picture.x + picture.w, py);
    if (hover) {
      context.moveTo(px, wave.y);
      context.lineTo(px, picture.y + picture.h);
    }
    context.stroke();
    context.restore();
    // The playhead, through both pictures.
    const x = Math.round(frameX(picture, WHOLE, player.time * FRAMES_PER_SECOND)) + 0.5;
    context.strokeStyle = colours.accent;
    context.lineWidth = 2;
    context.beginPath();
    context.moveTo(x, wave.y);
    context.lineTo(x, picture.y + picture.h);
    context.stroke();
  });

  const clearHover = (): void => {
    hover = null;
  };

  const inspect = (event: PointerEvent): void => {
    const box = canvas!.getBoundingClientRect();
    const { picture } = plots(box.width, box.height);
    const column = Math.floor(xFrame(picture, WHOLE, event.clientX - box.left));
    const bin = Math.floor(yBin(picture, WHOLE, event.clientY - box.top));
    const inside = column >= 0 && column < EXCERPT_FRAMES;
    hover = inside && bin >= 0 && bin < WHOLE.bin1 ? { column, row: bin } : null;
    if (inside && event.buttons === 1) {
      if (hover) row = hover.row;
      player.seek(column / FRAMES_PER_SECOND);
    }
  };

  const hear = (which: "released" | "engine"): void => {
    if (which === heard) return;
    const from = player;
    const wasPlaying = from.playing;
    const at = from.time;
    from.pause();
    heard = which;
    const to = which === "released" ? released : engine;
    to.seek(at);
    if (wasPlaying) to.play();
  };
</script>

<Frame title="Twenty seconds of music, twice" source="browser">
  <!-- svelte-ignore a11y_no_interactive_element_to_noninteractive_role (a drawn picture: the role gives it its description) -->
  <canvas
    bind:this={canvas}
    class="figure-canvas"
    role="img"
    aria-label="The excerpt's waveform above its spectrogram: time runs left to right over 20 seconds, frequency bottom to top from 0 to 4 kHz, with stronger colour for louder sounds. Bass notes are bands at the bottom, drum hits are vertical streaks."
    onpointermove={inspect}
    onpointerdown={inspect}
    onpointerleave={clearHover}
  ></canvas>
  <div class="controls">
    <PlayButton playing={player.playing} onclick={() => player.toggle()} />
    <label class="grow">
      <span class="visually-hidden">Position in the excerpt</span>
      <span class="elapsed" aria-hidden="true">{player.time.toFixed(1)} s</span>
      <input
        type="range"
        onfocus={clearHover}
        onkeydown={clearHover}
        min="0"
        max={EXCERPT_SECONDS}
        step={1 / FRAMES_PER_SECOND}
        value={player.time}
        oninput={(event) => {
          clearHover();
          player.seek(Number(event.currentTarget.value));
        }}
        aria-valuetext={`${player.time.toFixed(3)} seconds${reading} at ${frequency(row)} Hz`}
      />
    </label>
    <div class="segmented" role="group" aria-label="What you hear">
      <button type="button" aria-pressed={heard === "released"} onclick={() => hear("released")}>
        As released
      </button>
      <button type="button" aria-pressed={heard === "engine"} onclick={() => hear("engine")}>
        As gunfinger hears it
      </button>
    </div>
  </div>
  <div class="legend controls">
    <span class="scale">Quiet <i></i> Loud</span>
    <label>
      Frequency
      <input
        type="range"
        onfocus={clearHover}
        onkeydown={clearHover}
        min="0"
        max={WHOLE.bin1 - 1}
        step="1"
        bind:value={row}
        oninput={clearHover}
        aria-valuetext={`${frequency(row)} Hz${reading} at ${player.time.toFixed(3)} seconds`}
      />
    </label>
    <p class="readout">
      <strong>{(cursor.column / FRAMES_PER_SECOND).toFixed(3)} s</strong> ·
      <strong>{frequency(cursor.row)} Hz</strong> ·
      <strong>{decibels(cursor.column, cursor.row) ?? "…"} dB</strong>
    </p>
  </div>
  {#if released.failed}
    <p class="readout">The released file did not load; "As gunfinger hears it" still plays.</p>
  {/if}
  {#snippet caption()}
    Follow the waveform above and the spectrogram below. Select a point or move the two sliders to
    read the level at a particular time and frequency. Both plots use the 8 kHz mono samples.
    <span class="credit">
      {#if excerpt}
        “{excerpt.reference.credit.title}” by {excerpt.reference.credit.artist},
        {excerpt.reference.credit.excerpt.replace(" of the file", "")},
        <a href={excerpt.reference.credit.licence_url}>{excerpt.reference.credit.licence}</a>
        (<a href={excerpt.reference.credit.release_page}>release page</a>).
      {/if}
    </span>
  {/snippet}
</Frame>

<style>
  canvas {
    height: clamp(280px, 36vw, 390px);
    cursor: crosshair;
  }
  .elapsed {
    min-width: 6ch;
    margin-right: 6px;
    color: var(--foreground);
    font: 500 15px var(--mono);
  }
  .legend {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px 16px;
    margin: 0;
    padding: 8px 0 0;
    border: 0;
    color: var(--muted-foreground);
  }
  .legend label {
    flex: 1 1 230px;
    max-width: 380px;
  }
  .legend input[type="range"] {
    flex: 1;
    width: auto;
  }
  .legend .readout {
    font-size: 14px;
    text-align: right;
    min-width: 30ch;
  }
  .legend .scale {
    font-size: 0.85em;
  }
  .scale {
    display: inline-flex;
    align-items: center;
    gap: 8px;
  }
  .scale i {
    width: 88px;
    height: 10px;
    background: linear-gradient(
      to right,
      var(--heat-0),
      var(--heat-1),
      var(--heat-2),
      var(--heat-3),
      var(--heat-4)
    );
  }
  .credit {
    display: block;
    margin-top: 0.5em;
    font-size: 0.92em;
  }
  @media (max-width: 540px) {
    .scale {
      order: 2;
    }
    .legend .readout {
      text-align: left;
      min-width: 0;
    }
    .segmented {
      width: 100%;
    }
    .segmented button {
      flex-grow: 1;
    }
  }
</style>
