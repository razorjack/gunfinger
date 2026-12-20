<script lang="ts">
  import { onMount } from "svelte";
  import {
    ANCHOR_BITS,
    BIN_HZ,
    DELTA_BIN_BITS,
    DELTA_FRAME_BITS,
    FRAMES_PER_SECOND,
    MAX_DELTA_BINS,
    MAX_DELTA_FRAMES,
    hashFields,
  } from "../lib/engine.ts";
  import { loadExcerpt, spectrogramImage, type Excerpt } from "../lib/excerpt.ts";
  import { count, fitCanvas, heatLut, palette, type Palette } from "../lib/figure.ts";
  import {
    binY,
    drawSpectrogram,
    drawSpectrogramAxes,
    frameX,
    spectrogramPlot,
    type View,
  } from "../lib/plot.ts";
  import { onTheme } from "../lib/theme.ts";
  import Frame from "./Frame.svelte";

  let canvas = $state<HTMLCanvasElement>();
  let excerpt = $state<Excerpt>();
  let colours = $state<Palette>();
  let width = $state(0);
  let anchor = $state(0);
  let stepping = $state(false);
  let timer = 0;
  const image = $derived(
    excerpt && colours ? spectrogramImage(excerpt.frames, heatLut(colours.heat)) : undefined,
  );
  const from = $derived(excerpt?.peaks[anchor]);
  const pairs = $derived(excerpt ? excerpt.pairs.filter((pair) => pair.anchor === anchor) : []);
  const view = $derived.by((): View => {
    const frame = from?.frame ?? 0;
    const bin = Math.max(100, Math.min(412, from?.bin ?? 0));
    return { frame0: frame - 24, frame1: frame + 84, bin0: bin - 100, bin1: bin + 100 };
  });
  const cards = $derived(
    excerpt && from
      ? pairs.map((pair) => {
          const to = excerpt!.peaks[pair.target]!;
          const fields = hashFields(from, to);
          return {
            hash: pair.hash,
            fields,
            to,
            bits: [
              fields.anchor.toString(2).padStart(ANCHOR_BITS, "0"),
              (fields.deltaBins + MAX_DELTA_BINS).toString(2).padStart(DELTA_BIN_BITS, "0"),
              fields.deltaFrames.toString(2).padStart(DELTA_FRAME_BITS, "0"),
            ],
          };
        })
      : [],
  );

  onMount(() => {
    const stopTheme = onTheme(() => (colours = palette()));
    void loadExcerpt().then((loaded) => {
      excerpt = loaded;
      // Start on a peak in the middle of the band that has both of its pairs.
      const both = (at: number): boolean =>
        loaded.pairs.filter((pair) => pair.anchor === at).length === 2;
      anchor = Math.max(
        0,
        loaded.peaks.findIndex(
          (peak, at) => peak.frame > 330 && peak.bin > 90 && peak.bin < 200 && both(at),
        ),
      );
    });
    const observer = new ResizeObserver(() => (width = canvas!.clientWidth));
    observer.observe(canvas!);
    return () => {
      stopTheme();
      observer.disconnect();
      clearInterval(timer);
    };
  });

  const move = (by: number): void => {
    if (!excerpt) return;
    anchor = (anchor + by + excerpt.peaks.length) % excerpt.peaks.length;
  };
  const stepThrough = (): void => {
    stepping = !stepping;
    clearInterval(timer);
    if (stepping) timer = window.setInterval(() => move(1), 1100);
  };

  $effect(() => {
    if (!canvas || !excerpt || !colours || !image || !from || !width) return;
    const { context, width: w, height: h } = fitCanvas(canvas);
    const plot = spectrogramPlot(w, h);
    context.fillStyle = colours.heat[0]!;
    context.fillRect(plot.x, plot.y, plot.w, plot.h);
    context.save();
    context.beginPath();
    context.rect(plot.x, plot.y, plot.w, plot.h);
    context.clip();
    const clipped: View = {
      frame0: Math.max(0, view.frame0),
      frame1: Math.min(1250, view.frame1),
      bin0: view.bin0,
      bin1: view.bin1,
    };
    const x0 = frameX(plot, view, clipped.frame0);
    const x1 = frameX(plot, view, clipped.frame1);
    drawSpectrogram(context, image, { x: x0, y: plot.y, w: x1 - x0, h: plot.h }, clipped, 0.3);
    // The target zone: 1 to 63 columns ahead, up to 63 rows above or below.
    const zx0 = frameX(plot, view, from.frame + 1);
    const zx1 = frameX(plot, view, from.frame + MAX_DELTA_FRAMES);
    const zy0 = binY(plot, view, from.bin + MAX_DELTA_BINS);
    const zy1 = binY(plot, view, from.bin - MAX_DELTA_BINS);
    context.fillStyle = colours.theme === "dark" ? "#338ced26" : "#257de01c";
    context.fillRect(zx0, zy0, zx1 - zx0, zy1 - zy0);
    context.strokeStyle = colours.track;
    context.setLineDash([5, 4]);
    context.lineWidth = 1.5;
    context.strokeRect(zx0, zy0, zx1 - zx0, zy1 - zy0);
    context.setLineDash([]);
    const targets = new Set(pairs.map((pair) => pair.target));
    for (const pair of pairs) {
      const to = excerpt.peaks[pair.target]!;
      context.strokeStyle = colours.foreground;
      context.lineWidth = 2;
      context.beginPath();
      context.moveTo(frameX(plot, view, from.frame), binY(plot, view, from.bin));
      context.lineTo(frameX(plot, view, to.frame), binY(plot, view, to.bin));
      context.stroke();
    }
    for (const [at, peak] of excerpt.peaks.entries()) {
      if (peak.frame < view.frame0 - 2 || peak.frame > view.frame1 + 2) continue;
      const x = frameX(plot, view, peak.frame);
      const y = binY(plot, view, peak.bin);
      context.beginPath();
      context.arc(x, y, at === anchor || targets.has(at) ? 6.5 : 4, 0, 7);
      context.fillStyle =
        at === anchor ? colours.mix : targets.has(at) ? colours.track : colours.faint;
      context.fill();
      context.lineWidth = 1.5;
      context.strokeStyle = colours.surface;
      context.stroke();
    }
    context.restore();
    drawSpectrogramAxes(context, plot, view, colours);
  });

  const pick = (event: PointerEvent): void => {
    if (!excerpt) return;
    const box = canvas!.getBoundingClientRect();
    const plot = spectrogramPlot(box.width, box.height);
    let best = -1;
    let distance = 20;
    for (const [at, peak] of excerpt.peaks.entries()) {
      const d = Math.hypot(
        frameX(plot, view, peak.frame) - (event.clientX - box.left),
        binY(plot, view, peak.bin) - (event.clientY - box.top),
      );
      if (d < distance) {
        distance = d;
        best = at;
      }
    }
    if (best >= 0) anchor = best;
  };
  const hz = (bins: number): string => `${Math.round(bins * BIN_HZ).toLocaleString("en-GB")} Hz`;
</script>

<Frame title="From two peaks to one number" source="browser">
  <!-- svelte-ignore a11y_no_interactive_element_to_noninteractive_role (a drawn picture: the role gives it its description) -->
  <canvas
    bind:this={canvas}
    class="figure-canvas"
    role="img"
    aria-label="A close view of the peaks around one chosen peak, the anchor. A dashed box ahead of it marks its target zone; lines join the anchor to the next two peaks inside the box."
    onpointerdown={pick}
  ></canvas>
  <div class="controls">
    <div class="segmented" role="group" aria-label="Choose the anchor">
      <button type="button" onclick={() => move(-1)}>◀ Previous peak</button>
      <button type="button" onclick={() => move(1)}>Next peak ▶</button>
    </div>
    <button type="button" class="button" onclick={stepThrough} aria-pressed={stepping}>
      {stepping ? "Stop" : "Step through the peaks"}
    </button>
    <span class="readout">
      <span class="key" style="--swatch: var(--mix)"><i></i>anchor</span>
      <span class="key" style="--swatch: var(--track)"><i></i>its two targets</span>
    </span>
  </div>
  {#if from}
    <div class="cards" aria-live="polite">
      {#each cards as card (card.hash + ":" + card.to.frame)}
        <div class="card">
          <table>
            <tbody>
              <tr>
                <th>Anchor's frequency</th>
                <td>{hz(from.bin)}, step {card.fields.anchor}</td>
                <td class="bits a">{card.bits[0]}</td>
              </tr>
              <tr>
                <th>Frequency difference</th>
                <td>
                  {card.fields.deltaBins > 0 ? "+" : card.fields.deltaBins < 0 ? "−" : ""}{Math.abs(
                    card.fields.deltaBins,
                  )} rows ({hz(Math.abs(card.fields.deltaBins))})
                </td>
                <td class="bits b">{card.bits[1]}</td>
              </tr>
              <tr>
                <th>Time difference</th>
                <td>
                  {card.fields.deltaFrames} columns ({(
                    card.fields.deltaFrames / FRAMES_PER_SECOND
                  ).toFixed(2)} s)
                </td>
                <td class="bits c">{card.bits[2]}</td>
              </tr>
            </tbody>
          </table>
          <p class="hash">
            hash <span class="bits a">{card.bits[0]}</span><span class="bits b">
              {card.bits[1]}
            </span><span class="bits c">{card.bits[2]}</span>
            = <strong>{count(card.hash)}</strong>
          </p>
        </div>
      {:else}
        <p class="readout">
          This peak has no partner inside its zone in the excerpt, so it makes no hash here.
        </p>
      {/each}
    </div>
  {/if}
  {#snippet caption()}
    Each peak is an anchor. Gunfinger looks ahead of it, 1 to 63 columns (up to a second) and up to
    63 rows above or below (±492 Hz), and pairs it with the next two peaks in that zone. A pair
    becomes a number of 21 bits: 8 for the anchor's frequency, 7 for the difference in frequency, 6
    for the difference in time. The excerpt's {count(excerpt?.peaks.length ?? 775)} peaks make
    {count(excerpt?.pairs.length ?? 1534)} such numbers. Your browser computes them; a test of the site
    compares its copy with gunfinger's own output for this excerpt, and every hash is the same. Click
    a peak to make it the anchor.
  {/snippet}
</Frame>

<style>
  canvas {
    height: clamp(260px, 34vw, 360px);
    cursor: pointer;
  }
  .cards {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 330px), 1fr));
    gap: 12px;
    margin-top: 12px;
  }
  .card {
    padding: 8px 12px;
    border: 1px solid var(--border);
    border-radius: 8px;
    background: var(--background);
    font-size: 0.88em;
  }
  table {
    width: 100%;
  }
  th,
  td {
    padding: 3px 8px 3px 0;
    border: 0;
  }
  th {
    font-weight: 400;
  }
  .bits {
    font-family: var(--mono);
    letter-spacing: 0.04em;
    text-align: right;
  }
  .hash {
    margin-top: 4px;
    padding-top: 6px;
    border-top: 1px solid var(--border);
    font-family: var(--mono);
  }
  .hash .bits {
    padding: 1px 2px;
  }
  .bits.a {
    box-shadow: inset 0 -2px 0 var(--mix);
  }
  .bits.b {
    box-shadow: inset 0 -2px 0 var(--track);
  }
  .bits.c {
    box-shadow: inset 0 -2px 0 var(--agree);
  }
</style>
