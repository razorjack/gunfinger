import assert from "node:assert/strict";
import test from "node:test";
import { readRepositoryFile } from "../../src/lib/markdown.ts";
import { figureSources, publicBins } from "../../src/lib/research-figures.ts";

test("the linked phase source rejects extra fields at every level", () => {
  const source = readRepositoryFile(figureSources.public);
  assert.equal(publicBins(source).length, 20);
  const data = JSON.parse(source);
  for (const object of [data, data.bins[0], data.bins[0].found]) {
    object.inventory = ["example"];
    assert.throws(() => publicBins(JSON.stringify(data)), /Unexpected phase fields/);
    delete object.inventory;
  }
});
