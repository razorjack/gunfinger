#!/usr/bin/env python3
"""Session 155: "today's rule (or `shifted`), or H hits in 2 windows",
for H from 240 to 600, replayed from the night's saved evidence with each
session's own scorer (docs/brief-155.md; experiments 0960-0962). No search.

    two_window_threshold.py OUT

reads the shared panels (session 148's runs, `window_vote.py shared`),
session 137's fresh panel (`window_rules.py`), session 151's absent
recordings (`fresh_strangers.py`) and session 153's plays
(`relatives_by_placement.py`) from the paths below. Standard library only.
"""

import os
import sys
from collections import Counter
from types import SimpleNamespace

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fresh_strangers as fs  # noqa: E402
import query_ledger as ql  # noqa: E402
import relatives_by_placement as rp  # noqa: E402
import shared_outcomes as so  # noqa: E402
import shifted_safety as ss  # noqa: E402
import window_rules as wr  # noqa: E402
import window_vote as wv  # noqa: E402

W = os.path.join(ql.ROOT, 'work')
HS = list(range(240, 601, 20))
BASES = {'today': ('L', 240), 'shifted': ('L2r', 240)}
QUANTILES = (0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95)


def rule_name(base, h):
    return f'{base}-or-2w-{h}'


def terms(base, h):
    """The rule as `fresh_strangers.RULES` terms: named when one holds."""
    return (BASES[base], ('W2', h))


def named(v, base, h):
    return any(v[k] >= t for k, t in terms(base, h))


_confident = wv.confident_under


def confident_under(d, rule):
    """`window_vote.confident_under`, with the rules of this session."""
    if '-or-2w-' in rule:
        base, h = rule.split('-or-2w-')
        return _confident(d, 'today' if base == 'today' else 'shifted-240') or \
            (d['hits'] >= int(h) and d['windows'] >= 2)
    return _confident(d, rule)


wv.confident_under = confident_under


def quantiles(values):
    v = sorted(values)
    if not v:
        return {'n': 0}
    return dict({f'q{int(q * 100)}': v[min(len(v) - 1, int(q * len(v)))] for q in QUANTILES},
                n=len(v), positive=sum(x > 0 for x in v), min=v[0], max=v[-1], **{f'at_least_{h}': sum(x >= h for x in v) for h in (240, 380)})


def shared(rules):
    """Per panel and rule, `count_shared`'s counts; and on the 10 s cuts,
    per result, each wrong file's two-window hits (2 first-grid windows or
    more) and the played file's (0 when it has none; indexes that hold it)."""
    cluster_of = so.clusters_of(f'{W}/reports/library-nas-dnb-peaks/duplicate-clusters.json')
    run_cluster_of = so.clusters_of(f'{W}/s142/ws/reports/library-other/duplicate-clusters.json')
    out, hits = {}, {'wrong': [], 'played': []}
    for p, name, n in ((1, 'shared-material-seed-2026', 'shared-material-seed-2026-development'),
                       (2, 'shared-material-2-seed-2026-development', 'shared-material-2-seed-2026-development')):
        panel = ss.load(os.path.join(ql.ROOT, 'docs', 'panels', f'{name}.json'))
        base = ss.load(f'{W}/s142/ws/reports/library-other/{n}-silence-offsets.json')
        runs = []
        for index, tag in (('everything', 'everything'), ('played left out', 'played-left-out'),
                           ('source left out', 'source-left-out')):
            report = ss.load(f'{W}/s148/wv-{tag}/reports/library-other/variant-shifted-240/'
                             f'{n}-silence-offsets.json')
            runs.append((index, report, ss.Roles(report, panel, cluster_of, run_cluster_of),
                         {r['query']: r for r in base['results'] if r['index'] == index}))
        for rule in rules:
            rows, same = [], 0
            for index, report, roles, base_results in runs:
                here, k = wv.shared_rows(report, base_results, roles, index, 'shifted-240', rule)
                rows, same = rows + here, same + k
            keys = {(r['query'], r['index']) for r in rows}
            cells = Counter((r['scenario'], r['length'], r['index']) for r in rows)
            if same != len(rows) or len(keys) != len(rows) or \
                    keys != {(r['query'], r['index']) for r in base['results']} or set(cells.values()) != {ss.OFFSETS}:
                sys.exit(f'panel {p}: the runs are not session 142\'s results, each passage at ten offsets')
            c = ss.count_shared(rows)
            out[f'{p} {rule}'] = {
                'results': c['results'], 'wrong_l': c['l']['wrong_result_file'],
                'wrong': c['ls']['wrong_result_file'], 'added': len(c['added_result_file']),
                'dropped': len(c['dropped_result_file']), 'passages_wrong': len(c['ls']['passages_wrong']),
                'new_passages': c['new_passages'], 'right': c['ls']['right'], 'right_of': c['ls']['right_of'],
                'reading': c['reading']}
            if rule == rule_name('today', 0):
                for r in rows:
                    if r['length'] != 10:
                        continue
                    best = {}
                    for d in r['added']:
                        best[d['asset']] = max(best.get(d['asset'], 0), d['hits'])
                    hits['wrong'] += [h for a, h in best.items() if r['roles'][a] != 'played']
                    if r['index'] in ss.HOLDS_PLAYED:
                        hits['played'].append(max([h for a, h in best.items() if r['roles'][a] == 'played'] or [0]))
    return out, hits


def fresh137():
    """Session 137's fresh panel: plays of 11.0-25 s found by length, and
    the absent arm's (c) and (d) recording-file pairs beyond today's rule."""
    s = f'{W}/s137'
    args = SimpleNamespace(panel=f'{s}/panels/s137-panel-seed-2360.json',
                           report=f'{s}/fresh/reports/library-nas-dnb-peaks/panel-s137-panel-seed-2360.json',
                           evidence=f'{s}/fresh/evidence.jsonl', verdicts=wv.VERDICTS, same_titles=wv.SAME_TITLES)
    rows = wr.panel_rows(args)[2]
    plays = wr.plays(rows, wr.BRIEF_LONGEST)
    out, hits = {}, [max([v['W2'] for v in r['files'].values() if v['group'] == 'a'] or [0])
                     for r in plays if r['seconds'] == 11.0]
    for base in BASES:
        for h in HS:
            found = [r for r in plays if any(v['group'] in ('a', 'b') and named(v, base, h)
                                             for v in r['files'].values())]
            by = {}
            for r in found:
                by[f'{r["seconds"]:g}'] = by.get(f'{r["seconds"]:g}', 0) + 1
            beyond = {(r['cluster'], a) for r in rows if r['arm'] == 'absent' for a, v in r['files'].items()
                      if v['group'] in ('c', 'd') and named(v, base, h) and v['L'] < 240}
            out[rule_name(base, h)] = {'plays': len(found), 'of': len(plays), 'by_length': by,
                                       'absent_beyond_today': sorted(beyond)}
    return out, hits


def strangers151():
    """Session 151's 3,000 absent recordings (control): recordings with a
    (c), (d1) or (d2) file named beyond today's rule."""
    chunks = [(f'{W}/s151/panels/s151-panel-seed-2511-c{c}-{k}.json',
               f'{W}/s151/w/reports/library-nas-dnb-peaks/panel-s151-panel-seed-2511-c{c}-{k}.json',
               f'{W}/s151/w/lines/evidence-c{c}-{k}.jsonl') for c in range(1, 7) for k in ('control', 'blend')]
    fs.check_snapshot()
    rows = fs.all_rows(chunks, fs.REGISTERED, fs.st.Context(fs.VERDICTS, fs.SAME_TITLES))[1]
    rows = [r for r in rows if r['condition'] == fs.st.CONTROL]
    out = {}
    for base in BASES:
        for h in HS:
            fs.RULES[rule_name(base, h)] = terms(base, h)
            c = fs.rule_counts(rows, rule_name(base, h))
            out[rule_name(base, h)] = {'recordings': c['recordings'], 'beyond_today': c['beyond_today'],
                                       'beyond_today_recordings': c['beyond_today_recordings']}
    return out


def plays153():
    """Session 153's 4,200 plays per arm: plays found by length, plays
    newly wrong and plays with a relative named over today's rule."""
    ctx = fs.st.Context(fs.VERDICTS, fs.SAME_TITLES)
    out, hits = {}, []
    for arm in ('present', 'absent'):
        rows = []
        for c in range(1, 8):
            n = f's153-panel-seed-1532-c{c}-{arm}'
            panel, report, evidence = fs.read_chunk(f'{W}/s153/panels/{n}.json',
                                                    f'{W}/s153/w/reports/library-nas-dnb-peaks/panel-{n}.json',
                                                    f'{W}/s153/w/lines/evidence-c{c}-{arm}.jsonl', rp.REGISTERED)
            forbidden = {ql.cluster_of(ctx.of, p) for p in panel['excluded']}
            forbidden |= {e['partner']['cluster'] for e in panel['excerpts']}
            if arm == 'absent':
                forbidden |= {e['cluster'] for e in panel['excerpts']}
            rows += rp.play_rows(panel, report, evidence, ctx, forbidden)
        if arm == 'present':
            hits = [max([v['W2'] for v in r['files'].values() if v['group'] == 'a'] or [0])
                    for r in rows if r['condition'] == rp.CONDITIONS[0]]
        for base in BASES:
            for h in HS:
                rp.RULES[rule_name(base, h)] = terms(base, h)
        table = rp.arm_table(rows)[0]
        for rule, t in table.items():
            out[f'{arm} {rule}'] = {'played': t['played']['plays'], 'by_length': t['by_length_played'],
                                    'added_wrong': t['added_wrong']['plays'],
                                    'added_relative': t['added_relative']['plays'],
                                    'added_relative_recordings': t['added_relative']['recordings']}
    return out, hits


def main(argv=None):
    out_path = (argv or sys.argv[1:])[0]
    wv.check_snapshot()
    rules = ['today', 'shifted-240', rule_name('today', 0)] + \
        [rule_name(b, h) for b in BASES for h in HS]
    out = {'thresholds': HS, 'rules': {rule_name(b, h): [list(t) for t in terms(b, h)] for b in BASES for h in HS}}
    out['shared'], sh = shared(rules)
    out['fresh_137'], f11 = fresh137()
    out['strangers_151'] = strangers151()
    out['plays_153'], p10 = plays153()
    out['hits'] = {'shared_10s_wrong': quantiles(sh['wrong']), 'shared_10s_played': quantiles(sh['played']),
                   'plays_153_10s_played': quantiles(p10), 'fresh_137_11s_played': quantiles(f11)}
    wv.dump(out_path, out)


if __name__ == '__main__':
    main()
