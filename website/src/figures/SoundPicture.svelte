<script lang="ts">
  import { onMount } from "svelte";
  import { BIN_HZ, FRAMES_PER_SECOND, PROFILE } from "../lib/engine.ts";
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
  let hover = $state<{ seconds: number; hz: number; db: number } | null>(null);
  let heard = $state<"released" | "engine">("released");
  const released = new FilePlayer();
  const engine = new SamplePlayer();
  const player = $derived(heard === "released" ? released : engine);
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
    context.fillStyle = colours.muted;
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
      context.fillRect(wave.x + x, middle - high * scale, 1, Math.max(1, (high - low) * scale));
    }
    drawSpectrogram(context, image, picture, WHOLE);
    drawSpectrogramAxes(context, picture, WHOLE, colours);
    context.font = FONT;
    context.fillStyle = colours.muted;
    context.textAlign = "right";
    context.textBaseline = "middle";
    context.fillText("wave", wave.x - 7, wave.y + wave.h / 2);
    // The playhead, through both pictures.
    const x = Math.round(frameX(picture, WHOLE, player.time * FRAMES_PER_SECOND)) + 0.5;
    context.strokeStyle = colours.accent;
    context.lineWidth = 2;
    context.beginPath();
    context.moveTo(x, wave.y);
    context.lineTo(x, picture.y + picture.h);
    context.stroke();
  });

  const point = (event: PointerEvent): { seconds: number; bin: number; inside: boolean } => {
    const box = canvas!.getBoundingClientRect();
    const { picture } = plots(box.width, box.height);
    const frame = xFrame(picture, WHOLE, event.clientX - box.left);
    const bin = yBin(picture, WHOLE, event.clientY - box.top);
    return {
      seconds: Math.max(0, Math.min(EXCERPT_SECONDS - 0.05, frame / FRAMES_PER_SECOND)),
      bin,
      inside: frame >= 0 && frame < 1250 && bin >= 0 && bin < 512,
    };
  };
  const onmove = (event: PointerEvent): void => {
    const { seconds, bin, inside } = point(event);
    if (!excerpt || !inside) {
      hover = null;
      return;
    }
    const frame = excerpt.frames[Math.floor(seconds * FRAMES_PER_SECOND) + 24]!;
    hover = { seconds, hz: bin * BIN_HZ, db: 10 * Math.log10(frame[Math.floor(bin)]!) };
    if (event.buttons === 1) player.seek(seconds);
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
    aria-label="The excerpt's waveform above its spectrogram: time runs left to right over 20 seconds, frequency bottom to top from 0 to 4 kHz, darker where louder. Bass notes are bright bands at the bottom, drum hits are vertical streaks."
    onpointermove={onmove}
    onpointerdown={(event) => player.seek(point(event).seconds)}
    onpointerleave={() => (hover = null)}
  ></canvas>
  <div class="controls">
    <PlayButton playing={player.playing} onclick={() => player.toggle()} />
    <label class="grow">
      <span class="visually-hidden">Position in the excerpt</span>
      <input
        type="range"
        min="0"
        max={EXCERPT_SECONDS}
        step="0.1"
        value={player.time}
        oninput={(event) => player.seek(Number(event.currentTarget.value))}
        aria-valuetext={`${player.time.toFixed(1)} seconds`}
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
  <p class="readout" aria-live="off">
    {#if hover}
      <strong>{hover.seconds.toFixed(2)} s</strong> ·
      <strong>{Math.round(hover.hz).toLocaleString("en-GB")} Hz</strong> ·
      <strong>{hover.db.toFixed(0)} dB</strong>
    {:else}
      Point at the picture to read a time, a frequency and a level. Click to play from there.
    {/if}
  </p>
  {#if released.failed}
    <p class="readout">The released file did not load; "As gunfinger hears it" still plays.</p>
  {/if}
  {#snippet caption()}
    Top: the waveform, the air pressure at each moment. Below: the same 20 s as a spectrogram, drawn
    by your browser from the 8 kHz samples with gunfinger's own settings (a Hann window of 1,024
    samples every 128 samples: {BIN_HZ.toFixed(1)} Hz per row, 16 ms per column). "As gunfinger hears
    it" plays those samples: mono, nothing above 4 kHz.
    {#if excerpt}
      Audio: {excerpt.reference.credit.excerpt.replace(" of the file", "")} of "{excerpt.reference
        .credit.title}" by {excerpt.reference.credit.artist},
      <a href={excerpt.reference.credit.licence_url}>{excerpt.reference.credit.licence}</a>
      (<a href={excerpt.reference.credit.release_page}>release page</a>).
    {/if}
  {/snippet}
</Frame>

<style>
  canvas {
    height: clamp(300px, 44vw, 440px);
    cursor: crosshair;
  }
  .readout {
    margin-top: 8px;
    min-height: 1.5em;
  }
</style>
