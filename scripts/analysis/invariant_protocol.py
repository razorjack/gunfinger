#!/usr/bin/env python3
"""The invariant engine's protocol table (brief 93; `scripts/invariant-protocol.sh`).

    invariant_protocol.py WORK [--v0 WORK0] [--ladder DIR]
        One table: the profile in WORK beside version 0's protocol in WORK0
        (default work/s93/p-v0) and the ladder's reports of session 91
        (default work/s91/w, with the regress directory work/reports for
        the ladder's sweep of seed 2026 and its scans).
    invariant_protocol.py --derive-rule CALIBRATE_LOG
        The rule experiment 0304's procedure derives from `calibrate
        --engine invariant`'s output, as `HITS,POSSIBLE`.
    invariant_protocol.py --reports WORK PROFILE
        The directory the invariant engine's reports of PROFILE go to.
    invariant_protocol.py --check-profile WORK PROFILE
        Fails when WORK's sweep of seed 2026 was made under another profile.

Standard library only. Reads reports; writes nothing.
"""
import json
import math
import os
import re
import sys

SCANS = ('stakka-skynet-knowledge', 'razorjack-2003-03-29', 'nocny-trans-vertical-2002-08-23')
SHARED = {'1': 'shared-material-seed-2026-development', '2': 'shared-material-2-seed-2026-development'}


def derive_rule(text):
    """(hits, possible, note) by 0304's procedure from calibrate's output.

    A calibration query with no right detection (0 hits) is a miss that no
    rule can separate; it is reported, and the rule is then twice the
    strongest false candidate, never the geometric mean with 0.
    """
    weakest = int(re.search(r'^weakest identifying: (\d+) hits', text, re.M).group(1))
    strongest = int(re.search(r'^strongest false: +(\d+) hits', text, re.M).group(1))
    hits = 5 * math.ceil(2 * strongest / 5)
    note = None
    if weakest == 0:
        note = 'a calibration query has no right detection'
    elif hits >= weakest:
        hits = round(math.sqrt(weakest * strongest))
        note = 'hits alone do not separate the calibration set: the rule is the geometric mean'
    return hits, max(hits - 5, 0), note


def profile_dir(base, profile):
    """Version 1, the default since session 96, writes to `base`; any other
    profile to `variant-PROFILE`, except a protocol of version 0 run before
    session 96, when version 0 was the default and wrote to `base`."""
    if profile == 'v1':
        return base
    named = os.path.join(base, f'variant-{profile}')
    if profile == 'v0' and not os.path.isdir(named):
        return base
    return named


# The design text's choice of partners for each `partners-*` name (brief
# 101); without one, version 0's `loudest`.
PARTNERS = {
    'partners-nearest': 'nearest>=32',
    'partners-loudest-nearest': 'loudest+nearest>=32',
    'partners-loudest-of-8': 'loudest-of-8-nearest>=16',
    'partners-halves': 'loudest-per-half=16-63,64-128',
}


def label_matches(label, profile):
    """Whether a report's profile label (`events-v0 ...`, with the hash
    design's text after it when that is not version 0's) is that of PROFILE.
    A label without the design's text is version 0's, whose quota is 20
    (`quota-N` names another; brief 98) and whose partners are the loudest
    (`partners-*` names another; brief 101); its event points are refined
    only under `refined` (brief 101)."""
    names = set(profile.split('+'))
    quota_none = profile == 'v1' or 'query-dense' in names
    neighbours = 'neighbours-band' in names
    quota = next((name[len('quota-'):] for name in names if name.startswith('quota-')), '20')
    partners = next((PARTNERS[name] for name in names if name in PARTNERS), 'loudest')
    found = re.search(r' quota=(\d+)/s', label)
    found_partners = re.search(r' partners=\d+/(\S+)', label)
    return (
        ('query-quota=none' in label) == quota_none
        and ('neighbours=' in label) == neighbours
        and (found.group(1) if found else '20') == quota
        and (found_partners.group(1) if found_partners else 'loudest') == partners
        and (' refine=parabola' in label) == ('refined' in names)
    )


def check_profile(work, profile):
    """Fails when the sweep of seed 2026 in WORK was made under another
    profile than PROFILE: a build from before session 96 runs version 0
    where `v1` passes no option."""
    path = os.path.join(reports_dir(work, profile), 'sweep-seed-2026.json')
    report = load(path)
    if report is None:
        return
    if not label_matches(report.get('profile', ''), profile):
        raise SystemExit(f"{path} was made under `{report.get('profile')}`, not profile {profile}")


def reports_dir(work, profile):
    return profile_dir(os.path.join(work, 'reports', 'engine-invariant'), profile)


def seconds_dir(work, profile):
    return profile_dir(os.path.join(work, 'seconds', 'engine-invariant'), profile)


def load(path):
    try:
        with open(path) as file:
            return json.load(file)
    except FileNotFoundError:
        return None


def sweep(report):
    """Right of indexed, wrong answers, held-out queries with a confident detection."""
    if report is None:
        return None
    queries = report['queries']
    return dict(
        right=sum(row['recalled'] for row in report['per_speed']),
        of=sum(row['indexed_excerpts'] for row in report['per_speed']),
        wrong=sum(row['wrong_answers'] for row in report['per_speed']),
        held_out=sum(1 for q in queries if q['held_out'] and any(d['confident'] for d in q['detections'])),
    )


def robust(report):
    if report is None:
        return None
    rows = report['rows']
    by = {}
    for row in rows:
        by[row['condition']] = by.get(row['condition'], 0) + row['confident']
    return dict(
        right=sum(row['confident'] for row in rows),
        of=sum(row['indexed'] for row in rows),
        wrong=sum(row['wrong_confident'] for row in rows),
        held_out=sum(1 for q in report['queries'] if q['held_out'] and (q['confident'] or q['wrong_confident'])),
        by_condition=by,
    )


def mixes(report):
    if report is None:
        return None
    plays = [p for m in report['mixes'] for p in m['score']['plays']]
    indexed = [p for p in plays if not p['truth']['held_out']]
    return dict(
        right=sum(1 for p in indexed if p['level'] == 'confident'),
        possible=sum(1 for p in indexed if p['level'] == 'possible'),
        of=len(indexed),
        wrong=sum(len(m['score']['wrong_confident']) for m in report['mixes']),
        held_out=sum(1 for p in plays if p['truth']['held_out'] and p['level'] == 'confident'),
    )


def seconds(report):
    if report is None:
        return None
    total = {}
    for mix in report:
        for key, value in mix['score']['seconds'].items():
            total[key] = total.get(key, 0) + value
    played = sum(total.get(key, 0) for key in ('correct', 'possible', 'unlabelled', 'unlabelled_in_margin', 'mislabelled'))
    return dict(right=total.get('correct', 0), of=played)


def scan(report):
    """Identified of referenced and wrong, from an invariant or a ladder scan report."""
    if report is None:
        return None
    score = report.get('score', report)
    return dict(right=score['identified'], of=score['referenced'], wrong=score['wrong'])


def shared(report):
    """Per index: queries, with a related version confident, flagged (related or other)."""
    if report is None:
        return None
    out = {}
    for q in report['results']:
        row = out.setdefault(q['index'], dict(queries=0, related=0, flagged=0, played=0))
        row['queries'] += 1
        dets = q['detections']
        row['related'] += any(d['role'] == 'related' and d['level'] == 'confident' for d in dets)
        row['flagged'] += any(d['role'] in ('related', 'other') and d['level'] == 'confident' for d in dets)
        row['played'] += any(d['role'] == 'played' and d['level'] == 'confident' for d in dets)
    return out


def invariant_panels(work, profile):
    r = reports_dir(work, profile)
    j = lambda name: load(os.path.join(r, name))
    return dict(
        sweep_2026=sweep(j('sweep-seed-2026.json')),
        sweeps=[sweep(j(f'sweep-seed-{seed}.json')) for seed in (2027, 2028, 2029)],
        half_bin=sweep(j('sweep-seed-2026-half-bin.json')),
        key_lock=sweep(j('sweep-seed-2026-key-lock.json')),
        robust=robust(j('robust-seed-2026.json')),
        mixes=mixes(j('mixes-seed-2026.json')),
        seconds=seconds(load(os.path.join(seconds_dir(work, profile), 'mixes-seed-2026.json'))),
        scans=[scan(j(f'scan-{name}.json')) for name in SCANS],
        leave_outs=[scan(j(f'scan-stakka-skynet-knowledge-leave-out-{n}-seed-2026.json')) for n in (3, 11)],
        shared=[shared(j(f'library-other/{SHARED[p]}.json')) for p in ('1', '2')],
    )


def ladder_panels(ladder, regress):
    j = lambda name: load(os.path.join(ladder, 'reports', name))
    g = lambda name: load(os.path.join(regress, name))
    return dict(
        sweep_2026=sweep(g('sweep-seed-2026.json')),
        sweeps=[sweep(j(f'sweep-seed-{seed}.json')) for seed in (2027, 2028, 2029)],
        half_bin=sweep(j('sweep-seed-2026-half-bin.json')),
        key_lock=sweep(j('sweep-seed-2026-key-lock.json')),
        robust=robust(j('robust-seed-2026.json')),
        mixes=mixes(j('mixes-seed-2026.json')),
        seconds=seconds(load(os.path.join(ladder, 'seconds', 'mixes-seed-2026.json'))),
        scans=[scan(g(f'scan-{name}.json')) for name in SCANS],
        leave_outs=[scan(g(f'scan-stakka-skynet-knowledge-leave-out-{n}-seed-2026.json')) for n in (3, 11)],
        shared=[shared(j(f'library-other/{SHARED[p]}.json')) for p in ('1', '2')],
    )


def total(parts, key):
    present = [p for p in parts if p is not None]
    return sum(p[key] for p in present) if len(present) == len(parts) else None


def headline(panels):
    """Confident right answers on the panels with exact truth; confident wrong
    answers on them (wrong detections, held-out queries included, as each
    report counts them; the shared panels' versions are the third figure);
    queries naming a related version with the played file left out."""
    exact = [panels['sweep_2026'], *panels['sweeps'], panels['half_bin'], panels['key_lock'],
             panels['robust'], panels['mixes'], *panels['scans']]
    right = total(exact, 'right')
    wrong_parts = [panels['sweep_2026'], *panels['sweeps'], panels['half_bin'], panels['key_lock'],
                   panels['robust'], panels['mixes']]
    wrong = total(wrong_parts, 'wrong')
    scans_wrong = total(panels['scans'], 'wrong')
    shared_left = [s.get('played left out') if s else None for s in panels['shared']]
    related = total(shared_left, 'related')
    queries = total(shared_left, 'queries')
    return dict(right=right, wrong=None if None in (wrong, scans_wrong) else wrong + scans_wrong,
                related=related, related_of=queries)


def cell(value, of=None):
    if value is None:
        return '-'
    if isinstance(value, float):
        return f'{value:.1%}'
    return f'{value:,}' if of is None else f'{value:,} of {of:,}'


def rows(panels):
    p = panels
    out = []
    add = lambda name, value: out.append((name, value))
    s = p['sweep_2026']
    add('Sweep 2026 (calibration): right; wrong; held-out confident',
        s and f"{s['right']} of {s['of']}; {s['wrong']}; {s['held_out']}")
    sw = p['sweeps']
    add('Sweeps 2027-2029: right; wrong; held-out confident',
        None if None in sw else f"{sum(x['right'] for x in sw):,} of {sum(x['of'] for x in sw):,}; "
        f"{sum(x['wrong'] for x in sw)}; {sum(x['held_out'] for x in sw)}")
    for key, name in (('half_bin', 'Half-bin speeds'), ('key_lock', 'Key lock')):
        x = p[key]
        add(f'{name}: right; wrong; held-out confident', x and f"{x['right']} of {x['of']}; {x['wrong']}; {x['held_out']}")
    r = p['robust']
    add('`robust`: confident of indexed; wrong; held-out confident', r and f"{r['right']:,} of {r['of']:,}; {r['wrong']}; {r['held_out']}")
    for condition in ('high-pass-1khz', 'broadcast', 'blend-0db', 'telephone', 'echo', 'pitch-ride-2pct', 'needle-skip-2s'):
        add(f'`robust`, {condition}', r and r['by_condition'].get(condition))
    m = p['mixes']
    add('Mixes: plays confident; possible; wrong; held-out plays confident', m and f"{m['right']} of {m['of']}; {m['possible']}; {m['wrong']}; {m['held_out']}")
    sec = p['seconds']
    add('Mixes: seconds labelled right', sec and f"{sec['right']:,} of {sec['of']:,} ({sec['right'] / max(sec['of'], 1):.1%})")
    for name, x in zip(SCANS, p['scans']):
        add(f'Scan {name}: identified; wrong', x and f"{x['right']}/{x['of']}; {x['wrong']}")
    for n, x in zip((3, 11), p['leave_outs']):
        add(f'Stakka leave-out {n}: identified; wrong', x and f"{x['right']}/{x['of']}; {x['wrong']}")
    for number, x in zip(('1', '2'), p['shared']):
        for index in ('everything', 'played left out', 'source left out'):
            row = x and x.get(index)
            add(f'Shared {number}, {index}: related confident; flagged; played confident',
                row and f"{row['related']}; {row['flagged']}; {row['played']} of {row['queries']}")
    h = headline(p)
    add('**Confident right, panels with exact truth**', cell(h['right']))
    add('**Confident wrong answers, panels with exact truth**', cell(h['wrong']))
    add('**Queries naming a related version, played file left out**', cell(h['related'], h['related_of']))
    return out


def table(work, v0, ladder, regress):
    profile_file = os.path.join(work, 'profile.txt')
    profile = open(profile_file).read().strip() if os.path.exists(profile_file) else 'v0'
    rule = open(os.path.join(work, 'rule.txt')).read().strip() if os.path.exists(os.path.join(work, 'rule.txt')) else '-'
    build = open(os.path.join(work, 'build.txt')).read().split()[0][:12] if os.path.exists(os.path.join(work, 'build.txt')) else '-'
    v0_rule = open(os.path.join(v0, 'rule.txt')).read().strip() if os.path.exists(os.path.join(v0, 'rule.txt')) else '-'
    check_profile(work, profile)
    if os.path.isdir(v0):
        check_profile(v0, 'v0')
    columns = [(f'{profile} (rule {rule}; build {build})', rows(invariant_panels(work, profile))),
               (f'version 0 (rule {v0_rule}; {v0})', rows(invariant_panels(v0, 'v0')) if os.path.isdir(v0) else None),
               ('ladder (session 91; rule 240)', rows(ladder_panels(ladder, regress)))]
    names = [name for name, _ in columns[0][1]]
    print('| Panel | ' + ' | '.join(title for title, _ in columns) + ' |')
    print('|---|' + '--:|' * len(columns))
    for position, name in enumerate(names):
        cells = []
        for _, column in columns:
            value = column[position][1] if column else None
            cells.append('-' if value is None else str(value))
        print(f'| {name} | ' + ' | '.join(cells) + ' |')


def main(argv):
    if argv[:1] == ['--derive-rule']:
        hits, possible, note = derive_rule(open(argv[1]).read())
        if note:
            print(note, file=sys.stderr)
        print(f'{hits},{possible}')
        return 0
    if argv[:1] == ['--check-profile']:
        check_profile(argv[1], argv[2])
        return 0
    if argv[:1] == ['--reports']:
        print(reports_dir(argv[1], argv[2]))
        return 0
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    work = argv[0]
    options = dict(zip(argv[1::2], argv[2::2]))
    table(work, options.get('--v0', 'work/s93/p-v0'), options.get('--ladder', 'work/s91/w'),
          options.get('--regress', 'work/reports'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
