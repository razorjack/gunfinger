<script lang="ts">
  import { onMount } from "svelte";
  import { loadExcerpt, type Excerpt } from "../lib/excerpt.ts";
  import { count, fitCanvas, loadJson, palette, percent, type Palette } from "../lib/figure.ts";
  import { FilePlayer } from "../lib/player.svelte.ts";
  import { binY, drawSpectrogramAxes, frameX, spectrogramPlot, type View } from "../lib/plot.ts";
  import { onTheme } from "../lib/theme.ts";
  import Frame from "./Frame.svelte";
  import PlayButton from "./PlayButton.svelte";

  interface Condition {
    playback: "turntable" | "key-locked";
    speed: number;
    damage: string;
    bestRung: number;
    rungs: [pairs: number, hashHits: number, aligned: number, lineHits: number][];
    pairsKeptBest: number;
    pairsKeptNative: number;
    detection: { playback: string; speed: number; hits: number; windows: number } | null;
  }
  interface Measured {
    rungs: { playback: string; speed: number }[];
    conditions: Condition[];
  }

  const VIEW: View = { frame0: 300, frame1: 500, bin0: 0, bin1: 256 };
  const player = new FilePlayer();
  let canvas = $state<HTMLCanvasElement>();
  let measured = $state<Measured>();
  let excerpt = $state<Excerpt>();
  let colours = $state<Palette>();
  let width = $state(0);
  let playback = $state<"turntable" | "key-locked">("turntable");
  let at = $state(14);

  const speeds = $derived(
    measured
      ? [...new Set(measured.conditions.map((condition) => condition.speed))].sort((a, b) => a - b)
      : [1],
  );
  const speed = $derived(speeds[Math.min(at, speeds.length - 1)]!);
  const condition = $derived(
    measured?.conditions.find(
      (c) => c.damage === "none" && c.playback === playback && c.speed === speed,
    ),
  );
  const tallest = $derived(
    measured ? Math.max(...measured.conditions.flatMap((c) => c.rungs.map((rung) => rung[3]))) : 1,
  );
  const best = $derived(condition && measured ? measured.rungs[condition.bestRung] : undefined);
  const found = $derived(condition?.detection ?? null);

  onMount(() => {
    const stopTheme = onTheme(() => (colours = palette()));
    void loadJson<Measured>("/data/speed.json").then((loaded) => {
      measured = loaded;
      at = [...new Set(loaded.conditions.map((c) => c.speed))].sort((a, b) => a - b).indexOf(1.03);
    });
    void loadExcerpt().then((loaded) => (excerpt = loaded));
    const observer = new ResizeObserver(() => (width = canvas!.clientWidth));
    observer.observe(canvas!);
    return () => {
      stopTheme();
      observer.disconnect();
      player.pause();
    };
  });

  $effect(() => {
    player.setSpeed(speed, playback === "key-locked");
  });

  // Where the track's peaks land when it is played at this speed: a turntable divides every
  // time by the speed and multiplies every frequency by it; key lock changes the times only.
  $effect(() => {
    if (!canvas || !excerpt || !colours || !width) return;
    const { context, width: w, height: h } = fitCanvas(canvas);
    const plot = spectrogramPlot(w, h);
    context.fillStyle = colours.sunken;
    context.fillRect(plot.x, plot.y, plot.w, plot.h);
    drawSpectrogramAxes(context, plot, VIEW, colours);
    context.save();
    context.beginPath();
    context.rect(plot.x, plot.y, plot.w, plot.h);
    context.clip();
    const origin = VIEW.frame0;
    for (const peak of excerpt.peaks) {
      if (peak.frame < VIEW.frame0 - 40 || peak.frame > VIEW.frame1 + 40) continue;
      context.beginPath();
      context.arc(frameX(plot, VIEW, peak.frame), binY(plot, VIEW, peak.bin), 4.5, 0, 7);
      context.lineWidth = 1.6;
      context.strokeStyle = colours.track;
      context.stroke();
    }
    for (const peak of excerpt.peaks) {
      if (peak.frame < VIEW.frame0 - 40 || peak.frame > VIEW.frame1 + 40) continue;
      const frame = origin + (peak.frame - origin) / speed;
      const bin = playback === "turntable" ? peak.bin * speed : peak.bin;
      context.beginPath();
      context.arc(frameX(plot, VIEW, frame), binY(plot, VIEW, bin), 2.6, 0, 7);
      context.fillStyle = colours.mix;
      context.fill();
    }
    context.restore();
  });
</script>

<Frame title="Change the speed and climb the ladder" source="engine">
  <div class="controls top">
    <PlayButton
      playing={player.playing}
      onclick={() => player.toggle()}
      label="the excerpt at this speed"
    />
    <label class="grow">
      Speed
      <input
        type="range"
        min="0"
        max={speeds.length - 1}
        step="1"
        bind:value={at}
        aria-valuetext={`${percent(speed, 0)} speed`}
      />
      <span class="readout"><strong>{percent(speed, 0)}</strong></span>
    </label>
    <div class="segmented" role="group" aria-label="How the speed is changed">
      <button
        type="button"
        aria-pressed={playback === "turntable"}
        onclick={() => (playback = "turntable")}
      >
        Turntable
      </button>
      <button
        type="button"
        aria-pressed={playback === "key-locked"}
        onclick={() => (playback = "key-locked")}
      >
        Key lock
      </button>
    </div>
  </div>
  <div class="panels">
    <div>
      <p class="small muted">
        <span class="key" style="--swatch: var(--track)">
          <i class="ring"></i>Original peaks
        </span>
        <span class="key" style="--swatch: var(--mix)"><i></i>Played at {percent(speed, 0)}</span>
        (illustration)
      </p>
      <!-- svelte-ignore a11y_no_interactive_element_to_noninteractive_role (a drawn picture: the role gives it its description) -->
      <canvas
        bind:this={canvas}
        class="figure-canvas"
        role="img"
        aria-label={`Three seconds of the track's peaks as rings, and as dots where the same peaks land when the track is played at ${percent(speed, 0)} ${playback === "turntable" ? "on a turntable: earlier or later in time and higher or lower in frequency" : "with key lock: earlier or later in time, at the same frequency"}.`}
      ></canvas>
    </div>
    <div class="ladder">
      {#if measured && condition}
        {#each ["turntable", "key-locked"] as kind (kind)}
          <p class="small muted">
            <strong>{kind === "turntable" ? "Turntable" : "Key lock"}</strong> · 41 speeds
          </p>
          <svg
            viewBox="0 0 410 70"
            preserveAspectRatio="none"
            role="img"
            aria-label={`Hits found on each assumed ${kind === "turntable" ? "turntable" : "key-lock"} speed from minus 8 to plus 8 percent. Tallest: ${Math.max(...condition.rungs.filter((_, rung) => measured!.rungs[rung]!.playback === kind).map((rung) => rung[3]))} hits.`}
          >
            {#each measured.rungs as rung, index (index)}
              {#if rung.playback === kind}
                <rect
                  x={(index % 41) * 10 + 1}
                  width="8"
                  y={70 - Math.max(1, (condition.rungs[index]![3] / tallest) * 68)}
                  height={Math.max(1, (condition.rungs[index]![3] / tallest) * 68)}
                  class={{ best: index === condition.bestRung && found !== null }}
                >
                  <title>{percent(rung.speed)}: {condition.rungs[index]![3]} hits</title>
                </rect>
              {/if}
            {/each}
          </svg>
          <div class="scale small muted" aria-hidden="true">
            <span>−8%</span><span>−4%</span><span>0</span><span>+4%</span><span>+8%</span>
          </div>
        {/each}
      {/if}
    </div>
  </div>
  {#if condition}
    <dl class="stats" aria-live="polite">
      <div>
        <dt>Matching hashes at normal speed</dt>
        <dd>{count(condition.pairsKeptNative)} of 1,534</dd>
      </div>
      <div>
        <dt>
          On the best rung{best && found
            ? ` (${best.playback === "turntable" ? "turntable" : "key lock"} ${percent(best.speed)})`
            : ""}
        </dt>
        <dd>{count(condition.pairsKeptBest)} of 1,534</dd>
      </div>
      <div>
        <dt>Search result</dt>
        <dd>
          {#if found}
            {count(found.hits)} hits at {percent(found.speed, 2)}{found.playback === "key-locked"
              ? ", key lock"
              : ""}
          {:else}
            nothing found
          {/if}
        </dd>
      </div>
    </dl>
  {/if}
  {#snippet caption()}
    Try the same speed with and without key lock. The dots show how peaks move in each case. Each
    bar counts hits that line up at one assumed speed. Gunfinger fits the final speed to the hits,
    so it can fall between rungs. We measured the bars and counts by searching the excerpt against
    its own track at 23 speeds in each mode. Beyond ±8% the ladder ends and the search finds nothing
    here.
  {/snippet}
</Frame>

<style>
  .top {
    margin: 0 0 10px;
  }
  .panels {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px 20px;
    align-items: start;
  }
  canvas {
    height: 240px;
  }
  .ladder svg {
    width: 100%;
    height: 78px;
    margin-top: 4px;
    border-bottom: 1px solid var(--axis);
  }
  .ladder strong {
    color: var(--foreground);
  }
  .ladder p:not(:first-child) {
    margin-top: 14px;
  }
  rect {
    fill: var(--faint-foreground);
  }
  rect.best {
    fill: var(--agree);
  }
  .scale {
    display: flex;
    justify-content: space-between;
    font-family: var(--mono);
    font-size: 0.72em;
  }
  @media (max-width: 760px) {
    .panels {
      grid-template-columns: 1fr;
    }
    canvas {
      height: 220px;
    }
  }
</style>
