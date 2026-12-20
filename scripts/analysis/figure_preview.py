#!/usr/bin/env python3
"""Session 147: plain static previews of the website's figure data
(docs/publication/figures/README.md). Each preview is one HTML file with
its data inlined and a small script that draws it on canvases: no build
step, no network request. They check that the files carry what each
figure needs; they are not the website's design.

    figure_preview.py DATA_DIR OUT_DIR
"""

import argparse
import json
import os

PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>
body {{ font: 13px/1.4 system-ui, sans-serif; margin: 16px; background: #fff; color: #111; }}
canvas {{ border: 1px solid #ccc; margin: 4px 0; display: block; }}
.row {{ display: flex; flex-wrap: wrap; gap: 16px; }}
pre {{ background: #f4f4f4; padding: 6px; white-space: pre-wrap; }}
label {{ margin-right: 12px; }}
</style></head>
<body>
<h1>{title}</h1>
<p>{note}</p>
{body}
<script>
const DATA = {data};
{script}
</script>
</body></html>
"""

COMMON = r"""
function unb64(s) { const b = atob(s); const a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a; }
function picture(canvas, pic, scaleX, scaleY) {
  canvas.width = pic.columns * scaleX; canvas.height = pic.rows * scaleY;
  const ctx = canvas.getContext('2d');
  const img = ctx.createImageData(pic.columns, pic.rows);
  const v = unb64(pic.base64);
  for (let r = 0; r < pic.rows; r++) for (let c = 0; c < pic.columns; c++) {
    const g = 255 - v[r * pic.columns + c];
    const o = ((pic.rows - 1 - r) * pic.columns + c) * 4;
    img.data[o] = img.data[o + 1] = img.data[o + 2] = g; img.data[o + 3] = 255;
  }
  const tmp = document.createElement('canvas'); tmp.width = pic.columns; tmp.height = pic.rows;
  tmp.getContext('2d').putImageData(img, 0, 0);
  ctx.imageSmoothingEnabled = false; ctx.drawImage(tmp, 0, 0, canvas.width, canvas.height);
  return ctx;
}
function axes(ctx, w, h, pad, xr, yr, xl, yl) {
  ctx.strokeStyle = '#888'; ctx.strokeRect(pad, 0, w - pad, h - pad);
  ctx.fillStyle = '#333'; ctx.font = '11px sans-serif';
  ctx.fillText(xl + ' ' + xr[0] + '..' + xr[1], pad + 4, h - 4);
  ctx.save(); ctx.translate(10, h - pad - 4); ctx.rotate(-Math.PI / 2); ctx.fillText(yl + ' ' + yr[0] + '..' + yr[1], 0, 0); ctx.restore();
  return { x: v => pad + (v - xr[0]) / (xr[1] - xr[0]) * (w - pad), y: v => (h - pad) - (v - yr[0]) / (yr[1] - yr[0]) * (h - pad) };
}
"""

FIG1_BODY = """
<div><label>Render <select id="cond"></select></label></div>
<pre id="summary"></pre>
<div class="row">
 <div><b>Ladder: spectrogram (pooled), reference peaks (kept green, lost red), pairs kept at the best rung (blue)</b><canvas id="stft"></canvas></div>
 <div><b>Invariant: constant-Q energies (pooled), event points (kept green, lost red), triplets on a line (blue)</b><canvas id="cqt"></canvas></div>
</div>
<div class="row">
 <div><b>Ladder: line hits on each rung searched alone (turntable 41, then key-locked 41); red = best rung</b><canvas id="rungs" width="700" height="220"></canvas></div>
 <div><b>Invariant: every hit, query step against reference step (on a line black, other posting of a fingerprint on a line orange, not on a line grey); lines of the search red, wide range dashed</b><canvas id="hits" width="420" height="420"></canvas></div>
</div>
<div><b>Across turntable speeds: ladder line hits at its best rung (blue), invariant hits of the strongest line in each window, default range (red) and wide range (orange); share of reference peaks (blue dashed) and event points (red dashed) kept</b><canvas id="speeds" width="900" height="260"></canvas></div>
"""

FIG1_SCRIPT = r"""
const ref = DATA.reference.reference, conds = DATA.conditions;
const sel = document.getElementById('cond');
conds.forEach((c, i) => { const o = document.createElement('option'); o.value = i; o.textContent = c.name; sel.appendChild(o); });
sel.value = conds.findIndex(c => c.name === 'turntable-1.04');
const ones = s => [...s].filter(x => x === '1').length;
function draw() {
  const c = conds[sel.value], L = c.ladder, I = c.invariant;
  const best = L.rungs[L.best_rung];
  const lines = I.lines.map(l => `w${l.window} speed ${l.speed.toFixed(3)} hits ${l.hits}`).join('; ');
  document.getElementById('summary').textContent =
    `${c.name}: ladder query peaks ${L.query_peaks}; reference peaks kept ${ones(L.peaks_kept)}/${L.peaks_kept.length}; best rung ${best.playback} ${best.speed.toFixed(3)} line hits ${best.line_hits}; ` +
    `reference pairs kept at best rung ${ones(L.pairs_kept_best_rung)}/${L.pairs_kept_best_rung.length}, at turntable 1.000 ${ones(L.pairs_kept_native_rung)}; ` +
    `detection ${L.detection ? L.detection.playback + ' ' + L.detection.speed.toFixed(3) + ', ' + L.detection.hits + ' hits in ' + L.detection.windows + ' windows' : 'none'}\n` +
    `invariant: query events ${I.query_events}; reference events kept ${ones(I.events_kept)}/${I.events_kept.length}; fingerprints ${I.fingerprints}, with hits ${I.fingerprints_with_hits}; hits ${I.hits.length}; line hits ${I.line_hits} (attributed ${I.attributed_hits}); ` +
    `triplets on a line ${ones(I.triplets_on_line)}/${I.triplets_on_line.length}; detection ${I.detection ? I.detection.speed.toFixed(3) + ', ' + I.detection.hits + ' hits' : 'none'}; wide range ${I.wide_detection ? I.wide_detection.speed.toFixed(3) + ', ' + I.wide_detection.hits + ' hits' : 'none'}\nlines: ${lines}`;
  const sx = 1.4, sy = 2;
  const ctx = picture(document.getElementById('stft'), ref.stft, sx, sy);
  const px = f => f / ref.stft.pool_times * sx, py = b => (ref.stft.rows - b / ref.stft.pool_bins) * sy;
  ctx.strokeStyle = 'rgba(0,0,255,0.6)';
  ref.pairs.forEach((p, i) => { if (L.pairs_kept_best_rung[i] === '1') { const a = ref.peaks[p[0]], b = ref.peaks[p[1]]; ctx.beginPath(); ctx.moveTo(px(a[0]), py(a[1])); ctx.lineTo(px(b[0]), py(b[1])); ctx.stroke(); } });
  ref.peaks.forEach((p, i) => { ctx.fillStyle = L.peaks_kept[i] === '1' ? '#0a0' : '#d00'; ctx.fillRect(px(p[0]) - 1.5, py(p[1]) - 1.5, 3, 3); });
  const cx = picture(document.getElementById('cqt'), ref.cqt, 1.4, 3);
  const qx = s => s / ref.cqt.pool_times * 1.4, qy = b => (ref.cqt.rows - b / ref.cqt.pool_bins) * 3;
  cx.strokeStyle = 'rgba(0,0,255,0.6)';
  ref.triplets.forEach((t, i) => { if (I.triplets_on_line[i] === '1') { cx.beginPath(); [0, 1, 2, 0].forEach((k, j) => { const e = ref.events[t[k]]; j ? cx.lineTo(qx(e[0]), qy(e[1])) : cx.moveTo(qx(e[0]), qy(e[1])); }); cx.stroke(); } });
  ref.events.forEach((e, i) => { cx.fillStyle = I.events_kept[i] === '1' ? '#0a0' : '#d00'; cx.fillRect(qx(e[0]) - 1.5, qy(e[1]) - 1.5, 3, 3); });
  const rc = document.getElementById('rungs').getContext('2d'); rc.clearRect(0, 0, 700, 220);
  const most = Math.max(1, ...L.rungs.map(r => r.line_hits));
  L.rungs.forEach((r, i) => { rc.fillStyle = i === L.best_rung ? '#d00' : (r.playback === 'turntable' ? '#36c' : '#9a3'); const h = r.line_hits / most * 190; rc.fillRect(10 + i * 8.2, 200 - h, 6, h); });
  rc.fillStyle = '#333'; rc.fillText('max ' + most + ' hits; turntable 0.92..1.08 | key-locked 0.92..1.08', 10, 215);
  const hc = document.getElementById('hits').getContext('2d'); hc.clearRect(0, 0, 420, 420);
  const qmax = 2700, rmin = -300, rmax = 3000;
  const ax = axes(hc, 420, 420, 20, [0, qmax], [rmin, rmax], 'query step', 'reference step');
  I.hits.forEach(h => { hc.fillStyle = h[5] === 1 ? '#000' : (h[5] === 2 ? '#f80' : '#bbb'); hc.fillRect(ax.x(h[0]) - 1, ax.y(h[1]) - 1, 2, 2); });
  const first = ref.span.first_step, sps = 125;
  const lineDraw = (ls, dash) => { hc.setLineDash(dash); hc.strokeStyle = '#d00'; ls.forEach(l => { const q0 = l.first_seconds * sps, q1 = l.last_seconds * sps; const r = q => (l.speed * q / sps + l.offset_seconds) * sps - first; hc.beginPath(); hc.moveTo(ax.x(q0), ax.y(r(q0))); hc.lineTo(ax.x(q1), ax.y(r(q1))); hc.stroke(); }); hc.setLineDash([]); };
  lineDraw(I.lines, []); lineDraw(I.wide_lines, [4, 3]);
}
sel.onchange = draw; draw();
(function () {
  const sc = document.getElementById('speeds').getContext('2d');
  const tt = conds.filter(c => c.playback === 'turntable' && c.damage === 'none');
  const ax = axes(sc, 900, 260, 20, [0.84, 1.16], [0, 1000], 'turntable speed', 'hits');
  const series = (f, colour, dash, scale) => { sc.setLineDash(dash); sc.strokeStyle = colour; sc.beginPath(); tt.forEach((c, i) => { const y = ax.y(f(c) * scale); i ? sc.lineTo(ax.x(c.speed), y) : sc.moveTo(ax.x(c.speed), y); }); sc.stroke(); sc.setLineDash([]); };
  series(c => c.ladder.rungs[c.ladder.best_rung].line_hits, '#36c', [], 1);
  const perWindow = ls => { const best = {}; ls.forEach(l => { best[l.window] = Math.max(best[l.window] || 0, l.hits); }); return Object.values(best).reduce((a, b) => a + b, 0); };
  series(c => perWindow(c.invariant.lines), '#d00', [], 1);
  series(c => perWindow(c.invariant.wide_lines), '#f80', [], 1);
  series(c => ones(c.ladder.peaks_kept) / c.ladder.peaks_kept.length, '#36c', [5, 3], 1000);
  series(c => ones(c.invariant.events_kept) / c.invariant.events_kept.length, '#d00', [5, 3], 1000);
  sc.fillStyle = '#333'; sc.fillText('dashed: share kept x 1000; grey lines at 0.92 and 1.08', 30, 14);
  sc.strokeStyle = '#aaa'; [0.92, 1.08].forEach(s => { sc.beginPath(); sc.moveTo(ax.x(s), 0); sc.lineTo(ax.x(s), 240); sc.stroke(); });
})();
"""


def fig1(data_dir, out_dir):
    base = os.path.join(data_dir, 'fig1-speed')
    reference = json.load(open(os.path.join(base, 'reference.json')))
    index = json.load(open(os.path.join(base, 'conditions.json')))
    conditions = [json.load(open(os.path.join(base, c['file']))) for c in index]
    credit = reference['made']['credit']
    note = (f"Excerpt: {credit['artist']}, \u201c{credit['title']}\u201d, {credit['excerpt']}; "
            f"{credit['licence']} ({credit['licence_url']}). Data: docs/publication/figures/data/fig1-speed/.")
    page = PAGE.format(title='Figure 1 preview: speed changes', note=note, body=FIG1_BODY,
                       data=json.dumps({'reference': reference, 'conditions': conditions}),
                       script=COMMON + FIG1_SCRIPT)
    write(out_dir, 'fig1-speed.html', page)


FIG2_BODY = """
<div><label>Play <select id="play"></select></label><label>Phase <input id="phase" type="range" min="0" max="19" value="0"><span id="phaseText"></span></label></div>
<pre id="summary"></pre>
<div><b>The true file's timed hits from the first grid's search (query time against deviation in frames); first grid's windows (solid), second grid's (dashed); hits of the first grid's counted runs dark; the play shaded</b><canvas id="hits" width="900" height="260"></canvas></div>
<div><b>Acceptance by phase: each row a rule, a filled square where the rule names the true file (green) and where it names another file (red outline)</b><canvas id="rules" width="900" height="260"></canvas></div>
<div><b>Population: plays of 20 s found by the onset's place in the window (session 137's seen panel, 0791)</b><canvas id="pop" width="900" height="260"></canvas></div>
"""

FIG2_SCRIPT = r"""
const plays = DATA.plays;
const ps = document.getElementById('play'), ph = document.getElementById('phase');
plays.forEach((p, i) => { const o = document.createElement('option'); o.value = i; o.textContent = p.name; ps.appendChild(o); });
function draw() {
  const p = plays[ps.value]; ph.max = p.phases.length - 1; const f = p.phases[ph.value];
  document.getElementById('phaseText').textContent = ' ' + f.phase.toFixed(1) + ' s (onset ' + f.onset_in_first_window.toFixed(1) + ' s into a first-grid window)';
  const t = f.true_file, fe = t.first_evidence || {hit_seconds: [], hit_deviations: [], counted: [], counted_replayed_at_5: []}, se = t.second_evidence || {counted: []};
  const ws = list => list.map(w => 'w' + w.window + ':' + w.hits).join(' ') || 'none';
  document.getElementById('summary').textContent =
    `${p.name}: true file ${p.true_asset}; play from ${f.play_from_seconds.toFixed(1)} s to ${f.play_to_seconds.toFixed(1)} s of the query\n` +
    `first grid search: ${t.first ? t.first.hits + ' hits in ' + t.first.windows + ' windows' : 'no detection'}; second grid search: ${t.second ? t.second.hits + ' hits in ' + t.second.windows + ' windows' : 'no detection'}\n` +
    `counted windows: first grid's search ${ws(fe.counted)}; its evidence replayed 5 s earlier ${ws(fe.counted_replayed_at_5)}; second grid's own search ${ws(se.counted)}\n` +
    `named: ` + Object.entries(f.named).map(([r, files]) => r + ' -> ' + (files.length ? files.join(', ') : 'nothing')).join('; ');
  const c = document.getElementById('hits').getContext('2d'); c.clearRect(0, 0, 900, 260);
  const ax = axes(c, 900, 260, 20, [0, DATA.query_seconds], [-26, 26], 'query seconds', 'deviation (frames)');
  c.fillStyle = 'rgba(0,160,0,0.12)'; c.fillRect(ax.x(f.play_from_seconds), 0, ax.x(f.play_to_seconds) - ax.x(f.play_from_seconds), 240);
  for (let s = 0; s <= DATA.query_seconds; s += 10) { c.strokeStyle = '#555'; c.beginPath(); c.moveTo(ax.x(s), 0); c.lineTo(ax.x(s), 240); c.stroke(); }
  c.setLineDash([4, 4]); for (let s = 5; s <= DATA.query_seconds; s += 10) { c.beginPath(); c.moveTo(ax.x(s), 0); c.lineTo(ax.x(s), 240); c.stroke(); } c.setLineDash([]);
  const counted = new Set(fe.counted.flatMap(w => w.hits_index));
  fe.hit_seconds.forEach((q, i) => { c.fillStyle = counted.has(i) ? '#000' : '#aaa'; c.fillRect(ax.x(q) - 1, ax.y(fe.hit_deviations[i]) - 1, 2, 2); });
  const r = document.getElementById('rules').getContext('2d'); r.clearRect(0, 0, 900, 260);
  const rules = DATA.rules_shown;
  rules.forEach((rule, k) => {
    r.fillStyle = '#333'; r.fillText(rule, 4, 20 + k * 22);
    p.phases.forEach((g, j) => {
      const x = 120 + j * 36, y = 8 + k * 22;
      r.strokeStyle = '#ccc'; r.strokeRect(x, y, 16, 16);
      if (g.named[rule] && g.named[rule].includes(p.true_asset)) { r.fillStyle = '#2a2'; r.fillRect(x, y, 16, 16); }
      if (g.named[rule] && g.named[rule].some(a => a !== p.true_asset)) { r.strokeStyle = '#d00'; r.lineWidth = 2; r.strokeRect(x - 2, y - 2, 20, 20); r.lineWidth = 1; }
      if (j == ph.value) { r.strokeStyle = '#00f'; r.strokeRect(x - 3, y - 3, 22, 22); }
    });
  });
  p.phases.forEach((g, j) => { if (j % 2 == 0) { r.fillStyle = '#333'; r.fillText(g.phase.toFixed(0), 122 + j * 36, 250); } });
}
ps.onchange = draw; ph.oninput = draw; draw();
(function () {
  const c = document.getElementById('pop').getContext('2d');
  const pop = DATA.population;
  if (!pop) { c.fillText('no population data', 20, 20); return; }
  const ax = axes(c, 900, 260, 20, [0, 9], [0, 100], 'onset of the play within the window (s)', 'plays found %');
  const colours = {'L@240': '#36c', 'L+S@240': '#d00', 'W2@187': '#2a2', 'V3@200': '#f80'};
  const shown = pop.series.filter(s => s.seconds === 20);
  shown.forEach((s, k) => { c.strokeStyle = colours[s.rule]; c.setLineDash(s.edge === 'fade' ? [5, 3] : []); c.beginPath(); s.points.forEach((pt, i) => { const x = ax.x(pt.onset_second), y = ax.y(pt.share); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.stroke(); });
  c.setLineDash([]);
  Object.entries(colours).forEach(([r, col], k) => { c.fillStyle = col; c.fillText(r, 30 + 90 * k, 14); });
  c.fillStyle = '#333'; c.fillText('20 s plays; solid cut edges, dashed 3 s fades', 400, 14);
  c.setLineDash([]);
})();
"""


def fig2(data_dir, out_dir):
    base = os.path.join(data_dir, 'fig2-grid')
    data = json.load(open(os.path.join(base, 'index.json')))
    data['plays'] = [json.load(open(os.path.join(base, x['file']))) for x in data['plays']]
    page = PAGE.format(title='Figure 2 preview: the window grid', note=data.get('note', ''), body=FIG2_BODY,
                       data=json.dumps(data), script=COMMON + FIG2_SCRIPT)
    write(out_dir, 'fig2-grid.html', page)


FIG3_BODY = """
<div><label>Slice <select id="slice"></select></label><label>Ladder threshold <input id="tl" type="range"><span id="tlText"></span></label><label>R level <input id="tr" type="range"><span id="trText"></span></label></div>
<pre id="summary"></pre>
<div class="row">
<div><b>Recall in the chosen slice against related versions named per hour, pooled over the whole test side (the operating point); bars = 95% intervals; squares = the default rules; filled = the sliders</b><canvas id="curve" width="560" height="420"></canvas></div>
<div><b>Other wrong names per hour (pooled over the test side) against threshold</b><canvas id="other" width="420" height="420"></canvas></div>
</div>
"""

FIG3_SCRIPT = r"""
const E = DATA.engines, sl = document.getElementById('slice');
Object.keys(E.L.recall).forEach(s => { const o = document.createElement('option'); o.value = s; o.textContent = s + (E.L.recall[s].share ? '' : ' (left out)'); sl.appendChild(o); });
sl.value = 'present 30';
const tl = document.getElementById('tl'), tr = document.getElementById('tr');
tl.min = 0; tl.max = E.L.thresholds.length - 1; tl.value = E.L.thresholds.indexOf(E.L.own_rule);
tr.min = 0; tr.max = E.R.thresholds.length - 1; tr.value = E.R.thresholds.indexOf(E.R.own_rule);
function draw() {
  const s = sl.value;
  document.getElementById('tlText').textContent = ' ' + E.L.thresholds[tl.value];
  document.getElementById('trText').textContent = ' ' + E.R.thresholds[tr.value];
  const c = document.getElementById('curve').getContext('2d'); c.clearRect(0, 0, 560, 420);
  const ax = axes(c, 560, 420, 20, [0, 6], [0, 100], 'related per hour', 'recall %');
  const lines = [];
  [['L', '#36c', tl.value], ['R', '#d00', tr.value]].forEach(([e, colour, pick]) => {
    const x = E[e], rec = x.recall[s]; if (!rec.share) { lines.push(e + ': slice left out (' + rec.left_out + ')'); return; }
    c.strokeStyle = colour; c.beginPath();
    x.thresholds.forEach((t, k) => { const px = ax.x(x.risk.related.per_hour[k]), py = ax.y(rec.share[k]); k ? c.lineTo(px, py) : c.moveTo(px, py); });
    c.stroke();
    x.thresholds.forEach((t, k) => { const iv = rec.interval[k]; if (!iv) return; const px = ax.x(x.risk.related.per_hour[k]); c.beginPath(); c.moveTo(px, ax.y(iv[0])); c.lineTo(px, ax.y(iv[1])); c.stroke(); });
    const own = x.thresholds.indexOf(x.own_rule); c.strokeRect(ax.x(x.risk.related.per_hour[own]) - 4, ax.y(rec.share[own]) - 4, 8, 8);
    c.fillStyle = colour; c.fillRect(ax.x(x.risk.related.per_hour[pick]) - 4, ax.y(rec.share[pick]) - 4, 8, 8);
    lines.push(`${e} at ${x.thresholds[pick]}: recall ${rec.share[pick]}% [${rec.interval[pick]}], related ${x.risk.related.per_hour[pick]}/h (${x.risk.related.events[pick]} events) [${x.risk.related.interval[pick]}], other ${x.risk.other.per_hour[pick]}/h (${x.risk.other.events[pick]} events); ${rec.queries} queries, ${rec.families} families`);
  });
  document.getElementById('summary').textContent = lines.join('\n');
  const o = document.getElementById('other').getContext('2d'); o.clearRect(0, 0, 420, 420);
  const top = Math.max(...E.L.risk.other.per_hour, ...E.R.risk.other.per_hour);
  const bx = axes(o, 420, 420, 20, [0, 1], [0, top], 'threshold (position in each grid)', 'other per hour');
  [['L', '#36c'], ['R', '#d00']].forEach(([e, colour]) => { const x = E[e]; o.strokeStyle = colour; o.beginPath(); x.thresholds.forEach((t, k) => { const px = bx.x(k / (x.thresholds.length - 1)), py = bx.y(x.risk.other.per_hour[k]); k ? o.lineTo(px, py) : o.moveTo(px, py); }); o.stroke(); });
}
[sl, tl, tr].forEach(el => el.oninput = draw); draw();
"""


def fig3(data_dir, out_dir):
    data = json.load(open(os.path.join(data_dir, 'fig3-risk.json')))
    page = PAGE.format(title='Figure 3 preview: thresholds and risk', note=data['made_by'], body=FIG3_BODY,
                       data=json.dumps(data), script=COMMON + FIG3_SCRIPT)
    write(out_dir, 'fig3-risk.html', page)


def write(out_dir, name, page):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name)
    with open(path, 'w') as f:
        f.write(page)
    print(path, os.path.getsize(path), 'bytes')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('data_dir')
    p.add_argument('out_dir')
    args = p.parse_args(argv)
    fig1(args.data_dir, args.out_dir)
    fig2(args.data_dir, args.out_dir)
    fig3(args.data_dir, args.out_dir)


if __name__ == '__main__':
    main()
