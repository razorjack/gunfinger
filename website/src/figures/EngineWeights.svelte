<script lang="ts">
  import { onMount } from "svelte";
  import Frame from "./Frame.svelte";
  import study from "../../../docs/publication/paper/figures/engine-weights.json";

  let { caption: description }: { caption: string } = $props();
  const { interrupted, other, speed } = study;
  let ready = $state(false);
  let omit = $state(false);
  const rest = $derived(
    omit
      ? {
          queries: other.queries - speed.queries,
          pair: other.pair - speed.pair,
          triplet: other.triplet - speed.triplet,
        }
      : other,
  );
  const observed = $derived(interrupted.queries / (interrupted.queries + rest.queries));
  const tie = 67 / 1835;
  const panel = (end: number, top: number, bottom: number, mark: number) => ({
    end,
    top,
    bottom,
    mark,
    y: (value: number) => (100 * (top - value)) / (top - bottom),
  });
  const panels = $derived([panel(1, 10, -50, observed), panel(0.1, 3, -7, tie)]);
  let share = $state(interrupted.queries / (interrupted.queries + other.queries));
  const recall = (engine: "pair" | "triplet", x: number) =>
    100 *
    (((1 - x) * rest[engine]) / rest.queries + (x * interrupted[engine]) / interrupted.queries);
  const gap = (x: number) => recall("triplet", x) - recall("pair", x);
  const difference = $derived(gap(share));
  const percent = (x: number) => (100 * x).toFixed(2) + "%";
  const signed = (n: number) =>
    Math.abs(n) < 1e-10
      ? "0.00"
      : (n > 0 ? "+" : "−") + Math.abs(n).toFixed(Math.abs(n) < 0.005 ? 4 : 2);
  onMount(() => {
    ready = true;
  });
</script>

<Frame title="When do the engines tie?" source="weights">
  <div class="label">Triplet minus pair recall · percentage points</div>
  <div class="plots">
    {#each panels as { end, top, bottom, mark, y }}
      <div>
        <strong>{end === 1 ? "All weights" : "Detail · first 10%"}</strong>
        <div class="plot" aria-hidden="true">
          {#each [top, 0, bottom] as tick}
            <div class={["rule", { zero: tick === 0 }]} style:top={y(tick) + "%"}>
              <span>{tick > 0 ? "+" : ""}{tick}</span>
            </div>
          {/each}
          <svg viewBox="0 0 100 100" preserveAspectRatio="none">
            <line x1="0" x2="100" y1={y(gap(0))} y2={y(gap(end))} />
          </svg>
          {#if end === 1 || !omit}
            <div class="guide" style:left={(100 * mark) / end + "%"}>
              <span>{end === 1 ? "Observed" : "Tie"} {percent(mark)}</span>
            </div>
          {/if}
          {#if share <= end}
            <i style:left={(100 * share) / end + "%"} style:top={y(difference) + "%"}></i>
          {/if}
          <div class="ticks">
            <span>0%</span><span>{50 * end + "%"}</span><span>{100 * end + "%"}</span>
          </div>
        </div>
      </div>
    {/each}
  </div>
  <div class="label">Interrupted share of 30 s queries · above zero favours triplets</div>
  {#if ready}
    <label class="omit">
      <input type="checkbox" bind:checked={omit} /> Drop 138 speed-change queries and hold the slider
      fixed
    </label>
    <label class="slider">
      Interruption weight <b>{percent(share)}</b>
      <input
        type="range"
        min="0"
        max="100"
        step="any"
        value={100 * share}
        aria-valuetext={percent(share)}
        oninput={(event) => (share = event.currentTarget.valueAsNumber / 100)}
      />
    </label>
    <div class="segmented" role="group" aria-label="Set interruption weight">
      <button onclick={() => (share = 0)}>None</button>
      {#if !omit}<button onclick={() => (share = tie)}>Exact tie</button>{/if}
      <button onclick={() => (share = observed)}>Observed {percent(observed)}</button>
      <button onclick={() => (share = 1)}>All</button>
    </div>
  {/if}
  <div role="status" aria-atomic="true">
    <div class="label">
      B4 joint · {percent(share)} interrupted · observed {interrupted.queries} of {(
        rest.queries + interrupted.queries
      ).toLocaleString("en-US")}
    </div>
    <div class="scores">
      <span>Pairs <b>{recall("pair", share).toFixed(2)}%</b></span>
      <span>Triplets <b>{recall("triplet", share).toFixed(2)}%</b></span>
      <span>Gap <b>{signed(difference)} pt</b></span>
    </div>
    <strong>
      {Math.abs(difference) < 1e-10
        ? "Equal recall."
        : difference > 0
          ? "Triplets answer more."
          : "Pairs answer more."}
    </strong>
    {omit ? "No tie at any weight." : "Tie at 3.65%."}
  </div>
  {#if !ready}
    <table>
      <caption>Historical B4 joint · recall at fixed weights</caption>
      <thead><tr><th>Interrupted</th><th>Pairs</th><th>Triplets</th><th>Gap (pt)</th></tr></thead>
      <tbody>
        {#each [0, tie, 0.05, 0.1, observed, 1] as x}
          <tr>
            <th scope="row">{percent(x)}</th><td>{recall("pair", x).toFixed(2)}%</td><td>
              {recall("triplet", x).toFixed(2)}%
            </td><td>{signed(gap(x))}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  {/if}
  {#snippet caption()}{@html description}{/snippet}
</Frame>

<style>
  table {
    width: 100%;
    margin-top: 1em;
    font-size: clamp(12px, 3vw, 16px);
    font-variant-numeric: tabular-nums;
  }
  td,
  th {
    padding: 0.25em 0.1em;
    text-align: right;
  }
  caption {
    text-align: left;
  }
  .plots {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 17rem), 1fr));
    gap: 1.6em;
    margin: 1em 0;
    font-size: 0.88em;
  }
  .plot * {
    transition-property: none;
  }
  @media (max-width: 380px) {
    .segmented {
      display: grid;
      grid-template-columns: 1fr 1fr;
    }
  }
  .plot {
    position: relative;
    margin: 1.2em 1.3em 1.8em 2.5em;
    height: 11em;
    font: 0.94em var(--mono);
  }
  .rule {
    position: absolute;
    width: 100%;
    border-top: 1px solid var(--border-strong);
  }
  .zero {
    border-color: var(--foreground);
  }
  .rule span {
    position: absolute;
    right: 103%;
    transform: translateY(-55%);
  }
  svg {
    position: absolute;
    width: 100%;
    height: 100%;
    overflow: visible;
  }
  line {
    stroke: var(--accent);
    stroke-width: 3;
    vector-effect: non-scaling-stroke;
  }
  .guide {
    position: absolute;
    height: 100%;
    border-left: 1px dashed currentColor;
  }
  .guide span {
    position: absolute;
    bottom: 6%;
    left: 0.45em;
    white-space: nowrap;
    background: var(--surface);
    padding: 0 0.2em;
  }
  i {
    position: absolute;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    transform: translate(-50%, -50%);
    background: var(--foreground);
    box-shadow: 0 0 0 2px var(--surface);
  }
  .ticks {
    position: absolute;
    top: 105%;
    width: 100%;
    display: flex;
    justify-content: space-between;
  }
  .label,
  .omit {
    font-size: 0.87em;
    color: var(--muted-foreground);
  }
  .omit {
    display: flex;
    align-items: center;
    gap: 0.6em;
    margin: 1em 0;
    color: inherit;
  }
  input {
    accent-color: var(--accent);
  }
  .omit input {
    width: 1.25em;
    height: 1.25em;
    flex: none;
  }
  .slider {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
  }
  .slider input {
    width: 100%;
    margin: 0;
    height: 2.5em;
    cursor: pointer;
  }
  [role="status"] {
    margin-top: 1em;
    border-top: 1px solid var(--border);
    padding-top: 0.7em;
  }
  .scores {
    display: flex;
    justify-content: space-between;
    margin: 0.6em 0;
    gap: 0.3em;
    flex-wrap: wrap;
  }
  b {
    display: block;
    font-family: var(--mono);
  }
  @media (max-width: 420px) {
    .scores {
      font-size: 0.86em;
    }
  }
</style>
