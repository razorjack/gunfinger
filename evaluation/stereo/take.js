"use strict";

function requireValue(condition, message) {
  if (!condition) throw new Error(message);
}

async function waveInfo(file) {
  const format = "Incomplete or invalid RIFF WAV. Check that the recording finished and choose the intact original.";
  const unsupported = "Unsupported WAV encoding. Use stereo integer PCM (format 1), 16 or 24 bit, 8 to 192 kHz.";
  async function read(offset, length) {
    return new DataView(await file.slice(offset, offset + length).arrayBuffer());
  }
  const header = await read(0, 12);
  requireValue(header.byteLength === 12 && header.getUint32(0) === 0x52494646 &&
    header.getUint32(8) === 0x57415645 && header.getUint32(4, true) + 8 === file.size, format);
  let frameSize, rate, start, size;
  for (let at = 12; at < file.size;) {
    const chunk = await read(at, 24);
    requireValue(chunk.byteLength >= 8, format);
    const kind = chunk.getUint32(0);
    const length = chunk.getUint32(4, true);
    at += 8;
    requireValue(at + length <= file.size, format);
    if (kind === 0x666d7420) { // fmt
      requireValue(!rate && length >= 16, format);
      requireValue(chunk.getUint16(8, true) === 1 && chunk.getUint16(10, true) === 2 &&
        [16, 24].includes(chunk.getUint16(22, true)), unsupported);
      rate = chunk.getUint32(12, true);
      frameSize = chunk.getUint16(20, true);
      requireValue(rate >= 8000 && rate <= 192000, unsupported);
      requireValue([4, 6].includes(frameSize) &&
        frameSize * 4 === chunk.getUint16(22, true) && rate * frameSize === chunk.getUint32(16, true), format);
    }
    if (kind === 0x64617461) { // data
      requireValue(!start && rate && length >= frameSize && length % frameSize === 0, format);
      start = at;
      size = length;
    }
    at += length + length % 2;
  }
  requireValue(start && size, format);
  const frames = size / frameSize;
  const duration_ms = Math.round(1000 * frames / rate);
  requireValue(duration_ms > 0, format);

  // Read once in bounded slices. The envelope is only a navigation aid.
  const peaks = new Uint16Array(Math.ceil(frames * 20 / rate));
  const hashes = [];
  const block = 4 * 1024 * 1024;
  for (let at = 0; at < file.size; at += block) {
    const data = await read(at, block);
    const first = Math.max(0, Math.ceil((at - start) / frameSize));
    const end = Math.min(frames, Math.floor((at + data.byteLength - start) / frameSize));
    for (let frame = first; frame < end; frame += 8) {
      const bucket = Math.floor(frame * 20 / rate);
      const right = start - at + (frame + 1) * frameSize - 2;
      peaks[bucket] = Math.max(peaks[bucket], Math.abs(data.getInt16(right, true)),
        Math.abs(data.getInt16(right - frameSize / 2, true)));
    }
    hashes.push(await crypto.subtle.digest("SHA-256", data));
  }
  const digest = await crypto.subtle.digest("SHA-256", await new Blob(hashes).arrayBuffer());
  const block_hash = Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, "0")).join("");
  return { audio: { rate, frames, duration_ms, bytes: file.size, block_hash }, peaks };
}

function clock(ms) {
  const minutes = Math.floor(ms / 60000);
  const seconds = ((ms % 60000) / 1000).toFixed(3).padStart(6, "0");
  return minutes + ":" + seconds;
}

function parseTime(value) {
  const parts = /^(?:(\d+):([0-5]?\d)|(\d+))(?:\.(\d{1,3}))?$/.exec(value.trim());
  requireValue(parts, "Use minutes:seconds or seconds, with up to three decimal places.");
  return (Number(parts[1] || 0) * 60 + Number(parts[2] ?? parts[3])) * 1000 +
    Number((parts[4] || "").padEnd(3, "0"));
}

function bounds(best) {
  return [best, best, best];
}

function validCode(value) {
  return typeof value === "string" && /^[A-Za-z0-9_-]{1,24}$/.test(value);
}

function checkMark(mark, duration, aided) {
  const valid = edge => Array.isArray(edge) && edge.length === 3 &&
    edge.every(t => Number.isInteger(t) && t >= 0 && t <= duration) &&
    edge[0] <= edge[1] && edge[1] <= edge[2];
  requireValue(valid(mark.in) && mark.in[1] < duration && (mark.out === null ||
    (valid(mark.out) && mark.in[1] < mark.out[1])),
    "Check the order of the bounds. Best in must precede best out within the WAV.");
  requireValue(["heard", "possible", "disputed", "no"].includes(mark.support) &&
    typeof mark.notes === "string" && mark.notes.length <= 2000, "Invalid support or notes.");
  if (aided) {
    requireValue(["unknown", "candidate", "family", "exact", "disputed"].includes(mark.identity),
      "Choose an identity status.");
    requireValue(validCode(mark.ref) || (mark.ref === "" && mark.identity !== "exact"),
      "Use a short reference code (letters, digits, _ or -). Exact requires a code.");
  }
}

function exactKeys(value, keys) {
  return value && typeof value === "object" && !Array.isArray(value) &&
    Object.keys(value).length === keys.length && keys.every(k => Object.hasOwn(value, k));
}

function checkPass(marks, duration, stage, original = []) {
  const aided = stage === "aided";
  const keys = ["id", "layer", "in", "out", "support", "notes"];
  if (aided) keys.push("identity", "ref");
  requireValue(Array.isArray(marks), "Missing intervals.");
  let last = 0;
  for (const mark of marks) {
    requireValue(exactKeys(mark, keys) && Number.isSafeInteger(mark.id) && mark.id > last &&
      Number.isSafeInteger(mark.layer) && mark.layer > 0 && mark.layer <= mark.id,
      "Invalid interval or layer number.");
    last = mark.id;
    checkMark(mark, duration, aided);
    requireValue(stage !== "sealed" || mark.out !== null, "End all open intervals before sealing.");
  }
  const ends = new Map();
  for (const mark of [...marks].sort((a, b) => a.in[1] - b.in[1])) {
    requireValue(mark.in[1] >= (ends.get(mark.layer) ?? 0),
      "Overlapping returns. End the previous interval on this layer or adjust the best times.");
    ends.set(mark.layer, mark.out?.[1] ?? duration);
  }
  requireValue(original.every((m, i) => marks[i]?.id === m.id && marks[i].layer === m.layer),
    "The aided copy must keep every original interval.");
}

function validate(data, setup) {
  requireValue(exactKeys(data, ["version", "take", "listener", "role", "reader", "audio",
    "position_ms", "stage", "first", "marks"]) && data.version === 1 &&
    ["draft", "sealed", "aided"].includes(data.stage), "Choose a version 1 stereo notes file.");
  requireValue(["take", "listener", "role", "reader"].every(k => data[k] === setup[k]),
    "Check the take, listener and both roles against this copy.");
  const keys = Object.keys(setup.audio);
  requireValue(exactKeys(data.audio, keys) && keys.every(k => data.audio[k] === setup.audio[k]),
    "Different audio. Choose the same unedited WAV.");
  const duration = setup.audio.duration_ms;
  requireValue(Number.isInteger(data.position_ms) && data.position_ms >= 0 &&
    data.position_ms <= duration, "Invalid playback position.");
  if (data.stage === "draft") requireValue(data.first === null, "Unexpected sealed copy.");
  else checkPass(data.first, duration, "sealed");
  if (data.stage === "sealed") requireValue(data.marks === null, "Unexpected second pass.");
  else checkPass(data.marks, duration, data.stage, data.first ?? []);
}

function startAided(sealed) {
  const marks = structuredClone(sealed.first).map(m => ({ ...m, identity: "unknown", ref: "" }));
  return { ...sealed, stage: "aided", marks };
}
