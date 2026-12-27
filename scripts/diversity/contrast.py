"""Descriptive comparisons, equally weighting supported error families."""
from collections import defaultdict
from statistics import mean, median

METRICS = ('n', 'frames', 'span', 'pairs', 'anchors', 'targets', 'levels',
           'frame_share', 'frame_hhi', 'level_share', 'reuse', 'repeat')
MATCHES = ('all', 'same_query', 'counts', 'matched', 'exact', 'within', 'weakest', 'short')


def query(r):
    return tuple(r[k] for k in ('block', 'side', 'join', 'onset', 'period', 'phase'))


def focus(r, weakest=False):
    candidates = [w for w in r['windows'] if w['decisive'] and w['count'] == 3]
    if not candidates:
        return None
    return min(candidates, key=lambda w: w['n'] if weakest else w['position'])


def compatible(case, control, how):
    if how == 'all':
        return True
    if how == 'same_query':
        return query(case) == query(control)
    a, b = [focus(r, how == 'weakest') for r in (case, control)]
    if not (a['grid'] == b['grid'] and a['position'] == b['position'] and a['n'] == b['n']):
        return False
    if how == 'counts':
        return True
    if how == 'within' and case['block'] != control['block']:
        return False
    if how == 'exact' and a['total'] != b['total']:
        return False
    if how == 'short' and max(a['exposure'], b['exposure']) > 1:
        return False
    def coverage(row):
        return [(w['w'] - row['period'], w['exposure']) for w in row['windows']]

    return (case['onset'] == control['onset']
            and all(i == j and abs(x-y) <= .01 for (i, x), (j, y) in
                    zip(coverage(case), coverage(control), strict=True))
            and 10*abs(a['total'] - b['total']) <= a['total'])


def compare(cases, controls, how):
    groups = defaultdict(list)
    for case in cases:
        for control in controls:
            if compatible(case, control, how):
                groups[case['block'], query(case), case['file']].append((case, control))
    weakest = how == 'weakest'
    pairs = [(focus(a, weakest), focus(b, weakest), a['block'], b['block'], query(b), key)
             for key, group in groups.items() for a, b in group]
    blocks = {x for p in pairs for x in p[2:4]}
    result = dict(eligible=len(cases), supported=len(groups), comparisons=len(pairs),
                  controls=len({p[4] for p in pairs}), families=len({p[2] for p in pairs}),
                  control_families=len({p[3] for p in pairs}))
    if pairs:
        def score(metric, omit=None, bound=None):
            per_case = defaultdict(list)
            for a, b, x, y, _, key in pairs:
                if omit in (x, y):
                    continue
                left, right = a[metric], b[metric]
                if bound:
                    left, right = a[bound[0]], b[bound[1]]
                per_case[key].append((left < right) + .5*(left == right))
            by_block = defaultdict(list)
            for k, values in per_case.items():
                by_block[k[0]].append(mean(values))
            if by_block:
                return mean(mean(v) for v in by_block.values())

        for metric in METRICS:
            deletions = [score(metric, block) for block in sorted(blocks)]
            valid = [v for v in deletions if v is not None]
            result[metric] = dict(concordance=score(metric), minimum=min(valid, default=None),
                                  maximum=max(valid, default=None), empty=len(blocks)-len(valid))
        def bounds(omit=None):
            return [score('frames', omit, order) for order in
                    [('max_frames', 'min_frames'), ('min_frames', 'max_frames')]]

        result['tie_bounds'] = bounds()
        result['deletions'] = []
        for block in sorted(blocks):
            kept = {key for _, _, x, y, _, key in pairs if block not in (x, y)}
            result['deletions'].append(dict(supported=len(kept), families=len({k[0] for k in kept}),
                                            tie_bounds=bounds(block)))
    return result


def stable(result):
    for method in ('matched', 'exact', 'within', 'weakest'):
        cell = result[method]
        if cell['families'] < 3 or 2*cell['supported'] < cell['eligible']:
            return False
        for row in [cell, *cell['deletions']]:
            if not row['supported'] or row['tie_bounds'][0] <= .5:
                return False
    return True


def cohorts(calls):
    for rule in ('shifted', 'default'):
        for phase in (0, 64):
            rows = [r for r in calls if r['rule'] == rule and r['phase'] == phase
                    and r['arm'] == 'present' and r['side'] == 'before' and focus(r)]
            for added in (False, True):
                cases = [r for r in rows if r['file'] in 'bc' and r['added'] == added]
                controls = [r for r in rows if r['file'] == 'a' and (added or not r['added'])]
                key = f'{rule}/{phase}/' + ('new' if added else 'prior')
                yield key, cases, controls


def contrasts(calls):
    result = {}
    for key, cases, controls in cohorts(calls):
        result[key] = {m: compare(cases, controls, m) for m in MATCHES}
        result[key]['stable'] = stable(result[key])
    return result


def distribution(rows):
    if not rows:
        return dict(n=0)
    return dict(n=len(rows), single=sum(w['frames'] == 1 for w in rows),
                tied=sum(w['ties'] > 1 for w in rows),
                different=sum(w['min_frames'] != w['max_frames'] for w in rows),
                levels=[sum(w['low'] for w in rows), sum(w['n']-w['low']-w['high'] for w in rows),
                        sum(w['high'] for w in rows)],
                summary={k: [min(a), median(a), max(a)] for k in METRICS
                         for a in [[w[k] for w in rows]]})


def table(rows):
    windows = [w for r in rows for w in r['windows']]
    falls = [w for w in windows if w['frames'] == 1]
    result = dict(calls=len(rows), blocks=len({r['block'] for r in rows}),
                  loss_blocks=len({r['block'] for r in rows if r['lost']}),
                  other=sum(0 < r['lost_grids'] < r['grids'] for r in rows),
                  possible_loss=sum(not r['tie_robust'] for r in rows),
                  certain_loss=sum(not r['tie_rescue'] for r in rows),
                  weakened=sum(w['position'] == 0 and not w['grid_loss'] and any(
                      v['frames'] == 1 and (w['grid'], w['segment']) == (v['grid'], v['segment'])
                      for v in r['windows']) for r in rows for w in r['windows']),
                  decisive=distribution([w for w in windows if w['decisive']]),
                  short=distribution([w for w in windows if w['decisive'] and w['exposure'] <= 1]),
                  first=distribution([focus(r) for r in rows if focus(r)]),
                  weak=distribution([focus(r, True) for r in rows if focus(r)]),
                  dropped_windows=distribution(falls),
                  all_windows=distribution(windows))
    for k in ('segments', 'grids', 'dropped', 'removed', 'lost_grids', 'lost',
              'ties_any', 'crossing_loss', 'changed', 'vectors', 'ambiguous'):
        result[k] = sum(r.get(k) or 0 for r in rows)
    losses = defaultdict(int)
    for r in rows:
        losses[r['block']] += r['lost']
    result['loss_after_deletion'] = [result['lost'] - max(losses.values()),
                                     result['lost'] - min(losses.values())]
    return result


def tables(signals, music):
    groups = defaultdict(list)
    for r in signals:
        kind = r['side']
        if kind in ('before', 'after'):
            kind = 'source' if r['file'] == 'a' else 'error'
        key = '/'.join([r['rule'], str(r['phase']), r['arm'], kind,
                        'new' if r['added'] else 'prior'])
        groups[key].append(r)
        if kind == 'error':
            groups[key + ('/lost' if r['lost'] else '/kept')].append(r)
    for r in music:
        key = 'music/' + r['rule'] + '/'
        if r['gain'] != 'pair':
            groups[key + 'ordinary'].append(r)
        groups[key + r['gain']].append(r)
        if r['lost']:
            groups[key + 'lost'].append(r)
        if r['gain'] in ('complete', 'reach'):
            groups[key + r['gain'] + '/' + str(r['duration'])].append(r)
    return {key: table(rows) for key, rows in groups.items()}
