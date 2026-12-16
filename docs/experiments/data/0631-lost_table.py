#!/usr/bin/env python3
"""Session 121, step 1: lost reference event points by octave and cause
(`event-survival --lost-points`). Groups: whole-bin turntable speeds,
half-bin speeds, key lock, speed 1.00 on the grid, half a step off it.
Per octave: points, share lost, causes as shares of the lost, the
neighbour's lead, lost shares by the reference margin and by shape.
Standard library only. Usage: lost_table.py REPORT.json"""
import json, sys

r = json.load(open(sys.argv[1]))
OCT = ['110', '220', '440', '880', '1760']
CAUSES = ['moved_in_time', 'moved_in_frequency', 'moved_in_both', 'below_floor', 'neighbour_won', 'other']


def group(c):
    if c.get('start'):
        return c['start']
    if c.get('damage'):
        return c['damage']
    if c['key_lock']:
        return 'key-lock'
    frac = abs(c['bins_shifted']) % 1.0
    return 'half-bin' if abs(frac - 0.5) < 0.02 else 'whole-bin'


def add(a, b):
    for k, v in b.items():
        if isinstance(v, list):
            a[k] = [x + y for x, y in zip(a.get(k, [0] * len(v)), v)]
        else:
            a[k] = a.get(k, 0) + v


for p in r['profiles']:
    print('profile', p['profile'])
    groups = {}
    for c in p['conditions']:
        g = groups.setdefault(group(c), [dict() for _ in OCT])
        for o, l in enumerate(c['counts'].get('lost', [])):
            add(g[o], l)
    for name in ['whole-bin', 'half-bin', 'key-lock', 'on-grid', 'half-step']:
        if name not in groups:
            continue
        print(f'\n## {name}')
        print('| octave from Hz | points | lost | ' + ' | '.join(CAUSES) + ' | lead <1/1-3/3-6/6+ dB | further in time/freq | winner near | own fall <1/1-3/3-6/6+ dB |')
        print('|---' * (7 + len(CAUSES)) + '|')
        for o, l in enumerate(groups[name]):
            if not l:
                continue
            lost = max(l['lost'], 1)
            print(f"| {OCT[o]} | {l['points']} | {l['lost'] / max(l['points'], 1):.1%} | "
                  + ' | '.join(f"{l[c] / lost:.0%}" for c in CAUSES)
                  + ' | ' + '/'.join(f"{x / max(l['neighbour_won'], 1):.0%}" for x in l['neighbour_lead'])
                  + f" | {l['neighbour_further_in_time'] / max(l['neighbour_won'], 1):.0%}/{l['neighbour_further_in_frequency'] / max(l['neighbour_won'], 1):.0%} | "
                  + f"{l.get('neighbour_near', 0) / max(l['neighbour_won'], 1):.0%} | "
                  + '/'.join(f"{x / max(l['neighbour_won'], 1):.0%}" for x in l.get('neighbour_own_fall', [0, 0, 0, 0])) + ' |')
        print('\nlost share by reference margin (<1, 1-3, 3-6, 6+ dB; share of points in the class) and by shape (transient, tonal, both, neither)')
        for o, l in enumerate(groups[name]):
            if not l:
                continue
            m = ' '.join(f"{a / max(b, 1):.0%}({b / max(l['points'], 1):.0%})" for a, b in zip(l['margin_lost'], l['margin']))
            s = ' '.join(f"{a / max(b, 1):.0%}({b / max(l['points'], 1):.0%})" for a, b in zip(l['shape_lost'], l['shape']))
            print(f"  {OCT[o]:>5} Hz  margin {m}   shape {s}")
