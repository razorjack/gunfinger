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

<style>
  .frame {
    border: 1px solid var(--border);
    border-radius: 10px;
    background: var(--surface);
    box-shadow: var(--shadow);
  }
  header {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;
    padding: 12px 16px 0;
  }
  h3 {
    font-size: 0.98em;
    font-weight: 600;
  }
  .source {
    flex: none;
    padding: 0 6px;
    border: 1px solid var(--border);
    border-radius: 4px;
    color: var(--muted-foreground);
    font-family: var(--mono);
    font-size: 0.7em;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    cursor: help;
  }
  .source.drawing {
    border-style: dashed;
  }
  .stage {
    padding: 10px 16px 14px;
  }
  figcaption {
    padding: 10px 16px 12px;
    border-top: 1px solid var(--border);
    color: var(--muted-foreground);
    font-size: 0.88em;
    line-height: 1.5;
  }
  @media (max-width: 520px) {
    header,
    .stage,
    figcaption {
      padding-inline: 10px;
    }
  }
</style>
