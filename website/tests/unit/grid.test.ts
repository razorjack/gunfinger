import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { compareBands, type Selection } from "../../src/lib/grid.ts";

const file = new URL(
  "../../../docs/publication/figures/data/fig2-grid/true-play.json",
  import.meta.url,
);
const { phases } = JSON.parse(readFileSync(file, "utf8"));

test("the same measured hits can enter and leave the count", () => {
  const evidence = phases[10].true_file.first_evidence;
  const { first, second, gained, lost } = compareBands(
    evidence.counted,
    evidence.counted_replayed_at_5,
  );
  assert.deepEqual([first.size, second.size, gained.size, lost.size], [633, 644, 15, 4]);
  assert.ok([...lost].every((i) => first.has(i) && !second.has(i)));
  assert.ok([...gained].every((i) => !first.has(i) && second.has(i)));
});

test("each band's entries belong to one window and fit within two frames", () => {
  for (const phase of phases) {
    const { hit_seconds, hit_deviations, counted, counted_replayed_at_5 } =
      phase.true_file.first_evidence;
    assert.equal(hit_seconds.length, hit_deviations.length);
    for (const [shift, bands] of [
      [0, counted],
      [5, counted_replayed_at_5],
    ] as [number, Selection[]][]) {
      const used = new Set<number>();
      for (const band of bands) {
        assert.equal(band.hits_index.length, band.hits);
        assert.ok(band.hits >= 3);
        const residuals = band.hits_index.map((i) => hit_deviations[i]);
        assert.ok(Math.max(...residuals) - Math.min(...residuals) <= 2.000001);
        for (const i of band.hits_index) {
          assert.ok(!used.has(i));
          used.add(i);
          const time = hit_seconds[i] + shift;
          // The export rounds times to hundredths after selecting each band.
          assert.ok(time >= 10 * band.window && time <= 10 * (band.window + 1));
        }
      }
    }
  }
});
