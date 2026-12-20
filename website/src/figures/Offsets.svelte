<script lang="ts">
  import { onMount } from "svelte";
  import { FRAMES_PER_SECOND } from "../lib/engine.ts";
  import { clock, count, fitCanvas, loadJson, palette, type Palette } from "../lib/figure.ts";
  import type { MixData } from "../lib/mix-data.ts";
  import { FONT } from "../lib/plot.ts";
  import { onTheme } from "../lib/theme.ts";
  import Frame from "./Frame.svelte";

  // The search's own tolerance: hits whose offsets lie within 2 frames (32 ms) of each other
  // are one line. The histogram's bars are as wide, with one of them centred on the line.
  const BUCKET_SECONDS = 2 / FRAMES_PER_SECOND;

  let scatter = $state<HTMLCanvasElement>();
  let histogram = $state<HTMLCanvasElement>();
  let mix = $state<MixData>();
  let colours = $state<Palette>();
  let width = $state(0);
  let chosen = $state<number | null>(null);
  let near = $state(true);
  let removed = $state(false);

  const window = $derived(mix?.windows[0]);
  const files = $derived(window ? window.best.files : []);
  // The file with the most agreeing hits: the record playing in these ten seconds.
  const played = $derived(files[0]);
  const options = $derived(
    window
      ? files
          .filter((file) => window.best.hits[file.file] !== undefined)
          .map((file, at) => ({
            ...file,
            label:
              file.entry >= 0
                ? mix!.entries[file.entry]!.name
                : `Another track of the library (${String.fromCharCode(64 + at)})`,
          }))
          .filter((file) => !(removed && file.file === played?.file))
      : [],
  );
  const current = $derived(options.find((file) => file.file === chosen) ?? options[0]);
  const ranked = $derived(
    files.filter((file) => !(removed && file.file === played?.file)).map((file) => file.line),
  );
  const strongest = $derived(ranked.length ? Math.max(...ranked) : 0);
  const speedLabel = $derived(window ? window.best.speed.toFixed(3) : "");

  // The list no longer offers a track that was left out.
  $effect(() => {
    if (current && chosen !== current.file) chosen = current.file;
  });

  onMount(() => {
    const stopTheme = onTheme(() => (colours = palette()));
    void loadJson<MixData>("/data/mix.json").then((loaded) => {
      mix = loaded;
      chosen = loaded.windows[0]!.best.files[0]!.file;
    });
    const observer = new ResizeObserver(() => (width = scatter!.clientWidth));
    observer.observe(scatter!);
    return () => {
      stopTheme();
      observer.disconnect();
    };
  });

  $effect(() => {
    if (!scatter || !histogram || !window || !colours || !current || !width) return;
    const speed = window.best.speed;
    const hits = window.best.hits[current.file] ?? [];
    const start = window.startSeconds;
    // The engine marked the hits of the file's largest agreeing group; from 3 they are a line.
    const isLine = current.line >= 3;

    // Left: every hit of this file, mix time against the file's time.
    {
      const { context, width: w, height: h } = fitCanvas(scatter);
      const plot = { x: 58, y: 8, w: w - 58 - 22, h: h - 8 - 40 };
      const fileTimes = hits.map(([, seconds]) => seconds);
      const centre = speed * (start + 5) + current.offset;
      const [low, high] =
        near && current.line >= 3
          ? [centre - 14, centre + 14]
          : [0, Math.max(60, ...fileTimes) * 1.02];
      const x = (seconds: number): number => plot.x + ((seconds - start) / 10) * plot.w;
      const y = (seconds: number): number =>
        plot.y + plot.h - ((seconds - low) / (high - low)) * plot.h;
      context.fillStyle = colours.sunken;
      context.fillRect(plot.x, plot.y, plot.w, plot.h);
      context.font = FONT;
      context.strokeStyle = colours.axis;
      context.fillStyle = colours.muted;
      context.textAlign = "center";
      context.textBaseline = "top";
      for (let t = 0; t <= 10; t += 2) {
        context.fillText(clock(start + t), x(start + t), plot.y + plot.h + 6);
      }
      context.fillText("time in the mix", plot.x + plot.w / 2, plot.y + plot.h + 22);
      context.textAlign = "right";
      context.textBaseline = "middle";
      const step = high - low > 100 ? 60 : 5;
      for (let t = Math.ceil(low / step) * step; t <= high; t += step)
        context.fillText(clock(t), plot.x - 7, y(t));
      context.save();
      context.translate(12, plot.y + plot.h / 2);
      context.rotate(-Math.PI / 2);
      context.textAlign = "center";
      context.fillText("time in the track", 0, 0);
      context.restore();
      context.save();
      context.beginPath();
      context.rect(plot.x, plot.y, plot.w, plot.h);
      context.clip();
      for (const pass of [false, true]) {
        for (const [mixSeconds, fileSeconds, agrees] of hits) {
          if ((isLine && agrees === 1) !== pass) continue;
          context.beginPath();
          context.arc(x(mixSeconds), y(fileSeconds), pass ? 3 : 1.8, 0, 7);
          context.fillStyle = pass ? colours.agree : colours.faint;
          context.globalAlpha = pass ? 1 : 0.7;
          context.fill();
        }
      }
      context.restore();
    }

    // Right: the same hits counted by offset, in bars as wide as a line may be.
    {
      const { context, width: w, height: h } = fitCanvas(histogram);
      const plot = { x: 40, y: 8, w: w - 40 - 12, h: h - 8 - 40 };
      const offsets = hits.map(([mixSeconds, fileSeconds]) => fileSeconds - speed * mixSeconds);
      const low = Math.min(...offsets);
      const high = Math.max(...offsets);
      // [hits, those of the line] of each bar. The line's hits are counted in the bar centred
      // on the line's mean offset: they lie within 32 ms of each other, so within 32 ms of it.
      const buckets = new Map<number, [number, number]>();
      for (const [at, offset] of offsets.entries()) {
        const onLine = isLine && hits[at]![2] === 1;
        const bucket = onLine ? 0 : Math.round((offset - current.offset) / BUCKET_SECONDS);
        const counted = buckets.get(bucket) ?? [0, 0];
        counted[0]++;
        if (onLine) counted[1]++;
        buckets.set(bucket, counted);
      }
      const top = Math.max(10, ...[...buckets.values()].map(([hitCount]) => hitCount));
      const x = (offset: number): number => plot.x + ((offset - low) / (high - low || 1)) * plot.w;
      const y = (hitCount: number): number => plot.y + plot.h - (hitCount / top) * plot.h;
      context.fillStyle = colours.sunken;
      context.fillRect(plot.x, plot.y, plot.w, plot.h);
      context.font = FONT;
      context.fillStyle = colours.muted;
      context.textAlign = "right";
      context.textBaseline = "middle";
      for (const tick of [0, Math.round(top / 2), top])
        context.fillText(String(tick), plot.x - 7, y(tick));
      context.textAlign = "center";
      context.textBaseline = "top";
      context.fillText(
        `offset: track time − ${speed.toFixed(3)} × mix time`,
        plot.x + plot.w / 2,
        plot.y + plot.h + 22,
      );
      context.fillText("earlier", plot.x + 24, plot.y + plot.h + 6);
      context.fillText("later", plot.x + plot.w - 20, plot.y + plot.h + 6);
      for (const [bucket, [hitCount, lineCount]] of buckets) {
        const line = lineCount > 0;
        const at = x(current.offset + bucket * BUCKET_SECONDS);
        const wide = line ? 2 : 0.75;
        context.fillStyle = colours.faint;
        context.fillRect(at - wide, y(hitCount), 2 * wide, plot.y + plot.h - y(hitCount));
        if (line) {
          context.fillStyle = colours.agree;
          context.fillRect(at - wide, y(lineCount), 2 * wide, plot.y + plot.h - y(lineCount));
        }
      }
    }
  });
</script>

<Frame title="Ten seconds of a real mix against 265 tracks" source="engine">
  <div class="controls top">
    <label>
      Track
      <select bind:value={chosen}>
        {#each options as option (option.file)}
          <option value={option.file}>{option.label}</option>
        {/each}
      </select>
    </label>
    <div class="segmented" role="group" aria-label="How much of the track is shown">
      <button type="button" aria-pressed={near} onclick={() => (near = true)}>
        Around the line
      </button>
      <button type="button" aria-pressed={!near} onclick={() => (near = false)}>Whole track</button>
    </div>
  </div>
  <div class="panels">
    <div>
      <!-- svelte-ignore a11y_no_interactive_element_to_noninteractive_role (a drawn picture: the role gives it its description) -->
      <canvas
        bind:this={scatter}
        class="figure-canvas"
        role="img"
        aria-label={current
          ? `Every hash hit of the chosen track in these ten seconds, as dots: time in the mix across, time in the track upwards. ${current.line >= 3 ? `${current.line} of its ${current.hits} hits lie on one straight line.` : `Its ${current.hits} hits are scattered; at most ${current.line} agree.`}`
          : "Loading"}
      ></canvas>
    </div>
    <div>
      <!-- svelte-ignore a11y_no_interactive_element_to_noninteractive_role (a drawn picture: the role gives it its description) -->
      <canvas
        bind:this={histogram}
        class="figure-canvas"
        role="img"
        aria-label={current
          ? `The same hits counted by their offset, the track's time minus ${speedLabel} times the mix's. ${current.line >= 3 ? `One offset holds the ${current.line} hits of the line.` : "No offset stands out."}`
          : "Loading"}
      ></canvas>
    </div>
  </div>
  {#if window && current}
    <p class="readout" aria-live="polite">
      <strong>{count(current.hits)} hits</strong> on this track,
      {#if current.line >= 3}
        <strong>{current.line}</strong> of them on one line.
      {:else}
        no line: at most <strong>{current.line}</strong> of them agree, and a line needs 3.
      {/if}
      <span class="key" style="--swatch: var(--agree)"><i></i>on the line</span>
      <span class="key" style="--swatch: var(--faint-foreground)"><i></i>elsewhere</span>
    </p>
    <div class="ranking">
      <p class="small">
        <strong>The most hits that agree, for each of the {ranked.length} tracks</strong>, tallest
        first.
        {#if removed}
          Among the other {ranked.length} tracks the most is {strongest}: nothing to report.
        {:else}
          One track has {strongest}; the next has {files[1]?.line}.
        {/if}
      </p>
      <svg
        viewBox="0 0 {files.length * 3} 60"
        preserveAspectRatio="none"
        role="img"
        aria-label={`Bars for ${ranked.length} tracks; the tallest is ${strongest} agreeing hits.`}
      >
        {#each ranked as line, at (at)}
          <rect
            x={at * 3}
            y={60 - Math.max(0.6, (line / Math.max(strongest, 20)) * 58)}
            width="2"
            height={Math.max(0.6, (line / Math.max(strongest, 20)) * 58)}
            class={{ played: !removed && at === 0 }}
          />
        {/each}
      </svg>
      <label class="small">
        <input type="checkbox" bind:checked={removed} />
        Leave the playing track out of the picture
      </label>
    </div>
  {/if}
  {#snippet caption()}
    The mix is Stakka &amp; Skynet's Knowledge Magazine mix (2000), from 33:20 to 33:30; the library
    is the 265 files it was developed on. {#if window}These ten seconds made
      {count(window.rungs.find((rung) => rung.speed === window.best.speed)?.pairs ?? 0)} hashes, which
      met {count(window.best.totalHits)} entries of the index, spread over all {files.length} tracks:
      a hash of 21 bits is shared by many places in many tracks.{/if} A single hit means nothing. What
    tells the playing track apart is that its hits agree: the same offset between mix and track, again
    and again. The record turns 2.8% fast here, so the offset is the track's time minus 1.028 times the
    mix's time (next section). The green hits are the ones gunfinger's own search counted as the line:
    hits whose offsets lie within 32 ms of each other. This is the first, quick pass, which leaves out
    the 1% most common hashes. Only the tracks gunfinger found in the mix are named.
  {/snippet}
</Frame>

<style>
  .top {
    margin: 0 0 10px;
  }
  select {
    max-width: min(100%, 420px);
    padding: 5px 8px;
    border: 1px solid var(--border-strong);
    border-radius: 6px;
    background: var(--surface);
  }
  .panels {
    display: grid;
    grid-template-columns: 3fr 2fr;
    gap: 12px;
  }
  canvas {
    height: 300px;
  }
  @media (max-width: 700px) {
    .panels {
      grid-template-columns: 1fr;
    }
    canvas {
      height: 240px;
    }
  }
  .readout {
    margin-top: 8px;
  }
  .ranking {
    margin-top: 14px;
    padding-top: 12px;
    border-top: 1px solid var(--border);
  }
  .ranking svg {
    width: 100%;
    height: 64px;
    margin: 8px 0;
  }
  rect {
    fill: var(--faint-foreground);
  }
  rect.played {
    fill: var(--agree);
  }
  .ranking label {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
  }
  input[type="checkbox"] {
    width: 16px;
    height: 16px;
    accent-color: var(--accent-strong);
  }
</style>
