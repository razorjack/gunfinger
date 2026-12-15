#!/usr/bin/env python3
"""Session 96's classes of detections of a recording other than the one
played (docs/brief-96.md, the R-classes), moved from the unversioned
`work/s96/classes.py` in session 112 with its inputs as arguments.

A detection of another recording is class (ii) when a stored relation
joins it to the played recording (a pair verdict, a shared-material
panel family, both by duplicate cluster) or, for the invariant engine,
when the ladder's report of the same query holds at least `N_WITNESS`
hits of the detected recording (the ladder witness); otherwise class
(iii), no known relation. `rule_candidates.py` and `window_rule.py`
import it. Standard library only; reads reports, writes nothing.
"""
import json
import os

N_WITNESS = 60

# The relations session 96 classed by, relative to the data root (the
# main checkout, where `work/` lives).
CLUSTERS = 'work/reports/library-nas-dnb-peaks/duplicate-clusters.json'
VERDICTS = 'docs/pair-verdicts.txt'
PANELS = ('docs/panels/shared-material-seed-2026.json', 'docs/panels/shared-material-2-seed-2026.json')


def load(p):
    with open(p) as f:
        return json.load(f)


class Relations:
    """Stored relations between recordings, by duplicate cluster: from the
    clusters file `clusters`, the verdicts file `verdicts` and the panels
    `panels` (paths)."""

    def __init__(self, clusters, verdicts, panels):
        self.cluster = {}
        for i, members in enumerate(load(clusters)['duplicates']):
            for m in members:
                self.cluster[m] = i
        self.pairs = set()
        self.source = {}
        with open(verdicts) as f:
            for line in f:
                if line.startswith('#') or not line.strip():
                    continue
                verdict, a, b = line.rstrip('\n').split('\t')[:3]
                self.add(a, b, f'verdict {verdict}')
        for panel in panels:
            for family in load(panel)['families']:
                recordings = family['recordings']
                for i, one in enumerate(recordings):
                    for other in recordings[i + 1:]:
                        for a in one:
                            for b in other:
                                self.add(a, b, f"panel {os.path.basename(panel)} family {family['name']}")

    @classmethod
    def under(cls, root):
        """The relations session 96 classed by, under the data root `root`."""
        return cls(os.path.join(root, CLUSTERS), os.path.join(root, VERDICTS),
                   [os.path.join(root, p) for p in PANELS])

    def key(self, asset):
        return ('c', self.cluster[asset]) if asset in self.cluster else ('f', asset)

    def add(self, a, b, why):
        k = frozenset((self.key(a), self.key(b)))
        self.pairs.add(k)
        self.source.setdefault(k, why)

    def by_record(self, a, b):
        k = frozenset((self.key(a), self.key(b)))
        return self.source.get(k) if k in self.pairs else None


def sweep_queries(path):
    out = {}
    for q in load(path)['queries']:
        k = (q['asset'], round(q['start_seconds'], 3), round(q['speed_percent'], 3))
        out[k] = q
    return out


def is_right(d):
    return d.get('correct') or d.get('same_title')


def span_overlaps(a, b):
    return a['start_seconds'] < b['end_seconds'] and b['start_seconds'] < a['end_seconds']


class Run:
    """One engine's run: a list of (query, rights, others) with others classified."""

    def __init__(self, engine, kind, name, items):
        self.engine, self.kind, self.name, self.items = engine, kind, name, items


def classify(rel, engine, played, detected, witness_hits):
    why = None
    for p in played:
        why = rel.by_record(p, detected)
        if why:
            break
    if why:
        return 'ii', why
    if engine != 'ladder' and witness_hits >= N_WITNESS:
        return 'ii', f'ladder witness {witness_hits} hits'
    return 'iii', None


def scan_parts(r):
    if 'score' in r:   # the ladder
        sc = r['score']
        credited = [c for t in sc['tracks'] if t['referenced'] for c in t.get('credited', [])]
        strongest = [max((c['hits'] for c in t.get('credited', []) if c['confident']), default=0)
                     for t in sc['tracks'] if t['referenced']]
        pool = sc['wrong_identifications'] + sc['false_candidates']
        everything = r['detections'] + sc['false_candidates']
    else:
        credited = [t['strongest_credited'] for t in r['tracks'] if t['referenced'] and t.get('strongest_credited')]
        strongest = [t['strongest_credited']['hits'] if t.get('strongest_credited') and t['strongest_credited']['confident'] else 0
                     for t in r['tracks'] if t['referenced']]
        pool = r['wrong_identifications'] + r['false_candidates']
        everything = r['detections'] + r['false_candidates']
    return credited, strongest, pool, everything


def scan_run(rel, engine, path, ladder_path):
    r = load(path)
    credited, strongest, pool, _ = scan_parts(r)
    ladder_all = scan_parts(load(ladder_path))[3] if engine != 'ladder' else []
    played = sorted({c['asset'] for c in credited})
    played_keys = {rel.key(a) for a in played}
    seen = set()
    others = []
    for d in pool:
        ident = (d['asset'], round(d['start_seconds'], 2))
        if ident in seen or rel.key(d['asset']) in played_keys:
            continue
        seen.add(ident)
        key = rel.key(d['asset'])
        w = max((x['hits'] for x in ladder_all if rel.key(x['asset']) == key and span_overlaps(x, d)), default=0)
        cls, why = classify(rel, engine, played, d['asset'], w)
        others.append(dict(d, cls=cls, why=why, witness=w))
    rights = [dict(hits=h, confident=h > 0) for h in strongest]
    items = [dict(query=os.path.basename(path), played=None, held_out=False, rights=rights, others=others,
                  misses=sum(1 for h in strongest if h == 0))]
    return Run(engine, 'scan', os.path.basename(path), items)
