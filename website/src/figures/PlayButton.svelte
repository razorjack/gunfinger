<script lang="ts">
  interface Props {
    playing: boolean;
    onclick: () => void;
    label?: string;
    disabled?: boolean;
  }
  let { playing, onclick, label = "the excerpt", disabled = false }: Props = $props();
</script>

<button
  type="button"
  class="play"
  {onclick}
  {disabled}
  aria-label={playing ? `Pause ${label}` : `Play ${label}`}
>
  {#if playing}
    <svg viewBox="0 0 14 14" aria-hidden="true"><path d="M2 1h4v12H2zM8 1h4v12H8z" /></svg>
  {:else}
    <svg viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1l10 6-10 6z" /></svg>
  {/if}
</button>
