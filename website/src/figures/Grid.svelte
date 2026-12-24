<script lang="ts">
  import { onMount } from "svelte";
  import { count, loadJson, reducedMotion } from "../lib/figure.ts";
  import { compareBands, type Selection } from "../lib/grid.ts";
  import Frame from "./Frame.svelte";

  interface Found {
    hits: number;
    windows: number;
    confident: boolean;
  }
  interface Phase {
    phase: number;
    from: number;
    to: number;
    first: Found | null;
    second: Found | null;
    hits: number[];
    deviations: number[];
    counted: Selection[];
    shifted: Selection[];
  }
  interface GridData {
    windowSeconds: number;
    querySeconds: number;
    playSeconds: number;
    speed: number;
    phases: Phase[];
    credits: { licence: string; licenceUrl: string; attribution: string; page: string }[];
  }

  const MIN_HITS = 240;
  const MIN_WINDOWS = 3;
  let data = $state<GridData>();
  let at = $state(10);
  let moved = $state(false);
  let sliding = $state(false);
  let timer = 0;

  const phase = $derived(data?.phases[Math.min(at, (data?.phases.length ?? 1) - 1)]);
  // Hits in each half second of the query: the density strip.
  const density = $derived.by(() => {
    const bins = new Array<number>(80).fill(0);
    for (const hit of phase?.hits ?? []) bins[Math.min(79, Math.floor(hit / 50))]!++;
    return bins;
  });
  const selection = $derived(compareBands(phase?.counted ?? [], phase?.shifted ?? []));
  const active = $derived(moved ? selection.second : selection.first);
  const bands = $derived((moved ? phase?.shifted : phase?.counted) ?? []);
  const windows = $derived.by(() => {
    if (!phase) return [];
    // The first grid's windows start at 0, 10, 20 and 30 s; the moved grid's 5 s earlier.
    const counted = new Map(bands.map((band) => [band.window, band.hits]));
    const starts = moved ? [-5, 5, 15, 25, 35] : [0, 10, 20, 30];
    return starts.map((start) => {
      const index = moved ? (start + 5) / 10 : start / 10;
      return { start, hits: counted.get(index) ?? 0 };
    });
  });
  const total = $derived(windows.reduce((sum, window) => sum + window.hits, 0));
  const countedWindows = $derived(windows.filter((window) => window.hits >= 3).length);
  const confident = $derived(total >= MIN_HITS && countedWindows >= MIN_WINDOWS);
  // On a phone the drawing is half as many units wide, so that its text stays readable.
  let narrow = $state(false);
  const width = $derived(narrow ? 460 : 1000);
  const x = (seconds: number): number => ((seconds + 5) / 50) * width;

  const y = (residual: number): number => 108 - residual * 28;
  const rectangles = $derived(
    bands.map((band) => {
      const values = band.hits_index.map((i) => phase!.deviations[i]!);
      const top = y(Math.max(...values));
      return {
        start: band.window * 10 - (moved ? 5 : 0),
        top,
        height: y(Math.min(...values)) - top,
      };
    }),
  );
  const dots = $derived(
    (phase?.hits ?? [])
      .map((time, i) => ({
        time,
        i,
        deviation: phase!.deviations[i]!,
        changes: selection.gained.has(i) || selection.lost.has(i),
      }))
      .sort((a, b) => Number(a.changes) - Number(b.changes)),
  );
  const outside = $derived(phase?.deviations.filter((value) => Math.abs(value) > 3).length ?? 0);

  onMount(() => {
    void loadJson<GridData>("/data/grid.json").then((loaded) => (data = loaded));
    const phone = matchMedia("(max-width: 600px)");
    const fit = (): void => void (narrow = phone.matches);
    fit();
    phone.addEventListener("change", fit);
    return () => {
      clearInterval(timer);
      phone.removeEventListener("change", fit);
    };
  });

  const slide = (): void => {
    sliding = !sliding;
    clearInterval(timer);
    if (sliding)
      timer = window.setInterval(
        () => (at = (at + 1) % (data?.phases.length ?? 1)),
        reducedMotion() ? 1200 : 450,
      );
  };
</script>

<Frame title="One play, two ways to count" source="engine">
  {#if data && phase}
    <svg
      viewBox="0 0 {width} 222"
      class={{ narrow }}
      role="img"
      aria-label={`In this 40-second mix the track plays for 20 seconds, from ${phase.from} to ${phase.to} seconds. ${moved ? "Windows moved by 5 seconds" : "Windows at 0, 10, 20 and 30 seconds"}: ${windows
        .filter((w) => w.hits >= 3)
        .map((w) => `${w.hits} hits from ${w.start} s`)
        .join(", ")}. ${confident ? "Confident" : "Not confident"} on this grid.`}
    >
      <!-- the other audio before and after, and the play -->
      <rect x={x(0)} y="20" width={x(40) - x(0)} height="26" class="other" />
      <rect
        x={x(phase.from)}
        y="20"
        width={x(phase.to) - x(phase.from)}
        height="26"
        class="played"
      />
      <text x={x(phase.from) + 6} y="38" class="on-play">
        {narrow ? "the track" : "the track, 20 s"}
      </text>
      <text x={x(0) + 6} y="14" class="label">
        {narrow ? "40 s of a mix" : "40 s of music with the middle track highlighted"}
      </text>
      <!-- matching hits by half second -->
      {#each density as hits, bin (bin)}
        {#if hits}
          <rect
            x={x(bin / 2) + 1}
            width={x(0.5) - x(0) - 2}
            y={110 - Math.min(50, hits * 1.6)}
            height={Math.min(50, hits * 1.6)}
            class="hits"
          />
        {/if}
      {/each}
      <line x1={x(0)} x2={x(40)} y1="110.5" y2="110.5" class="axis" />
      <text x={x(0) + 6} y="62" class="label">
        {narrow ? "matching hits" : "matching hits, by half second"}
      </text>
      <!-- the windows and what each counts -->
      {#each windows as window (window.start)}
        <g class={{ counted: window.hits >= 3 }}>
          <rect
            x={x(window.start) + 2}
            y="126"
            width={x(10) - x(0) - 4}
            height="64"
            rx="5"
            class="window"
          />
          <text x={x(window.start + 5)} y="154" text-anchor="middle" class="count">
            {window.hits >= 3 ? count(window.hits) : "–"}
          </text>
          <text x={x(window.start + 5)} y="176" text-anchor="middle" class="label">
            {window.hits >= 3 ? "hits" : "none"}
          </text>
        </g>
      {/each}
      {#each [0, 10, 20, 30, 40] as tick (tick)}
        <text x={x(tick)} y="212" text-anchor="middle" class="label">{tick} s</text>
      {/each}
    </svg>
    <p class={["verdict", { yes: confident }]} aria-live="polite">
      {count(total)} hits in {countedWindows} window{countedWindows === 1 ? "" : "s"}:
      {confident ? "confident" : "not confident"} on this grid
    </p>
    <div class="controls">
      <button type="button" class="button" onclick={slide} aria-pressed={sliding}>
        {sliding ? "Stop" : "Slide the play"}
      </button>
      <label class="grow">
        The play starts at
        <input
          type="range"
          min="0"
          max={data.phases.length - 1}
          step="1"
          bind:value={at}
          aria-valuetext={`${phase.from} seconds`}
        />
        <span class="readout"><strong>{phase.from.toFixed(1)} s</strong></span>
      </label>
      <div class="segmented" role="group" aria-label="Where the windows start">
        <button type="button" aria-pressed={!moved} onclick={() => (moved = false)}>
          Windows at 0, 10, 20 s
        </button>
        <button type="button" aria-pressed={moved} onclick={() => (moved = true)}>
          Moved by 5 s
        </button>
      </div>
    </div>
    <p class="detail" aria-live="polite">
      <strong>{active.size} of {phase.hits.length} hits count.</strong>
      The 5 s shift adds {selection.gained.size} and drops {selection.lost.size}.
    </p>
    <svg
      viewBox="0 0 {width} 220"
      class={{ narrow }}
      role="img"
      aria-label={`Offset from the fit, in frames. ${moved ? "Shifted" : "Original"} windows. ${bands.map((band) => `${band.hits} hits from ${band.window * 10 - (moved ? 5 : 0)} seconds`).join(", ")}. ${outside} hits outside the plotted range.`}
    >
      <text x={x(0)} y="15" class="label">Offset from the fit (frames)</text>
      {#each [-3, 0, 3] as tick (tick)}
        <line x1={x(0)} x2={x(40)} y1={y(tick)} y2={y(tick)} class="guide" />
        <text x={x(0) - 7} y={y(tick) + 5} text-anchor="end" class="label">{tick}</text>
      {/each}
      {#each windows as w (w.start)}
        {#if w.start > 0}
          <line x1={x(w.start)} x2={x(w.start)} y1={y(3)} y2={y(-3)} class="edge" />
        {/if}
      {/each}
      {#each rectangles as { start, top, height } (start)}
        <rect x={x(start)} width={x(10) - x(0)} y={top} {height} class="band" />
      {/each}
      {#each dots as { time, i, deviation, changes } (i)}
        {#if Math.abs(deviation) <= 3}
          <circle
            cx={x(time / 100)}
            cy={y(deviation)}
            r={changes ? 5 : 2}
            class={{ selected: active.has(i), changes }}
          />
        {/if}
      {/each}
      {#each [0, 10, 20, 30, 40] as tick (tick)}
        <text x={x(tick)} y="214" text-anchor="middle" class="label">{tick} s</text>
      {/each}
    </svg>
    <p class="band-key">
      Filled dots count. Large dots switch in or out. Shading shows the winning band in each window.
      Some hits share a dot.
      {#if outside}{outside} outside ±3 frames.{/if}
    </p>
  {:else}
    <p class="readout">Loading the window counts…</p>
  {/if}
  {#snippet caption()}
    We put 20 seconds of this track between two others, slowed the middle track by 3% and searched
    21 files from a public label mix. The slider changes when the track starts. The buttons show one
    grid at a time. We replayed the count on the original alignment to find the shifted bands, then
    rounded the positions for display. The shifted option accepts a match if either grid passes.
    {#if data}
      Tracks in this example.
      {#each data.credits as credit, index (credit.page)}
        <a href={credit.page}>
          {credit.attribution}
        </a>
        (<a href={credit.licenceUrl}>{credit.licence}</a>){index < data.credits.length - 1
          ? "; "
          : "."}
      {/each}
      <a href="/material/#figure-licences">Full credits and sample sources</a>.
    {/if}
  {/snippet}
</Frame>

<style>
  svg {
    width: 100%;
    height: auto;
  }
  .detail,
  .band-key {
    text-align: center;
  }
  .detail {
    margin: 1.25rem 0 0.6rem;
  }
  .band-key {
    font-size: 0.94rem;
    color: var(--muted-foreground);
    margin: 0.35rem 0 0;
  }
  .guide {
    stroke: var(--grid);
  }
  .edge {
    stroke: var(--axis);
    stroke-dasharray: 4 3;
  }
  .band {
    fill: color-mix(in srgb, var(--agree) 14%, transparent);
    stroke: var(--agree);
  }
  circle {
    fill: var(--surface);
    stroke: var(--axis);
  }
  .selected {
    fill: var(--agree);
    stroke: none;
  }
  .changes {
    stroke: var(--accent);
    stroke-width: 2;
  }
  .selected.changes {
    fill: var(--accent);
    stroke: var(--surface);
    stroke-width: 1;
  }
  .other {
    fill: var(--sunken);
    stroke: var(--border-strong);
  }
  .played {
    fill: var(--mix);
  }
  .on-play {
    fill: #1d0d04;
    font-size: 13px;
    font-weight: 500;
  }
  .hits {
    fill: var(--agree);
  }
  .axis {
    stroke: var(--axis);
  }
  .label {
    fill: var(--muted-foreground);
    font-family: var(--mono);
    font-size: 12px;
  }
  .window {
    fill: none;
    stroke: var(--border-strong);
    stroke-dasharray: 5 4;
    stroke-width: 1.5;
  }
  .counted .window {
    fill: color-mix(in srgb, var(--agree) 14%, transparent);
    stroke: var(--agree);
    stroke-dasharray: none;
  }
  .count {
    fill: var(--foreground);
    font-family: var(--mono);
    font-size: 20px;
    font-weight: 500;
  }
  .verdict {
    margin: 2px 0 12px;
    color: var(--critical);
    font-weight: 600;
    text-align: center;
  }
  @media (max-width: 600px) {
    .verdict {
      min-height: 2lh;
    }
  }
  .verdict.yes {
    color: var(--foreground);
  }
  .narrow .label {
    font-size: 16px;
  }
  .narrow .count {
    font-size: 22px;
  }
  .narrow .on-play {
    font-size: 15px;
  }
</style>
