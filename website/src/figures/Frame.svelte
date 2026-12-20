<script lang="ts">
  import type { Snippet } from "svelte";

  interface Props {
    title: string;
    /** Where the figure's content comes from. */
    source: "engine" | "browser" | "drawing";
    children: Snippet;
    caption?: Snippet;
  }
  let { title, source, children, caption }: Props = $props();

  const sources = {
    engine: ["Measured", "Data written by gunfinger's own code"],
    browser: ["Computed here", "Computed in your browser by a port of gunfinger's front end"],
    drawing: ["Drawing", "An illustration, not data"],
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
