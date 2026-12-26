<script lang="ts">
  import { onMount } from "svelte";
  import Frame from "./Frame.svelte";
  import study from "../../../docs/publication/paper/figures/cue-placement.json";

  let { caption: captionHtml }: { caption: string } = $props();
  const { querySeconds, cueSeconds, copySeconds, original, additional, queriesPerSide } = study;
  const position = (seconds: number) => `${(seconds / querySeconds) * 100}%`;
  let placement = $state(study.placements[0]!);
  const onset = $derived(placement.onset);
  const strips = $derived(
    (["last", "first"] as const).map((side) => {
      const start = side === "last" ? onset + cueSeconds - copySeconds : onset;
      const end = start + copySeconds;
      const windows = 1 + additional.filter((t) => start < t && t < end).length;
      return { side, start, end, windows, affected: placement[side] };
    }),
  );
  let ready = $state(false);
  onMount(() => {
    ready = true;
  });
</script>

<Frame title="Move the silence" source="engine">
  <div class="timing">
    {#if ready}
      <div class="segmented" role="group" aria-label="Silence before the cue">
        {#each study.placements as choice}
          <button aria-pressed={onset === choice.onset} onclick={() => (placement = choice)}>
            {choice.onset} s before
          </button>
        {/each}
      </div>
    {:else}
      <strong>{onset} s before</strong>
    {/if}
    <span>{querySeconds - onset - cueSeconds} s after</span>
  </div>
  <div class="scale" aria-hidden="true">
    <div>Original grid (seconds)</div>
    <div class="ruler">
      {#each [0, ...original] as t}
        <span style:left={position(t)}>{t}</span>
      {/each}
    </div>
    <div>Second grid</div>
    <div class="ruler second">
      {#each [0, ...additional, querySeconds] as t}
        <span style:left={position(t)}>{t}</span>
      {/each}
    </div>
  </div>
  <div class="visually-hidden">
    The original grid divides the recording at {original.join(", ")} seconds. The second grid divides
    it at {additional.join(", ")} seconds.
  </div>
  <div class="results" role="status" aria-atomic="true">
    <span class="visually-hidden">
      {cueSeconds} second cues starting at {onset} seconds. Silence after each cue lasts
      {querySeconds - onset - cueSeconds} seconds.
    </span>
    {#each strips as { side, start, end, windows, affected }}
      <div class="result">
        <div class="row">
          <strong>Shared {side} · {start}–{end} s</strong>
          <span>Touches {windows} windows</span>
        </div>
        <div class="strip" aria-hidden="true">
          <div class="cue" style:left={position(onset)} style:width={position(cueSeconds)}></div>
          <div class="copy" style:left={position(start)} style:width={position(copySeconds)}></div>
          {#each additional as t}
            <i style:left={position(t)}></i>
          {/each}
        </div>
        <div class="outcome">
          Extra name on <b>{affected} of {queriesPerSide}</b> queries
        </div>
      </div>
    {/each}
  </div>
  <div class="explanation">
    Stripes mark the shared {copySeconds} s of each {cueSeconds} s cue. Lines mark the second grid’s boundaries.
  </div>
  {#snippet caption()}
    {@html captionHtml}
  {/snippet}
</Frame>

<style>
  .timing,
  .row {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 4px 8px;
    font-variant-numeric: tabular-nums;
  }
  .timing,
  .scale,
  .row,
  .explanation,
  .outcome {
    font-size: max(15px, 0.92em);
    color: var(--muted-foreground);
  }
  .timing {
    align-items: center;
    min-height: 50px;
    justify-content: flex-start;
    gap: 12px;
  }
  .segmented button {
    min-height: 44px;
    font-size: 1em;
  }
  [aria-pressed="true"] {
    font-weight: 700;
    text-decoration: underline;
    text-underline-offset: 4px;
  }
  .scale,
  .results {
    margin: 16px 8px 0;
  }
  .scale {
    display: grid;
    gap: 6px;
  }
  .ruler {
    position: relative;
    height: 24px;
    border-bottom: 1px solid var(--axis);
    font: 500 14px/1 var(--mono);
  }
  .ruler span {
    position: absolute;
    transform: translateX(-50%);
  }
  .ruler span::after {
    content: "";
    display: block;
    margin: 3px auto 0;
    height: 10px;
    width: 1px;
    background: currentColor;
  }
  .second,
  strong,
  .outcome {
    color: var(--foreground);
  }
  .second {
    border-width: 2px;
    border-color: currentColor;
  }
  .result + .result {
    margin-top: 16px;
  }
  .strip {
    position: relative;
    height: 32px;
    margin: 8px 0;
    background: var(--sunken);
  }
  .strip > * {
    transition-property: none;
    position: absolute;
    inset-block: 0;
  }
  .cue {
    background: var(--accent-wash);
    border: 1px solid var(--accent);
  }
  .copy {
    background:
      repeating-linear-gradient(120deg, var(--track) 0 2px, transparent 2px 6px),
      color-mix(in srgb, var(--track) 14%, var(--surface));
    border: 1px solid var(--track);
  }
  .strip i {
    inset-block: -5px;
    width: 2px;
    margin-left: -1px;
    background: var(--foreground);
    box-shadow: 0 0 0 1px var(--surface);
  }
  .outcome {
    font-variant-numeric: tabular-nums;
  }
  .outcome b {
    color: var(--accent);
    font-size: 1.12em;
    font-weight: 650;
  }
  .explanation {
    margin-top: 16px;
    max-width: var(--measure);
  }
</style>
