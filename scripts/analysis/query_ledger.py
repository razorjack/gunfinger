#!/usr/bin/env python3
"""Session 109: the query ledger, which recording clusters have served as
queries or been inspected, and the adviser's freshness count
(docs/brief-109.md, step 1, decisions D1 and D2).

    query_ledger.py clusters [--root R] [--out DIR]
    query_ledger.py ledger   [--root R] [--repo P] [--out DIR]
    query_ledger.py adviser  [--root R] [--out DIR]

R is the main checkout, which holds the untracked `work/` and `corpus/`
(default: /home/razorjack/Projects/opensource/gunfinger); P is the
checkout whose `docs/` is read (default: this script's); DIR defaults to
R/work/s109/ledger.

`clusters` (D1): union-find over the members of the corpus clusters
(work/reports/duplicate-clusters.json), the NAS clusters in use
(work/reports/library-nas-dnb-peaks/duplicate-clusters.json) and session
86's library-wide clusters (work/s86/clusters/library-wide.json). A file
in no list is its own cluster. A cluster is named by its lexicographically
smallest member.

`ledger` (D2): every exposure of a cluster, from (1) the corpus library
(every audio file under R/corpus/library), (2) the panel files
P/docs/panels/*.json and R/work/s*/panels/*.json (identical copies read
once and listed), (3) the three development sets' manifests, named
explicitly, and (4) P/docs/pair-verdicts.txt and P/docs/same-titles.txt.
Writes ledger.json, summary.json, exposed-clusters.txt and
exposed-files.txt.

`adviser`: the freshness count of the adviser's report
(work/advice/astra-2026-12-15.md, "Freshness"), by the method it states,
beside its numbers; writes adviser.json.

`compact`: reads OUT/ledger.json and writes the committed copy
P/docs/experiments/data/0510-query-ledger.json: per cluster, its size
and, per kind, each distinct source path and role, with the NAS-scale
decisions a sweep seed fed.

To extend the ledger: put a later session's panels under
R/work/sNNN/panels/ (they are globbed; a panel of the collection's own
files, as `nas_panel.py draw` or `pilot` writes it, is recognised by its
fields and read by arm), add NAS-scale uses of a sweep
seed to NAS_DECISIONS, add any other source to `collect` with its kind,
and rerun `ledger`. Standard library only.
"""
import argparse
import glob
import hashlib
import json
import os
import sys
import tomllib

sys.dont_write_bytecode = True

ROOT = '/home/razorjack/Projects/opensource/gunfinger'
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

CLUSTER_FILES = [
    'work/reports/duplicate-clusters.json',
    'work/reports/library-nas-dnb-peaks/duplicate-clusters.json',
    'work/s86/clusters/library-wide.json',
]
CORPUS_CLUSTERS = CLUSTER_FILES[0]
DEV_SETS = [
    'stakka-skynet-knowledge',
    'razorjack-2003-03-29',
    'nocny-trans-vertical-2002-08-23',
]
NAS_PREFIX = 'second-library/'
AUDIO = ('.mp3', '.m4a', '.opus', '.flac', '.wav', '.ogg', '.aac', '.wma',
         '.aif', '.aiff', '.mp4', '.webm')

# Each NAS-scale use of a sweep seed's panel in sessions 92-108, by
# experiment (checked against the experiments' method lines). Uses at
# 262 tracks only are not listed.
NAS_DECISIONS = {
    2026: ['0331 version 0 at NAS scale', '0362 confirmation pass',
           '0391 classes and rule derived (seen)', '0410/0412 quota, seen margins',
           '0450 one-rule candidates (seen)', '0480/0481 window rule stage one (seen)',
           '0485 union setting M (seen)', '0490 refined N1 (seen)'],
    2031: ['0381 confirmation candidate (fresh)', '0391 classes and rule derived (seen)',
           '0410/0412 quota, seen margins', '0433 wider range R1/R2 (seen)',
           '0450 one-rule candidates (seen)', '0480/0481 window rule stage one (seen)',
           '0485 union setting M (seen)', '0490 refined N1 (seen)',
           '0501 ladder count separation (seen)'],
    2032: ['0381 confirmation candidate (fresh)', '0391 classes and rule derived (seen)',
           '0410/0412 quota, seen margins', '0450 one-rule candidates (seen)',
           '0480/0481 window rule stage one (seen)', '0485 union setting M (seen)',
           '0490 refined N1 (seen)'],
    2033: ['0393 rule of 67 R1-R3 (fresh)', '0410/0412 quota, seen margins',
           '0450 one-rule candidates (seen)', '0480/0481 window rule stage one (seen)',
           '0485 union setting M (seen)', '0490 refined N1 (seen)'],
    2034: ['0393 rule of 67 R1-R3 (fresh)', '0410/0412 quota, seen margins',
           '0450 one-rule candidates (seen)', '0480/0481 window rule stage one (seen)',
           '0485 union setting M (seen)', '0490 refined N1 (seen)'],
    2035: ['0413 quota 40 confirmation (fresh)', '0433 wider range R1/R2 (seen)',
           '0450 one-rule candidates (seen)', '0480/0481 window rule stage one (seen)',
           '0485 union setting M (seen)'],
    2036: ['0413 quota 40 confirmation (fresh)', '0450 one-rule candidates (seen)',
           '0480/0481 window rule stage one (seen)', '0485 union setting M (seen)'],
    2037: ['0433 wider range O1 past 8% (fresh)', '0501 ladder count past 8% (seen)',
           '0502 joint rule L derived (seen)'],
    2042: ['0451 A58 (fresh)'],
    2043: ['0451 A58 (fresh)'],
    2060: ['0461 band lookup (fresh)'],
    2061: ['0461 band lookup (fresh)'],
    2067: ['0491 refined N2-N4 (fresh)'],
    2068: ['0491 refined N2-N4 (fresh)'],
    2070: ['0482 T3-38 (fresh)', '0485 union setting M (seen)'],
    2071: ['0482 T3-38 (fresh)', '0485 union setting M (seen)'],
    2074: ['0486 union A58 or T3-44 (fresh)'],
    2075: ['0486 union A58 or T3-44 (fresh)'],
    2080: ['0491 refined N2-N4 (fresh)'],
    2081: ['0491 refined N2-N4 (fresh)'],
    2090: ['0503 joint rule J1-J4, inside (fresh)'],
    2091: ['0503 joint rule J1-J4, wide (fresh)'],
}

# The adviser's numbers (work/advice/astra-2026-12-15.md, "Freshness").
ADVISER = {
    'earlier_draws': 720, 'earlier_files': 252, 'earlier_clusters': 234,
    'new_draws': 160, 'new_files': 140, 'new_clusters': 131,
    'recurring_files': 133, 'recurring_clusters': 125,
    'held_out_draws': 40, 'held_out_clusters': 39, 'held_out_recurring_clusters': 38,
    'starts_within_30s': 78, 'starts_within_15s': 51,
}


def zero_event_bound(n, confidence=0.95):
    """One-sided upper bound on a rate after zero events in n independent trials."""
    return 1 - (1 - confidence) ** (1 / n)


def read_json(path):
    with open(path) as f:
        return json.load(f)


class Clusters:
    def __init__(self):
        self.parent = {}

    def find(self, x):
        self.parent.setdefault(x, x)
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)

    def groups(self):
        out = {}
        for x in self.parent:
            out.setdefault(self.find(x), []).append(x)
        return {min(v): sorted(v) for v in out.values()}


def load_clusters(paths):
    """Union of the `duplicates` lists of each cluster file. Returns
    (path -> cluster id, cluster id -> sorted members); files in no list
    are absent from both and are their own clusters (see `cluster_of`)."""
    uf = Clusters()
    for p in paths:
        for group in read_json(p)['duplicates']:
            for x in group:
                uf.find(x)
            for x in group[1:]:
                uf.union(group[0], x)
    members = uf.groups()
    of = {x: cid for cid, ms in members.items() for x in ms}
    return of, members


def cluster_of(of, path):
    return of.get(path, path)


def members_of(members, cid):
    return members.get(cid, [cid])


def is_audio(s):
    return isinstance(s, str) and s.lower().endswith(AUDIO)


def corpus_files(root):
    lib = os.path.join(root, 'corpus/library')
    out = []
    for d, _, fs in os.walk(lib):
        for x in fs:
            if is_audio(x):
                out.append(os.path.relpath(os.path.join(d, x), lib))
    return sorted(out)


def is_nas_panel(data):
    """A panel of the collection's own files as `nas_panel.py` writes it,
    recognised by its fields so that its file name may vary."""
    return (isinstance(data, dict) and isinstance(data.get('excerpts'), list)
            and 'conditions' in data and 'excluded' in data)


def panel_kind(name, data=None):
    if is_nas_panel(data):
        return 'nas panel'
    if name.startswith('sweep-seed-'):
        return 'sweep panel'
    if name.startswith('recall-'):
        return 'recall panel'
    if name.startswith('shared-material'):
        return 'shared panel'
    if name.startswith('shared-mixes'):
        return 'shared-mixes panel'
    if '-panel-seed-' in name or '-pilot-seed-' in name:
        return 'nas panel'
    return 'other panel'


def strings(x, keys=()):
    """Every audio path string in x, with the dict keys on its path."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from strings(v, keys + (k,))
    elif isinstance(x, list):
        for v in x:
            yield from strings(v, keys)
    elif is_audio(x):
        yield x, keys


def panel_exposures(data, kind, seed):
    """(file, role, key) of each path a panel names."""
    if kind == 'sweep panel':
        drawn = set()
        for d in data['draws']:
            drawn.add(d['asset'])
            yield d['asset'], 'held-out draw' if d['held_out'] else 'indexed draw', 'draws'
        for a in data.get('held_out', []):
            if a not in drawn:
                yield a, 'held out (not drawn)', 'held_out'
        return
    if kind == 'nas panel':
        # Session 109's panels of the collection's own files: each played
        # excerpt by its arm, and its related clusters, whose detections
        # become known too. The draw verifies that the relatives arm's
        # relations stay in the index; the other arms' are only noted.
        for e in data['excerpts']:
            yield e['asset'], f'{e["arm"]} excerpt', 'excerpts'
            role = 'relative kept' if e['arm'] == 'relatives' else f'relation of a {e["arm"]} excerpt'
            for related in e.get('relations', {}):
                yield related, role, 'excerpts.relations'
        return
    if kind == 'recall panel':
        for half in ('development', 'validation'):
            for s in data.get(half, {}).get('sources', []):
                yield (s['asset'], 'held-out draw' if s.get('held_out') else 'indexed draw',
                       f'{half}.sources')
        rest = {k: v for k, v in data.items() if k not in ('development', 'validation')}
        for s, keys in strings(rest):
            yield s, 'family member', '.'.join(keys)
        return
    for s, keys in strings(data):
        yield s, 'family member', '.'.join(keys)


def verdict_lines(path):
    """(label, file a, file b, line number) of a tab-separated verdicts file."""
    out = []
    with open(path) as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip('\n')
            if not line.strip() or line.startswith('#'):
                continue
            parts = line.split('\t')
            if len(parts) != 3:
                sys.exit(f'{path}:{n}: expected 3 tab-separated fields')
            out.append((parts[0], parts[1], parts[2], n))
    return out


def manifest_references(path):
    with open(path, 'rb') as f:
        data = tomllib.load(f)
    for t in data.get('track', []):
        refs = t.get('reference', [])
        for r in [refs] if isinstance(refs, str) else refs:
            yield r, t.get('position')


# Searched panels kept outside a panels folder.
OTHER_PANELS = ['work/s115/pilot-panel-seed-2159.json']


def panel_paths(root, repo):
    return (sorted(glob.glob(os.path.join(repo, 'docs/panels/*.json')))
            + sorted(glob.glob(os.path.join(root, 'work/s*/panels/*.json')))
            + [os.path.join(root, p) for p in OTHER_PANELS if os.path.exists(os.path.join(root, p))])


def collect(root, repo, of, panels=None, manifests=None, verdicts=None):
    """Exposure records and the bookkeeping of what was read."""
    corpus = set(corpus_files(root))
    records = []
    info = dict(panels_read=[], panel_copies={}, not_library=set())

    def is_library(p):
        return p in corpus or p.startswith(NAS_PREFIX)

    def add(path, **rec):
        records.append(dict(cluster=cluster_of(of, path), file=path, **rec))

    for p in sorted(corpus):
        add(p, source='corpus/library', kind='corpus', seed=None, role='corpus file')

    seen = {}
    for p in panel_paths(root, repo) if panels is None else panels:
        with open(p, 'rb') as f:
            raw = f.read()
        digest = hashlib.sha256(raw).hexdigest()
        rel = os.path.relpath(p, repo if p.startswith(repo) else root)
        if digest in seen:
            info['panel_copies'].setdefault(seen[digest], []).append(rel)
            continue
        seen[digest] = rel
        info['panels_read'].append(rel)
        data = json.loads(raw)
        kind = panel_kind(os.path.basename(p), data)
        seed = data.get('seed') if isinstance(data, dict) else None
        decisions = NAS_DECISIONS.get(seed, []) if kind == 'sweep panel' else []
        for path, role, key in panel_exposures(data, kind, seed):
            if not is_library(path):
                info['not_library'].add(path)
                continue
            rec = dict(source=rel, kind=kind, seed=seed, role=role, key=key)
            if decisions:
                rec['decisions'] = decisions
            add(path, **rec)

    for p in [os.path.join(root, f'corpus/sets/{s}/tracklist.toml') for s in DEV_SETS] \
            if manifests is None else manifests:
        rel = os.path.relpath(p, root)
        for path, position in manifest_references(p):
            if not is_library(path):
                info['not_library'].add(path)
                continue
            add(path, source=rel, kind='dev manifest', seed=None, role='manifest track',
                key=f'track {position}')

    for p, kind in [(os.path.join(repo, 'docs/pair-verdicts.txt'), 'verdict'),
                    (os.path.join(repo, 'docs/same-titles.txt'), 'same-title')] \
            if verdicts is None else verdicts:
        rel = os.path.relpath(p, repo)
        for label, a, b, n in verdict_lines(p):
            for path in (a, b):
                add(path, source=rel, kind=kind, seed=None, role='verdict pair',
                    key=f'line {n}: {label}')
    info['not_library'] = sorted(info['not_library'])
    return records, info


def build_ledger(records, members):
    ledger = {}
    for r in records:
        cid = r['cluster']
        entry = ledger.setdefault(cid, dict(members=len(members_of(members, cid)), exposures=[]))
        entry['exposures'].append({k: v for k, v in r.items() if k != 'cluster'})
    return dict(sorted(ledger.items()))


def summarise(ledger):
    by_kind = {}
    for cid, e in ledger.items():
        for k in {x['kind'] for x in e['exposures']}:
            by_kind.setdefault(k, set()).add(cid)
    only = {}
    for cid, e in ledger.items():
        kinds = {x['kind'] for x in e['exposures']}
        if len(kinds) == 1:
            only[next(iter(kinds))] = only.get(next(iter(kinds)), 0) + 1
    return dict(
        exposed_clusters=len(ledger),
        by_kind={k: len(v) for k, v in sorted(by_kind.items())},
        by_kind_only={k: only[k] for k in sorted(only)},
        exposed_files=sum(e['members'] for e in ledger.values()),
    )


def dedupe_rows(rows):
    """One row per (asset, start_seconds), first occurrence kept."""
    out, seen = [], set()
    for r in rows:
        k = (r['asset'], r['start_seconds'])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def near_starts(new, earlier, limit):
    """New draws whose start lies less than `limit` s from an earlier
    start on the same file."""
    starts = {}
    for r in earlier:
        starts.setdefault(r['asset'], []).append(r['start_seconds'])
    return sum(1 for r in new
               if any(abs(r['start_seconds'] - s) < limit for s in starts.get(r['asset'], [])))


def near_starts_sequential(new, earlier, limit):
    """As `near_starts`, with each new draw also compared with the new
    draws before it."""
    count = 0
    prior = list(earlier)
    for r in new:
        count += near_starts([r], prior, limit)
        prior.append(r)
    return count


def freshness(earlier, new, of):
    """The adviser's counts on deduplicated rows, clusters by `of`."""
    def cl(rows):
        return {cluster_of(of, r['asset']) for r in rows}
    e_files = {r['asset'] for r in earlier}
    n_files = {r['asset'] for r in new}
    e_cl, n_cl = cl(earlier), cl(new)
    held = [r for r in new if r['held_out']]
    h_cl = cl(held)
    pairs = {(r['asset'], r['start_seconds']) for r in earlier}
    return dict(
        earlier_draws=len(earlier), earlier_files=len(e_files), earlier_clusters=len(e_cl),
        new_draws=len(new), new_files=len(n_files), new_clusters=len(n_cl),
        new_draws_repeating_an_earlier_file_and_start=sum(
            1 for r in new if (r['asset'], r['start_seconds']) in pairs),
        recurring_files=len(n_files & e_files), recurring_clusters=len(n_cl & e_cl),
        held_out_draws=len(held), held_out_clusters=len(h_cl),
        held_out_recurring_clusters=len(h_cl & e_cl),
        starts_within_30s=near_starts(new, earlier, 30.0),
        starts_within_15s=near_starts(new, earlier, 15.0),
    )


def sweep_rows(root, triples):
    rows = []
    for t in triples:
        rows.extend(read_json(os.path.join(root, t[0]))['queries'])
    return rows


def write(out, name, data):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name), 'w') as f:
        if isinstance(data, str):
            f.write(data)
        else:
            json.dump(data, f, indent=1, ensure_ascii=False)
            f.write('\n')


def cmd_clusters(args):
    paths = [os.path.join(args.root, p) for p in CLUSTER_FILES]
    of, members = load_clusters(paths)
    lists = {os.path.relpath(p, args.root): len(read_json(p)['duplicates']) for p in paths}
    sizes = [len(v) for v in members.values()]
    summary = dict(
        files=CLUSTER_FILES,
        lists_per_file=lists,
        clusters_with_duplicates=len(members),
        files_in_them=sum(sizes),
        largest=max(sizes),
    )
    print(json.dumps(summary, indent=1))
    write(args.out, 'clusters.json', dict(summary=summary, clusters=members))


def cmd_ledger(args):
    of, members = load_clusters([os.path.join(args.root, p) for p in CLUSTER_FILES])
    records, info = collect(args.root, args.repo, of)
    ledger = build_ledger(records, members)
    summary = summarise(ledger)
    summary.update(panels_read=info['panels_read'], panel_copies=info['panel_copies'],
                   not_library_paths_skipped=info['not_library'],
                   exposed_cluster_ids=list(ledger))
    printed = {k: v for k, v in summary.items()
               if k not in ('exposed_cluster_ids', 'panel_copies', 'panels_read')}
    printed['panels_read'] = len(info['panels_read'])
    printed['panel_copies_skipped'] = sum(len(v) for v in info['panel_copies'].values())
    print(json.dumps(printed, indent=1, ensure_ascii=False))
    write(args.out, 'ledger.json', ledger)
    write(args.out, 'summary.json', summary)
    write(args.out, 'exposed-clusters.txt', ''.join(c + '\n' for c in ledger))
    files = sorted({m for c in ledger for m in members_of(members, c)})
    write(args.out, 'exposed-files.txt', ''.join(f + '\n' for f in files))


COMPACT_PATH = 'docs/experiments/data/0510-query-ledger.json'


def compact(ledger):
    clusters = {}
    for cid in sorted(ledger):
        entry = ledger[cid]
        by = {}
        for x in entry['exposures']:
            line = f"{x['source']}: {x['role']}"
            if x.get('decisions'):
                line += f" ({','.join(x['decisions'])})"
            by.setdefault(x['kind'], set()).add(line)
        clusters[cid] = dict(members=entry['members'], **{k: sorted(v) for k, v in sorted(by.items())})
    return dict(
        experiment='0510',
        built_by='scripts/analysis/query_ledger.py ledger, compacted: per cluster and kind, '
                 'each distinct source path and role, with the NAS-scale decisions a sweep seed fed',
        clusters=clusters,
    )


def cmd_compact(args):
    data = compact(read_json(os.path.join(args.out, 'ledger.json')))
    with open(os.path.join(args.repo, COMPACT_PATH), 'w') as f:
        json.dump(data, f, indent=0, ensure_ascii=False)
        f.write('\n')
    print(f"{len(data['clusters'])} clusters -> {COMPACT_PATH}")


def cmd_adviser(args):
    root = args.root
    m = read_json(os.path.join(root, 'work/s108/m.json'))['configurations']['v1-nas']
    fresh = read_json(os.path.join(root, 'work/s108/fresh.json'))['configurations']['v1-nas']
    cal = m['calibration']['sweeps']
    m_eval = m.get('evaluation', {}).get('sweeps', [])
    new = dedupe_rows(sweep_rows(root, fresh['evaluation']['sweeps']))
    earlier = dedupe_rows(sweep_rows(root, cal))
    earlier_with_eval = dedupe_rows(sweep_rows(root, cal + m_eval))

    maps = {
        'corpus clusters': load_clusters([os.path.join(root, CORPUS_CLUSTERS)])[0],
        'corpus and NAS clusters in use': load_clusters(
            [os.path.join(root, p) for p in CLUSTER_FILES[:2]])[0],
        'D1 union': load_clusters([os.path.join(root, p) for p in CLUSTER_FILES])[0],
    }
    out = dict(
        adviser=ADVISER,
        earlier_sweeps=[t[0] for t in cal],
        earlier_sweeps_with_m_evaluation=[t[0] for t in cal + m_eval],
        new_sweeps=[t[0] for t in fresh['evaluation']['sweeps']],
        stated_method={k: freshness(earlier, new, of) for k, of in maps.items()},
        with_m_evaluation={k: freshness(earlier_with_eval, new, of) for k, of in maps.items()},
    )
    for name, e in (('stated_method', earlier), ('with_m_evaluation', earlier_with_eval)):
        out[name]['corpus clusters']['starts_within_30s_counting_earlier_new_draws'] = \
            near_starts_sequential(new, e, 30.0)
        out[name]['corpus clusters']['starts_within_15s_counting_earlier_new_draws'] = \
            near_starts_sequential(new, e, 15.0)
    keys = list(ADVISER)
    cols = [('stated_method', 'corpus clusters'), ('with_m_evaluation', 'corpus clusters'),
            ('stated_method', 'D1 union'), ('with_m_evaluation', 'D1 union')]
    print('count'.ljust(30) + 'adviser'.rjust(8)
          + ''.join(f'{a[:6]}+{b[:6]}'.rjust(16) for a, b in cols))
    for k in keys:
        print(k.ljust(30) + str(ADVISER[k]).rjust(8)
              + ''.join(str(out[a][b][k]).rjust(16) for a, b in cols))
    for name in ('stated_method', 'with_m_evaluation'):
        c = out[name]['corpus clusters']
        print(f'{name}: within 30 s / 15 s counting earlier new draws too: '
              f'{c["starts_within_30s_counting_earlier_new_draws"]} / '
              f'{c["starts_within_15s_counting_earlier_new_draws"]}')
    print(f'bounds: n=39 {zero_event_bound(39):.4f}, n=131 {zero_event_bound(131):.4f}')
    write(args.out, 'adviser.json', out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('command', choices=['clusters', 'ledger', 'adviser', 'compact'])
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--repo', default=REPO)
    ap.add_argument('--out', default=None)
    args = ap.parse_args(argv)
    args.out = args.out or os.path.join(args.root, 'work/s109/ledger')
    dict(clusters=cmd_clusters, ledger=cmd_ledger, adviser=cmd_adviser,
         compact=cmd_compact)[args.command](args)


if __name__ == '__main__':
    main()
