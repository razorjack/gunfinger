// Run with Node and an existing Playwright Chromium installation. All files are synthetic.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");

const dir = fs.mkdtempSync(path.join(process.env.TMPDIR, "stereo-"));
console.log("Synthetic fixtures and screenshots in", dir);
const here = name => path.join(dir, name);
const url = pathToFileURL(path.join(__dirname, "index.html")).href;

function wave(name, seconds, rate, size) {
  const head = Buffer.alloc(44);
  const bytes = seconds * rate * size;
  head.write("RIFF");
  head.writeUInt32LE(bytes + 36, 4);
  head.write("WAVEfmt ", 8);
  head.writeUInt32LE(16, 16);
  head.writeUInt16LE(1, 20);
  head.writeUInt16LE(2, 22);
  head.writeUInt32LE(rate, 24);
  head.writeUInt32LE(rate * size, 28);
  head.writeUInt16LE(size, 32);
  head.writeUInt16LE(size * 4, 34);
  head.write("data", 36);
  head.writeUInt32LE(bytes, 40);
  const fd = fs.openSync(here(name), "wx");
  fs.writeSync(fd, head);
  const second = Buffer.alloc(rate * size);
  for (let t = 0; t < seconds; t++) {
    for (let i = 0; i < rate; i++) {
      const gain = 9000 + 5000 * Math.sin(t / 18) + 3600 * Math.sin(t);
      const sample = gain * Math.sin(2 * Math.PI * 220 * i / rate);
      second.writeInt16LE(sample, i * size + size / 2 - 2);
      second.writeInt16LE(-sample, i * size + size - 2);
    }
    fs.writeSync(fd, second);
  }
  fs.closeSync(fd);
  return here(name);
}

async function run(browser) {
  const wav = wave("neutral.wav", 900, 8000, 4);
  const changed = here("different.wav");
  fs.copyFileSync(wav, changed);
  const fd = fs.openSync(changed, "r+");
  fs.writeSync(fd, Buffer.from([1]), 0, 1, 15300000);
  fs.closeSync(fd);
  const context = await browser.newContext({ offline: true, viewport: { width: 1280, height: 800 } });
  const page = await context.newPage();
  page.setDefaultTimeout(5000);
  const failures = [];
  page.on("pageerror", e => failures.push(e.message));
  page.on("console", m => { if (m.type() === "error") failures.push(m.text()); });
  page.on("request", r => {
    if (!/^(file|blob):/.test(r.url())) failures.push("External request");
  });
  const loc = id => page.locator("#" + id);
  const click = id => loc(id).click();
  const press = key => page.keyboard.press(key);
  const text = id => loc(id).innerText();
  const shot = name => page.screenshot({ path: here(name + ".png"), fullPage: true });
  const position = () => loc("seek").evaluate(s => Number(s.value));
  const seek = async ms => {
    await loc("seek").evaluate((s, value) => {
      s.value = value;
      s.dispatchEvent(new Event("input"));
    }, ms);
    await page.waitForFunction(() => !document.querySelector("audio").seeking);
    assert.ok(Math.abs((await position()) - ms) <= 1);
  };
  async function open(waveFile, copy, error, reader = "independent") {
    await loc("wav").setInputFiles(waveFile);
    await loc("take").fill("T01");
    await loc("listener").fill("L01");
    await loc("role").selectOption("ordinary");
    await loc("reader").selectOption(reader);
    await loc("resume").setInputFiles(copy ?? []);
    await click("open");
    if (error) {
      await page.waitForFunction(() => !document.querySelector("#source").disabled);
      assert.match(await text("loading"), error);
      assert.equal(await loc("workspace").isVisible(), false);
    } else await loc("workspace").waitFor();
  }
  async function download(id) {
    await click(id);
    const pending = page.waitForEvent("download");
    await click("download");
    const result = await pending;
    const dest = here(result.suggestedFilename());
    await result.saveAs(dest);
    const raw = fs.readFileSync(dest, "utf8");
    assert.ok(!raw.includes("neutral.wav") && !raw.includes(dir));
    return { dest, data: JSON.parse(raw) };
  }
  async function verify(dest) {
    await loc("verify").setInputFiles(dest);
    await loc("backup").waitFor({ state: "hidden" });
    assert.equal(await text("state"), "Verified copy");
  }
  async function mark(from, to, key = "i") {
    await seek(from);
    await press(key);
    await seek(to);
    await press("o");
  }
  async function layout(width, name) {
    await page.setViewportSize({ width, height: 800 });
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    const unlabelled = await page.evaluate(() => [...document.querySelectorAll("input,textarea,select,button")]
      .filter(e => e.offsetWidth && !(e.labels?.length || e.getAttribute("aria-label") || e.innerText)).length);
    assert.equal(unlabelled, 0);
    await shot(name);
  }
  await page.goto(url);
  assert.deepEqual(failures, []);
  await layout(390, "start");
  await open(wav);
  assert.equal(await loc("identity").isVisible(), false);
  assert.equal(await text("duration"), "15:00.000");
  await press("Space");
  await page.waitForFunction(() => document.querySelector("audio").currentTime > .15);
  await press("k");
  assert.ok(await position() >= 150 && await position() < 2000);
  const box = await loc("seek").boundingBox();
  await page.mouse.click(box.x + box.width / 2, box.y + 10);
  assert.ok(Math.abs(await position() - 450000) < 4000);
  await seek(0);
  await press("ArrowLeft");
  assert.equal(await position(), 0);
  await press("ArrowRight");
  await press("Shift+ArrowLeft");
  assert.equal(await position(), 4900);
  console.log("Playback, pointer, position and keyboard seek passed");

  await click("help");
  await loc("shortcuts").uncheck();
  await press("Escape");
  await loc("enter").focus();
  await press("i");
  assert.equal(await text("count"), "0");
  await press("Space");
  await press("z");
  assert.equal(await text("count"), "1");
  await press("Tab");
  assert.ok(await loc("exit").evaluate(b => b === document.activeElement));
  await click("help");
  await loc("shortcuts").check();
  await press("Escape");
  await press("z");
  assert.equal(await text("count"), "0");
  await seek(10000);
  await page.keyboard.down("i");
  await page.keyboard.down("i");
  await page.keyboard.up("i");
  await press("Control+i");
  assert.equal(await text("count"), "1");
  await press("o");
  assert.match(await text("message"), /precede/);
  await mark(106000, 128000);
  await press("[");
  await seek(210000);
  await click("exit");
  await press("]");
  await seek(195000);
  await press("r");
  await press("[");
  await seek(205000);
  await press("r");
  assert.match(await text("message"), /Overlapping returns/);
  assert.equal(await text("count"), "3");
  await press("]");
  await seek(362000);
  await press("o");
  await seek(120000);
  await click("inSet");
  assert.match(await text("message"), /Overlapping returns/);
  await click("remove");
  assert.equal(await text("count"), "2");
  await press("z");
  assert.equal(await text("count"), "3");
  await mark(330000, 595000);
  await mark(565000, 786000);
  await mark(758000, 900000);
  await loc("list").getByRole("button").nth(1).click();
  await press("a");
  await page.waitForFunction(() => !document.querySelector("audio").paused);
  assert.ok(Math.abs(await position() - 103500) < 1000);
  await page.waitForFunction(() => document.querySelector("audio").paused, null, { timeout: 9000 });
  assert.ok(Math.abs(await position() - 108500) < 500);
  await seek(107000);
  await click("inSet");
  await press("e");
  assert.equal(await loc("in1").inputValue(), "1:47.000");
  await loc("notes").focus();
  await page.keyboard.type("i o r z s k");
  assert.equal(await loc("notes").inputValue(), "i o r z s k");
  await loc("notes").fill("High percussion under the bass");
  await loc("support").selectOption("possible");
  await loc("in0").fill("109");
  await loc("details").getByText("Apply changes").click();
  assert.match(await text("problem"), /order/);
  await loc("in0").fill("105.5");
  await loc("in2").fill("108");
  await loc("out1").fill("200");
  await loc("details").getByText("Apply changes").click();
  assert.match(await text("problem"), /Overlapping returns/);
  await loc("out1").fill("128");
  await loc("out2").fill("196");
  await loc("details").getByText("Apply changes").click();
  assert.equal(await loc("editor").isVisible(), false);
  await press("e");
  await loc("out2").fill("130");
  await layout(390, "bounds");
  await loc("details").getByText("Apply changes").click();
  await seek(118000);
  await layout(1280, "laptop");
  await layout(390, "narrow");
  await layout(320, "small");
  console.log("Mixed inputs, overlaps, returns, undo, replay, bounds and layout passed");

  await click("save");
  await press("Escape");
  assert.equal(await text("state"), "Unsaved");
  const warned = await page.evaluate(() => {
    const event = new Event("beforeunload", { cancelable: true });
    return !dispatchEvent(event);
  });
  assert.equal(warned, true);
  const draft = await download("save");
  assert.equal(draft.data.first, null);
  const [bed, brief, back] = draft.data.marks;
  assert.equal(bed.out[1], 210000);
  assert.deepEqual(brief.in, [105500, 107000, 108000]);
  assert.equal(back.layer, brief.layer);
  assert.ok(!("identity" in brief));
  assert.equal(brief.support, "possible");
  await verify(draft.dest);
  await page.reload();
  await open(changed, draft.dest, /Different audio/);
  await open(wav, draft.dest, /listener/, "dj");
  const bad = here("bad.json");
  for (const [data, error] of [
    [{ ...draft.data, version: 2 }, /version/],
    [{ ...draft.data, marks: [bed, bed] }, /interval/],
    [{ ...draft.data, marks: [brief, { ...back, in: [120000, 120000, 120000] }] }, /Overlapping returns/],
    [{ ...draft.data, marks: [{ ...bed, identity: "exact" }] }, /interval/],
    [{ ...draft.data, marks: [{ ...bed, out: [1, 1, 1] }] }, /order/],
  ]) {
    fs.writeFileSync(bad, JSON.stringify(data));
    await open(wav, bad, error);
  }
  fs.writeFileSync(bad, "{");
  await open(wav, bad, /JSON/);
  await open(bad, null, /invalid RIFF WAV/);
  const unsupported = wave("unsupported.wav", 1, 44100, 4);
  const other = fs.openSync(unsupported, "r+");
  fs.writeSync(other, Buffer.from([254, 255]), 0, 2, 20);
  fs.closeSync(other);
  await open(unsupported, null, /Unsupported WAV encoding/);
  await open(wav, draft.dest);
  assert.equal(await position(), 118000);
  await press("i");
  await click("seal");
  assert.match(await text("message"), /End all/);
  await press("z");
  const sealed = await download("seal");
  assert.deepEqual(sealed.data.first, draft.data.marks);
  assert.equal(sealed.data.marks, null);
  await loc("verify").setInputFiles(draft.dest);
  await page.getByText(/Different copy/).waitFor();
  assert.equal(await text("state"), "Unsaved");
  await verify(sealed.dest);
  assert.equal(await loc("seal").isVisible(), false);
  assert.equal(await loc("remove").isDisabled(), true);
  await page.reload();
  await open(wav, sealed.dest);
  assert.match(await text("pass"), /Aided/);
  await loc("list").getByRole("button").nth(1).click();
  await press("e");
  await loc("identity").selectOption("exact");
  await loc("details").getByText("Apply changes").click();
  assert.match(await text("problem"), /requires/);
  await loc("identity").selectOption("disputed");
  await loc("ref").fill("X01");
  await loc("out1").fill("129");
  await loc("details").getByText("Apply changes").click();
  await mark(400000, 411000);
  const aided = await download("save");
  assert.deepEqual(aided.data.first, sealed.data.first);
  assert.equal(aided.data.marks[1].out[1], 129000);
  assert.equal(aided.data.marks[1].identity, "disputed");
  assert.equal(aided.data.marks[1].support, "possible");
  assert.equal(aided.data.marks[6].identity, "unknown");
  await verify(aided.dest);
  await page.reload();
  fs.writeFileSync(bad, JSON.stringify({ ...aided.data, marks: aided.data.marks.slice(1) }));
  await open(wav, bad, /original/);
  await open(wav, aided.dest);
  await layout(1280, "review");
  assert.deepEqual((await download("save")).data, aided.data);
  await page.reload();
  const many = Array.from({ length: 40 }, (_, i) => ({
    ...bed, id: i + 1, layer: i + 1,
    in: Array(3).fill(21000 * i), out: Array(3).fill(21000 * i + 30000),
  }));
  fs.writeFileSync(bad, JSON.stringify({ ...draft.data, marks: many, position_ms: 830000 }));
  await open(wav, bad);
  for (const width of [1280, 390]) {
    await layout(width, "busy-" + width);
    assert.ok((await loc("bands").boundingBox()).height <= 88);
    assert.ok((await loc("enter").boundingBox()).y < 650);
    for (const row of [0, 39]) {
      await loc("list").getByRole("button").nth(row).click();
      const bounds = await loc("bands").boundingBox();
      const active = await loc("bands").locator(".active").boundingBox();
      assert.ok(active.y >= bounds.y && active.y + active.height <= bounds.y + bounds.height);
    }
  }
  console.log("Shortcut toggle, same-layer conflicts, WAV encoding and 40 intervals passed");
  await page.reload();
  await open(wave("24.wav", 5, 44100, 6));
  assert.equal(await text("duration"), "0:05.000");
  assert.deepEqual(failures, []);
  console.log("Draft, seal, aided round trips, mismatches, malformed copies, 24-bit PCM and offline checks passed");
  await context.close();
}

(async () => {
  const browser = await chromium.launch({ env: { ...process.env, HOME: dir }, downloadsPath: dir });
  try {
    await run(browser);
  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
