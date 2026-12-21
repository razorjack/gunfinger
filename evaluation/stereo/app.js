"use strict";

const el = id => document.getElementById(id);
const audio = el("audio");
let take, peaks, selected, replayEnd;
let dirty = false;
let historyStack = [];

function say(message) {
  el("message").textContent = message;
}

function saved(value) {
  dirty = !value;
  el("state").textContent = value ? "Verified copy" : "Unsaved";
  el("state").classList.toggle("dirty", dirty);
}

window.addEventListener("beforeunload", event => {
  if (dirty || el("editor").open) {
    event.preventDefault();
    event.returnValue = true;
  }
});

function loadPlayer(file) {
  return new Promise((resolve, reject) => {
    audio.onloadedmetadata = resolve;
    audio.onerror = () => reject(new Error("Cannot play this WAV. Check the original and your browser."));
    audio.src = URL.createObjectURL(file);
  });
}

el("setup").onsubmit = async event => {
  event.preventDefault();
  const file = el("wav").files[0];
  const copy = el("resume").files[0];
  el("source").disabled = true;
  el("loading").textContent = "Checking WAV and building the overview...";
  try {
    const info = await waveInfo(file);
    const setup = { version: 1, take: el("take").value, listener: el("listener").value,
      role: el("role").value, reader: el("reader").value, audio: info.audio };
    requireValue(!copy || !copy.type.startsWith("audio/"), "Choose a JSON file for the saved marks.");
    const data = copy ? JSON.parse(await copy.text()) :
      { ...setup, stage: "draft", marks: [], first: null, position_ms: 0 };
    validate(data, setup);
    await loadPlayer(file);
    requireValue(Number.isFinite(audio.duration) && Math.abs(1000 * audio.duration - info.audio.duration_ms) <= 1,
      "The playback length differs from the PCM clock. Check the original recording.");
    audio.onerror = () => say("Playback failed. Save a copy and reopen the original WAV.");
    peaks = info.peaks;
    el("setup").hidden = true;
    el("workspace").hidden = false;
    el("seek").max = info.audio.duration_ms;
    el("duration").textContent = clock(info.audio.duration_ms);
    el("codes").textContent = [setup.take, setup.role, setup.listener, setup.reader].join(" · ");
    start(data);
    saved(Boolean(copy));
    seek(data.position_ms);
    drawWave();
    el("play").focus();
  } catch (error) {
    if (audio.src) URL.revokeObjectURL(audio.src);
    el("loading").textContent = error instanceof SyntaxError ? "Cannot read JSON. Choose an intact copy." : error.message;
  } finally {
    el("source").disabled = false;
  }
};

function start(data) {
  take = data.stage === "sealed" ? startAided(data) : data;
  historyStack = [];
  selected = take.marks.at(-1)?.id;
  el("pass").textContent = take.first ? "02 / Aided review" : "01 / First listen";
  el("seal").hidden = Boolean(take.first);
  el("advice").textContent = take.first
    ? "First pass locked. Wait for all listeners to seal before using coded DJ notes. Keep identity separate from audibility."
    : "Listen through the whole take before sealing. Keep unidentified layers. Save a copy often. There is no autosave.";
  render();
  say(take.first ? "Edit the working copy only. Use reference codes, never paths." :
    "Press K to play. Start each layer with I, even while another is open.");
}

function now() {
  return Math.min(take.audio.duration_ms, Math.round(audio.currentTime * 1000));
}

function seek(ms) {
  replayEnd = null;
  audio.currentTime = Math.max(0, Math.min(ms, take.audio.duration_ms)) / 1000;
  position();
}

function position() {
  const ms = now();
  el("clock").textContent = clock(ms);
  el("seek").value = ms;
  el("seek").setAttribute("aria-valuetext", clock(ms));
  el("head").style.left = percent(ms);
  if (replayEnd !== null && ms >= replayEnd) audio.pause();
}

function frame() {
  position();
  if (!audio.paused) requestAnimationFrame(frame);
}

function play() {
  audio.play().catch(error => {
    if (error.name !== "AbortError") say("Cannot start playback. Check the WAV and your browser.");
  });
}

audio.onplay = () => {
  el("play").textContent = "Pause · K";
  frame();
};
audio.onpause = () => {
  replayEnd = null;
  el("play").textContent = "Play · K";
  position();
};
el("play").onclick = () => audio.paused ? play() : audio.pause();
el("seek").oninput = event => seek(Number(event.target.value));
for (const button of document.querySelectorAll("[data-step]")) {
  button.onclick = () => seek(now() + Number(button.dataset.step));
}

function replay(edge) {
  const time = current()[edge][1];
  seek(time - 2500);
  replayEnd = time + 2500;
  play();
}

function percent(ms) {
  return (ms * 100 / take.audio.duration_ms) + "%";
}

function drawWave() {
  if (!take) return;
  const canvas = el("wave");
  const width = canvas.width = Math.round(canvas.clientWidth * devicePixelRatio);
  const height = canvas.height = Math.round(canvas.clientHeight * devicePixelRatio);
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#739ac5";
  for (let x = 0; x < width; x++) {
    let peak = 0;
    for (let i = Math.floor(x * peaks.length / width); i < (x + 1) * peaks.length / width; i++) {
      peak = Math.max(peak, peaks[i]);
    }
    const size = Math.max(1, Math.sqrt(peak / 32768) * height);
    ctx.fillRect(x, (height - size) / 2, 1, size);
  }
  const duration = take.audio.duration_ms;
  const ticks = canvas.clientWidth < 560 ? 4 : 8;
  const labels = [];
  for (let i = 0; i <= ticks; i++) {
    const label = document.createElement("span");
    const step = duration < 30000 ? 100 : 1000;
    const ms = i === ticks ? duration : Math.round(i * duration / ticks / step) * step;
    label.style.left = percent(ms);
    label.textContent = clock(ms).slice(0, duration < 30000 ? -2 : -4);
    labels.push(label);
  }
  el("scale").replaceChildren(...labels);
}
window.addEventListener("resize", drawWave);

function current() {
  return take.marks.find(m => m.id === selected);
}

function intervalLabel(m) {
  return "Layer " + m.layer + " / #" + m.id;
}

function render() {
  const list = el("list");
  const bands = el("bands");
  const focusList = list.contains(document.activeElement);
  list.replaceChildren();
  bands.replaceChildren();
  el("count").textContent = take.marks.length;
  for (const mark of take.marks) {
    const button = document.createElement("button");
    button.style.setProperty("--lane", (mark.layer - 1) % 5);
    const title = document.createElement("strong");
    title.textContent = intervalLabel(mark);
    const times = document.createElement("span");
    times.textContent = clock(mark.in[1]) + " - " + (mark.out ? clock(mark.out[1]) : "open");
    const info = document.createElement("small");
    info.textContent = [mark.support, mark.identity, mark.ref, mark.notes].filter(Boolean).join(" · ");
    button.append(title, times, info);
    button.onclick = () => select(mark.id);
    list.append(button);

    const lane = document.createElement("div");
    const bar = document.createElement("div");
    bar.style.setProperty("--lane", (mark.layer - 1) % 5);
    bar.style.left = percent(mark.in[1]);
    bar.style.right = mark.out ? percent(take.audio.duration_ms - mark.out[1]) : "0";
    bar.classList.toggle("open", !mark.out);
    lane.append(bar);
    bands.append(lane);
  }
  if (!take.marks.length) list.textContent = "No intervals yet. Mark an entrance with I.";
  el("undo").disabled = !historyStack.length;
  select(selected);
  if (focusList) list.querySelector('[aria-pressed="true"]')?.focus();
}

// Scroll only the interval pane, leaving the transport in place.
function revealRow(row) {
  const box = row.getBoundingClientRect();
  const pane = row.parentElement;
  const view = pane.getBoundingClientRect();
  if (box.top < view.top) pane.scrollTop += box.top - view.top;
  if (box.bottom > view.bottom) pane.scrollTop += box.bottom - view.bottom;
}

function select(id) {
  selected = id;
  const mark = current();
  [...el("list").children].forEach((button, i) => {
    const active = take.marks[i].id === id;
    button.setAttribute("aria-pressed", active);
    const lane = el("bands").children[i];
    lane.classList.toggle("active", active);
    if (active) {
      revealRow(lane);
      revealRow(button);
    }
  });
  el("detail").hidden = !mark;
  el("exit").disabled = !mark || Boolean(mark.out);
  el("repeat").disabled = !mark?.out;
  if (!mark) return;
  el("selected").textContent = intervalLabel(mark);
  el("remove").disabled = Boolean(take.first?.some(m => m.id === id));
  el("outReplay").disabled = !mark.out;
  el("inReplay").textContent = "Replay in · " + clock(mark.in[1]);
  el("outReplay").textContent = "Replay out" + (mark.out ? " · " + clock(mark.out[1]) : "");
  const summary = [];
  if (take.first) summary.push(take.first.some(m => m.id === id) ? "From first pass" : "Added in review");
  for (const edge of ["in", "out"]) {
    const times = mark[edge];
    if (times && times[0] !== times[2]) summary.push(edge + " " + clock(times[0]) + " to " + clock(times[2]));
  }
  el("summary").textContent = summary.join(" · ");
  el("note").textContent = mark.notes;
}

function change(marks, id, message) {
  checkPass(marks, take.audio.duration_ms, take.stage, take.first ?? []);
  historyStack.push({ marks: take.marks, selected });
  if (historyStack.length > 100) historyStack.shift();
  take.marks = marks;
  selected = id;
  saved(false);
  render();
  say(message);
}

function enter(returning) {
  const time = now();
  if (time >= take.audio.duration_ms) return say("Seek before the end to start a layer.");
  if (returning && time < current().out[1]) return say("Move past this interval before marking its return.");
  const id = (take.marks.at(-1)?.id ?? 0) + 1;
  const mark = { id, layer: returning ? current().layer : id, in: bounds(time),
    out: null, support: "heard", notes: "" };
  if (take.first) Object.assign(mark, { identity: "unknown", ref: "" });
  try {
    change([...take.marks, mark], id, intervalLabel(mark) + " started at " + clock(time));
  } catch (error) {
    say(error.message);
  }
}

function update(mark) {
  change(take.marks.map(m => m.id === mark.id ? mark : m), mark.id, intervalLabel(mark) + " updated.");
}

function setEdge(edge) {
  const mark = current();
  const time = now();
  const old = mark[edge];
  if (old && old[0] !== old[2] && !confirm("Replace this edge and clear its uncertainty?")) return;
  try {
    update({ ...mark, [edge]: bounds(time) });
  } catch (error) {
    say(error.message);
  }
}

el("enter").onclick = () => enter(false);
el("repeat").onclick = () => enter(true);
el("exit").onclick = () => setEdge("out");
el("inSet").onclick = () => setEdge("in");
el("outSet").onclick = () => setEdge("out");
el("inReplay").onclick = () => replay("in");
el("outReplay").onclick = () => replay("out");
el("remove").onclick = () => {
  const remaining = take.marks.filter(m => m.id !== selected);
  change(remaining, remaining.at(-1)?.id, "Interval removed. Press Z to undo.");
};
el("undo").onclick = () => {
  const last = historyStack.pop();
  take.marks = last.marks;
  selected = last.selected;
  saved(false);
  render();
  say("Undid the last change.");
};

el("edit").onclick = () => {
  audio.pause();
  const mark = current();
  el("editTitle").textContent = intervalLabel(mark);
  el("problem").textContent = "";
  el("aids").hidden = !take.first;
  for (const edge of ["in", "out"]) {
    const times = mark[edge];
    for (let i = 0; i < 3; i++) {
      el(edge + i).value = times && (i === 1 || times[i] !== times[1]) ? clock(times[i]) : "";
    }
  }
  for (const key of ["notes", "support", "identity", "ref"]) el(key).value = mark[key] ?? "";
  el("editor").showModal();
};

function readEdge(edge) {
  const values = [0, 1, 2].map(i => el(edge + i).value.trim());
  if (edge === "out" && values.every(v => !v)) return null;
  const best = parseTime(values[1]);
  return values.map(v => v ? parseTime(v) : best);
}

el("details").onsubmit = event => {
  event.preventDefault();
  try {
    const mark = { ...current(), in: readEdge("in"), out: readEdge("out"),
      notes: el("notes").value, support: el("support").value };
    if (take.first) Object.assign(mark, { identity: el("identity").value, ref: el("ref").value.trim() });
    update(mark);
    el("editor").close();
  } catch (error) {
    el("problem").textContent = error.message;
  }
};

function backup(sealing) {
  audio.pause();
  const copy = { ...take, position_ms: now() };
  if (sealing) Object.assign(copy, { stage: "sealed", first: take.marks, marks: null });
  try {
    validate(copy, take);
  } catch (error) {
    return say(error.message);
  }
  el("saveTitle").textContent = sealing ? "Seal the first pass" : "Save a private copy";
  el("explain").textContent = sealing
    ? "Continue only after reviewing the whole WAV. Keep this file unchanged. Verifying it opens a separate aided copy."
    : "Keep the new file in a private folder. Check the download before closing. Reopen with this JSON and the same WAV.";
  const text = JSON.stringify(copy, null, 2);
  const blob = new Blob([text], { type: "application/json" });
  el("download").onclick = () => {
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = [take.take, take.listener, copy.stage, Date.now()].join("-") + ".json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
    el("check").textContent = "Choose the downloaded file to check it.";
  };
  el("check").textContent = "";
  const verify = el("verify");
  verify.value = "";
  verify.onchange = async function checkCopy() {
    try {
      const file = verify.files[0];
      if (!file) return;
      const match = file.size === blob.size && await file.text() === text;
      if (!el("backup").open || verify.onchange !== checkCopy || verify.files[0] !== file) return;
      requireValue(match, "Different copy. Select the latest download or download again.");
      if (sealing) start(copy);
      saved(true);
      el("backup").close();
      say(sealing ? "First pass verified and locked. Review a separate copy." : "Download verified.");
    } catch (error) {
      el("check").textContent = error.message;
    }
  };
  el("backup").showModal();
}

el("save").onclick = () => backup(false);
el("seal").onclick = () => backup(true);
el("help").onclick = () => el("keys").showModal();
for (const button of document.querySelectorAll("[data-close]")) {
  button.onclick = () => button.closest("dialog").close();
}

function step(direction) {
  const index = take.marks.findIndex(m => m.id === selected);
  const mark = take.marks[index + direction];
  if (!mark) return;
  select(mark.id);
  const button = el("list").children[index + direction];
  if (el("list").contains(document.activeElement)) button.focus({ preventScroll: true });
  say(intervalLabel(mark) + " selected.");
}

const shortcuts = new Map(Object.entries({
  k: "play", " ": "play", i: "enter", o: "exit", r: "repeat", z: "undo", e: "edit",
  a: "inReplay", b: "outReplay", s: "save", "?": "help",
}));

document.addEventListener("keydown", event => {
  if (!take || document.querySelector("dialog[open]") || event.metaKey || event.ctrlKey ||
      event.altKey || event.isComposing || event.defaultPrevented) return;
  const key = event.key.toLowerCase();
  if (key.length === 1 && !el("shortcuts").checked) return;
  if (key === " " && event.target.matches("button")) return;
  if (key === "arrowleft" || key === "arrowright") {
    event.preventDefault();
    seek(now() + (key === "arrowleft" ? -1 : 1) * (event.shiftKey ? 100 : 5000));
    return;
  }
  if (key === "[" || key === "]") {
    event.preventDefault();
    step(key === "[" ? -1 : 1);
    return;
  }
  if (!shortcuts.has(key)) return;
  event.preventDefault();
  const button = el(shortcuts.get(key));
  if (!event.repeat && !button.closest("[hidden]")) button.click();
});
