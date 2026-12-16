#!/usr/bin/env python3
"""Session 123: the 262-track protocol of refined places and pooled steps
(brief 123, step 3; bars Q1-Q4 and the format's identity registered in
docs/brief-123.md before the runs).

Four arms on session 121's seeds (sweeps 2212 and 2213 at the sweep and
half-bin speeds, `robust` 2214, mixes 2215), run under the union with
`--chain-windows`: base, refined, pooled-3 and the pair. Each detection is
joined to its chain (scripts/analysis/window_rule.py's joins) and levelled
again under two rules at quota 40, each 3 windows with A scaled hits
(20 x hits >= A x 40) or at least 3 windows of at least 5 scaled hits
(4 x hits >= 40) summing to T scaled hits: U = A58 or T3-44 (the union,
which must reproduce the harness's own levels, checked), and A40T36 =
A40 or T3-36 (0642). Right: the played file's cluster or a same-title
credit (ADR 0022). Other confident detections are classed by session
96's classes (work/s96/classes.py, which reads docs/pair-verdicts.txt and
the duplicate clusters as they are now) with the ladder's sweeps as
witness: group (c) when a verdict or a shared panel's family records the
relation, else group (d) (a ladder witness only is still (d)).

Then the strangers (reported only): the strongest detections of another
file than the played one's cluster or title, by A (3 windows) and by T3,
per arm. And the identity checks: pooled-3 from the pair's store read as
whole places, the base from session 104's refined store, and this
build's base and pooled-3 against session 121's union runs: every
query's detections (file, hits, windows, speed, confident) equal.
Standard library only; reads reports, writes nothing.
Usage: score262.py (from the main checkout)
"""
import json
import os
import re
import sys
from fractions import Fraction

sys.dont_write_bytecode = True
ROOT = '/home/razorjack/Projects/opensource/gunfinger'
WT = '/home/razorjack/.t3/worktrees/gunfinger/s123-pooled-and-refined-357663e43bc39759'
sys.path.insert(0, os.path.join(WT, 'scripts/analysis'))
sys.path.insert(0, os.path.join(ROOT, 'work/s96'))
import classes  # noqa: E402
import rule_candidates as rc  # noqa: E402
import window_rule as wr  # noqa: E402

QUOTA = 40
RULES = {'U': dict(A=58, T=44), 'A40T36': dict(A=40, T=36)}
FLOOR, K = 5, 3
B = 'query-dense+quota-40'
V = 'reports/engine-invariant'
ARMS = {
    'base': f'work/s123/w262/{V}/variant-{B}',
    'refined': f'work/s123/w262/{V}/variant-refined+{B}',
    'pooled': f'work/s123/w262/{V}/variant-{B}/front-end-pooled-3',
    'pair': f'work/s123/w262/{V}/variant-refined+{B}/front-end-pooled-3',
}
PROFILE_TOKENS = {'base': ('', ''), 'refined': ('', ' refine=parabola'),
                  'pooled': (' upper=pooled-3', ''), 'pair': (' upper=pooled-3', ' refine=parabola')}
SWEEPS = ['sweep-seed-2212', 'sweep-seed-2212-half-bin', 'sweep-seed-2213', 'sweep-seed-2213-half-bin']
HALF_BIN = [s for s in SWEEPS if s.endswith('half-bin')]
LADDER = 'work/s123/ladder'
CLUSTERS = ['work/reports/duplicate-clusters.json']


def path(p):
    return os.path.join(ROOT, p)


def passes(rule, det):
    """Under `rule`, from the chain's hits per window, in exact arithmetic."""
    lines = det['lines']
    if len(lines) >= 3 and 20 * sum(lines) >= rule['A'] * QUOTA:
        return True
    counted = [h for h in lines if 20 * h >= FLOOR * QUOTA]
    return len(counted) >= K and 20 * sum(counted) >= rule['T'] * QUOTA


def scaled(hits):
    return Fraction(20 * hits, QUOTA)


def check(report, arm, name):
    """The run's record must name quota 40, the union and the arm's front end."""
    text = json.dumps({k: report.get(k) for k in ('rule', 'profile', 'design', 'made', 'invariant')})
    upper, refine = PROFILE_TOKENS[arm]
    ok = ('quota=40/s' in text and 'A58' in text and 'T3-44' in text
          and ('upper=pooled-3' in text) == bool(upper) and ('refine=parabola' in text) == bool(refine))
    if not ok:
        sys.exit(f'{arm} {name}: not made as registered: {text[:400]}')


def chains(arm, name):
    return wr.chains(path(f'work/s123/chains/{arm}/{name}.jsonl'))


def sweep(arm, name, rel):
    """Per query (key): held out, right detections, other detections, each
    with its chain; others classed."""
    report = rc.load(path(f'{ARMS[arm]}/{name}.json'))
    check(report, arm, name)
    lines = wr.sweep_lines(report, chains(arm, name))
    ladder = classes.sweep_queries(path(f'{LADDER}/{name}.json'))
    out = {}
    for q, line in zip(report['queries'], lines):
        k = (q['asset'], round(q['start_seconds'], 3), round(q['speed_percent'], 3))
        rights, others = [], []
        for d, t in zip(q['detections'], line['detections']):
            det = wr.det_of(d, t) | dict(confident=d['confident'], played=q['asset'])
            counted = [h for h in det['lines'] if 20 * h >= FLOOR * QUOTA]
            if d['counted'] != dict(windows=len(counted), hits=sum(counted)):
                sys.exit(f'{arm} {name} {k}: the chain does not hold the report\'s counted windows')
            if rc.is_right(d):
                rights.append(det)
            else:
                key = rel.key(d['asset'])
                w = max((x['hits'] for x in ladder[k]['detections'] if rel.key(x['asset']) == key), default=0)
                cls, why = classes.classify(rel, 'invariant', [q['asset']], d['asset'], w)
                others.append(det | dict(cls=cls, why=why, group='c' if rel.by_record(q['asset'], d['asset']) else 'd'))
        # The union replayed reproduces the harness's level of every detection.
        if any(passes(RULES['U'], d) != d['confident'] for d in rights + others):
            sys.exit(f'{arm} {name} {k}: the union does not reproduce the report')
        out[k] = dict(held_out=q['held_out'], rights=rights, others=others)
    return out


def robust(arm, rel, clusters, pairs):
    report = rc.load(path(f'{ARMS[arm]}/robust-seed-2214.json'))
    check(report, arm, 'robust')
    by = {}
    for line in chains(arm, 'robust-seed-2214'):
        m = wr.ROBUST_LABEL.search(line['label'] or '')
        if not m or '/seed-2214/' not in line['label']:
            sys.exit(f'{arm} robust: a chain line of another run: {line["label"]}')
        k = (m.group(1), int(m.group(2)), m.group(3))
        if k in by:
            sys.exit(f'{arm} robust: two chain lines for {k}')
        by[k] = line
    if len(by) != len(report['queries']):
        sys.exit(f'{arm} robust: {len(by)} chain lines for {len(report["queries"])} queries')
    asset_of = {q['number']: q['asset'] for q in report['queries'] if q['condition'] == 'control'}
    out = {}
    for q in report['queries']:
        line = by[(q['condition'], q['number'], f'{q["speed"]:.3f}')]
        own = wr.members(clusters, q['asset'])
        title = wr.credited(pairs, clusters, own)
        partner = set()
        if q['condition'].startswith(('blend', 'beatmatched', 'combined')):
            p = wr.members(clusters, asset_of[(q['number'] + 1) % 40])
            partner = p | wr.credited(pairs, clusters, p)
        partner_asset = asset_of[(q['number'] + 1) % 40] if partner else None
        # Right is the played file's cluster, as the harness counts it; a
        # same-title credit is counted apart (ADR 0022: `robust` does not
        # credit it).
        rights, titled, others = [], [], []
        for t in line['detections']:
            det = wr.det_of(t, t) | dict(played=q['asset'])
            if t['asset'] in own:
                rights.append(det)
            elif t['asset'] in title:
                titled.append(det)
            elif t['asset'] not in partner:
                recorded = rel.by_record(q['asset'], t['asset']) or (
                    partner_asset and rel.by_record(partner_asset, t['asset']))
                others.append(det | dict(cls='?', why=recorded or None, group='c' if recorded else 'd'))
        # The union replayed reproduces the harness's levels and counts.
        if any(passes(RULES['U'], d) for d in rights) != q['confident']:
            sys.exit(f'{arm} robust {q["condition"]} {q["number"]}: the union does not reproduce the report')
        if sum(passes(RULES['U'], d) for d in others) != q['wrong_confident']:
            sys.exit(f'{arm} robust {q["condition"]} {q["number"]}: the wrong count does not reproduce the report')
        k = (q['condition'], q['asset'], q['number'], round(q['speed'], 4))
        out[k] = dict(held_out=q['held_out'], rights=rights, titled=titled, others=others, condition=q['condition'])
    return out


def mixes(arm, clusters, pairs, rel):
    report = rc.load(path(f'{ARMS[arm]}/mixes-seed-2215.json'))
    check(report, arm, 'mixes')
    qs = wr.mix_queries(report, chains(arm, 'mixes-seed-2215'), clusters, pairs)
    plays, wrong = {}, []
    for q in qs:
        if q['panel'] == 'mixes':
            plays[(q['mix'], q['position'])] = dict(held_out=q['held_out'], rights=q['dets'])
        else:
            for d in q['dets']:
                # A mix's detection matching no play is paired with the mix.
                wrong.append(d | dict(played=f"mix {q['mix']}", cls='?', why=None, group='d'))
    # Plays confident under the union as the harness levelled them.
    levelled = {(mm['mix']['name'], j) for mm in report['mixes'] for j, p in enumerate(mm['score']['plays'], 1)
                if p['level'] == 'confident'}
    replayed = {k for k, p in plays.items() if any(passes(RULES['U'], d) for d in p['rights'])}
    if levelled != replayed:
        sys.exit(f'{arm} mixes: the union does not reproduce the harness ({len(levelled)} against {len(replayed)})')
    return plays, wrong


def exists(arm, name):
    return os.path.exists(path(f'{ARMS[arm]}/{name}.json'))


def load_arm(arm, rel, clusters, pairs):
    """An arm's runs; a run brief 123's D10 left out is None."""
    return dict(sweeps={n: sweep(arm, n, rel) if exists(arm, n) else None for n in SWEEPS},
                robust=robust(arm, rel, clusters, pairs) if exists(arm, 'robust-seed-2214') else None,
                mixes=mixes(arm, clusters, pairs, rel) if exists(arm, 'mixes-seed-2215') else None)


def right_set(queries, rule):
    return {k for k, q in queries.items() if not q['held_out'] and any(passes(rule, d) for d in q['rights'])}


def confident_others(queries, rule):
    return [d for q in queries.values() for d in q['others'] if passes(rule, d)]


SESSION_121 = {'base': f'work/s121/w262-union/{V}/variant-{B}/robust-seed-2214.json',
               'pooled': f'work/s121/w262-union/{V}/variant-{B}/front-end-pooled-3/robust-seed-2214.json'}


def robust_of_121(arm):
    """Under the union only, where brief 123's D10 and D11 left this
    session's run out: session 121's run of the same arm, seed and build
    behaviour (D4), by the harness's own levels; its wrong detections are
    counted, not listed (no chains)."""
    p = path(SESSION_121.get(arm, '/nonexistent'))
    if not os.path.exists(p):
        return None
    r = rc.load(p)
    right = {(q['condition'], q['asset'], q['number'], round(q['speed'], 4)) for q in r['queries']
             if not q['held_out'] and q['confident']}
    return right, sum(q['wrong_confident'] for q in r['queries'] if not q['held_out'])


def sweep_of_121(arm, name, rel):
    """Under the union only, where this session did not run a sweep:
    session 121's sweep of the same arm and seed (D4, D14), by the
    harness's levels; other confident detections classed as this
    session's are."""
    sub_ = {'base': '', 'pooled': '/front-end-pooled-3'}.get(arm)
    p = path(f'work/s121/w262-union/{V}/variant-{B}{sub_}/{name}.json') if sub_ is not None else None
    if not p or not os.path.exists(p):
        return None
    run = classes.sweep_run(rel, 'invariant', p, path(f'{LADDER}/{name}.json'))
    right = set()
    others = []
    for it, q in zip(run.items, rc.load(p)['queries']):
        k = (q['asset'], round(q['start_seconds'], 3), round(q['speed_percent'], 3))
        if not it['held_out'] and any(d['confident'] for d in it['rights']):
            right.add(k)
        if not it['held_out']:
            others += [dict(d, played=it['played'], lines=None,
                            group='c' if rel.by_record(it['played'], d['asset']) else 'd')
                       for d in it['others'] if d['confident']]
    return right, others


def mixes_of_121(arm):
    sub_ = {'base': '', 'pooled': '/front-end-pooled-3'}.get(arm)
    p = path(f'work/s121/w262-union/{V}/variant-{B}{sub_}/mixes-seed-2215.json') if sub_ is not None else None
    if not p or not os.path.exists(p):
        return None
    m = rc.load(p)
    plays = {(mm['mix']['name'], j) for mm in m['mixes'] for j, pl in enumerate(mm['score']['plays'], 1)
             if not pl['truth']['held_out'] and pl['level'] == 'confident'}
    return plays, sum(len(mm['score']['wrong_confident']) for mm in m['mixes'])


def summary(got, rule, arm=None, rel=None):
    """Right sets and other confident detections; None where a run is missing."""
    sweeps = {n: q for n, q in got['sweeps'].items() if q is not None}
    s = dict(sweeps={n: right_set(got['sweeps'][n], rule) if n in sweeps else None for n in SWEEPS},
             robust=right_set(got['robust'], rule) if got['robust'] is not None else None)
    s['mixes'] = None if got['mixes'] is None else {
        k for k, p in got['mixes'][0].items() if not p['held_out'] and any(passes(rule, d) for d in p['rights'])}
    others = [d for n in sweeps for d in confident_others(sweeps[n], rule)]
    held_sweeps = sum(1 for n in sweeps for q in sweeps[n].values()
                      if q['held_out'] and any(passes(rule, d) for d in q['rights'] + q['others']))
    others_r = confident_others(got['robust'], rule) if got['robust'] is not None else []
    others_m = [d for d in got['mixes'][1] if passes(rule, d)] if got['mixes'] is not None else []
    s['others'] = others + others_r + others_m
    s['others_rm'] = others_r + others_m
    s['robust_source'] = 'this session'
    if got['robust'] is None and rule is RULES['U'] and robust_of_121(arm):
        s['robust'], wrong = robust_of_121(arm)
        s['robust_source'] = f'session 121 ({wrong} confident wrong)'
    s['titled_robust'] = None if got['robust'] is None else sum(
        1 for k, q in got['robust'].items() if not q['held_out'] and k not in s['robust']
        and any(passes(rule, d) for d in q['titled']))
    s['iii'] = sum(1 for d in others if d['cls'] == 'iii')
    s['held_sweeps'] = held_sweeps
    s['d_pairs'] = {frozenset((d['played'], d['asset'])) for d in s['others'] if d['group'] == 'd'}
    # Queries naming a related version: a confident group (c) detection
    # (sweeps and robust; the shared panels were not run, brief 123 D10).
    s['c_queries'] = sum(1 for n in sweeps for q in sweeps[n].values()
                         if any(d['group'] == 'c' and passes(rule, d) for d in q['others']))
    if got['robust'] is not None:
        s['c_queries'] += sum(1 for q in got['robust'].values()
                              if any(d['group'] == 'c' and passes(rule, d) for d in q['others']))
    s['c_pairs'] = {frozenset((d['played'], d['asset'])) for d in s['others'] if d['group'] == 'c'}
    s['from_121'] = []
    if rule is RULES['U']:
        for n in SWEEPS:
            if s['sweeps'][n] is None and rel is not None and sweep_of_121(arm, n, rel):
                s['sweeps'][n], extra = sweep_of_121(arm, n, rel)
                s['others'] += extra
                s['iii'] += sum(1 for d in extra if d['cls'] == 'iii')
                s['d_pairs'] |= {frozenset((d['played'], d['asset'])) for d in extra if d['group'] == 'd'}
                s['c_pairs'] |= {frozenset((d['played'], d['asset'])) for d in extra if d['group'] == 'c'}
                s['from_121'].append(n)
        if s['mixes'] is None and mixes_of_121(arm):
            s['mixes'], wrong = mixes_of_121(arm)
            s['from_121'].append(f'mixes ({wrong} confident wrong)')
    return s


TIMING = {'mean_analysis_seconds', 'mean_search_seconds', 'index_build_seconds', 'search_seconds',
          'analysis_seconds'}


def differences(a, b, where=()):
    """The paths at which two reports differ, timing fields left out, and
    the panel's file name (its digest is compared)."""
    if where[-3:] == ('invariant', 'panel', 'name'):
        return []
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k in TIMING:
                continue
            if k not in a or k not in b:
                out.append(where + (k,))
            else:
                out += differences(a[k], b[k], where + (k,))
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [where + ('length',)]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in differences(x, y, where + (i,))]
    return [] if a == b else [where]


def chain_view(p):
    """A chain file's lines with the work directory left out of each label,
    sorted: parallel searches write their lines in the order they finish."""
    return sorted(json.dumps(dict(line, label=re.sub(r'^work/s1\d\d/[^/]+/', '', line['label'] or '')),
                             sort_keys=True) for line in wr.chains(p))


def arm_of(report):
    """The arm whose chains sit beside a report of this session."""
    if report.startswith('work/s123/wid2/'):
        return 'id-base'
    if report.startswith('work/s123/wid/'):
        return 'id-pooled'
    return max((d, arm) for arm, d in ARMS.items() if report.startswith(d + '/'))[1]


def main():
    os.chdir(ROOT)
    rel = classes.Relations()
    clusters = rc.Clusters(CLUSTERS)
    pairs = wr.same_titles()
    got = {arm: load_arm(arm, rel, clusters, pairs) for arm in ARMS}
    for rname, rule in RULES.items():
        s = {arm: summary(got[arm], rule, arm, rel) for arm in ARMS}
        print(f'\n== {rname} (quota 40)\n')
        print('Queries naming a related version (group c, sweeps and robust where run): '
              + ', '.join(f'{arm} {s[arm]["c_queries"]}' for arm in ARMS))
        print('From session 121 (union, harness levels; D14): ' + '; '.join(
            f'{arm}: {", ".join(s[arm]["from_121"])}' for arm in ARMS if s[arm]['from_121']))
        print('robust from: ' + ', '.join(f'{arm} {s[arm]["robust_source"]}' for arm in ARMS
                                          if s[arm]['robust'] is not None) + '\n')
        print('| arm | ' + ' | '.join(SWEEPS) + ' | robust 2214 | mix plays 2215 | confident other (iii) | (c) pairs | (d) pairs | held-out sweeps |')
        print('|---|' + '--:|' * (len(SWEEPS) + 7))
        n_ = lambda v: 'not run' if v is None else str(len(v))  # noqa: E731
        for arm in ARMS:
            x = s[arm]
            print(f'| {arm} | ' + ' | '.join(n_(x['sweeps'][n]) for n in SWEEPS)
                  + f" | {n_(x['robust'])} | {n_(x['mixes'])} | {len(x['others'])} ({x['iii']}) | {len(x['c_pairs'])} | {len(x['d_pairs'])} | {x['held_sweeps']} |")
        p, c = s['pooled'], s['pair']
        print()
        for label, a, b in (('pair against pooled-3', p, c), ('pair against refined', s['refined'], c),
                            ('pooled-3 against base', s['base'], p), ('refined against base', s['base'], s['refined'])):
            parts = []
            for n, x, y in [(n, a['sweeps'][n], b['sweeps'][n]) for n in SWEEPS] + [
                    ('robust', a['robust'], b['robust']), ('mixes', a['mixes'], b['mixes'])]:
                parts.append(f'{n} not run' if x is None or y is None else f'{n} +{len(y - x)} -{len(x - y)}')
            print(f'- {label} (gains, losses): ' + '; '.join(parts))
        # Q1 and Q2 on the sweeps both arms ran (brief 123 D13 left seed 2213 out where time ran short).
        ran = [n for n in SWEEPS if c['sweeps'][n] is not None and p['sweeps'][n] is not None]
        print(f'Sweeps both arms ran: {", ".join(ran)}')
        half = lambda x: sum(len(x['sweeps'][n]) for n in HALF_BIN if n in ran)  # noqa: E731
        whole = lambda x: sum(len(x['sweeps'][n]) for n in SWEEPS if n not in HALF_BIN and n in ran)  # noqa: E731
        q1 = half(c) >= half(p) + 1
        within = lambda x, y: None if x is None or y is None else len(x) >= len(y) - 2  # noqa: E731
        q2 = (whole(c) >= whole(p) - 2, within(c['robust'], p['robust']), within(c['mixes'], p['mixes']))
        # Q3 read strictly: a confident detection of another file than the
        # played one's cluster or title in any pair run is a confident wrong
        # answer, as the sweep harness counts it.
        rm_wrong = len(c['others'])
        q3 = c['iii'] == 0 and rm_wrong == 0
        added, dropped = c['d_pairs'] - p['d_pairs'], p['d_pairs'] - c['d_pairs']
        q4 = len(added) <= len(dropped)
        print(f'\nQ1 half-bin sweeps: pair {half(c)}, pooled-3 {half(p)} (at least +1): {"holds" if q1 else "fails"}')
        q2_text = 'not assessable (a run missing)' if None in q2 else ('holds' if all(q2) else 'fails')
        print(f'Q2 sweep speeds {whole(c)} vs {whole(p)}, robust {n_(c["robust"])} vs {n_(p["robust"])}, '
              f'mix plays {n_(c["mixes"])} vs {n_(p["mixes"])} (each at least -2): {q2_text}')
        print(f'Q3 pair: confident wrong {rm_wrong} (robust and mixes {len(c["others_rm"])}), sweeps class (iii) {c["iii"]} '
              f'(other confident detections, all listed: {len(c["c_pairs"])} (c) and {len(c["d_pairs"])} (d) file pairs): '
              f'{"holds" if q3 else "fails"}')
        print(f'Q4 (d) file pairs added {len(added)}, dropped {len(dropped)}: {"holds" if q4 else "fails"}')
        for label, pairs_ in (('added', added), ('dropped', dropped)):
            for pr in sorted(sorted(x) for x in pairs_):
                print(f'   {label}: {" <-> ".join(pr)}')
        print('Robust queries right only by a same-title credit (counted apart): '
              + ', '.join(f'{arm} {s[arm]["titled_robust"]}' for arm in ARMS))
        print('Q2 per sweep at the sweep speeds (pair, pooled-3): '
              + ', '.join(f'{n} {len(c["sweeps"][n])}, {len(p["sweeps"][n])}' for n in ran if n not in HALF_BIN))
        for arm in ARMS:
            for d in s[arm]['others']:
                print(f'   {arm}: ({d["group"]}, class {d["cls"]}) {d["played"]} -> {d["asset"]}: {d["hits"]} hits in '
                      f'{d["windows"]} windows {d["lines"]}' + (f' [{d["why"]}]' if d['why'] else ''))

    print('\n== Strangers (any level): the strongest detections of an unrecorded other file (group d; in sweeps class iii)')
    for arm in ARMS:
        # Strangers: group (d) only, and in sweeps no ladder witness (class iii).
        pool = [d for n in SWEEPS if got[arm]['sweeps'][n] is not None
                for q in got[arm]['sweeps'][n].values() for d in q['others'] if d['cls'] == 'iii']
        if got[arm]['robust'] is not None:
            pool += [d for q in got[arm]['robust'].values() for d in q['others'] if d['group'] == 'd']
        if got[arm]['mixes'] is not None:
            pool += got[arm]['mixes'][1]
        if not pool:
            print(f'- {arm}: no run with chains, or no stranger')
            continue
        a_stat = lambda d: scaled(sum(d['lines'])) if len(d['lines']) >= 3 else 0  # noqa: E731

        def t3(d):
            counted = [h for h in d['lines'] if 20 * h >= FLOOR * QUOTA]
            return scaled(sum(counted)) if len(counted) >= K else 0
        for label, stat in (('A (3 windows)', a_stat), ('T3', t3)):
            top = sorted(pool, key=stat, reverse=True)[:3]
            print(f'- {arm} by {label}: ' + '; '.join(
                f'{float(stat(d)):.1f} ({d["group"]}, {d["cls"]}) {d["played"]} -> {d["asset"]} {d["lines"]}' for d in top))

    print('\n== Identity (D3, D4)')
    pairs_to_check = []
    for n in SWEEPS + ['robust-seed-2214', 'mixes-seed-2215']:
        pairs_to_check.append((f'pooled-3 from the pair\'s store, {n}', f'{ARMS["pooled"]}/{n}.json',
                               f'work/s123/wid/{V}/variant-{B}/front-end-pooled-3/{n}.json'))
    for n in ['sweep-seed-2212', 'robust-seed-2214']:
        pairs_to_check.append((f'base from the refined store, {n}', f'{ARMS["base"]}/{n}.json',
                               f'work/s123/wid2/{V}/variant-{B}/{n}.json'))
    for n in SWEEPS + ['robust-seed-2214', 'mixes-seed-2215']:
        for arm, sub in (('base', ''), ('pooled', '/front-end-pooled-3')):
            pairs_to_check.append((f'{arm} against session 121, {n}', f'{ARMS[arm]}/{n}.json',
                                   f'work/s121/w262-union/{V}/variant-{B}{sub}/{n}.json'))
    for label, a, b in pairs_to_check:
        if not os.path.exists(path(a)) and label.startswith('pooled-3 from the pair'):
            # This session's pooled-3 run is missing: session 121's (D4, D14).
            a = a.replace('work/s123/w262/', 'work/s121/w262-union/')
            label += ' (against session 121\'s pooled-3)'
        if not os.path.exists(path(a)) or not os.path.exists(path(b)):
            print(f'- {label}: not run (no report at {a if not os.path.exists(path(a)) else b})')
            continue
        diff = differences(rc.load(path(a)), rc.load(path(b)))
        text = 'report identical' if not diff else f'report DIFFERENT at {len(diff)} places, first {diff[:3]}'
        name = os.path.basename(a)[:-5]
        chain_a = path(f'work/s123/chains/{arm_of(a)}/{name}.jsonl') if a.startswith('work/s123/') else None
        chain_b = path(f'work/s123/chains/{arm_of(b)}/{name}.jsonl') if b.startswith('work/s123/wid') else None
        if chain_a and chain_b and os.path.exists(chain_b):
            same = chain_view(chain_a) == chain_view(chain_b)
            text += f'; chains {"identical" if same else "DIFFERENT"} ({len(chain_view(chain_a))} searches)'
        print(f'- {label}: {text}')


if __name__ == '__main__':
    main()
