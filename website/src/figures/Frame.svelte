<script lang="ts">
  import type { Snippet } from "svelte";

  interface Props {
    title: string;
    /** Where the figure's content comes from. */
    source: "engine" | "browser" | "drawing" | "comparison" | "weights";
    children: Snippet;
    caption?: Snippet;
  }
  let { title, source, children, caption }: Props = $props();

  const sources = {
    comparison: ["Drawing + results", "Illustrative lines and measured report counts"],
    weights: ["Reweighted", "Computed from historical counts at fixed thresholds"],
    engine: ["Measured", "Results from a Gunfinger run"],
    browser: ["Computed here", "Your browser analyses the excerpt"],
    drawing: ["Drawing", "Illustration of the method"],
  } as const;
</script>

<figure class="frame wide">
  <header>
    <h3>{title}</h3>
    <span class="source {source}" title={sources[source][1]}>{sources[source][0]}</span>
  </header>
  <div class="stage">
    {@render children()}
  </div>
  {#if caption}
    <figcaption>{@render caption()}</figcaption>
  {/if}
</figure>
