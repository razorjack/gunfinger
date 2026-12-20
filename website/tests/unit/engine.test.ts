// The page's port of the front end against the Rust core's own output for the excerpt
// (docs/publication/figures/data/fig1-speed/reference.json, written by `figure-data speed`).
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import {
  EXCERPT_FRAMES,
  EXCERPT_MARGIN_FRAMES,
  pairsOf,
  pickPeaks,
  powerFrames,
  samplesFromPcm,
} from "../../src/lib/engine.ts";

const docs = new URL("../../../docs/publication/figures/", import.meta.url);
const reference = JSON.parse(readFileSync(new URL("data/fig1-speed/reference.json", docs), "utf8"))
  .reference as { peaks: [number, number, number][]; pairs: [number, number, number][] };
const pcm = readFileSync(new URL("audio/fig1-excerpt-8k.s16le", docs));
const samples = samplesFromPcm(pcm.buffer.slice(pcm.byteOffset, pcm.byteOffset + pcm.byteLength));

const all = pickPeaks(powerFrames(samples));
const excerpt = all
  .map((peak, at) => ({ ...peak, frame: peak.frame - EXCERPT_MARGIN_FRAMES, at }))
  .filter((peak) => peak.frame >= 0 && peak.frame < EXCERPT_FRAMES);

test("the port picks the peaks the Rust core picked", () => {
  assert.equal(excerpt.length, reference.peaks.length);
  let exact = 0;
  for (const [at, [frame, bin, magnitude]] of reference.peaks.entries()) {
    const peak = excerpt[at]!;
    // The shipped samples are rounded to 16 bits, which can move a refined position by 1/64.
    assert.ok(Math.abs(peak.frame - frame) <= 1 / 64, `peak ${at} frame`);
    assert.ok(Math.abs(peak.bin - bin) <= 1 / 64, `peak ${at} bin`);
    assert.ok(Math.abs(peak.magnitude - magnitude) <= 0.5, `peak ${at} level`);
    if (peak.frame === frame && peak.bin === bin && peak.magnitude === magnitude) exact++;
  }
  console.log(`${exact} of ${reference.peaks.length} peaks equal to the last digit`);
  assert.ok(exact >= reference.peaks.length * 0.98);
});

test("the port makes the pairs and hashes the Rust core made", () => {
  const position = new Map(excerpt.map((peak, at) => [peak.at, at]));
  const pairs = pairsOf(all).flatMap(({ anchor, target, hash }) => {
    const from = position.get(anchor);
    const to = position.get(target);
    return from === undefined || to === undefined ? [] : [[from, to, hash]];
  });
  assert.equal(pairs.length, reference.pairs.length);
  let equal = 0;
  for (const [at, pair] of reference.pairs.entries())
    if (pair.every((value, field) => value === pairs[at]![field])) equal++;
  console.log(`${equal} of ${reference.pairs.length} pairs with the same hash`);
  // "How it works" says every hash is the same.
  assert.equal(equal, reference.pairs.length);
});
