<script lang="ts">
  import { onMount } from "svelte";
  import Frame from "./Frame.svelte";
  import study from "../../../docs/publication/paper/figures/search-links.json";

  let { caption: description }: { caption: string } = $props();
  let ready = $state(false);
  let restore = $state(false);
  const result = $derived(restore ? study.compatible : study.ordinary);
  onMount(() => {
    ready = true;
  });
</script>

<Frame title="Which lines can link?" source="comparison">
  {#if ready}
    <div class="segmented" role="group" aria-label="Lines to keep">
      <button aria-pressed={!restore} onclick={() => (restore = false)}>Winners only</button>
      <button aria-pressed={restore} onclick={() => (restore = true)}>Restore a line</button>
    </div>
  {/if}
  <div class="label">Illustration · trial speed and hits</div>
  <div class="lines" aria-hidden="true">
    <strong>First window</strong><strong>Next window</strong>
    <div class="winner">0.996<b>11 hits</b></div>
    <div class="winner">1.004<b>11 hits</b></div>
    <div>1.000<b>Dropped</b></div>
    <div class={{ added: restore }}>1.000<b>{restore ? "10 hits" : "Dropped"}</b></div>
    <svg viewBox="0 0 100 100" preserveAspectRatio="none">
      <path d="M0 25 H38 M62 25 H100" stroke="var(--critical)" />
      {#if restore}<path d="M0 25 L100 75" stroke="var(--agree)" />{/if}
    </svg>
  </div>
  <div role="status" aria-atomic="true">
    <div class="outcome">
      {#if restore}
        <strong>Link at 0.004.</strong> Keep both winners. The first can now link to 1.000 in the next
        window.
      {:else}
        <strong>No link at 0.008.</strong> The two winners exceed the allowed difference of 0.006.
      {/if}
    </div>
    <div class="label">Measured · {study.placements} placements</div>
    {#each [["Clean answers", result.clean], ["Reports with a wrong name", result.affected], ["Wrong names", result.wrong]] as [label, value]}
      <div class="metric"><span>{label}</span><b>{value}</b></div>
    {/each}
    <div class="outcome">
      {restore
        ? "45 clean gains, one clean loss. Seven more reports name an unplayed file."
        : "A report can name more than one unplayed file."}
    </div>
  </div>
  {#if !ready}
    <div class="outcome">
      Restoring the second normal line permits a link at 0.004. With compatible selection, {study
        .compatible.clean} clean answers, {study.compatible.affected} affected reports and {study
        .compatible.wrong} wrong names.
    </div>
  {/if}
  {#snippet caption()}{@html description}{/snippet}
</Frame>

<style>
  .label {
    font-size: 0.86em;
    color: var(--muted-foreground);
    margin: 1em 0 0.45em;
  }
  .lines {
    display: grid;
    grid-template-columns: 39% 39%;
    justify-content: space-between;
    text-align: center;
    font-size: 0.94em;
    position: relative;
    gap: 0;
  }
  .lines strong {
    height: 2em;
    font-size: 0.9em;
  }
  .lines div {
    height: 4em;
    display: grid;
    align-content: center;
    font: 500 1em/1.35 var(--mono);
    color: var(--muted-foreground);
    border: 1px dashed var(--border-strong);
  }
  .lines b {
    font-size: 0.83em;
    font-weight: 400;
  }
  .lines .winner {
    background: var(--accent-wash);
    color: var(--accent);
    border: 1px solid currentColor;
  }
  .lines .added {
    color: var(--foreground);
    border: 2px solid var(--agree);
  }
  svg {
    position: absolute;
    left: 39%;
    width: 22%;
    bottom: 0;
    height: 8em;
  }
  path {
    fill: none;
    stroke-width: 3;
    vector-effect: non-scaling-stroke;
  }
  .outcome {
    margin-top: 0.7em;
    font-size: 0.92em;
  }
  .metric {
    display: flex;
    justify-content: space-between;
    gap: 1em;
    border-top: 1px solid var(--border);
    padding: 0.3em 0;
  }
  .metric b {
    font-family: var(--mono);
  }
</style>
