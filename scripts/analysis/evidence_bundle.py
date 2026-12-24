#!/usr/bin/env python3
"""Session 143: the evidence bundle, one versioned format for the
evidence that published tables rest on, and the offline command that
regenerates those tables from the bundle alone (docs/brief-143.md;
experiments 0840-0849; the format is `docs/publication/evidence-schema.md`).

The bundle has three tables and a manifest:

- `material.jsonl`: one row per query (what was played, its recording,
  cluster and family as opaque identifiers, the condition, the length,
  the speed, the side of the risk curves' split);
- `opportunity.jsonl.gz`: one row per query and search (run and engine
  configuration): every saved candidate at or above the export floor,
  with its class, hits, windows and what else the run saved;
- `evidence.jsonl.gz`: timed hits per candidate where a run saved them
  (session 137's `--ladder-evidence`);
- `manifest.json`: the schema version, each table's SHA-256 and row
  count, each run's configurations and floors.

Recordings, clusters, families, scenarios and queries are named by a keyed
hash (HMAC-SHA256 with a key kept in `work/`, never committed): stable
across exports with the same key, not reversible to a path, artist or
title without it. `validate` refuses any string that is not an identifier
of the right kind or a value of the field's fixed vocabulary, so a path or
a title cannot reach the bundle.

    evidence_bundle.py export OUTDIR [--key PATH]
    evidence_bundle.py export-public OUTDIR --key PATH --plays P --present E --held-out E0 ... E4
    evidence_bundle.py public BUNDLE OUTDIR
    evidence_bundle.py check BUNDLE [--public] [--out JSON]
    evidence_bundle.py rule BUNDLE [--out JSON]
    evidence_bundle.py disclosure BUNDLE [--out JSON]

`export` reads the saved reports through the checked loaders of
`grid_cost.py` and `risk_curves.py` (the main checkout's `work/`), so it
runs only where the private files are. `check` and `rule` read the bundle
alone, with the standard library only: `check` recomputes 0712's brief
plays, 0761's matched rules and table, 0762's error pairs on 0712's arms,
0802's calibrated readings and 0803's curve rows, and fails when any
differs from the published value; `rule` scores a rule no saved report
scored (three grids every 10/3 s) on the queries with timed evidence.

Session 152 (docs/brief-152.md; experiments 0930-0934) added session
137's fresh panel and its search of session 135's absent controls, and
session 141's plays generated from UnmixDB's open half (public names);
`check` recomputes 0794, 0793's column, 0906 and 0851 with session 137's
rules and session 141's scores ported to the bundle. `export-public`
writes the public part from a plays file and runs with any key, reading
no private file; `public` copies the public rows of a bundle; `check
--public` makes only the comparisons of public material; `disclosure`
measures how far a recording's hit times repeat between two renders.
"""

import argparse
import bisect
import gzip
import hashlib
import hmac
import io
import json
import math
import os
import random
import re
import secrets
import sys
from collections import Counter, defaultdict

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))

VERSION = 'gunfinger-evidence/1'
TABLES = {'material': 'material.jsonl', 'opportunity': 'opportunity.jsonl.gz', 'evidence': 'evidence.jsonl.gz'}

# --- the schema ---------------------------------------------------------------------
#
# Field types: `id:<k>` an opaque identifier of kind k (`<k>_` and 16 hex
# digits); `enum:<v>` a value of the vocabulary v; `int`, `num`, `bool`;
# `public` a public name, allowed only in public collections; a trailing
# `?` allows null. Lists and nested records are declared below.

ID_KINDS = {'f': 'file', 'c': 'cluster', 'm': 'family', 'q': 'query', 's': 'scenario'}
ID_RE = re.compile(r'^([fcmqs])_[0-9a-f]{16}$')

VOCAB = {
    'collection': {'nas', 'shared-262', 'unmixdb-open', 'public-mixes'},
    'panel': {
        's109-panel-seed-2100', 's119-panel-seed-2190', 's124-panel-seed-2240', 's127-panel-seed-2270',
        's129-panel-seed-2291', 's137-panel-seed-2360', 's141-unmixdb-seed-2410',
        *(f's135-panel-seed-2351-c{n}-{k}' for n in range(1, 7) for k in ('control', 'blend')),
        'shared-material-seed-2026-development', 'shared-material-2-seed-2026-development',
    },
    'arm': {'present', 'absent', 'relatives', 'left-out'},
    'kind': {'excerpt', 'mix', 'play'},
    'side': {'development', 'test', 'excluded'},
    'join': {'intact', 'cut', 'fade'},
    'length_class': {'30', '60', '90', 'brief'},
    'condition': {
        'control', 'clipping-12db', 'high-pass-1khz', 'beatmatched-0db', 'blend--6db', 'pitch-ride-2pct',
        'pink-noise-snr-0db', 'beatmatched--6db', 'broadcast', 'bass-kill-26db', 'key-lock+5pct',
        'needle-skip-2s', 'skip+2s-at9s', 'cue+64b-at15s', 'loop8bx2-at15s', 'skip2s-drawn', 'cue-drawn',
        'pitch-ride-2pct-throughout', 'amid15s-cut', 'amid20s-cut', 'amid25s-cut', 'amid15s-fade',
        'amid20s-fade', 'amid25s-fade', 'shared',
        *(f'amid{n}s-{j}' for n in ('11', '22.1', '30', '44.1') for j in ('cut', 'fade')),
    },
    'run': {'s109', 's119', 's124', 's127-30-60', 's127-90', 's129',
            *(f's135-c{n}-{k}' for n in range(1, 7) for k in ('control', 'blend')),
            's91', 's105', 's134', 's137-seen', 's137-shared', 's137-fresh', 's137-s135',
            's141-present', 's141-held-out'},
    'config': {'ladder/g0', 'ladder/lead5', 'ladder/shift5', 'invariant/g0', 'invariant/shift5'},
    'engine': {'ladder', 'invariant'},
    'class': {'a', 'b', 'partner', 'c', 'f', 'd1', 'd2'},
    'role': {'played', 'related', 'partner', 'other'},
    'untimed': {'under-floor', 'clamped', 'not-saved'},
}

MATERIAL = {
    'schema': 'enum:schema', 'query': 'id:q', 'kind': 'enum:kind', 'mix': 'id:q?', 'collection': 'enum:collection',
    'panel': 'enum:panel', 'seed': 'int', 'arm': 'enum:arm', 'recording': 'id:f?', 'cluster': 'id:c?',
    'family': 'id:m?', 'play_onset_seconds': 'num?',
    'side': 'enum:side?', 'scenario': 'id:s?', 'partner_recording': 'id:f?', 'partner_cluster': 'id:c?',
    'condition': 'enum:condition', 'play_seconds': 'num?', 'join': 'enum:join?', 'speed_percent': 'num?',
    'audio_seconds': 'num?', 'length_class': 'enum:length_class?', 'eligible_related': 'bool?',
    'public_name': 'public?',
}
OPPORTUNITY = {
    'schema': 'enum:schema', 'query': 'id:q', 'run': 'enum:run', 'config': 'enum:config',
    'engine': 'enum:engine', 'grid_offset_seconds': 'num', 'floor_hits': 'int', 'search_seconds': 'num?',
    'candidates': 'candidates', 'strongest': 'strongest',
}
CANDIDATE = {
    'file': 'id:f', 'cluster': 'id:c', 'class': 'enum:class?', 'role': 'enum:role?', 'hits': 'int',
    'windows': 'int', 'counted_windows': 'int?', 'counted_hits': 'int?', 'window_hits': 'ints?',
    'start_seconds': 'num?', 'end_seconds': 'num?', 'speed_percent': 'num?', 'confident': 'bool?',
    'evidence': 'bool', 'untimed': 'enum:untimed?', 'play_classes': 'play_classes?', 'reference_seconds': 'num?',
}
EVIDENCE = {
    'schema': 'enum:schema', 'query': 'id:q', 'run': 'enum:run', 'config': 'enum:config',
    'candidate': 'int', 'frames_per_second': 'num', 'window_frames': 'num', 'reach_frames': 'num',
    'hit_frames': 'nums', 'hit_deviations': 'nums',
}
SCHEMAS = {'material': MATERIAL, 'opportunity': OPPORTUNITY, 'evidence': EVIDENCE}
VOCAB['schema'] = {VERSION}
PUBLIC_COLLECTIONS = {'unmixdb-open', 'public-mixes'}
ALL_VOCAB = set().union(*VOCAB.values())

# A string anywhere in a row that looks like a path, a file name or an
# "Artist - Title" fails the export, whatever the field.
SUSPECT = re.compile(r'[/\\]|\.(?:m4a|mp3|flac|wav|ogg|opus|aiff?)\b| - |\w \w', re.IGNORECASE)


class Unsafe(ValueError):
    """A row that would carry something a recording could be recognised by."""


def _check_value(table, field, kind, value, row):
    optional = kind.endswith('?')
    kind = kind.rstrip('?')
    if value is None:
        if not optional:
            raise Unsafe(f'{table}.{field}: null in a required field')
        return
    if kind.startswith('id:'):
        m = isinstance(value, str) and ID_RE.match(value)
        if not m or m.group(1) != kind[3:]:
            raise Unsafe(f'{table}.{field}: {value!r} is not an opaque identifier of kind {kind[3:]}')
    elif kind.startswith('enum:'):
        if not isinstance(value, str) or value not in VOCAB[kind[5:]]:
            raise Unsafe(f'{table}.{field}: {value!r} is not in the vocabulary {kind[5:]}')
    elif kind == 'public':
        if row.get('collection') not in PUBLIC_COLLECTIONS:
            raise Unsafe(f'{table}.{field}: a public name in the private collection {row.get("collection")!r}')
        if not isinstance(value, str) or re.search(r'[/\\]', value):
            raise Unsafe(f'{table}.{field}: a public name is a bare name, without a directory')
        return
    elif kind == 'int':
        if not isinstance(value, int) or isinstance(value, bool):
            raise Unsafe(f'{table}.{field}: {value!r} is not an integer')
    elif kind == 'num':
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            raise Unsafe(f'{table}.{field}: {value!r} is not a number')
    elif kind == 'bool':
        if not isinstance(value, bool):
            raise Unsafe(f'{table}.{field}: {value!r} is not a boolean')
    elif kind in ('ints', 'nums'):
        if not isinstance(value, list):
            raise Unsafe(f'{table}.{field}: not a list')
        for x in value:
            _check_value(table, field, kind[:-1] if kind == 'ints' else 'num', x, row)
    elif kind == 'play_classes':
        if not isinstance(value, dict):
            raise Unsafe(f'{table}.{field}: not a record')
        for k, v in value.items():
            _check_value(table, field, 'id:q', k, row)
            _check_value(table, field, 'enum:class', v, row)
    elif kind == 'candidates':
        if not isinstance(value, list):
            raise Unsafe(f'{table}.{field}: not a list')
        for c in value:
            _check_record(f'{table}.candidate', CANDIDATE, c, row)
    elif kind == 'strongest':
        if not isinstance(value, dict):
            raise Unsafe(f'{table}.{field}: not a record')
        for k, v in value.items():
            if k not in VOCAB['class'] | VOCAB['role']:
                raise Unsafe(f'{table}.{field}: {k!r} is not a class or role')
            if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v < len(row['candidates']):
                raise Unsafe(f'{table}.{field}: {v!r} is not a candidate index')
    else:
        raise Unsafe(f'{table}.{field}: unknown type {kind}')


def _check_record(table, schema, rec, row):
    if not isinstance(rec, dict):
        raise Unsafe(f'{table}: not a record')
    extra = set(rec) - set(schema)
    if extra:
        raise Unsafe(f'{table}: fields outside the schema: {sorted(extra)}')
    for field, kind in schema.items():
        if field not in rec:
            raise Unsafe(f'{table}.{field}: missing')
        _check_value(table, field, kind, rec[field], row)


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)


def validate(table, row):
    """Raises `Unsafe` unless `row` holds exactly the table's fields, each of
    its declared type, and no string that looks like a path or a title
    (public names of public collections excepted)."""
    _check_record(table, SCHEMAS[table], row, row)
    if table == 'material':
        if (row['kind'] == 'mix') != (row['recording'] is None) or (row['kind'] == 'mix') != (row['cluster'] is None):
            raise Unsafe('material: a mix row names no recording, every other row names one')
        if (row['kind'] == 'play') != (row['mix'] is not None):
            raise Unsafe('material: a play row, and only a play row, names its mix')
    for s in _strings({k: v for k, v in row.items() if k != 'public_name'}):
        if SUSPECT.search(s) and s not in ALL_VOCAB:
            raise Unsafe(f'{table}: the string {s!r} looks like a path or a title')


def validate_manifest(manifest):
    """The manifest is written by this program, but a string in it that
    looks like a path or a media file's name fails the export all the same."""
    allowed = ALL_VOCAB | set(TABLES.values())
    for s in _strings(manifest):
        if s not in allowed and re.search(r'[/\\]|\.(?:m4a|mp3|flac|wav|ogg|opus|aiff?)\b', s, re.IGNORECASE):
            raise Unsafe(f'manifest: the string {s!r} looks like a path')


# --- keyed identifiers ------------------------------------------------------------------

class Keyed:
    """Opaque identifiers: the first 64 bits of HMAC-SHA256(key, kind NUL
    value). Without the key, a guessed path cannot be tested against an
    identifier."""

    def __init__(self, key):
        if len(key) < 32:
            raise ValueError('the key must hold at least 32 bytes')
        self.key = key
        self.seen = {}

    def __call__(self, kind, value):
        if kind not in ID_KINDS:
            raise ValueError(f'no identifier kind {kind}')
        if value is None:
            return None
        mac = hmac.new(self.key, f'{ID_KINDS[kind]}\0{value}'.encode('utf-8'), hashlib.sha256).hexdigest()
        out = f'{kind}_{mac[:16]}'
        prev = self.seen.setdefault(out, (kind, value))
        if prev != (kind, value):
            raise ValueError(f'identifier collision on {out}')
        return out


def load_key(path, outdir=None):
    """The export key: 32 random bytes in hex, made on first use with mode
    0600. It stays in `work/` and is never committed or released, so a key
    inside the output directory, or readable by others, is refused."""
    if outdir is not None:
        key, out = os.path.realpath(path), os.path.realpath(outdir)
        if os.path.commonpath([key, out]) == out:
            raise ValueError('the key may not lie inside the bundle\'s directory')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w') as f:
            f.write(secrets.token_hex(32) + '\n')
    if os.stat(path).st_mode & 0o077:
        raise ValueError(f'{path} is readable by others: chmod 600 it')
    with open(path) as f:
        return bytes.fromhex(f.read().strip())


# --- writing and reading ----------------------------------------------------------------

def _open(path, mode):
    """A table for reading or writing; a `.gz` table is written with no file
    name and a zero time in its header, so that the same rows give the same
    digest in every export."""
    if not path.endswith('.gz'):
        return open(path, mode, encoding='utf-8')
    if mode == 'w':
        raw = open(path, 'wb')
        return io.TextIOWrapper(_ClosingGzip(raw), encoding='utf-8')
    return gzip.open(path, 'rt', encoding='utf-8')


class _ClosingGzip(gzip.GzipFile):
    def __init__(self, raw):
        super().__init__(filename='', mode='wb', fileobj=raw, mtime=0)
        self._raw = raw

    def close(self):
        try:
            super().close()
        finally:
            self._raw.close()


def write_table(outdir, table, rows):
    path = os.path.join(outdir, TABLES[table])
    n = 0
    with _open(path, 'w') as f:
        for row in rows:
            validate(table, row)
            f.write(json.dumps(row, sort_keys=True, separators=(',', ':')) + '\n')
            n += 1
    return n


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def read_table(bundle, table, manifest=None):
    path = os.path.join(bundle, TABLES[table])
    if manifest is not None and sha256_file(path) != manifest['tables'][table]['sha256']:
        sys.exit(f'{TABLES[table]}: its SHA-256 is not the manifest\'s')
    with _open(path, 'r') as f:
        for line in f:
            row = json.loads(line)
            if row.get('schema') != VERSION:
                sys.exit(f'{TABLES[table]}: a row of another schema version: {row.get("schema")}')
            yield row


# --- export (needs the private reports) ------------------------------------------------

LADDER_EXPORT_FLOOR = 20  # the lowest rule any published table reads (0803: H 20)
S137_EVIDENCE = 'work/s137/seen/evidence.jsonl'
S137_SHARED = ('work/s137/lines/evidence-shared-material-seed-2026-development.jsonl',
               'work/s137/lines/evidence-shared-material-2-seed-2026-development.jsonl')
CONFIG_DOC = {
    'ladder/g0': ('ladder', 0.0, 'the default matcher, windows of 10 s from the query\'s start'),
    'ladder/lead5': ('ladder', 5.0, 'the same search after 5 s of silence put in front (session 129, '
                     '--ladder-second-grid): windows 5 s earlier relative to the audio'),
    'ladder/shift5': ('ladder', 5.0, 'the same search with the windows 5 s earlier (Grid::Second, the '
                      'product\'s shifted windows; session 137, --ladder-evidence)'),
    'invariant/g0': ('invariant', 0.0, 'quota 40 with the dense query; windows of 10 s'),
    'invariant/shift5': ('invariant', 5.0, 'quota 40, the second grid (--second-grid, windows 5 s earlier)'),
}


def _private():
    sys.path.insert(0, HERE)
    import equal_cost as ec  # noqa: E402
    import grid_cost as gc  # noqa: E402
    import nas_panel as npn  # noqa: E402
    import query_ledger as ql  # noqa: E402
    import risk_curves as rcv  # noqa: E402
    import rule_candidates as rc  # noqa: E402
    import window_rule as wr  # noqa: E402
    return ec, gc, npn, ql, rcv, rc, wr


def _num(x, digits=6):
    return None if x is None else round(float(x), digits)


def _strongest(cands, engine, key):
    out = {}
    for i, c in enumerate(cands):
        k = c.get(key)
        if k is None:
            continue
        lv = level(engine, c)
        rank = (lv is not None, lv if lv is not None else 0, c['hits'])
        if k not in out or rank > out[k][0]:
            out[k] = (rank, i)
    return {k: v[1] for k, v in sorted(out.items())}


def _candidate(keyed, ql, of, d, cls=None, role=None, engine='ladder', ec=None, evidence=False):
    c = dict(file=keyed('f', d['asset']), cluster=keyed('c', ql.cluster_of(of, d['asset'])), **{'class': cls},
             role=role, hits=int(d['hits']), windows=int(d['windows']), counted_windows=None, counted_hits=None,
             window_hits=None, start_seconds=_num(d.get('start_seconds')), end_seconds=_num(d.get('end_seconds')),
             speed_percent=None, confident=d.get('confident'), evidence=evidence,
             untimed=None if evidence else 'not-saved', play_classes=None, reference_seconds=None)
    if d.get('speed_percent') is not None:
        c['speed_percent'] = _num(d['speed_percent'])
    elif d.get('speed') is not None:
        c['speed_percent'] = _num((d['speed'] - 1.0) * 100.0)
    if engine == 'invariant':
        windows, hits, cw, ch = ec.evidence(d)
        if (windows, hits) != (c['windows'], c['hits']):
            sys.exit('an invariant detection\'s windows disagree with its evidence')
        c['counted_windows'], c['counted_hits'] = int(cw), int(ch)
        if d.get('lines') is not None:
            c['window_hits'] = [int(x) for x in d['lines']]
    return c


def _opportunity(query, run, config, cands, key, floor, seconds=None):
    engine, offset, _ = CONFIG_DOC[config]
    return dict(schema=VERSION, query=query, run=run, config=config, engine=engine, grid_offset_seconds=offset,
                floor_hits=floor, search_seconds=_num(seconds, 3), candidates=cands,
                strongest=_strongest(cands, engine, key))


def query_key(panel_name, number, condition, speed, play_seconds):
    return json.dumps([panel_name, number, condition, speed, play_seconds])


def export_nas(keyed, mods, materials, opportunities):
    """The risk curves' material (0800): every query of the six NAS panels,
    both engines' first grids, classes and sides as `risk_curves.py` makes
    them; then 0712's second grids from session 129's grid and break
    lines. Every level the bundle implies is checked against
    `risk_curves.load_material`'s."""
    ec, gc, npn, ql, rcv, rc, wr = mods
    rctx = rcv.Context('snapshot')
    all_rows = []
    per = []
    for m in rcv.MATERIALS:
        rows, _ = rcv.load_material(m, rctx)
        all_rows += rows
        per.append((m, rows))
    rcv.assign(all_rows, rctx)
    by_key = {}
    s129_keys = {}
    for m, rows in per:
        panel = ql.read_json(os.path.join(rcv.W, m['panel']))
        lrep = ql.read_json(os.path.join(rcv.W, m['ladder']))
        rrep = ql.read_json(os.path.join(rcv.W, m['r']))
        rq = npn.joined(rrep, wr.chains(os.path.join(rcv.W, m['chains']))) if m['chains'] else \
            [dict(q, dets=q['detections']) for q in rrep['queries']]
        lqs = [dict(q, dets=q['detections']) for q in lrep['queries']]
        for row, lq, iq in zip(rows, lqs, rq):
            e = rcv.canonical(panel['excerpts'][lq['number']], rctx)
            blend = rcv.has_partner(lq['condition'])
            key = query_key(panel['name'], lq['number'], lq['condition'], lq['speed_percent'], lq.get('play_seconds'))
            if key in by_key:
                sys.exit(f'{m["name"]}: query {lq["number"]} twice')
            qid = keyed('q', key)
            by_key[key] = qid
            if m['name'] == 's129':
                s129_keys[os.path.basename(os.path.dirname(lq['render'])), lq['number']] = (qid, e, blend)
            amid = re.match(r'^amid(\d+)s-(cut|fade)$', lq['condition'])
            play = float(amid.group(1)) if amid else (float(lq['play_seconds']) if lq.get('play_seconds') else 30.0)
            join = amid.group(2) if amid else 'intact'
            materials.append(dict(
                schema=VERSION, query=qid, kind='excerpt', mix=None, play_onset_seconds=None, collection='nas',
                panel=panel['name'], seed=int(panel['seed']),
                arm=row['arm'], recording=keyed('f', e['asset']), cluster=keyed('c', e['cluster']),
                family=keyed('m', row['family']),
                side='excluded' if row['side'] == rcv.EXCLUDED_SIDE else row['side'], scenario=None,
                partner_recording=keyed('f', e['partner']['asset']) if blend else None,
                partner_cluster=keyed('c', e['partner']['cluster']) if blend else None,
                condition=lq['condition'], play_seconds=play, join=join, speed_percent=_num(lq['speed_percent']),
                audio_seconds=_num(row['seconds']), length_class=row['length'],
                eligible_related=bool(row['eligible']), public_name=None))
            for engine, q, rep in (('ladder', lq, lrep), ('invariant', iq, rrep)):
                cands = []
                levels = {}
                for d in q['dets']:
                    if engine == 'ladder' and d['hits'] < LADDER_EXPORT_FLOOR:
                        continue
                    cls = rcv.classify(d['asset'], e, blend, rctx)
                    c = _candidate(keyed, ql, rctx.of, d, cls=cls, engine=engine, ec=ec)
                    cands.append(c)
                    lv = level(engine, c)
                    if lv is not None:
                        levels[cls] = max(levels.get(cls, lv), lv)
                want = {k: v for k, v in row['L' if engine == 'ladder' else 'R']['levels'].items()
                        if engine == 'invariant' or v >= LADDER_EXPORT_FLOOR}
                if levels != want:
                    sys.exit(f'{m["name"]} {lq["number"]} {engine}: the exported levels are not risk_curves\'s')
                floor = LADDER_EXPORT_FLOOR if engine == 'ladder' else 6
                opportunities.append(_opportunity(qid, m['name'], f'{engine}/g0', cands, 'class', floor,
                                                  q.get('search_seconds')))
    # 0712: session 129's second grids, and the ladder's first-grid spans.
    ctx = ec.Context('snapshot')
    rows = gc.panel_rows(ctx)
    first = {(o['query'], o['config']): o for o in opportunities if o['run'] == 's129'}
    for r in rows:
        cond_dir = os.path.basename(os.path.dirname(r['render']))
        number = int(os.path.basename(r['render']).split('--')[0])
        qid, e, blend = s129_keys[cond_dir, number]
        lo = first[(qid, 'ladder/g0')]
        g1 = [d for d in r['dets']['L'] if d['grid'] == 1 and d['hits'] >= LADDER_EXPORT_FLOOR]
        if len(g1) != len(lo['candidates']):
            sys.exit(f'{r["render"]}: the grid line\'s first grid is not the report\'s')
        for d, c in zip(g1, lo['candidates']):
            if (keyed('f', d['asset']), d['hits'], d['windows']) != (c['file'], c['hits'], c['windows']):
                sys.exit(f'{r["render"]}: the grid line\'s first grid is not the report\'s')
            c['start_seconds'], c['end_seconds'] = _num(d['start_seconds']), _num(d['end_seconds'])
        for engine, config, floor in (('L', 'ladder/lead5', LADDER_EXPORT_FLOOR), ('R', 'invariant/shift5', 40)):
            cands = []
            for d in r['dets'][engine]:
                if d['grid'] != 2 or (engine == 'L' and d['hits'] < floor):
                    continue
                cls = rcv.classify(d['asset'], e, blend, rctx)
                collapsed = 'd' if cls in ('f', 'd1', 'd2') else cls
                if collapsed != d['group']:
                    sys.exit(f'{r["render"]}: the class of {d["asset"]} disagrees with grid_cost\'s group')
                cands.append(_candidate(keyed, ql, rctx.of, dict(d, confident=None), cls=cls,
                                        engine='ladder' if engine == 'L' else 'invariant', ec=ec))
            opportunities.append(_opportunity(qid, 's129', config, cands, 'class', floor))
    return s129_keys, by_key


def export_shared(keyed, mods, materials, opportunities):
    """The 419 queries of the shared panels' development halves, played
    file left out, at 262 tracks (0740, 0760): both engines on both grids,
    each candidate with its role in the scenario."""
    ec, gc, npn, ql, rcv, rc, wr = mods
    roles = gc.Roles(gc.SHARED_CLUSTERS)
    lq = gc.ladder_queries(roles)
    iq = gc.invariant_queries(roles)
    of = {}
    for g in roles.cluster.values():
        rep = min(g)
        for f in g:
            of.setdefault(f, rep)
    cluster = lambda a: keyed('c', of.get(a, a))
    out = {}
    for lrow, irow in zip(lq, iq):
        if (lrow['panel'], lrow['query']) != (irow['panel'], irow['query']):
            sys.exit('the shared queries of the two engines differ')
        plan = ql.read_json(os.path.join(ql.REPO, 'docs/panels', lrow['panel'] + '.json'))
        scen = {s['name']: s for s in plan['scenarios']}[lrow['scenario']]
        qid = keyed('q', json.dumps(['shared', lrow['panel'], lrow['query']]))
        out[lrow['panel'], lrow['query']] = (qid, scen, plan.get('blend_partner'))
        materials.append(dict(
            schema=VERSION, query=qid, kind='excerpt', mix=None, play_onset_seconds=None, collection='shared-262',
            panel=lrow['panel'], seed=2026,
            arm='left-out', recording=keyed('f', scen['played']), cluster=cluster(scen['played']),
            family=keyed('m', 'shared:' + lrow['family']), side=None,
            scenario=keyed('s', lrow['panel'] + ':' + lrow['scenario']), partner_recording=None,
            partner_cluster=None, condition='shared', play_seconds=None, join=None, speed_percent=None,
            audio_seconds=None, length_class=None, eligible_related=None, public_name=None))
        for engine, row, runs in (('ladder', lrow, {1: ('s91', 'ladder/g0'), 2: ('s134', 'ladder/lead5')}),
                                  ('invariant', irow, {1: ('s105', 'invariant/g0'), 2: ('s134', 'invariant/shift5')})):
            for grid, (run, config) in runs.items():
                cands = []
                for d in row['dets']:
                    if d['grid'] != grid:
                        continue
                    c = dict(file=keyed('f', d['asset']), cluster=cluster(d['asset']), **{'class': None},
                             role=d['role'], hits=int(d['hits']), windows=int(d['windows']), counted_windows=None,
                             counted_hits=None, window_hits=None, start_seconds=_num(d.get('start_seconds')),
                             end_seconds=_num(d.get('end_seconds')), speed_percent=None, confident=None,
                             evidence=False, untimed='not-saved', play_classes=None, reference_seconds=None)
                    if engine == 'invariant':
                        windows, hits, cw, ch = ec.evidence(d)
                        c['counted_windows'], c['counted_hits'] = int(cw), int(ch)
                        if d.get('lines') is not None:
                            c['window_hits'] = [int(x) for x in d['lines']]
                    cands.append(c)
                floor = 3 if engine == 'ladder' else (6 if grid == 1 else 40)
                opportunities.append(_opportunity(qid, run, config, cands, 'role', floor))
    return out, roles, cluster


def export_s137_shared(keyed, mods, shared, opportunities, evidence):
    """Session 137's search of the 419 shared queries (262 tracks, played
    file left out) with `--ladder-evidence`: both grids' detections with
    their roles, and the timed hits of every candidate with 40 or more."""
    ec, gc, npn, ql, rcv, rc, wr = mods
    queries, roles, cluster = shared
    seen = set()
    for rel in S137_SHARED:
        with open(os.path.join(ql.ROOT, rel)) as f:
            for line in f:
                rec = json.loads(line)
                path, index = rec['label'].split(' | ')
                if index != 'played left out':
                    sys.exit(f'{rec["label"]}: not the left-out index')
                panel = re.sub(r'-[0-9a-f]{16}$', '', path.split('/')[-2])
                name = os.path.splitext(path.split('/')[-1])[0]
                qid, scen, partner = queries[panel, name]
                if qid in seen:
                    sys.exit(f'{rec["label"]}: twice')
                seen.add(qid)
                for key, config in (('first', 'ladder/g0'), ('second', 'ladder/shift5')):
                    cands = []
                    for d in rec[key]:
                        measured = d.get('measured')
                        c = dict(file=keyed('f', d['asset']), cluster=cluster(d['asset']), **{'class': None},
                                 role=roles.of(scen, d['asset'], partner), hits=int(d['hits']),
                                 windows=int(d['windows']), counted_windows=None, counted_hits=None,
                                 window_hits=None, start_seconds=_num(d['start_seconds']),
                                 end_seconds=_num(d['end_seconds']), speed_percent=_num((d['speed'] - 1.0) * 100.0),
                                 confident=d.get('confident'), evidence=bool(measured),
                                 untimed=None if measured else ('clamped' if d.get('clamped') else 'under-floor'),
                                 play_classes=None, reference_seconds=None)
                        if measured:
                            evidence.append(dict(
                                schema=VERSION, query=qid, run='s137-shared', config=config, candidate=len(cands),
                                frames_per_second=rec['frames_per_second'], window_frames=rec['window_frames'],
                                reach_frames=rec['reach_frames'], hit_frames=measured['hit_frames'],
                                hit_deviations=measured['hit_deviations']))
                        cands.append(c)
                    opportunities.append(_opportunity(qid, 's137-shared', config, cands, 'role', 3))
    if len(seen) != len(queries):
        sys.exit(f'session 137\'s shared evidence covers {len(seen)} of {len(queries)} queries')


def export_s137(keyed, mods, s129_keys, opportunities, evidence):
    """Session 137's seen search of 0712's panel with `--ladder-evidence`
    (rendered again): both grids' detections, and for each detection of
    the second pass with 40 hits or more its timed hits."""
    ec, gc, npn, ql, rcv, rc, wr = mods
    rctx = rcv.Context('snapshot')
    path = os.path.join(ql.ROOT, S137_EVIDENCE)
    seen = set()
    with open(path) as f:
        for line in f:
            rec = json.loads(line)
            parts = rec['label'].split('/')
            if parts[-3] != 's129-panel-seed-2291':
                sys.exit(f'{rec["label"]}: not a render of 0712\'s panel')
            number = int(parts[-1].split('--')[0])
            qid, e, blend = s129_keys[parts[-2], number]
            if qid in seen:
                sys.exit(f'{rec["label"]}: twice')
            seen.add(qid)
            for key, config in (('first', 'ladder/g0'), ('second', 'ladder/shift5')):
                cands = []
                for d in rec[key]:
                    cls = rcv.classify(d['asset'], e, blend, rctx)
                    measured = d.get('measured')
                    i = len(cands)
                    c = _candidate(keyed, ql, rctx.of, d, cls=cls, ec=ec, evidence=bool(measured))
                    if not measured:
                        c['untimed'] = 'clamped' if d.get('clamped') else 'under-floor'
                    cands.append(c)
                    if measured:
                        evidence.append(dict(
                            schema=VERSION, query=qid, run='s137-seen', config=config, candidate=i,
                            frames_per_second=rec['frames_per_second'], window_frames=rec['window_frames'],
                            reach_frames=rec['reach_frames'], hit_frames=measured['hit_frames'],
                            hit_deviations=measured['hit_deviations']))
                opportunities.append(_opportunity(qid, 's137-seen', config, cands, 'class', 3))
    if len(seen) != len(s129_keys):
        sys.exit(f'session 137\'s evidence covers {len(seen)} of {len(s129_keys)} queries')


# --- session 152: session 137's fresh panel and session 135's controls, session 141's public plays ----

S137_FRESH = ('work/s137/panels/s137-panel-seed-2360.json',
              'work/s137/fresh/reports/library-nas-dnb-peaks/panel-s137-panel-seed-2360.json',
              'work/s137/fresh/evidence.jsonl')
S137_S135 = [(f'work/s135/panels/s135-panel-seed-2351-c{n}-control.json',
              f'work/s137/s135/reports/library-nas-dnb-peaks/panel-s135-panel-seed-2351-c{n}-control.json',
              f'work/s137/s135/lines/evidence-c{n}.jsonl') for n in range(1, 7)]
S137_FRESH_PANEL_SHA256 = '831fd0c66160e8421dc5248f7601f923d839466fe17cdd60223b15ceb34ec562'
S141_PLAYS_SHA256 = '32a59ce829a076e3c7ae03c8574cf251c06ca11a9a099b86947104d0a9eae4fb'
S141_PANEL = 's141-unmixdb-seed-2410'
# Every detection the harness wrote: session 137's runs, like `s137-seen`, keep detections
# from 3 hits; session 141's from 3 (held out) and 5 (present). The misses' split of 0794
# ("no candidate") needs them all.
TIMED_FLOOR = 3
AMID_RE = re.compile(r'^amid(\d+(?:\.\d)?)s-(cut|fade)$')
UNMIXDB_TARGET = re.compile(r'^(set\d{3})/([^/]+)$')


def read_lines(path):
    """`window_rules.read_evidence`: one evidence line per query label."""
    out = {}
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            if r['label'] in out:
                sys.exit(f'{path}: two evidence lines for one query')
            out[r['label']] = r
    return out


def timed_rows(keyed, qid, run, rec, classify, cluster, evidence, floor=TIMED_FLOOR):
    """Both grids' searches of one query, saved by `--ladder-evidence`, as two
    opportunity rows; the timed hits of every measured candidate go to `evidence`
    (query frames and deviations only: the alignment's reference time is not
    exported)."""
    out = []
    for key, config in (('first', 'ladder/g0'), ('second', 'ladder/shift5')):
        cands = []
        for d in rec[key]:
            if d['hits'] < floor:
                sys.exit(f'{run}: a detection under the floor of {floor} hits')
            measured = d.get('measured')
            if measured and len(measured['hit_frames']) != len(measured['hit_deviations']):
                sys.exit(f'{run}: hit frames and deviations of different lengths')
            c = dict(file=keyed('f', d['asset']), cluster=cluster(d['asset']), **{'class': classify(d['asset'])},
                     role=None, hits=int(d['hits']), windows=int(d['windows']), counted_windows=None,
                     counted_hits=None, window_hits=None, start_seconds=_num(d['start_seconds']),
                     end_seconds=_num(d['end_seconds']), speed_percent=_num((d['speed'] - 1.0) * 100.0),
                     confident=d.get('confident'), evidence=bool(measured),
                     untimed=None if measured else ('clamped' if d.get('clamped') else 'under-floor'),
                     play_classes=None, reference_seconds=None)
            if measured:
                evidence.append(dict(
                    schema=VERSION, query=qid, run=run, config=config, candidate=len(cands),
                    frames_per_second=rec['frames_per_second'], window_frames=rec['window_frames'],
                    reach_frames=rec['reach_frames'], hit_frames=measured['hit_frames'],
                    hit_deviations=measured['hit_deviations']))
            cands.append(c)
        out.append(_opportunity(qid, run, config, cands, 'class', floor))
    return out


def _same_first(rec, q):
    return [(d['asset'], d['hits'], d['windows'], d['confident']) for d in rec['first']] == \
        [(d['asset'], d['hits'], d['windows'], d['confident']) for d in q['detections']]


def export_s137_fresh(keyed, mods, materials, opportunities, evidence):
    """Session 137's registered fresh panel (0790, 0794): 9,000 queries on 400
    present and 200 absent recordings new to the ledger, both grids' searches
    and every measured candidate's timed hits."""
    ec, gc, npn, ql, rcv, rc, wr = mods
    sys.path.insert(0, HERE)
    import window_rules as wrs  # noqa: E402
    rctx = rcv.Context('snapshot')
    panel_path, report_path, ev_path = (os.path.join(ql.ROOT, p) for p in S137_FRESH)
    if sha256_file(panel_path) != S137_FRESH_PANEL_SHA256:
        sys.exit('the fresh panel is not the registered one')
    panel = ql.read_json(panel_path)
    report = ql.read_json(report_path)
    wrs.check_report(report, panel, S137_FRESH_PANEL_SHA256)
    lines = read_lines(ev_path)
    if len(lines) != len(report['queries']):
        sys.exit('the fresh evidence is not one line per query')
    for q in report['queries']:
        rec = lines.get(q['render'])
        if rec is None or not _same_first(rec, q):
            sys.exit(f'{q["render"]}: the evidence\'s first grid is not the report\'s')
        raw = panel['excerpts'][q['number']]
        e = rcv.canonical(raw, rctx)
        if e['cluster'] != raw['cluster'] or (raw.get('partner') and e['partner']['cluster'] != raw['partner']['cluster']):
            sys.exit(f'{q["render"]}: the panel\'s cluster is not the frozen map\'s')
        amid = AMID_RE.match(q['condition'])
        if q['condition'] != 'control' and not amid:
            sys.exit(f'{q["render"]}: a condition outside the panel\'s')
        qid = keyed('q', query_key(panel['name'], q['number'], q['condition'], q['speed_percent'],
                                   q.get('play_seconds')))
        materials.append(dict(
            schema=VERSION, query=qid, kind='excerpt', mix=None,
            play_onset_seconds=_num(wrs.play_onset(panel, raw['number'])) if amid else None,
            collection='nas', panel=panel['name'], seed=int(panel['seed']), arm=raw['arm'],
            recording=keyed('f', e['asset']), cluster=keyed('c', e['cluster']), family=None, side=None,
            scenario=None, partner_recording=keyed('f', e['partner']['asset']) if amid else None,
            partner_cluster=keyed('c', e['partner']['cluster']) if amid else None, condition=q['condition'],
            play_seconds=float(amid.group(1)) if amid else 30.0, join=amid.group(2) if amid else 'intact',
            speed_percent=_num(q['speed_percent']), audio_seconds=None, length_class=None,
            eligible_related=None, public_name=None))
        opportunities.extend(timed_rows(
            keyed, qid, 's137-fresh', rec, lambda a, e=e, b=bool(amid): rcv.classify(a, e, b, rctx),
            lambda a: keyed('c', ql.cluster_of(rctx.of, a)), evidence))


def export_s137_s135(keyed, mods, by_key, opportunities, evidence):
    """Session 135's six registered chunks of absent controls (3,000 recordings,
    already in the bundle as runs `s135-c<n>-control`), searched again by session
    137 with the evidence (0793): both grids and the timed hits."""
    ec, gc, npn, ql, rcv, rc, wr = mods
    rctx = rcv.Context('snapshot')
    seen = set()
    for panel_rel, report_rel, ev_rel in S137_S135:
        panel = ql.read_json(os.path.join(ql.ROOT, panel_rel))
        report = ql.read_json(os.path.join(ql.ROOT, report_rel))
        lines = read_lines(os.path.join(ql.ROOT, ev_rel))
        if len(lines) != len(report['queries']) or report['panel'] != panel['name']:
            sys.exit(f'{ev_rel}: not one line per query of {panel["name"]}')
        for q in report['queries']:
            key = query_key(panel['name'], q['number'], q['condition'], q['speed_percent'], q.get('play_seconds'))
            qid = by_key.get(key)
            if qid is None or q['condition'] != 'control' or qid in seen:
                sys.exit(f'{q["render"]}: not a control query of session 135 in the bundle, or twice')
            seen.add(qid)
            rec = lines.get(q['render'])
            if rec is None or not _same_first(rec, q):
                sys.exit(f'{q["render"]}: the evidence\'s first grid is not the report\'s')
            e = rcv.canonical(panel['excerpts'][q['number']], rctx)
            opportunities.extend(timed_rows(
                keyed, qid, 's137-s135', rec, lambda a, e=e: rcv.classify(a, e, False, rctx),
                lambda a: keyed('c', ql.cluster_of(rctx.of, a)), evidence))
    if len(seen) != 3000:
        sys.exit(f'session 137\'s search of session 135\'s controls covers {len(seen)} of 3,000 queries')


S141_DIGESTS = 'e5d415694c7b49e39e8c3c21fb4a9f1c68796fd41dc8352e29990231a08b1d3b'
UNMIXDB_INVENTORY = os.path.join(HERE, '..', '..', 'docs', 'experiments', 'data', '0854-unmixdb-window-digests.txt')


def unmixdb_inventory(path=None):
    """The 141 excerpts of UnmixDB's open half, as session 141 decoded them
    (the `decoded/<set>/<file>` lines of 0854's digests): the only files whose
    names may go into `public_name`."""
    path = path or UNMIXDB_INVENTORY
    if not os.path.exists(path):
        sys.exit(f'{path}: the inventory of UnmixDB\'s open half is missing')
    with open(path, 'rb') as f:
        data = f.read()
    if hashlib.sha256(data).hexdigest() != S141_DIGESTS:
        sys.exit('UnmixDB inventory differs from the registered digest list')
    return {line.split(None, 1)[1].strip()[len('decoded/'):] for line in data.decode().splitlines()
                if line.split(None, 1)[1].startswith('decoded/')}


def unmixdb_public_name(target):
    """UnmixDB's public name of an excerpt: `<set>:<file name>`. The colon
    replaces the directory separator, which a public name may not hold, and
    keeps the order of the targets, which session 141's resampling follows."""
    m = UNMIXDB_TARGET.match(target)
    if not m:
        sys.exit(f'{target!r} is not an excerpt of UnmixDB\'s open half')
    if m.group(1) not in ('set044', 'set222', 'set281'):
        sys.exit(f'{target!r} is not in UnmixDB\'s open half (sets 044, 222, 281)')
    return f'{m.group(1)}:{m.group(2)}'


def export_s141(keyed, plays_path, present_path, held_paths, materials, opportunities, evidence, digest=True,
                inventory_path=None):
    """Session 141's 702 plays generated from UnmixDB's open half (0850, 0851):
    each play twice, present (the 117 targets indexed) and held out (its fold of
    targets left out), with public names. Needs no private file: anyone who ran
    the recipe of `unmixdb-window-test.md` can export their own runs with a key
    of their own (`export-public`)."""
    if digest and sha256_file(plays_path) != S141_PLAYS_SHA256:
        sys.exit('the plays file is not session 141\'s registered one')
    with open(plays_path) as f:
        design = json.load(f)
    present = read_lines(present_path)
    held, fold_of = {}, {}
    for k, path in enumerate(held_paths):
        for label, r in read_lines(path).items():
            if label in held:
                sys.exit(f'{label}: in two held-out files')
            held[label], fold_of[label] = r, k
    names = [q['name'] for q in design['queries']]
    if len(set(names)) != len(names) or set(present) != set(names) or set(held) != set(names):
        sys.exit('the runs are not one line per play on each arm')
    # Older archival runs and alternate designs use the original inventory.
    local = os.path.join(os.path.dirname(plays_path), 'digests.txt')
    if inventory_path is None and (digest or not os.path.exists(UNMIXDB_INVENTORY)) and os.path.exists(local):
        inventory_path = local
    inventory = unmixdb_inventory(inventory_path)
    outside = sorted({x for q in design['queries'] for x in (q['target'], q['surroundings'])} - inventory)
    if outside:
        sys.exit(f'{len(outside)} files of the plays are not excerpts of UnmixDB\'s open half')
    targets = sorted({q['target'] for q in design['queries']})
    if [unmixdb_public_name(t) for t in targets] != sorted(unmixdb_public_name(t) for t in targets):
        sys.exit('public names do not keep the order of the targets')
    for q in design['queries']:
        if fold_of[q['name']] != q['fold']:
            sys.exit(f'{q["name"]}: searched in another fold than drawn')
        if any(d['asset'] == q['target'] for d in held[q['name']]['first'] + held[q['name']]['second']):
            sys.exit(f'{q["name"]}: the held-out search names its own target')
        for arm, run, rec in (('present', 's141-present', present[q['name']]),
                              ('absent', 's141-held-out', held[q['name']])):
            qid = keyed('q', json.dumps(['s141', q['name'], arm]))
            materials.append(dict(
                schema=VERSION, query=qid, kind='excerpt', mix=None, play_onset_seconds=q['start_seconds'],
                collection='unmixdb-open', panel=S141_PANEL, seed=int(design['seed']), arm=arm,
                recording=keyed('f', q['target']), cluster=keyed('c', q['target']), family=None, side=None,
                scenario=None, partner_recording=keyed('f', q['surroundings']),
                partner_cluster=keyed('c', q['surroundings']),
                condition=f'amid{int(q["length_seconds"])}s-{q["join"]}', play_seconds=float(q['length_seconds']),
                join=q['join'], speed_percent=_num((design['speed'] - 1.0) * 100.0), audio_seconds=None, length_class=None,
                eligible_related=None, public_name=unmixdb_public_name(q['target'])))
            opportunities.extend(timed_rows(
                keyed, qid, run, rec, lambda a, t=q['target']: 'a' if a == t else 'd2',
                lambda a: keyed('c', a), evidence))


def write_bundle(outdir, materials, opportunities, evidence):
    os.makedirs(outdir, exist_ok=True)
    counts = {'material': write_table(outdir, 'material', materials),
              'opportunity': write_table(outdir, 'opportunity', opportunities),
              'evidence': write_table(outdir, 'evidence', evidence)}
    runs = defaultdict(lambda: defaultdict(int))
    floors = defaultdict(dict)
    for o in opportunities:
        runs[o['run']][o['config']] += 1
        if floors[o['run']].setdefault(o['config'], o['floor_hits']) != o['floor_hits']:
            sys.exit(f'{o["run"]} {o["config"]}: two floors')
    manifest = {
        'schema': VERSION,
        'tables': {t: {'file': TABLES[t], 'rows': counts[t],
                       'sha256': sha256_file(os.path.join(outdir, TABLES[t])),
                       'bytes': os.path.getsize(os.path.join(outdir, TABLES[t]))} for t in TABLES},
        'configs': {k: {'engine': v[0], 'grid_offset_seconds': v[1], 'meaning': v[2]} for k, v in CONFIG_DOC.items()},
        'runs': {r: dict(c) for r, c in sorted(runs.items())},
        'floors': {r: dict(sorted(c.items())) for r, c in sorted(floors.items())},
        'snapshot': {'pair-verdicts.txt': '100bc83d', 'same-titles.txt': 'b5e49fe1',
                     'duplicate-clusters.json': '4c2c8d4f'},
    }
    validate_manifest(manifest)
    with open(os.path.join(outdir, 'manifest.json'), 'w') as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
        f.write('\n')
    print(json.dumps(manifest['tables'], indent=1))


S141_RUNS = ('work/s141/plays/plays.json', 'work/s141/runs/present/evidence.jsonl',
             [f'work/s141/runs/fold-{k}/evidence.jsonl' for k in range(5)])


def cmd_export(args):
    mods = _private()
    keyed = Keyed(load_key(args.key, args.outdir))
    materials, opportunities, evidence = [], [], []
    s129_keys, by_key = export_nas(keyed, mods, materials, opportunities)
    shared = export_shared(keyed, mods, materials, opportunities)
    export_s137(keyed, mods, s129_keys, opportunities, evidence)
    export_s137_shared(keyed, mods, shared, opportunities, evidence)
    export_s137_fresh(keyed, mods, materials, opportunities, evidence)
    export_s137_s135(keyed, mods, by_key, opportunities, evidence)
    root = mods[3].ROOT
    plays, present, held = S141_RUNS
    export_s141(keyed, os.path.join(root, plays), os.path.join(root, present), [os.path.join(root, p) for p in held],
                materials, opportunities, evidence)
    write_bundle(args.outdir, materials, opportunities, evidence)


def cmd_export_public(args):
    """The public part alone, from session 141's plays file and runs (or a
    reader's own runs of the recipe), with any key: no private file is read."""
    keyed = Keyed(load_key(args.key, args.outdir))
    materials, opportunities, evidence = [], [], []
    export_s141(keyed, args.plays, args.present, args.held_out, materials, opportunities, evidence,
                digest=not args.any_plays, inventory_path=args.inventory)
    write_bundle(args.outdir, materials, opportunities, evidence)


def cmd_public(args):
    """Copies the public part of a bundle (rows of public collections, with
    their searches and timed hits) into a bundle of its own."""
    b = Bundle(args.bundle)
    keep = {q for q, m in b.material.items() if m['collection'] in PUBLIC_COLLECTIONS}
    materials = [m for q, m in b.material.items() if q in keep]
    opportunities = [o for rows in b.opp.values() for q, o in rows.items() if q in keep]
    evidence = [e for (q, _, _, _), e in b.evidence.items() if q in keep]
    write_bundle(args.outdir, materials, opportunities, evidence)


# --- reading the bundle (standard library only) ---------------------------------------

R_A, R_T, R_FLOOR = 80, 72, 10  # R: A80+k hits in 3 windows, or 3 windows of 10 hits summing to 72+k
R_OWN_LEVEL = 72


def level(engine, c):
    """A candidate's strength on its engine's rule family: the ladder's
    hits when it holds 3 windows; R's 72 + the largest k at which A80+k or
    T72+k passes. None when no rule of the family can pass it."""
    if engine == 'ladder':
        return c['hits'] if c['windows'] >= 3 else None
    if c.get('window_hits') is not None:
        counted = [x for x in c['window_hits'] if x >= R_FLOOR]
        cw, ch = len(counted), sum(counted)
    else:
        cw, ch = c['counted_windows'], c['counted_hits']
    ks = ([c['hits'] - R_A] if c['windows'] >= 3 else []) + ([ch - R_T] if cw >= 3 else [])
    return R_OWN_LEVEL + max(ks) if ks else None


class Bundle:
    def __init__(self, path):
        with open(os.path.join(path, 'manifest.json')) as f:
            self.manifest = json.load(f)
        if self.manifest['schema'] != VERSION:
            sys.exit(f'the bundle is of schema {self.manifest["schema"]}, this program reads {VERSION}')
        self.material = {}
        for r in read_table(path, 'material', self.manifest):
            if r['query'] in self.material:
                sys.exit('two material rows of one query')
            self.material[r['query']] = r
        self.opp = defaultdict(dict)  # (run, config) -> query -> row
        n = 0
        for r in read_table(path, 'opportunity', self.manifest):
            if r['query'] not in self.material:
                sys.exit('an opportunity of a query outside the material')
            if r['query'] in self.opp[(r['run'], r['config'])]:
                sys.exit(f'two {r["run"]} {r["config"]} rows of one query')
            if self.material[r['query']]['collection'] not in PUBLIC_COLLECTIONS and \
                    any(c['reference_seconds'] is not None for c in r['candidates']):
                sys.exit('a reference time of a private recording')
            if r['floor_hits'] != self.floor(r['run'], r['config']):
                sys.exit(f'{r["run"]} {r["config"]}: a row\'s floor is not the manifest\'s')
            self.opp[(r['run'], r['config'])][r['query']] = r
            n += 1
        self.evidence = {}
        for r in read_table(path, 'evidence', self.manifest):
            k = (r['query'], r['run'], r['config'], r['candidate'])
            if k in self.evidence:
                sys.exit('two evidence rows of one candidate')
            row = self.opp.get((r['run'], r['config']), {}).get(r['query'])
            if row is None or not 0 <= r['candidate'] < len(row['candidates']) \
                    or not row['candidates'][r['candidate']]['evidence']:
                sys.exit('an evidence row of a candidate that does not announce it')
            self.evidence[k] = r
        announced = sum(c['evidence'] for rows in self.opp.values() for o in rows.values() for c in o['candidates'])
        counts = {'material': len(self.material), 'opportunity': n, 'evidence': len(self.evidence)}
        for t, got in counts.items():
            if got != self.manifest['tables'][t]['rows']:
                sys.exit(f'{TABLES[t]}: {got} rows, the manifest says {self.manifest["tables"][t]["rows"]}')
        if announced != len(self.evidence):
            sys.exit(f'{announced} candidates announce timed hits, {len(self.evidence)} evidence rows hold them')

    def floor(self, run, config):
        return self.manifest['floors'][run][config]


def need(bundle, run, config, threshold):
    """Refuses a rule below the floor of the run's saved candidates (raw
    hits): below it the bundle does not hold every candidate. `threshold`
    is the ladder's H, or R's level 72 + k: a candidate at R level t holds
    t counted hits or t + 8 raw hits, so a floor at or under t loses none."""
    if threshold < bundle.floor(run, config):
        sys.exit(f'{run} {config}: a rule at {threshold} hits lies below the saved floor')


def passes_ladder(c, h):
    return c['windows'] >= 3 and c['hits'] >= h


def passes_r(c, k):
    lv = level('invariant', c)
    return lv is not None and lv >= R_OWN_LEVEL + k


def passes_b15(c, h=240):
    return c['hits'] >= h and c['start_seconds'] is not None and c['end_seconds'] - c['start_seconds'] >= 15.0


def boot_diff(a, b, units, seed=2320, n=10000):
    """b - a in points over paired booleans with a 95% interval from
    resampling units (recordings), as `equal_cost.boot_diff`; the draws
    follow the units' sorted order, which opaque identifiers change."""
    by = defaultdict(list)
    for x, y, u in zip(a, b, units):
        by[u].append((x, y))
    keys = sorted(by)
    rng = random.Random(seed)

    def diff(sample):
        pairs = [p for u in sample for p in by[u]]
        return 100.0 * sum(y - x for x, y in pairs) / len(pairs)
    stats = sorted(diff([rng.choice(keys) for _ in keys]) for _ in range(n))
    return {'points': round(diff(keys), 1), 'low': round(stats[int(0.025 * n)], 1),
            'high': round(stats[int(0.975 * n) - 1], 1)}


# --- claim 2: 0712 and 0761-0762 ------------------------------------------------------------

SYSTEMS_0712 = {
    # name -> (engine, [(run, config)], test(candidate, x))
    'L': ('ladder', [('s129', 'ladder/g0')], passes_ladder),
    'L+2': ('ladder', [('s129', 'ladder/g0'), ('s129', 'ladder/lead5')], passes_ladder),
    'B15': ('ladder', [('s129', 'ladder/g0')], lambda c, x: passes_b15(c)),
    'L|B15': ('ladder', [('s129', 'ladder/g0')], lambda c, x: passes_ladder(c, x) or passes_b15(c)),
    'R': ('invariant', [('s129', 'invariant/g0')], passes_r),
    'R+2': ('invariant', [('s129', 'invariant/g0'), ('s129', 'invariant/shift5')], passes_r),
}
SHARED_RUNS = {'ladder/g0': 's91', 'ladder/lead5': 's134', 'invariant/g0': 's105', 'invariant/shift5': 's134'}


def system_cands(b, name, query, runs_for=None):
    engine, runs, test = SYSTEMS_0712[name]
    out = []
    for run, config in runs:
        if runs_for:
            run = runs_for[config]
        row = b.opp[(run, config)].get(query)
        if row is None:
            sys.exit(f'{name}: no {run} {config} row for a query')
        out += row['candidates']
    return out, test


def threshold_of(name, x):
    if name in ('B15', 'L|B15'):
        return min(240, x) if name == 'L|B15' else 240
    return R_OWN_LEVEL + x if name.startswith('R') else x


def found(b, name, x, query, ok, runs_for=None):
    engine, runs, _ = SYSTEMS_0712[name]
    for run, config in runs:
        need(b, runs_for[config] if runs_for else run, config, threshold_of(name, x))
    cands, test = system_cands(b, name, query, runs_for)
    return any(ok(c) and test(c, x) for c in cands)


def right(c):
    return c['class'] in ('a', 'b')


def brief_plays(b):
    qs = [q for q, m in b.material.items() if m['panel'] == 's129-panel-seed-2291' and m['arm'] == 'present'
          and m['condition'] != 'control']
    return sorted(qs, key=lambda q: (b.material[q]['play_seconds'], b.material[q]['join'], q))


def table_0712(b, systems):
    plays = brief_plays(b)
    out = {}
    for label, (name, x) in systems.items():
        row = {}
        for s in (15, 20, 25):
            for j in ('cut', 'fade'):
                qs = [q for q in plays if b.material[q]['play_seconds'] == s and b.material[q]['join'] == j]
                row[f'{s} s {j}'] = sum(found(b, name, x, q, right) for q in qs)
        row['all'] = sum(found(b, name, x, q, right) for q in plays)
        out[label] = row
    out['queries'] = {'brief plays': len(plays), 'recordings': len({b.material[q]['cluster'] for q in plays}),
                      'per cell': sorted(Counter((b.material[q]['play_seconds'], b.material[q]['join'])
                                                 for q in plays).values())}
    return out, plays


def shared_cost(b, name, x, without=None):
    rel = lambda c: c['role'] == 'related'
    qs = [q for q, m in b.material.items() if m['collection'] == 'shared-262' and m['family'] != without]
    return sum(found(b, name, x, q, rel, SHARED_RUNS) for q in qs)


def matched(b, fixed, x_fixed, moving, grid):
    """0760: the first rule of `grid`, lowest first, at which `moving`
    names no more related versions than `fixed` at `x_fixed`."""
    target = shared_cost(b, fixed, x_fixed)
    for x in grid:
        if shared_cost(b, moving, x) <= target:
            return x, shared_cost(b, moving, x), target
    return None, None, target


def errors_0712(b, name, x, arm):
    """0762: confident detections of group (c) and (d) = f, d1 and d2, as
    recording-file and query-file pairs, on one arm of 0712's panel."""
    qs = [q for q, m in b.material.items() if m['panel'] == 's129-panel-seed-2291' and m['arm'] == arm]
    rec, qf = defaultdict(set), defaultdict(int)
    for q in qs:
        cands, test = system_cands(b, name, q)
        seen = set()
        for c in cands:
            g = 'd' if c['class'] in ('f', 'd1', 'd2') else c['class']
            if g in ('c', 'd') and test(c, x) and c['file'] not in seen:
                seen.add(c['file'])
                rec[g].add((b.material[q]['cluster'], c['file']))
                qf[g] += 1
    return {g: [len(rec[g]), qf[g]] for g in ('c', 'd')}


def strongest_d_absent(b):
    best = 0
    for q, m in b.material.items():
        if m['panel'] != 's129-panel-seed-2291' or m['arm'] != 'absent':
            continue
        for c in b.opp[('s129', 'ladder/g0')][q]['candidates']:
            if c['class'] in ('f', 'd1', 'd2') and c['windows'] >= 3:
                best = max(best, c['hits'])
    return best


def check_claim2(b):
    ladder_grid = range(60, 401)
    h_star = matched(b, 'L+2', 240, 'L', ladder_grid)
    h2_star = matched(b, 'L', 240, 'L+2', ladder_grid)
    k_star = matched(b, 'R+2', 0, 'R', range(-40, 201))
    k2_star = matched(b, 'R', 0, 'R+2', range(0, 201))
    hs, h2, ks, k2 = h_star[0], h2_star[0], k_star[0], k2_star[0]
    systems = {'L 240': ('L', 240), f'L {hs}': ('L', hs), 'L+2 240': ('L+2', 240), f'L+2 {h2}': ('L+2', h2),
               'B15': ('B15', 240), 'L|B15 240': ('L|B15', 240), 'R 0': ('R', 0), f'R {ks:+d}': ('R', ks),
               'R+2 0': ('R+2', 0), f'R+2 {k2:+d}': ('R+2', k2)}
    table, plays = table_0712(b, systems)
    cost = {label: shared_cost(b, *sx) for label, sx in systems.items()}
    a = [found(b, 'L', hs, q, right) for q in plays]
    c = [found(b, 'L+2', 240, q, right) for q in plays]
    units = [b.material[q]['cluster'] for q in plays]
    primary = boot_diff(a, c, units)
    primary['only_L+2'] = sum(y and not x for x, y in zip(a, c))
    primary['only_L'] = sum(x and not y for x, y in zip(a, c))
    errs = {label: {arm: errors_0712(b, n, x, arm) for arm in ('absent', 'relatives', 'present')}
            for label, (n, x) in systems.items()}
    shared = sum(1 for m in b.material.values() if m['collection'] == 'shared-262')
    return {'queries': dict(table.pop('queries'), shared=shared),
            'rules': {'H*': list(h_star), 'H2*': list(h2_star), 'k*': list(k_star), 'k2*': list(k2_star)},
            'brief_plays': table, 'cost_of_419': cost, 'primary': primary, 'errors': errs,
            'strongest_d_absent_ladder_grid1': strongest_d_absent(b)}


# --- claim 4: 0802 and 0803 ------------------------------------------------------------------

BUDGETS = [(0.5, 0.05), (1.0, 0.1), (2.0, 0.2), (4.0, 0.5)]
KINDS = {'related': ('c', 'f', 'd1'), 'other': ('d2',)}
GRIDS = {'ladder': (20, 1500), 'invariant': (12, 1072)}
RISK_RUNS = {'s109', 's119', 's124', 's127-30-60', 's127-90', 's129',
             *(f's135-c{n}-{k}' for n in range(1, 7) for k in ('control', 'blend'))}


def risk_rows(b):
    """One row per NAS query: side, seconds, eligibility, the arm and length
    and each engine's strongest level per class."""
    rows = []
    for run in sorted(RISK_RUNS):
        need(b, run, 'ladder/g0', GRIDS['ladder'][0])
        need(b, run, 'invariant/g0', GRIDS['invariant'][0])
        for q, lo in b.opp[(run, 'ladder/g0')].items():
            m = b.material[q]
            row = dict(query=q, side=m['side'], seconds=m['audio_seconds'], eligible=m['eligible_related'],
                       arm=m['arm'], length=m['length_class'], condition=m['condition'], family=m['family'])
            for engine, o in (('ladder', lo), ('invariant', b.opp[(run, 'invariant/g0')][q])):
                levels = {}
                for c in o['candidates']:
                    lv = level(engine, c)
                    if lv is not None:
                        levels[c['class']] = max(levels.get(c['class'], lv), lv)
                row[engine] = levels
            rows.append(row)
    return rows


def kind_level(row, engine, classes):
    lv = [v for k, v in row[engine].items() if k in classes]
    return max(lv) if lv else None


def lowest_meeting(levels, allowed, lo, hi):
    """The smallest integer threshold in [lo, hi] with at most `allowed`
    events at or above it (`levels` sorted, highest first)."""
    total = 0
    allowed += 1e-9
    for lv in levels:
        if lv < lo:
            break
        total += 1
        if total > allowed:
            t = int(lv) + 1
            return max(t, lo) if t <= hi else None
    return lo


def side_events(rows, engine, kind):
    ev = [kind_level(r, engine, KINDS[kind]) for r in rows]
    return sorted((x for x in ev if x is not None), reverse=True)


def calibrate(rows, engine, budget, reading):
    related, other = budget
    lo, hi = GRIDS[engine]
    hours = sum(r['seconds'] for r in rows) / 3600.0
    t = lowest_meeting(side_events(rows, engine, 'other'), other * hours, lo, hi)
    if t is None:
        return None
    if reading == 'strict':
        u = lowest_meeting(side_events(rows, engine, 'related'), related * hours, lo, hi)
        if u is None:
            return None
        t = max(t, u)
    return t


def risk_per_hour(rows, engine, kind, t):
    hours = sum(r['seconds'] for r in rows) / 3600.0
    return sum(1 for x in side_events(rows, engine, kind) if x >= t) / hours


def recall(rows, engine, t, length):
    qs = [r for r in rows if r['arm'] == 'present' and r['length'] == length]
    hit = sum(1 for r in qs if (kind_level(r, engine, ('a', 'b')) or -1) >= t)
    return 100.0 * hit / len(qs), len(qs)


STRANGER_RUNS = ('s109', 's119', 's124', 's127-90')


def strangers_0742(b, engine, x):
    """0742: on the absent and relatives arms of the four stranger panels,
    confident detections of group (c) and (d) = f, d1 and d2 at a rule
    (the ladder's H hits in 3 windows, R's k), as recording-file pairs and
    query-file pairs, by arm. 0742 took clusters from the panel file, so a
    file the frozen cluster map puts in an absent recording's own cluster
    (class `a` on an absent arm; 0800: one s109 recording) was group (d)
    there; it is counted so here and reported apart as `absent a`."""
    config = 'ladder/g0' if engine == 'ladder' else 'invariant/g0'
    if engine == 'ladder':
        for run in STRANGER_RUNS:
            need(b, run, config, x)
    test = (lambda c: passes_ladder(c, x)) if engine == 'ladder' else (lambda c: passes_r(c, x))
    out = {}
    for arm in ('absent', 'relatives'):
        rec, qf = defaultdict(set), defaultdict(set)
        for run in STRANGER_RUNS:
            for q, o in b.opp[(run, config)].items():
                m = b.material[q]
                if m['arm'] != arm:
                    continue
                for c in o['candidates']:
                    g = 'd' if c['class'] in ('f', 'd1', 'd2') else c['class']
                    if not test(c):
                        continue
                    if g == 'a' and arm == 'absent':
                        rec['absent a'].add((m['cluster'], c['file']))
                        qf['absent a'].add((q, c['file']))
                        g = 'd'
                    if g in ('c', 'd'):
                        rec[g].add((m['cluster'], c['file']))
                        qf[g].add((q, c['file']))
        out[arm] = {g: [len(rec[g]), len(qf[g])] for g in ('c', 'd', 'absent a')}
    return out


def check_claim4(b):
    rows = risk_rows(b)
    dev = [r for r in rows if r['side'] == 'development']
    test = [r for r in rows if r['side'] == 'test']
    out = {'queries': [len(rows), len({r['family'] for r in rows})],
           'sides': {'development': [len(dev), sum(r['seconds'] for r in dev) / 3600],
                     'test': [len(test), sum(r['seconds'] for r in test) / 3600],
                     'excluded': sum(1 for r in rows if r['side'] == 'excluded')},
           'budgets': [], 'own': {}, 'curves': {}}
    for i, budget in enumerate(BUDGETS, 1):
        for reading in ('strict', 'user'):
            tl, tr = calibrate(dev, 'ladder', budget, reading), calibrate(dev, 'invariant', budget, reading)
            e = {'budget': f'B{i}', 'reading': reading, 'rules': [tl, tr, tr - R_OWN_LEVEL]}
            for kind in KINDS:
                e[kind] = [risk_per_hour(test, 'ladder', kind, tl), risk_per_hour(test, 'invariant', kind, tr)]
            for length in ('30', '60'):
                rl, n = recall(test, 'ladder', tl, length)
                rr, _ = recall(test, 'invariant', tr, length)
                e[f'{length} s'] = [rl, rr, rr - rl, n]
            out['budgets'].append(e)
    for length in ('30', '60', '90', 'brief'):
        out['own'][length] = [recall(test, 'ladder', 240, length)[0], recall(test, 'invariant', R_OWN_LEVEL, length)[0]]
    out['own']['risk'] = {k: [risk_per_hour(test, 'ladder', k, 240), risk_per_hour(test, 'invariant', k, R_OWN_LEVEL)]
                          for k in KINDS}
    out['strangers_0742'] = {f'ladder {h}': strangers_0742(b, 'ladder', h) for h in (240, 141, 131, 118, 187, 249)}
    out['strangers_0742'] |= {f'R {k:+d}': strangers_0742(b, 'invariant', k) for k in (0, 21)}
    for engine, points in (('ladder', (600, 400, 240, 130, 100, 60, 20)), ('invariant', (300, 212, 72, 40, 30, 20, 12))):
        out['curves'][engine] = {str(t): [risk_per_hour(test, engine, 'related', t),
                                          risk_per_hour(test, engine, 'other', t),
                                          recall(test, engine, t, '30')[0], recall(test, engine, t, '60')[0]]
                                 for t in points}
    return out


# --- the published values (the experiment files' text) ----------------------------------------

EXPECTED = {
    # 0712's first table and 0761's table (brief plays found of 150 per cell, all of 900).
    'claim2.brief_plays': {
        'L 240': {'15 s cut': 67, '15 s fade': 27, '20 s cut': 143, '20 s fade': 101, '25 s cut': 150,
                  '25 s fade': 148, 'all': 636},
        'L 187': {'15 s cut': 67, '15 s fade': 28, '20 s cut': 143, '20 s fade': 101, '25 s cut': 150,
                  '25 s fade': 148, 'all': 637},
        'L+2 240': {'15 s cut': 131, '15 s fade': 47, '20 s cut': 150, '20 s fade': 149, '25 s cut': 150,
                    '25 s fade': 150, 'all': 777},
        'L+2 249': {'15 s cut': 130, '15 s fade': 47, '20 s cut': 150, '20 s fade': 149, '25 s cut': 150,
                    '25 s fade': 150, 'all': 776},
        'B15': {'15 s cut': 5, '15 s fade': 2, '20 s cut': 150, '20 s fade': 142, '25 s cut': 150,
                '25 s fade': 150, 'all': 599},
        'L|B15 240': {'15 s cut': 67, '15 s fade': 27, '20 s cut': 150, '20 s fade': 145, '25 s cut': 150,
                      '25 s fade': 150, 'all': 689},
        'R 0': {'15 s cut': 62, '15 s fade': 7, '20 s cut': 136, '20 s fade': 78, '25 s cut': 150,
                '25 s fade': 147, 'all': 580},
        'R -23': {'15 s cut': 62, '15 s fade': 7, '20 s cut': 136, '20 s fade': 78, '25 s cut': 150,
                  '25 s fade': 147, 'all': 580},
        'R+2 0': {'15 s cut': 113, '15 s fade': 12, '20 s cut': 150, '20 s fade': 141, '25 s cut': 150,
                  '25 s fade': 150, 'all': 716},
        'R+2 +5': {'15 s cut': 113, '15 s fade': 12, '20 s cut': 150, '20 s fade': 141, '25 s cut': 150,
                   '25 s fade': 150, 'all': 716},
    },
    # 0760's matched rules and 0761's row "related named of 419".
    'claim2.rules': {'H*': 187, 'H2*': 249, 'k*': -23, 'k2*': 5},
    'claim2.cost_of_419': {'L 240': 105, 'L 187': 107, 'L+2 240': 109, 'L+2 249': 105, 'B15': 106,
                           'L|B15 240': 106, 'R 0': 181, 'R -23': 197, 'R+2 0': 197, 'R+2 +5': 178},
    # 0761's primary: 777 against 637, +15.6 points; only L+2 141, only L 1.
    'claim2.primary': {'points': 15.6, 'only_L+2': 141, 'only_L': 1},
    # 0762's table on 0712's arms: [recording-file, query-file] pairs of group (d) on the relatives
    # arm, (d) on the present arm, and nothing of (c) or (d) on the absent arm.
    'claim2.errors': {
        'L 240': {'relatives d': [12, 53], 'present d': [1, 2]},
        'L 187': {'relatives d': [15, 66], 'present d': [1, 3]},
        'L+2 240': {'relatives d': [13, 59], 'present d': [1, 2]},
        'L+2 249': {'relatives d': [13, 58], 'present d': [1, 2]},
        'B15': {'relatives d': [13, 51], 'present d': [1, 2]},
        'L|B15 240': {'relatives d': [13, 56], 'present d': [1, 2]},
        'R 0': {'relatives d': [17, 72], 'present d': [0, 0]},
        'R -23': {'relatives d': [17, 76], 'present d': [0, 0]},
        'R+2 0': {'relatives d': [18, 81], 'present d': [0, 0]},
        'R+2 +5': {'relatives d': [18, 80], 'present d': [0, 0]},
    },
    'claim2.strongest_d_absent': 114,
    # 0712 and 0760: 900 brief plays, 150 recordings, 150 per cell; 419 shared queries.
    'claim2.queries': {'brief plays': 900, 'recordings': 150, 'per cell': [150] * 6, 'shared': 419},
    # 0800 and 0802: 22,330 NAS queries.
    'claim4.queries': 22330,
    # 0800: the one s109 absent recording whose other upload the frozen cluster map puts in its own
    # cluster; 0742 counted it as group (d). [recording-file, query-file] pairs, ladder and R.
    'claim4.absent_a': {'ladder': [1, 8], 'R': [1, 7]},
    # 0742's table and 0762's paragraph on session 132's arms: [recording-file, query-file] pairs of
    # groups (c) and (d) on the absent and relatives arms (sessions 109, 119, 124, 127 at 90 s).
    'claim4.strangers_0742': {
        'ladder 240': {'absent': {'c': [0, 0], 'd': [3, 17]}, 'relatives': {'c': [1, 1], 'd': [67, 267]}},
        'ladder 141': {'absent': {'c': [1, 3], 'd': [5, 29]}, 'relatives': {'c': [1, 7], 'd': [92, 491]}},
        'ladder 131': {'absent': {'c': [1, 4], 'd': [6, 35]}, 'relatives': {'c': [1, 7], 'd': [94, 522]}},
        'ladder 118': {'absent': {'c': [1, 4], 'd': [7, 40]}, 'relatives': {'c': [2, 10], 'd': [99, 567]}},
        'ladder 187': {'absent': {'d': [4, 23]}, 'relatives': {'c': [1, None], 'd': [82, 391]}},
        'ladder 249': {'absent': {'d': [3, 16]}},
        'R +0': {'absent': {'c': [1, 2], 'd': [3, 16]}, 'relatives': {'c': [2, 7], 'd': [80, 299]}},
        'R +21': {'absent': {'c': [1, 2], 'd': [3, 13]}, 'relatives': {'c': [2, 6], 'd': [74, 259]}},
    },
    # 0802's table: rules (ladder hits, R level), test-side risks per hour (related; other),
    # R - L in points at 30 and 60 s; and the sides.
    'claim4.sides': {'development': [9629, 96.97], 'test': [9777, 97.90], 'excluded': 2924},
    'claim4.budgets': [
        ('B1', 'strict', 408, 212, [0.52, 0.47], [0, 0], -18.1, -18.7),
        ('B1', 'user', 116, 46, [2.64, 1.74], [0.020, 0.061], -11.8, 0.0),
        ('B2', 'strict', 293, 132, [0.82, 0.81], [0.010, 0.010], -17.0, -10.2),
        ('B2', 'user', 88, 36, [3.17, 1.84], [0.102, 0.133], -12.3, -0.6),
        ('B3', 'strict', 190, 40, [1.68, 1.80], [0.020, 0.112], -5.5, 5.2),
        ('B3', 'user', 70, 23, [3.62, 2.10], [0.347, 0.245], -11.0, -1.0),
        ('B4', 'strict', 75, 17, [3.51, 2.17], [0.255, 0.490], -9.5, -0.2),
        ('B4', 'user', 58, 17, [3.98, 2.17], [0.644, 0.490], -10.9, -1.7),
    ],
    # 0802: the primary's recalls at 30 and 60 s (B4 strict).
    'claim4.primary_recall': {'30': [82.95, 73.41], '60': [95.85, 95.64]},
    # 0802's own rules on the test side.
    'claim4.own': {'30': [72.1, 62.8], '60': [85.3, 84.4], '90': [88.6, 92.1], 'brief': [69.4, 63.4],
                   'related': [1.18, 1.35], 'other': [0.010, 0.020]},
    # 0803's table of curve shapes: related, other per hour; recall at 30 and 60 s.
    'claim4.curves': {
        'ladder': {'600': [0.18, '0', 49.5, 67.6], '400': [0.53, '0', 63.1, 79.5], '240': [1.18, '0.010', 72.1, 85.3],
                   '130': [2.37, '0.020', 78.8, 90.9], '100': [2.90, '0.041', 81.2, 92.7],
                   '60': [3.91, '0.592', 84.3, 96.9], '20': [5.63, '7.40', 87.3, 98.3]},
        'invariant': {'300': [0.21, '0', 39.0, 51.2], '212': [0.47, '0', 44.5, 60.8],
                      '72': [1.35, '0.020', 62.8, 84.4], '40': [1.80, '0.112', 69.2, 92.9],
                      '30': [1.91, '0.184', 70.7, 94.8], '20': [2.13, '0.337', 73.0, 95.6],
                      '12': [2.24, '0.940', 74.0, 96.1]},
    },
}


def _close(a, b, digits=None):
    """`a` (recomputed, unrounded) equals the published `b` when rounded to
    the digits `b` was published with; a published value given as a string
    carries its own digits ("7.40": two; "0": none)."""
    if isinstance(b, str):
        digits = len(b.split('.')[1]) if '.' in b else 0
    if float(b) == 0:
        return float(a) == 0
    return round(float(a), digits) == round(float(b), digits)


def compare(c2, c4):
    """Each published value beside the recomputed one: (name, published,
    recomputed, equal)."""
    out = []
    add = lambda name, pub, got, ok: out.append((name, pub, got, bool(ok)))
    for name, x in (('H*', 'H*'), ('H2*', 'H2*'), ('k*', 'k*'), ('k2*', 'k2*')):
        add(f'0760 {name}', EXPECTED['claim2.rules'][name], c2['rules'][x][0],
            c2['rules'][x][0] == EXPECTED['claim2.rules'][name])
    for label, cells in EXPECTED['claim2.brief_plays'].items():
        got = c2['brief_plays'].get(label)
        for cell, v in cells.items():
            g = None if got is None else got[cell]
            add(f'0712/0761 {label} {cell}', v, g, g == v)
    for label, v in EXPECTED['claim2.cost_of_419'].items():
        g = c2['cost_of_419'].get(label)
        add(f'0760/0761 cost {label}', v, g, g == v)
    p = EXPECTED['claim2.primary']
    add('0761 primary points', p['points'], c2['primary']['points'], _close(c2['primary']['points'], p['points'], 1))
    for k in ('only_L+2', 'only_L'):
        add(f'0761 primary {k}', p[k], c2['primary'][k], c2['primary'][k] == p[k])
    for label, e in EXPECTED['claim2.errors'].items():
        got = c2['errors'].get(label)
        add(f'0762 {label} relatives (d)', e['relatives d'], got and got['relatives']['d'],
            got is not None and got['relatives']['d'] == e['relatives d'])
        add(f'0762 {label} present (d)', e['present d'], got and got['present']['d'],
            got is not None and got['present']['d'] == e['present d'])
        absent = got and [got['absent']['c'][0], got['absent']['d'][0]]
        add(f'0762 {label} absent (c); (d)', [0, 0], absent, absent == [0, 0])
        rel_c = got and got['relatives']['c'][0]
        add(f'0762 {label} relatives (c)', 0, rel_c, rel_c == 0)
    add('0762 strongest (d), absent, 3 windows', EXPECTED['claim2.strongest_d_absent'],
        c2['strongest_d_absent_ladder_grid1'], c2['strongest_d_absent_ladder_grid1'] == 114)
    q = EXPECTED['claim2.queries']
    for k, v in q.items():
        add(f'0712/0760 queries: {k}', v, c2['queries'][k], c2['queries'][k] == v)
    add('0800 NAS queries', EXPECTED['claim4.queries'], c4['queries'][0], c4['queries'][0] == EXPECTED['claim4.queries'])
    for rule, arms in EXPECTED['claim4.strangers_0742'].items():
        for arm, groups in arms.items():
            for g, pub in groups.items():
                got = c4['strangers_0742'][rule][arm][g]
                ok = all(p is None or p == v for p, v in zip(pub, got))
                note = ' (query-file count not published, not compared)' if None in pub else ''
                add(f'0742 {rule} {arm} ({g}){note}', pub, got, ok)
        engine = 'R' if rule.startswith('R') else 'ladder'
        got = c4['strangers_0742'][rule]['absent']['absent a']
        add(f'0800 {rule}: the one absent pair of class (a), counted (d) as 0742 did', EXPECTED['claim4.absent_a'][engine],
            got, got == EXPECTED['claim4.absent_a'][engine])
    s = EXPECTED['claim4.sides']
    for k in ('development', 'test'):
        add(f'0802 {k} side, queries', s[k][0], c4['sides'][k][0], c4['sides'][k][0] == s[k][0])
        add(f'0802 {k} side, hours', s[k][1], c4['sides'][k][1], _close(c4['sides'][k][1], s[k][1], 2))
    add('0802 excluded queries', s['excluded'], c4['sides']['excluded'], c4['sides']['excluded'] == s['excluded'])
    for (bud, reading, tl, tr, rel, oth, d30, d60), got in zip(EXPECTED['claim4.budgets'], c4['budgets']):
        n = f'0802 {bud} {reading}'
        add(f'{n} rules L / R', [tl, tr], got['rules'][:2], got['rules'][:2] == [tl, tr])
        add(f'{n} related per h L / R', rel, got['related'],
            all(_close(g, p, 2) for g, p in zip(got['related'], rel)))
        add(f'{n} other per h L / R', oth, got['other'],
            all(_close(g, p, 3) for g, p in zip(got['other'], oth)))
        add(f'{n} R - L at 30 s', d30, got['30 s'][2], _close(got['30 s'][2], d30, 1))
        add(f'{n} R - L at 60 s', d60, got['60 s'][2], _close(got['60 s'][2], d60, 1))
    b4 = [x for x in c4['budgets'] if x['budget'] == 'B4' and x['reading'] == 'strict'][0]
    for length, (pl, pr) in EXPECTED['claim4.primary_recall'].items():
        got = b4[f'{length} s'][:2]
        add(f'0802 primary recall at {length} s L / R', [pl, pr], got, _close(got[0], pl, 2) and _close(got[1], pr, 2))
    own = EXPECTED['claim4.own']
    for length in ('30', '60', '90', 'brief'):
        got = c4['own'][length]
        add(f'0802 own rules recall {length} L / R', own[length], got,
            all(_close(g, p, 1) for g, p in zip(got, own[length])))
    for kind, digits in (('related', 2), ('other', 3)):
        got = c4['own']['risk'][kind]
        add(f'0802 own rules {kind} per h L / R', own[kind], got,
            all(_close(g, p, digits) for g, p in zip(got, own[kind])))
    for engine, pts in EXPECTED['claim4.curves'].items():
        for t, vals in pts.items():
            got = c4['curves'][engine][t]
            ok = _close(got[0], vals[0], 2) and _close(got[1], vals[1]) and _close(got[2], vals[2], 1) \
                and _close(got[3], vals[3], 1)
            add(f'0803 {engine} at {t}', vals, got, ok)
    return out


# --- evidence: the replay ---------------------------------------------------------------------

LINE_SPAN = 2.0
MIN_RUN = 3


def densest(devs):
    """The first longest run of sorted deviations within LINE_SPAN frames:
    (start, end) indices."""
    best, end = (0, 0), 0
    for s in range(len(devs)):
        end = max(end, s)
        while end < len(devs) and devs[end] - devs[s] <= LINE_SPAN:
            end += 1
        if end - s > best[1] - best[0]:
            best = (s, end)
    return best


def replay(ev, start):
    """The second pass's count on windows that start at `start` s: each
    hit within the reach goes to window floor((frame + shift) / W), shift
    = (10 - start) mod 10 s of frames; a window counts its densest run of
    deviations when the run holds 3 hits or more. Returns (hits, windows,
    first, last) with first and last in seconds."""
    w, frames, devs = ev['window_frames'], ev['hit_frames'], ev['hit_deviations']
    shift = w * (((10 - start) % 10) / 10.0)
    by = defaultdict(list)
    for i, (q, d) in enumerate(zip(frames, devs)):
        if abs(d) <= ev['reach_frames']:
            by[int((q + shift) / w)].append(i)
    counted = []
    for k in sorted(by):
        idx = sorted(by[k], key=lambda i: devs[i])
        a, z = densest([devs[i] for i in idx])
        if z - a >= MIN_RUN:
            counted.append(idx[a:z])
    if not counted:
        return 0, 0, None, None
    fps = ev['frames_per_second']
    return (sum(len(c) for c in counted), len(counted), min(frames[i] for i in counted[0]) / fps,
            max(frames[i] for i in counted[-1]) / fps)


def check_evidence(b):
    """Every timed candidate, replayed on its own grid, gives its search's
    hits, windows and span."""
    n = bad = 0
    for (q, run, config, i), ev in b.evidence.items():
        c = b.opp[(run, config)][q]['candidates'][i]
        hits, windows, first, last = replay(ev, 0 if config.endswith('g0') else 5)
        n += 1
        same = hits == c['hits'] and windows == c['windows'] and first is not None \
            and abs(first - c['start_seconds']) < 1e-3 and abs(last - c['end_seconds']) < 1e-3
        bad += not same
    return n, bad


def shown(x):
    if isinstance(x, float):
        return round(x, 4)
    if isinstance(x, list):
        return [shown(v) for v in x]
    return x


def cmd_check(args):
    b = Bundle(args.bundle)
    rows = []
    c2 = c4 = c94 = c06 = None
    if not args.public:
        c2 = check_claim2(b)
        c4 = check_claim4(b)
        rows = compare(c2, c4)
        c94 = check_0794(b)
        c06 = check_0906(b)
    c51 = check_0851(b)
    rows += compare_152(c94, c06, c51)
    n, bad = check_evidence(b)
    announced = sum(c['evidence'] for rs in b.opp.values() for o in rs.values() for c in o['candidates'])
    rows.append(('timed candidates (announced in the opportunities), replayed on their own grid, give their detection',
                 announced, n - bad, bad == 0 and n == announced))
    runs = [('s141-present', 702), ('s141-held-out', 702)]
    if not args.public:
        runs = [('s137-seen', 2100), ('s137-shared', 419), ('s137-fresh', 9000), ('s137-s135', 3000)] + runs
    for run, want in runs:
        for config in ('ladder/g0', 'ladder/shift5'):
            got = len(b.opp[(run, config)])
            rows.append((f'{run} {config} queries', want, got, got == want))
    failed = [r for r in rows if not r[3]]
    for name, pub, got, ok in rows:
        print(f'{"ok  " if ok else "FAIL"} {name}: published {pub}, recomputed {shown(got)}')
    print(f'{len(rows) - len(failed)} of {len(rows)} comparisons with the published values pass')
    if c2 is not None:
        print(f'0761 primary from the bundle: {c2["primary"]} (interval over recordings in opaque order; '
              'published [+13.3, +17.8])')
    if c94 is not None:
        print('0794 intervals in the bundle\'s order of opaque identifiers (reproducible from the bundle): '
              f'primary {c94["primary"]["diff"]}, D4 share {c94["misses"]["share"]}')
    if args.out:
        with open(args.out, 'w') as f:
            json.dump({'claim2': c2, 'claim4': c4, '0794': c94, '0906': c06, '0851': c51, 'compared': rows,
                       'failed': len(failed)}, f, indent=1, default=str)
    if failed:
        sys.exit(f'{len(failed)} values differ from the published ones')


# --- session 152: the window rules of session 137, read from the bundle (0794, 0906, 0851) -----------
#
# A port of `window_rules.py`'s rules (session 137, frozen in 0790) and of
# `unmixdb_window_score.py`'s scores (session 141, frozen in 0850), on the
# bundle's timed hits alone. Expressions follow the originals operation by
# operation, so that floating-point results are the same.

STARTS = list(range(10))
LADDER_RULE = 240
BRIEF_LONGEST = 25.0
WR_ALTERNATIVES = ['L2r', 'W2', 'V3', 'V4', 'A15', 'S15', 'Z20']
WR_RULES = ['L', 'L+S'] + [f'L@{g}' for g in STARTS] + WR_ALTERNATIVES
# 0790's matched thresholds (`work/s137/cost.json`), used by 0794 and 0851.
WR_MATCHED = {'L': 187, 'L2r': 198, 'W2': 187, 'V3': 200, 'V4': 200, 'A15': 187, 'S15': 187, 'Z20': 114}
GROUP = {'a': 'a', 'b': 'b', 'partner': 'partner', 'c': 'c', 'f': 'd', 'd1': 'd', 'd2': 'd'}
SEED_0794, SEED_0851, BOOT_N = 2360, 2410, 10000
IOU_0851 = 0.30
# 0794's intervals resample private cluster keys in their sorted order, which the
# opaque identifiers change (brief 152, D4): an interval recomputed from the bundle
# passes when each end lies within these of the published end. Fixed before the
# first check was run.
TOL_POINTS = 0.10
TOL_SHARE = 0.005


class Timed:
    """One candidate's timed hits (`window_rules.Candidate`); with `label`, only
    the hits within the play's labelled span (`unmixdb_window_score.Within`)."""

    def __init__(self, ev, label=None):
        frames, devs = ev['hit_frames'], ev['hit_deviations']
        self.fps = ev['frames_per_second']
        if label is not None:
            lo, hi = label[0] * self.fps, label[1] * self.fps
            keep = [i for i, q in enumerate(frames) if lo <= q <= hi]
            frames, devs = [frames[i] for i in keep], [devs[i] for i in keep]
        self.frames, self.devs = frames, devs
        self.window, self.reach = ev['window_frames'], ev['reach_frames']
        self._grids = {}

    def measure(self, shift):
        by = defaultdict(list)
        for i, (q, d) in enumerate(zip(self.frames, self.devs)):
            if abs(d) <= self.reach:
                by[int((q + shift) / self.window)].append(i)
        out = []
        for w in sorted(by):
            idx = sorted(by[w], key=lambda i: self.devs[i])
            a, z = densest([self.devs[i] for i in idx])
            if z - a >= MIN_RUN:
                out.append((w, idx[a:z]))
        return out

    def at(self, start):
        if start not in self._grids:
            self._grids[start] = self.measure(self.window * ((10 - start) % 10) / 10.0)
        return self._grids[start]

    def summary(self, windows):
        if not windows:
            return 0, 0, None, None
        return (sum(len(m) for _, m in windows), len(windows), min(self.frames[i] for i in windows[0][1]),
                max(self.frames[i] for i in windows[-1][1]))

    def today(self, start):
        hits, windows, _, _ = self.summary(self.at(start))
        return hits if windows >= 3 else 0

    def strengths(self):
        f, fps = self.frames, self.fps
        g0, g5 = self.at(0), self.at(5)
        hits0, windows0, first0, last0 = self.summary(g0)
        out = {f'L@{g}': self.today(g) for g in STARTS}
        out['L2r'] = max(out['L@0'], out['L@5'])
        out['W2'] = hits0 if windows0 >= 2 else 0
        pooled = g0 + g5
        distinct = len({i for _, m in pooled for i in m})
        out['V3'] = distinct if len(pooled) >= 3 else 0
        out['V4'] = distinct if len(pooled) >= 4 else 0
        out['A15'] = hits0 if windows0 and (last0 - first0) / fps >= 15.0 else 0
        counted = [f[i] for _, m in g0 for i in m]
        seconds = {int((q - first0) / fps) for q in counted} if counted else set()
        out['S15'] = hits0 if len(seconds) >= 15 else 0
        out['Z20'] = self.stretch()[0]
        return out

    def stretch(self):
        """Z20: the most hits of the densest run of deviations within some 20 s,
        and their span (the first densest stretch)."""
        idx = [i for i, d in enumerate(self.devs) if abs(d) <= self.reach]
        idx.sort(key=lambda i: self.devs[i])
        a, z = densest([self.devs[i] for i in idx])
        times = sorted(self.frames[i] for i in idx[a:z])
        width = 20.0 * self.fps
        best, where = 0, None
        for s in range(len(times)):
            e = bisect.bisect_left(times, times[s] + width)
            if e - s > best:
                best, where = e - s, (times[s] / self.fps, times[e - 1] / self.fps)
        return best, where

    def passes_at(self, shift, h):
        hits, windows, _, _ = self.summary(self.measure(shift % self.window))
        return windows >= 3 and hits >= h

    def span(self, windows):
        idx = [i for _, m in windows for i in m]
        if not idx:
            return None
        return (min(self.frames[i] for i in idx) / self.fps, max(self.frames[i] for i in idx) / self.fps)

    def events(self):
        """{rule: [(strength, span)]} (`unmixdb_window_score.candidate_events`)."""
        st = self.strengths()
        out = {f'L@{g}': [(st[f'L@{g}'], self.span(self.at(g)))] for g in STARTS}
        out['L2r'] = [(self.today(g), self.span(self.at(g))) for g in (0, 5)]
        g0 = self.span(self.at(0))
        for r in ('W2', 'A15', 'S15'):
            out[r] = [(st[r], g0)]
        pooled = self.span(self.at(0) + self.at(5))
        for r in ('V3', 'V4'):
            out[r] = [(st[r], pooled)]
        out['Z20'] = [self.stretch()]
        return out


def found_shares(cands, h=LADDER_RULE):
    """`window_rules.found_shares`, exact: the share of uniform grid starts at
    which today's rule passes for some candidate (and at the start or 5 s later)."""
    if not cands:
        return 0.0, 0.0
    w = cands[0].window
    cuts = {0.0}
    for c in cands:
        for q, d in zip(c.frames, c.devs):
            if abs(d) <= c.reach:
                cut = (-q) % w
                cuts.add(cut)
                cuts.add((cut - w / 2) % w)
    edges = sorted(cuts) + [w]
    pieces = [(a, z) for a, z in zip(edges, edges[1:]) if z > a]
    one = either = 0.0
    for a, z in pieces:
        shift, weight = (a + z) / 2, (z - a) / w
        x = any(c.passes_at(shift, h) for c in cands)
        y = x or any(c.passes_at(shift + w / 2, h) for c in cands)
        one += weight * x
        either += weight * y
    return round(one, 6), round(either, 6)


def boot2(xs, ys, units, seed, n=BOOT_N):
    """`equal_cost.boot_diff`: ys - xs in points over paired booleans, a 95%
    interval from resampling the units in their sorted order (the same draws,
    summed per unit)."""
    by = defaultdict(lambda: [0, 0])
    for x, y, u in zip(xs, ys, units):
        by[u][0] += y - x
        by[u][1] += 1
    keys = sorted(by)
    if not keys:
        return None
    rng = random.Random(seed)

    def diff(sample):
        return 100.0 * sum(by[u][0] for u in sample) / sum(by[u][1] for u in sample)
    stats = sorted(diff([rng.choice(keys) for _ in keys]) for _ in range(n))
    cut = int(0.025 * n)
    return {'points': round(diff(keys), 2), 'low': round(stats[cut], 2), 'high': round(stats[n - 1 - cut], 2),
            'units': len(keys)}


def boot_share(by, seed, n=BOOT_N, digits=4):
    """A ratio of sums over units, resampled (`window_rules.crossing`,
    `unmixdb_window_score.causes`): by[u] = (denominator, numerator); draws
    without a denominator are left out and counted."""
    keys = sorted(by)
    rng = random.Random(seed)

    def frac(sample):
        den = sum(by[u][0] for u in sample)
        return sum(by[u][1] for u in sample) / den if den else None
    draws = [frac([rng.choice(keys) for _ in keys]) for _ in range(n)]
    stats = sorted(x for x in draws if x is not None)
    m = len(stats)
    if frac(keys) is None:
        return {'share': None, 'low': None, 'high': None, 'draws_without': n, 'units': len(keys)}
    cut = int(0.025 * m)
    return {'share': round(frac(keys), digits), 'low': round(stats[cut], digits),
            'high': round(stats[m - 1 - cut], digits), 'draws_without': n - m, 'units': len(keys)}


def wr_rows(b, run):
    """`window_rules.panel_rows` from the bundle: per query, each file's class
    and strength under every rule (the strongest of its candidates), and the
    right file's timed candidates."""
    rows = []
    for q, first in b.opp[(run, 'ladder/g0')].items():
        m = b.material[q]
        second = b.opp[(run, 'ladder/shift5')][q]
        files = {}

        def entry(c):
            e = files.setdefault(c['file'], dict({r: 0 for r in WR_RULES}, cls=c['class']))
            if e['cls'] != c['class']:
                sys.exit('one file of two classes on one query')
            return e
        right_first, second_timed = [], []
        for i, c in enumerate(first['candidates']):
            e = entry(c)
            s = c['hits'] if c['windows'] >= 3 else 0
            e['L'], e['L+S'] = max(e['L'], s), max(e['L+S'], s)
            ev = b.evidence.get((q, run, 'ladder/g0', i))
            if ev is not None:
                t = Timed(ev)
                for r, v in t.strengths().items():
                    e[r] = max(e[r], v)
                if c['class'] in ('a', 'b'):
                    right_first.append(t)
        for i, c in enumerate(second['candidates']):
            e = entry(c)
            e['L+S'] = max(e['L+S'], c['hits'] if c['windows'] >= 3 else 0)
            ev = b.evidence.get((q, run, 'ladder/shift5', i))
            if ev is not None and c['class'] in ('a', 'b'):
                second_timed.append(Timed(ev))
        rights = [c for c in first['candidates'] if c['class'] in ('a', 'b')]
        rows.append({
            'query': q, 'arm': m['arm'], 'cluster': m['cluster'], 'condition': m['condition'],
            'seconds': m['play_seconds'], 'edge': m['join'], 'files': files, 'right_first': right_first,
            'detected': bool(rights), 'first_hits': max([c['hits'] for c in rights] or [0]),
            'second_confident': any(passes_ladder(c, LADDER_RULE) and c['class'] in ('a', 'b')
                                    for c in second['candidates']),
            'flags_differ': sum(bool(c['confident']) != passes_ladder(c, LADDER_RULE)
                                for c in first['candidates'] + second['candidates']),
            'second_timed': second_timed})
    return rows


def wr_right(row, rule, h):
    return any(v['cls'] in ('a', 'b') and v[rule] >= h for v in row['files'].values())


def wr_plays(rows, longest=None):
    return [r for r in rows if r['arm'] == 'present' and r['condition'] != 'control'
            and (longest is None or r['seconds'] <= longest)]


def wr_paired(rows, a, b, seed, longest=None, test=wr_right):
    ps = wr_plays(rows, longest)
    xs = [test(r, *a) for r in ps]
    ys = [test(r, *b) for r in ps]
    units = [r['cluster'] for r in ps]
    only_a = [u for u, x, y in zip(units, xs, ys) if x and not y]
    only_b = [u for u, x, y in zip(units, xs, ys) if y and not x]
    return {'found_a': sum(xs), 'found_b': sum(ys), 'only_a': len(only_a), 'only_a_recordings': len(set(only_a)),
            'only_b': len(only_b), 'only_b_recordings': len(set(only_b)), 'diff': boot2(xs, ys, units, seed)}


def wr_cells(rows, rule, h, test=wr_right):
    out = Counter()
    for r in wr_plays(rows):
        out[f'{r["seconds"]:g} {r["edge"]}'] += test(r, rule, h)
    out['brief'] = sum(test(r, rule, h) for r in wr_plays(rows, BRIEF_LONGEST))
    out['all'] = sum(test(r, rule, h) for r in wr_plays(rows))
    return dict(out)


def wr_pairs(rows, rule, h, arm, groups, test=None):
    """Recording-file pairs (cluster, file) and query-file pairs of files of
    `groups` (bundle classes) passing a rule on an arm."""
    pairs, queries = set(), set()
    for r in rows:
        if r['arm'] != arm:
            continue
        for f, v in r['files'].items():
            if v['cls'] in groups and (test(v) if test else v[rule] >= h):
                pairs.add((r['cluster'], f))
                queries.add((r['query'], f))
    return len(pairs), len(queries)


def wr_strongest(rows, rule, arm, groups):
    return max([v[rule] for r in rows if r['arm'] == arm for v in r['files'].values() if v['cls'] in groups] or [0])


def wr_misses(rows):
    """0794's D4: why today's rule misses each play, and the rescues of the
    second grid's search split by evidence (`window_rules.miss_conditions`,
    `crossing`)."""
    why, saved, groups, units = Counter(), Counter(), Counter(), []
    for r in wr_plays(rows):
        if wr_right(r, 'L', LADDER_RULE):
            continue
        saved[bool(r['right_first'])] += 1
        why['no candidate' if not r['detected'] else
            'too few hits' if r['first_hits'] < LADDER_RULE else 'too few windows'] += 1
        e0d5 = any(c.today(5) >= LADDER_RULE for c in r['right_first'])
        product = r['second_confident']
        g = ('rescued on unchanged evidence' if product and e0d5 else
             'rescued only with the second grid\'s evidence' if product else
             'rescued only in the replay' if e0d5 else 'not rescued')
        groups[g] += 1
        units.append((r['cluster'], product, g == 'rescued on unchanged evidence'))
    by = defaultdict(lambda: [0, 0])
    for u, p, x in units:
        by[u][0] += p
        by[u][1] += x
    share = boot_share(by, SEED_0794)
    share['rescues'] = sum(p for _, p, _ in units)
    share['recordings_with_a_rescue'] = len({u for u, p, _ in units if p})
    return {'missed': sum(why.values()), 'why': dict(why), 'without_saved_evidence': saved[False],
            'groups': dict(groups), 'share': share}


def check_0794(b):
    """0794 (session 137's registered fresh panel) and 0793's and 0906's
    readings of session 137's evidence, from the bundle."""
    out = {}
    rows = wr_rows(b, 's137-fresh')
    out['queries'] = len(rows)
    out['recordings'] = {arm: len({r['cluster'] for r in rows if r['arm'] == arm}) for arm in ('present', 'absent')}
    prim = wr_paired(rows, ('V3', 200), ('L+S', LADDER_RULE), SEED_0794, BRIEF_LONGEST)
    out['primary'] = prim
    table = {}
    systems = [('L+S', 240), ('L', 240)] + [(r, h) for r, h in WR_MATCHED.items()]
    for rule, h in systems:
        row = {'cells': wr_cells(rows, rule, h),
               'absent d': wr_pairs(rows, rule, h, 'absent', ('f', 'd1', 'd2'))[0],
               'present d': wr_pairs(rows, rule, h, 'present', ('f', 'd1', 'd2'))[0],
               'absent c': wr_pairs(rows, rule, h, 'absent', ('c',))[0],
               'strongest d2 absent': wr_strongest(rows, rule, 'absent', ('d2',)),
               # Beside, not compared: class f is assigned before the name link is tested, so an
               # f file without a name link would be d2 for 0794's scorer (brief 152, review).
               'strongest f absent': wr_strongest(rows, rule, 'absent', ('f',))}
        row['margin'] = h - row['strongest d2 absent']
        row['share of H'] = round(row['margin'] / h, 3)
        if (rule, h) not in (('L+S', 240), ('L', 240)):
            d = wr_paired(rows, (rule, h), ('L+S', LADDER_RULE), SEED_0794, BRIEF_LONGEST)['diff']
            row['alternative minus L+S'] = {'points': -d['points'], 'low': -d['high'], 'high': -d['low']}
        table[f'{rule} {h}'] = row
    l240 = table['L 240']['cells']['brief']
    table['L 240']['alternative minus L+S'] = {'points': round(100.0 * (l240 - table['L+S 240']['cells']['brief'])
                                                                / len(wr_plays(rows, BRIEF_LONGEST)), 2)}
    out['table'] = table
    out['grid_starts_L240'] = {g: [wr_cells(rows, f'L@{g}', 240)[k] for k in ('all', 'brief')] for g in STARTS}
    out['misses'] = wr_misses(rows)
    out['flags_differ'] = sum(r['flags_differ'] for r in rows)
    return out


def check_0906(b):
    """0906's readings of session 137's evidence: 0712's 900 plays (`s137-seen`)
    and session 135's 3,000 absent controls (`s137-s135`); and 0793's column of
    the 3,000."""
    out = {}
    seen = wr_rows(b, 's137-seen')
    v3_or_l = lambda r, rule, h: wr_right(r, 'V3', 242) or wr_right(r, 'L', 240)
    systems = {'L 240': (('L', 240), wr_right), 'L+S 240': (('L+S', 240), wr_right),
               'L2r 240': (('L2r', 240), wr_right), 'W2 240': (('W2', 240), wr_right),
               'V3 242, or L': ((None, None), v3_or_l), 'V3 200': (('V3', 200), wr_right)}
    plays = {}
    for name, ((rule, h), test) in systems.items():
        cells = wr_cells(seen, rule, h, test)
        if name == 'V3 242, or L':
            rel = wr_pairs(seen, None, None, 'relatives', ('f', 'd1', 'd2'),
                           test=lambda v: v['V3'] >= 242 or v['L'] >= 240)[0]
        else:
            rel = wr_pairs(seen, rule, h, 'relatives', ('f', 'd1', 'd2'))[0]
        plays[name] = {'all': cells['all'], '15 s cut': cells.get('15 cut'), '15 s fade': cells.get('15 fade'),
                       'relatives d': rel}
    out['seen'] = plays
    out['paired_with_L+S'] = {}
    for name, (rule, h), test in (('L2r 240', ('L2r', 240), wr_right), ('W2 240', ('W2', 240), wr_right),
                                  ('V3 242, or L', (None, None), v3_or_l)):
        p = wr_paired(seen, ('L+S', 240), (rule, h), SEED_0794,
                      test=lambda r, x, y, t=test, n=name: wr_right(r, x, y) if x == 'L+S' else t(r, x, y))
        out['paired_with_L+S'][name] = {k: p[k] for k in ('only_a', 'only_b', 'only_b_recordings')}
    s135 = wr_rows(b, 's137-s135')
    out['s135_queries'] = len(s135)
    out['s135_recordings'] = len({r['cluster'] for r in s135})
    beyond = {}
    for name, rule, h in (('L+S 240', 'L+S', 240), ('L2r 240', 'L2r', 240), ('W2 240', 'W2', 240),
                          ('V3 242', 'V3', 242), ('V3 200', 'V3', 200)):
        named = [(r['cluster'], v['cls'], v[rule]) for r in s135 for v in r['files'].values()
                 if v['cls'] in ('c', 'f', 'd1', 'd2') and v[rule] >= h and v['L'] < 240]
        beyond[name] = {'recordings': len({u for u, _, _ in named}),
                        'recordings with d2': len({u for u, k, _ in named if k == 'd2'}),
                        'strongest d2': max([s for _, k, s in named if k == 'd2'] or [0])}
    out['s135_beyond_L'] = beyond
    out['s135_strongest_d2'] = {name: wr_strongest(s135, rule, 'absent', ('d2',))
                                for name, rule in (('L', 'L'), ('L+S', 'L+S'), ('W2', 'W2'), ('V3', 'V3'),
                                                   ('S15', 'S15'), ('A15', 'A15'), ('Z20', 'Z20'))}
    out['s135_strongest_f'] = {name: wr_strongest(s135, rule, 'absent', ('f',))
                               for name, rule in (('L', 'L'), ('L+S', 'L+S'), ('W2', 'W2'), ('V3', 'V3'),
                                                  ('S15', 'S15'), ('A15', 'A15'), ('Z20', 'Z20'))}
    out['s135_d_pairs_0793'] = {f'{rule} {h}': wr_pairs(s135, rule, h, 'absent', ('f', 'd1', 'd2'))[0]
                                for rule, h in (('L+S', 240), ('L', 240), ('W2', 187), ('V3', 200), ('S15', 187),
                                                ('A15', 187), ('Z20', 114))}
    return out


# --- 0851: session 141's public plays -------------------------------------------------------

SYSTEMS_0851 = [(r, LADDER_RULE) for r in WR_RULES] + list(WR_MATCHED.items())


def merge_spans(intervals):
    out = []
    for a, z in sorted(intervals):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], z)
        else:
            out.append([a, z])
    return [tuple(x) for x in out]


def covered(spans, within=None):
    total = 0.0
    for a, z in spans:
        if within:
            a, z = max(a, within[0]), min(z, within[1])
        total += max(0.0, z - a)
    return total


def iou(a, z):
    inter = max(0.0, min(a[1], z[1]) - max(a[0], z[0]))
    union = max(a[1], z[1]) - min(a[0], z[0])
    return inter / union if union > 0 else 0.0


class Searched:
    """One query's two searches and its replayed events (`unmixdb_window_score.Record`)."""

    def __init__(self, b, run, q):
        first, second = b.opp[(run, 'ladder/g0')][q], b.opp[(run, 'ladder/shift5')][q]
        self.first = first['candidates']
        self.searched = {'L': [], 'L+S': []}
        for config, row in (('ladder/g0', first), ('ladder/shift5', second)):
            for c in row['candidates']:
                item = (c['file'], c['hits'] if c['windows'] >= 3 else 0, (c['start_seconds'], c['end_seconds']))
                self.searched['L+S'].append(item)
                if config == 'ladder/g0':
                    self.searched['L'].append(item)
        self.replayed = defaultdict(list)
        self.timed_first = defaultdict(list)
        for i, c in enumerate(self.first):
            ev = b.evidence.get((q, run, 'ladder/g0', i))
            if ev is None:
                continue
            self.timed_first[c['file']].append(ev)
            for rule, items in Timed(ev).events().items():
                self.replayed[rule].extend((c['file'], v, s) for v, s in items)

    def items(self, rule):
        return self.searched[rule] if rule in self.searched else self.replayed[rule]

    def events(self, rule, h):
        out = defaultdict(list)
        for f, strength, span in self.items(rule):
            if strength >= h and span:
                out[f].append(span)
        return {f: merge_spans(v) for f, v in out.items()}


def score_play(ev, target, label):
    mine = ev.get(target, [])
    matched = max((iou(s, label) for s in mine), default=0.0) >= IOU_0851
    right = covered(mine, label)
    return {'any': any(a < label[1] and z > label[0] for a, z in mine), 'event': matched,
            'false_events': sum(len(v) for v in ev.values()) - int(matched), 'right_seconds': right,
            'wrong_seconds': covered(mine) - right + sum(covered(v) for f, v in ev.items() if f != target),
            'others': sum(1 for f in ev if f != target)}


def check_0851(b):
    out = {}
    pres = {(m['recording'], m['condition']): q for q, m in b.material.items()
            if m['panel'] == S141_PANEL and m['arm'] == 'present'}
    held = {(m['recording'], m['condition']): q for q, m in b.material.items()
            if m['panel'] == S141_PANEL and m['arm'] == 'absent'}
    if set(pres) != set(held):
        sys.exit('0851: the present and held-out arms hold different plays')
    rows = []
    for key in sorted(pres):
        m = b.material[pres[key]]
        label = (m['play_onset_seconds'], m['play_onset_seconds'] + m['play_seconds'])
        rp, rh = Searched(b, 's141-present', pres[key]), Searched(b, 's141-held-out', held[key])
        target = m['recording']
        row = {'unit': m['public_name'], 'length': int(m['play_seconds']), 'join': m['join'], 'label': label,
               'present': {}, 'held': {}}
        for rule, h in SYSTEMS_0851:
            row['present'][f'{rule}@{h}'] = score_play(rp.events(rule, h), target, label)
            row['held'][f'{rule}@{h}'] = rh.events(rule, h)
        row['first'] = [Timed(ev, label) for ev in rp.timed_first.get(target, [])]
        row['detected'] = any(c['file'] == target for c in rp.first)
        row['unknown'] = any(c['file'] == target and not c['evidence'] and (c['untimed'] == 'clamped' or c['hits'] >= 40)
                             for c in rp.first)
        row['held_strongest'] = {r: max([v for f, v, _ in rh.items(r) if f != target] or [0]) for r in ('L', 'L+S')}
        row['held_timed'] = sum(len(v) for v in rh.timed_first.values()) + sum(
            1 for i, c in enumerate(b.opp[('s141-held-out', 'ladder/shift5')][held[key]]['candidates'])
            if c['evidence'])
        rows.append(row)
    out['plays'] = len(rows)
    out['recordings'] = len({r['unit'] for r in rows})
    table = {}
    for rule, h in SYSTEMS_0851:
        k = f'{rule}@{h}'
        t = Counter()
        for r in rows:
            s = r['present'][k]
            t[f'{r["length"]} {r["join"]}'] += s['any']
            t['all'] += s['any']
            t['event differs'] += s['event'] != s['any']
            t['false events'] += s['false_events']
        t['right seconds'] = round(sum(r['present'][k]['right_seconds'] for r in rows), 2)
        t['wrong seconds'] = round(sum(r['present'][k]['wrong_seconds'] for r in rows), 2)
        table[k] = dict(t)
    out['table'] = table
    out['labelled_seconds'] = round(sum(r['label'][1] - r['label'][0] for r in rows), 2)

    def paired(a, z, subset=None):
        ps = [r for r in rows if subset is None or subset(r)]
        xs = [r['present'][a]['any'] for r in ps]
        ys = [r['present'][z]['any'] for r in ps]
        units = [r['unit'] for r in ps]
        only_a = [u for u, x, y in zip(units, xs, ys) if x and not y]
        only_z = [u for u, x, y in zip(units, xs, ys) if y and not x]
        return {'found_a': sum(xs), 'found_b': sum(ys), 'only_a': len(only_a), 'only_a_recordings': len(set(only_a)),
                'only_b': len(only_z), 'only_b_recordings': len(set(only_z)), 'diff': boot2(xs, ys, units, SEED_0851)}
    out['a'] = paired('L@240', 'L+S@240')
    out['b'] = paired('V3@200', 'L+S@240')
    out['a_by_length'] = {n: paired('L@240', 'L+S@240', lambda r, n=n: r['length'] == n) for n in (15, 20, 25)}
    out['b_by_length'] = {n: paired('V3@200', 'L+S@240', lambda r, n=n: r['length'] == n) for n in (15, 20, 25)}
    groups, by = Counter(), defaultdict(lambda: [0, 0])
    for r in rows:
        if r['present']['L@240']['any']:
            continue
        one, _ = found_shares(r['first']) if r['first'] else (0.0, 0.0)
        g = 'placement' if one > 0 else ('unknown' if r['unknown'] and not r['first'] else 'evidence')
        groups[g] += 1
        by[r['unit']][0] += 1
        by[r['unit']][1] += g == 'placement'
    out['c'] = {'groups': dict(groups), 'share': boot_share(by, SEED_0851)}
    out['held_out'] = {
        'named': {k: sum(bool(r['held'][k]) for r in rows) for k in (f'{r}@{h}' for r, h in SYSTEMS_0851)},
        'timed candidates': sum(r['held_timed'] for r in rows),
        'strongest other': {k: max(r['held_strongest'][k] for r in rows) for k in ('L', 'L+S')}}
    out['present_others'] = sum(r['present'][f'{rule}@{h}']['others'] for r in rows for rule, h in SYSTEMS_0851)
    return out


EXPECTED_152 = {
    # 0794: rule at H -> plays of 11.0-25 s, all plays, 11.0 s cut / faded, 15 s cut / faded, 20 s faded,
    # alternative minus L+S [95%] (None: not given; a bare number: no interval), absent (d) pairs,
    # strongest d2 on the absent arm, margin, share of H, present (d) pairs.
    '0794.table': {
        'L+S 240': [2894, 4494, 33, 0, 358, 109, 396, None, 1, 197, 43, 0.18, 2],
        'L 240': [2418, 4018, 12, 0, 172, 66, 251, -11.9, 1, 197, 43, 0.18, 2],
        'L 187': [2422, 4022, 12, 0, 172, 67, 252, [-11.80, -12.78, -10.82], 2, 197, -10, -0.05, 2],
        'L2r 198': [2904, 4504, 35, 0, 362, 111, 396, [0.25, 0.03, 0.50], 1, 197, 1, 0.01, 2],
        'W2 187': [3792, 5392, 390, 220, 399, 385, 398, [22.45, 21.70, 23.18], 2, 197, -10, -0.05, 2],
        'V3 200': [3772, 5372, 388, 203, 399, 384, 398, [21.95, 21.18, 22.68], 2, 204, -4, -0.02, 2],
        'V4 200': [3701, 5301, 388, 134, 399, 382, 398, [20.18, 19.48, 20.85], 2, 204, -4, -0.02, 2],
        'S15 187': [2798, 4398, 0, 0, 395, 5, 398, [-2.40, -3.02, -1.75], 2, 197, -10, -0.05, 2],
        'A15 187': [2399, 3999, 2, 0, 7, 1, 389, [-12.38, -13.05, -11.70], 2, 197, -10, -0.05, 2],
        'Z20 114': [3877, 5477, 398, 284, 400, 395, 400, [24.57, 23.90, 25.25], 2, 171, -57, -0.50, 3],
    },
    '0794.primary': {'found L+S': 2894, 'found V3': 3772, 'only V3': 879, 'only V3 recordings': 397, 'only L+S': 1,
                     'points': -21.95, 'interval': [-22.68, -21.18]},
    '0794.queries': {'queries': 9000, 'present': 400, 'absent': 200},
    '0794.grid_starts': {'all': [3976, 4028], 'brief': [2376, 2428]},
    '0794.misses': {'missed': 1582, 'too few windows': 1225, 'too few hits': 246, 'no candidate': 111,
                    'without saved evidence': 113, 'rescues': 476, 'rescue recordings': 262,
                    'rescued on unchanged evidence': 469, 'rescued only with the second grid\'s evidence': 7,
                    'rescued only in the replay': 10, 'share': [0.985, 0.974, 0.996], 'resampled': 400,
                    'draws without': 0},
    # 0906's table (0712's plays on `s137-seen`; session 135's 3,000 on `s137-s135`).
    '0906.seen': {'L 240': [636, 67, 27, 12], 'L+S 240': [776, 131, 46, 13], 'L2r 240': [778, 133, 46, 13],
                  'W2 240': [891, 150, 141, 15], 'V3 242, or L': [891, 150, 141, 15],
                  'V3 200': [897, 150, 147, 18]},
    '0906.paired': {'L2r 240': [1, 3], 'W2 240': [0, 115, 98], 'V3 242, or L': [0, 115, 98]},
    '0906.beyond_L': {'L+S 240': [1, 0], 'L2r 240': 0, 'W2 240': 0, 'V3 242': 0, 'V3 200': [6, 3, 241]},
    '0906.strongest_d2': 311,
    # 0793's column of session 135's 3,000 (the same evidence): (d) pairs; strongest d2.
    '0793.s135_d': {'L+S 240': 5, 'L 240': 4, 'W2 187': 11, 'V3 200': 11, 'S15 187': 11, 'A15 187': 11,
                    'Z20 114': 14},
    # 0793: strongest d2 and the margin of each rule's threshold over it.
    '0793.s135_strongest_d2': {'L 240': [311, -71], 'L+S 240': [311, -71], 'W2 187': [311, -124],
                               'V3 200': [311, -111], 'S15 187': [311, -124], 'A15 187': [311, -124],
                               'Z20 114': [205, -91]},
    # 0851: plays found, any overlap (117 per cell): 15 s cut / faded, 20 s, 25 s, all.
    '0851.table': {
        'L@240': [53, 20, 103, 67, 114, 106, 463], 'L+S@240': [90, 36, 107, 103, 114, 109, 559],
        'L2r@240': [91, 37, 108, 104, 114, 109, 563], 'V3@200': [106, 97, 109, 107, 115, 113, 647],
        'W2@187': [106, 99, 109, 107, 116, 113, 650], 'A15@187': [3, 2, 108, 102, 116, 113, 444],
        'S15@187': [103, 8, 107, 105, 116, 112, 551], 'Z20@114': [112, 107, 112, 112, 116, 113, 672],
        'L@187': [55, 21, 104, 68, 116, 110, 474]},
    '0851.L2r198': 575,
    '0851.seconds': {'labelled': 14040, 'right': {'L@240': 9349, 'L+S@240': 10872, 'V3@200': 12045},
                     'outside': {'L@240': 73, 'L+S@240': 78, 'V3@200': 81}},
    '0851.a': {'found': [463, 559], 'points': 13.68, 'interval': [11.11, 16.24], 'only L+S': 96,
               'only L+S recordings': 63, 'only L': 0,
               'by length': {15: [22.65, 16.24, 29.49], 20: [17.09, 12.39, 22.22], 25: [1.28, 0.00, 2.99]}},
    '0851.b': {'found': [647, 559], 'points': -12.54, 'interval': [-14.39, -10.54], 'only V3': 88,
               'only V3 recordings': 75, 'only L+S': 0, 'by length': {15: [-32.91, -38.46, -27.35],
                                                                      20: [-2.56, None, None],
                                                                      25: [-2.14, None, None]}},
    '0851.c': {'misses': 239, 'recordings': 97, 'placement': 165, 'evidence': 74, 'share': [0.690, 0.589, 0.796]},
    '0851.held': {'named': 0, 'timed': 0, 'strongest L': 27, 'strongest L+S': 32},
    '0851.queries': {'plays': 702, 'recordings': 117},
}


def _tol(got, pub, tol):
    return abs(got - pub) <= tol + 1e-9


def compare_152(c94, c06, c51):
    """Session 152's comparisons: (name, published, recomputed, equal). Counts and
    points are exact; 0851's intervals are exact at the printed digits (the bundle
    reproduces its resampling order); 0794's intervals are within TOL_POINTS or
    TOL_SHARE (D4)."""
    out = []
    add = lambda name, pub, got, ok: out.append((name, pub, got, bool(ok)))
    if c94 is not None:
        e = EXPECTED_152
        add('0794 queries', e['0794.queries']['queries'], c94['queries'], c94['queries'] == 9000)
        for arm in ('present', 'absent'):
            add(f'0794 {arm} recordings', e['0794.queries'][arm], c94['recordings'][arm],
                c94['recordings'][arm] == e['0794.queries'][arm])
        p, pe = c94['primary'], e['0794.primary']
        for name, got in (('found L+S', p['found_b']), ('found V3', p['found_a']), ('only V3', p['only_a']),
                          ('only V3 recordings', p['only_a_recordings']), ('only L+S', p['only_b'])):
            add(f'0794 primary {name}', pe[name], got, got == pe[name])
        add('0794 primary points (L+S minus V3)', pe['points'], p['diff']['points'], p['diff']['points'] == pe['points'])
        iv = [p['diff']['low'], p['diff']['high']]
        add(f'0794 primary interval (opaque order, within {TOL_POINTS})', pe['interval'], iv,
            all(_tol(g, q, TOL_POINTS) for g, q in zip(iv, pe['interval'])))
        for label, v in e['0794.table'].items():
            t = c94['table'][label]
            c = t['cells']
            cells = [c['brief'], c['all'], c.get('11 cut', 0), c.get('11 fade', 0), c.get('15 cut', 0),
                     c.get('15 fade', 0), c.get('20 fade', 0)]
            add(f'0794 {label} plays (11-25 s, all, 11 s cut/faded, 15 s cut/faded, 20 s faded)', v[:7], cells,
                cells == v[:7])
            d = t.get('alternative minus L+S')
            if isinstance(v[7], list):
                add(f'0794 {label} alternative minus L+S, points', v[7][0], d['points'], d['points'] == v[7][0])
                iv = [d['low'], d['high']]
                add(f'0794 {label} alternative minus L+S, interval (opaque order, within {TOL_POINTS})', v[7][1:],
                    iv, all(_tol(g, q, TOL_POINTS) for g, q in zip(iv, v[7][1:])))
            elif v[7] is not None:
                add(f'0794 {label} alternative minus L+S, points (no interval)', v[7], d['points'],
                    _close(d['points'], v[7], 1))
            got = [t['absent d'], t['strongest d2 absent'], t['margin'], t['share of H'], t['present d']]
            want = [v[8], v[9], v[10], v[11], v[12]]
            add(f'0794 {label} absent (d) pairs; strongest d2, margin, share; present (d) pairs', want, got,
                got[:3] + [got[4]] == want[:3] + [want[4]] and _close(got[3], want[3], 2))
            add(f'0794 {label} absent (c) pairs', 0, t['absent c'], t['absent c'] == 0)
        gs = c94['grid_starts_L240']
        for k, i in (('all', 0), ('brief', 1)):
            got = [min(v[i] for v in gs.values()), max(v[i] for v in gs.values())]
            add(f'0794 L at 240 over grid starts 0-9, {k}', e['0794.grid_starts'][k], got,
                got == e['0794.grid_starts'][k])
        m, me = c94['misses'], e['0794.misses']
        sh = m['share']
        got = {'missed': m['missed'], 'too few windows': m['why'].get('too few windows'),
               'too few hits': m['why'].get('too few hits'), 'no candidate': m['why'].get('no candidate'),
               'without saved evidence': m['without_saved_evidence'], 'rescues': sh['rescues'],
               'rescue recordings': sh['recordings_with_a_rescue'], 'resampled': sh['units'],
               'draws without': sh['draws_without']}
        for g in ('rescued on unchanged evidence', 'rescued only with the second grid\'s evidence',
                  'rescued only in the replay'):
            got[g] = m['groups'].get(g, 0)
        for k, v in got.items():
            add(f'0794 D4 {k}', me[k], v, v == me[k])
        add('0794 saved confident flags equal 240 hits in 3 windows (both grids, every candidate)', 0,
            c94['flags_differ'], c94['flags_differ'] == 0)
        add('0794 D4 share on unchanged evidence', me['share'][0], sh['share'], _close(sh['share'], me['share'][0], 3))
        iv = [sh['low'], sh['high']]
        add(f'0794 D4 share interval (opaque order, within {TOL_SHARE})', me['share'][1:], iv,
            all(_tol(g, q, TOL_SHARE) for g, q in zip(iv, me['share'][1:])))
    if c06 is not None:
        e = EXPECTED_152
        for name, v in e['0906.seen'].items():
            s = c06['seen'][name]
            got = [s['all'], s['15 s cut'], s['15 s fade'], s['relatives d']]
            add(f'0906 {name} on 0712\'s plays (all, 15 s cut/faded, relatives (d) pairs)', v, got, got == v)
        for name, v in e['0906.paired'].items():
            p = c06['paired_with_L+S'][name]
            got = [p['only_a'], p['only_b']] + ([p['only_b_recordings']] if len(v) == 3 else [])
            add(f'0906 {name} paired with L+S (only L+S, only {name}[, recordings])', v, got, got == v)
        for name, v in e['0906.beyond_L'].items():
            s = c06['s135_beyond_L'][name]
            got = s['recordings'] if not isinstance(v, list) else \
                [s['recordings'], s['recordings with d2'], s['strongest d2']][:len(v)]
            add(f'0906 {name}: recordings of 135\'s 3,000 with a (c)/(d) file named beyond L', v, got, got == v)
        add('0906 strongest d2 on 135\'s 3,000 (L)', e['0906.strongest_d2'], c06['s135_strongest_d2']['L'],
            c06['s135_strongest_d2']['L'] == e['0906.strongest_d2'])
        add('0793/0906 session 135\'s queries and recordings', [3000, 3000],
            [c06['s135_queries'], c06['s135_recordings']], [c06['s135_queries'], c06['s135_recordings']] == [3000, 3000])
        for name, v in e['0793.s135_d'].items():
            got = c06['s135_d_pairs_0793'][name]
            add(f'0793 {name}: (d) pairs on 135\'s 3,000', v, got, got == v)
        for name, v in e['0793.s135_strongest_d2'].items():
            rule, h = name.split()
            got = [c06['s135_strongest_d2'][rule], int(h) - c06['s135_strongest_d2'][rule]]
            add(f'0793 {name}: strongest d2 on 135\'s 3,000 and the margin', v, got, got == v)
    if c51 is not None:
        e = EXPECTED_152
        add('0851 plays and recordings', [702, 117], [c51['plays'], c51['recordings']],
            [c51['plays'], c51['recordings']] == [702, 117])
        for k, v in e['0851.table'].items():
            t = c51['table'][k]
            got = [t.get(f'{n} {j}', 0) for n in (15, 20, 25) for j in ('cut', 'fade')] + [t['all']]
            add(f'0851 {k} plays found (15/20/25 s cut and faded, all)', v, got, got == v)
        add('0851 L2r@198 all', e['0851.L2r198'], c51['table']['L2r@198']['all'],
            c51['table']['L2r@198']['all'] == e['0851.L2r198'])
        bad = {k: (t['event differs'], t['false events']) for k, t in c51['table'].items()
               if t['event differs'] or t['false events']}
        add('0851 events at IoU 0.30 equal any overlap for every rule, no false event', {}, bad, not bad)
        add('0851 present arm: files other than the target named', 0, c51['present_others'], c51['present_others'] == 0)
        s = e['0851.seconds']
        add('0851 labelled seconds', s['labelled'], c51['labelled_seconds'], round(c51['labelled_seconds']) == s['labelled'])
        for k in ('L@240', 'L+S@240', 'V3@200'):
            got = [round(c51['table'][k]['right seconds']), round(c51['table'][k]['wrong seconds'])]
            add(f'0851 {k} labelled seconds covered; seconds outside the plays', [s['right'][k], s['outside'][k]], got,
                got == [s['right'][k], s['outside'][k]])
        for reading, names in (('a', ('only L+S', 'only L+S recordings', 'only L')),
                               ('b', ('only V3', 'only V3 recordings', 'only L+S'))):
            x, want = c51[reading], e[f'0851.{reading}']
            got = [x['found_a'], x['found_b']]
            add(f'0851 ({reading}) plays found', want['found'], got, got == want['found'])
            got = [x['only_b'], x['only_b_recordings'], x['only_a']] if reading == 'a' else \
                [x['only_a'], x['only_a_recordings'], x['only_b']]
            pub = [want[n] for n in names]
            add(f'0851 ({reading}) {", ".join(names)}', pub, got, got == pub)
            d = x['diff']
            got = [d['points'], d['low'], d['high']]
            pub = [want['points']] + want['interval']
            add(f'0851 ({reading}) difference and interval (exact at 2 digits)', pub, got, got == pub)
            for n, v in want['by length'].items():
                dd = c51[f'{reading}_by_length'][n]['diff']
                got = [dd['points'], dd['low'], dd['high']]
                ok = all(p is None or g == p for g, p in zip(got, v))
                if v[1] is None:
                    ok = ok and dd['high'] < 0
                add(f'0851 ({reading}) at {n} s' + (' (interval below 0)' if v[1] is None else ''), v, got, ok)
        n15 = c51['b_by_length'][15]['only_a']
        add('0851 (b) V3\'s extra plays at 15 s', 77, n15, n15 == 77)
        c, want = c51['c'], e['0851.c']
        got = [sum(c['groups'].values()), c['share']['units'], c['groups'].get('placement', 0),
               c['groups'].get('evidence', 0), c['groups'].get('unknown', 0)]
        pub = [want['misses'], want['recordings'], want['placement'], want['evidence'], 0]
        add('0851 (c) misses, recordings, placement, evidence, unknown', pub, got, got == pub)
        got = [c['share']['share'], c['share']['low'], c['share']['high']]
        add('0851 (c) placement share and interval (exact at 3 digits)', want['share'], got,
            all(_close(g, p, 3) for g, p in zip(got, want['share'])))
        h, want = c51['held_out'], e['0851.held']
        got = max(h['named'].values())
        add('0851 held out: queries naming a file, any rule at 240 or matched', 0, got, got == 0)
        add('0851 held out: timed candidates (none reaches 40 hits within reach)', 0, h['timed candidates'],
            h['timed candidates'] == 0)
        got = [h['strongest other']['L'], h['strongest other']['L+S']]
        add('0851 held out: strongest other file, first grid and with the second', [27, 32], got, got == [27, 32])
    return out


# --- step 5: a rule no saved report scored -------------------------------------------------

THIRDS = (0.0, 10.0 / 3.0, 20.0 / 3.0)


def shared_related(c):
    return c['role'] == 'related'


def cmd_rule(args):
    """Three grids every 10/3 s on the first grid's evidence (a file named
    when one of its timed candidates holds at least 240 counted hits in at
    least 3 windows on any of them), beside the replayed L@0 and
    L@0-or-L@5 and the two searches' own decisions: brief plays found on
    session 137's seen search of 0712's panel, and related versions named
    on its search of the 419 shared queries."""
    b = Bundle(args.bundle)
    run = 's137-seen'
    plays = [q for q in b.opp[(run, 'ladder/g0')] if b.material[q]['arm'] == 'present'
             and b.material[q]['condition'] != 'control']
    out = {'plays': len(plays), 'rules': {}, 'unscorable': {}}

    def timed(q, run=run):
        row = b.opp[(run, 'ladder/g0')][q]
        return [(c, b.evidence.get((q, run, 'ladder/g0', i))) for i, c in enumerate(row['candidates'])]

    memo = {}

    def strength(q, starts, ok, run):
        """The most counted hits in at least 3 windows that a timed candidate
        accepted by `ok` holds on one of the grids `starts`; 0 if none."""
        key = (q, starts, ok, run)
        if key not in memo:
            best = 0
            for c, ev in timed(q, run):
                if ev is not None and ok(c):
                    for st in starts:
                        hits, windows, _, _ = replay(ev, st)
                        if windows >= 3:
                            best = max(best, hits)
            memo[key] = best
        return memo[key]

    def replayed(q, starts, h=240, ok=right, run=run):
        return strength(q, tuple(starts), ok, run) >= h

    def searched(q, configs, h=240, ok=right, run=run):
        return any(ok(c) and passes_ladder(c, h) for cfg in configs for c in b.opp[(run, cfg)][q]['candidates'])

    rules = {'L (search, first grid)': lambda q: searched(q, ('ladder/g0',)),
             'L+S (both searches)': lambda q: searched(q, ('ladder/g0', 'ladder/shift5')),
             'L@0 (replayed)': lambda q: replayed(q, (0,)),
             'L@0 or L@5 (replayed)': lambda q: replayed(q, (0, 5)),
             'T3: L@0 or L@3.33 or L@6.67 (replayed)': lambda q: replayed(q, THIRDS)}
    cells = sorted({(b.material[q]['play_seconds'], b.material[q]['join']) for q in plays})
    for name, f in rules.items():
        res = {q: f(q) for q in plays}
        out['rules'][name] = {'all': sum(res.values()),
                              **{f'{int(s)} s {j}': sum(v for q, v in res.items() if
                                                        (b.material[q]['play_seconds'], b.material[q]['join']) == (s, j))
                                 for s, j in cells}}
    t3 = {q: rules['T3: L@0 or L@3.33 or L@6.67 (replayed)'](q) for q in plays}
    two = {q: rules['L@0 or L@5 (replayed)'](q) for q in plays}
    units = [b.material[q]['cluster'] for q in plays]
    out['T3 against L@0 or L@5'] = boot_diff([two[q] for q in plays], [t3[q] for q in plays], units)
    out['T3 against L@0 or L@5']['only_T3'] = sum(t3[q] and not two[q] for q in plays)
    out['T3 against L@0 or L@5']['only_two'] = sum(two[q] and not t3[q] for q in plays)
    # The cost: shared queries on which a file of the scenario's related role is named.
    related = shared_related
    shared = list(b.opp[('s137-shared', 'ladder/g0')])
    out['related_named_of_shared'] = {
        'queries': len(shared),
        'L (search, first grid)': sum(searched(q, ('ladder/g0',), ok=related, run='s137-shared') for q in shared),
        'L+S (both searches)': sum(searched(q, ('ladder/g0', 'ladder/shift5'), ok=related, run='s137-shared')
                                   for q in shared),
        'L@0 (replayed)': sum(replayed(q, (0,), ok=related, run='s137-shared') for q in shared),
        'L@0 or L@5 (replayed)': sum(replayed(q, (0, 5), ok=related, run='s137-shared') for q in shared),
        'T3 (replayed)': sum(replayed(q, THIRDS, ok=related, run='s137-shared') for q in shared),
    }
    for h in range(240, 401):
        if sum(replayed(q, THIRDS, h=h, ok=related, run='s137-shared') for q in shared) <= \
                out['related_named_of_shared']['L@0 or L@5 (replayed)']:
            res = {q: replayed(q, THIRDS, h=h) for q in plays}
            out['T3 raised to the cost of L@0 or L@5'] = {
                'H': h, 'related named': sum(replayed(q, THIRDS, h=h, ok=related, run='s137-shared') for q in shared),
                'brief plays': sum(res.values()),
                'against L@0 or L@5': boot_diff([two[q] for q in plays], [res[q] for q in plays], units)}
            break
    # Wrong files, classes (c), (f), (d1), (d2), on every arm as recording-file pairs, for each
    # replayed rule.
    out['wrong_recording_file_pairs'] = {}
    for name, starts in (('L@0', (0,)), ('L@0 or L@5', (0, 5)), ('T3', THIRDS)):
        wrong = defaultdict(set)
        for q in b.opp[(run, 'ladder/g0')]:
            m = b.material[q]
            for c, ev in timed(q):
                if ev is None or c['class'] not in ('c', 'f', 'd1', 'd2'):
                    continue
                if any(w >= 3 and h >= 240 for h, w, _, _ in (replay(ev, s) for s in starts)):
                    wrong[(m['arm'], c['class'])].add((m['cluster'], c['file']))
        out['wrong_recording_file_pairs'][name] = {f'{a} {k}': len(v) for (a, k), v in sorted(wrong.items())}
    # Where the rule cannot be scored.
    untimed = Counter(c['untimed'] for q in b.opp[(run, 'ladder/g0')] for c, ev in timed(q) if ev is None)
    untimed_240 = sum(1 for q in b.opp[(run, 'ladder/g0')] for c, ev in timed(q)
                      if ev is None and c['untimed'] != 'under-floor')
    out['unscorable'] = {
        'first-grid candidates without timed hits, by reason': dict(untimed),
        'of them clamped or not saved (their count on another grid is unknown)': untimed_240,
        'candidates under 40 hits collected': 'hold fewer than 40 hits within the reach on any grid, so none '
        'reaches 240 on another grid',
        'shared queries, untimed first-grid candidates by reason': dict(Counter(
            c['untimed'] for q in shared for c, ev in timed(q, 's137-shared') if ev is None)),
        'runs without timed hits': sorted({f'{r} {c}' for (r, c) in b.opp if not r.startswith('s137')}),
    }
    print(json.dumps(out, indent=1))
    if args.out:
        with open(args.out, 'w') as f:
            json.dump(out, f, indent=1)


def _onset_hits(b, run, q):
    """The played file's first-grid timed hits within the reach, in seconds
    after the play's onset (the right class only)."""
    m = b.material[q]
    row = b.opp[(run, 'ladder/g0')][q]
    out = []
    for i, c in enumerate(row['candidates']):
        ev = b.evidence.get((q, run, 'ladder/g0', i))
        if ev is not None and c['class'] == 'a':
            out += [f / ev['frames_per_second'] - m['play_onset_seconds']
                    for f, d in zip(ev['hit_frames'], ev['hit_deviations']) if abs(d) <= ev['reach_frames']]
    return sorted(out)


def _coincide(xs, ys, tol):
    """The share of `xs` with a value of `ys` within `tol`."""
    if not xs or not ys:
        return None
    n = 0
    for x in xs:
        i = bisect.bisect_left(ys, x - tol)
        n += i < len(ys) and ys[i] <= x + tol
    return n / len(xs)


def cmd_disclosure(args):
    """What the timed hits of private queries say about a recording (brief 152,
    step 3): on the fresh panel's present arm, the plays of one recording cut and
    faded at one length hold the same passage at the same onset, rendered twice.
    The share of the cut play's hit times (after the onset) that the faded play
    repeats within 1 frame, beside the same share for the cut play of one
    recording against the faded play of another (the next recording in the
    order of opaque identifiers, at the same length)."""
    b = Bundle(args.bundle)
    run = 's137-fresh'
    tol = 1.0 / 62.5
    by = defaultdict(dict)
    for q, m in b.material.items():
        if m['panel'] == 's137-panel-seed-2360' and m['arm'] == 'present' and m['join'] in ('cut', 'fade') \
                and m['play_seconds'] >= 20.0:
            by[(m['play_seconds'], m['recording'])][m['join']] = q
    out = {}
    for length in sorted({k[0] for k in by}):
        recs = sorted(r for (n, r), v in by.items() if n == length and len(v) == 2)
        same, other, hits = [], [], []
        for i, r in enumerate(recs):
            # Only the play's own seconds: the faded play's crossfades change its first and last 3 s.
            cut = [t for t in _onset_hits(b, run, by[(length, r)]['cut']) if 3.0 <= t <= length - 3.0]
            fade = [t for t in _onset_hits(b, run, by[(length, r)]['fade']) if 3.0 <= t <= length - 3.0]
            nxt = [t for t in _onset_hits(b, run, by[(length, recs[(i + 1) % len(recs)])]['fade'])
                   if 3.0 <= t <= length - 3.0]
            x, y = _coincide(cut, fade, tol), _coincide(cut, nxt, tol)
            if x is not None and y is not None:
                same.append(x)
                other.append(y)
                hits.append(len(cut))
        med = lambda v: sorted(v)[len(v) // 2] if v else None
        out[f'{length:g} s'] = {'recordings': len(same), 'median hits in the cut play': med(hits),
                                'median share repeated, same recording': med(same),
                                'median share repeated, another recording': med(other),
                                'recordings with share above 0.5, same / another': [
                                    sum(x > 0.5 for x in same), sum(y > 0.5 for y in other)]}
    print(json.dumps(out, indent=1))
    if args.out:
        with open(args.out, 'w') as f:
            json.dump(out, f, indent=1)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = p.add_subparsers(dest='cmd', required=True)
    e = sub.add_parser('export')
    e.add_argument('outdir')
    e.add_argument('--key', default='/home/razorjack/Projects/opensource/gunfinger/work/s143/bundle-key.txt')
    e = sub.add_parser('export-public')
    e.add_argument('outdir')
    e.add_argument('--key', required=True)
    e.add_argument('--plays', required=True)
    e.add_argument('--present', required=True)
    e.add_argument('--held-out', nargs=5, required=True)
    e.add_argument('--inventory', help='original pinned digests.txt for an alternate design')
    e.add_argument('--any-plays', action='store_true', help='accept a plays file other than session 141\'s')
    e = sub.add_parser('public')
    e.add_argument('bundle')
    e.add_argument('outdir')
    c = sub.add_parser('check')
    c.add_argument('bundle')
    c.add_argument('--out')
    c.add_argument('--public', action='store_true', help='only the comparisons of public material (0851)')
    d = sub.add_parser('disclosure')
    d.add_argument('bundle')
    d.add_argument('--out')
    r = sub.add_parser('rule')
    r.add_argument('bundle')
    r.add_argument('--out')
    args = p.parse_args(argv)
    {'export': cmd_export, 'export-public': cmd_export_public, 'public': cmd_public, 'check': cmd_check,
     'rule': cmd_rule, 'disclosure': cmd_disclosure}[args.cmd](args)


if __name__ == '__main__':
    main()
