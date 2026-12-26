"""1300. Reconstruct STFT indices and discard whole winning runs on fixed fits."""
from collections import defaultdict
from math import floor

from study import mixing, require

RULES = ('B', 'L')


def frame(time, start, end, speed, locked, hop):
    """Undo speed.rs and hits_near, requiring an exact forward round trip."""
    origin = start / 8000 * 62.5
    scale = hop * speed / 128
    peak = round((time - origin) * speed / scale * 64) / 64
    centre = round(peak)
    size = 1024 if locked else floor(1024 / speed + .5)
    require(hop == floor(128 / speed + .5) and 0 <= centre
            and start + centre * hop + size <= end and abs(peak - centre) <= 31/64
            and origin + peak * scale / speed == time, 'invalid analysis frame')
    return centre


def lines(raw, centres, shift):
    times = [t for t, _ in raw]
    deviations = [d for _, d in raw]
    selected = mixing.wr.measure(times, deviations, shift, 625, 24)
    result = []
    hits = set()
    for window, ids in selected:
        hits.update(ids)
        result.append(dict(w=window, n=len(ids), frames=len({centres[i] for i in ids})))
    return result, hits


def passes(grid):
    return len(grid) >= 3 and sum(w['n'] for w in grid) >= 240


def retain(grid):
    require(all(1 <= w['frames'] <= w['n'] and w['n'] >= 3 for w in grid)
            and [w['w'] for w in grid] == sorted({w['w'] for w in grid}), 'bad winner')
    return [w for w in grid if w['frames'] >= 2]


def verify(d, samples):
    if 'fit' not in d:
        require(d['native'][0] < 10 and not d['L'] and not d['B'], 'unmeasured confidence')
        return []
    fit = d['fit']
    start, end = fit['slice']
    raw = fit['raw']
    require(0 <= start < end <= samples and all(abs(v) <= 24 for _, v in raw), 'fit geometry')
    centres = [frame(t, start, end, d['speed'], d['locked'], fit['hop']) for t, _ in raw]
    union = set()
    grids = []
    for field, offset in (('native', 0), ('shift', 312.5)):
        grid, ids = lines(raw, centres, offset)
        require([len(ids), len(grid)] == d[field], 'grid count')
        times = sorted(raw[i][0] for i in ids)
        span = [times[0]/62.5, times[-1]/62.5] if times else None
        if not offset:
            require(span == d['span'] and times == sorted(fit['first']), 'first winners')
        union.update(ids)
        grids.append((grid, span))
    first, second = (g for g, _ in grids)
    require([len(union), len(first)+len(second)] == d['union']
            and d['L'] == passes(first) and d['B'] == (passes(first) or passes(second)),
            'unfiltered confidence')
    return grids


def assess(segments, counts):
    """Segments for one file, each containing its own eligible grids."""
    surviving = False
    failed = 0
    for segment in segments:
        before = after = 0
        for grid in segment:
            kept = retain(grid)
            if not passes(grid):
                require(not passes(kept), 'new passing grid')
                continue
            before += 1
            counts['passing_grids'] += 1
            counts['windows_removed'] += len(grid) - len(kept)
            counts['hits_removed'] += sum(w['n'] for w in grid if w['frames'] == 1)
            if passes(kept):
                after += 1
                counts['weakened_pass'] += kept != grid
            else:
                why = ('hits' if len(kept) >= 3 else
                       'both' if sum(w['n'] for w in kept) < 240 else 'windows')
                counts['fail_' + why] += 1
        counts['passing_segments'] += bool(before)
        counts['both_grids'] += before == 2
        counts['other_grid'] += 0 < after < before
        failed += bool(before and not after)
        surviving |= bool(after)
    counts['file_other_segment'] += bool(failed and surviving)
    counts['file_loss'] += bool(failed and not surviving)
    return surviving


def events(rows, rule, main, counts):
    """Freeze the unfiltered event grouping within one selection and rule."""
    segments = defaultdict(list)
    spans = defaultdict(list)
    for d, grids in rows:
        eligible = grids[:1] if rule == 'L' else grids
        passing = [(g, span) for g, span in eligible if passes(g)]
        require(bool(passing) == d[rule], 'native report')
        if not passing:
            continue
        file = d['file']
        segments[file].append([g for g, _ in eligible])
        # 1080 contributes one interval per passing grid. 1173 contributes
        # one per detection, using the original first-grid span.
        segment = len(segments[file])
        if main:
            spans[file].extend((*s, segment, passes(retain(g))) for g, s in passing)
        else:
            spans[file].append((*d['span'], segment, any(passes(retain(g)) for g, _ in passing)))
    before, after = [], []
    for file in sorted(spans):
        groups = []
        for a, b, segment, remains in sorted(spans[file]):
            if groups and (a < groups[-1][1] or (main and a == groups[-1][1])):
                groups[-1][1] = max(groups[-1][1], b)
                groups[-1][2][segment] |= remains
            else:
                support = defaultdict(bool)
                support[segment] = remains
                groups.append([a, b, support])
        survives = any(any(g[2].values()) for g in groups)
        require(assess(segments[file], counts) == survives, 'group survival')
        for a, b, support in groups:
            remains = any(support.values())
            counts['event_other_segment'] += remains and not all(support.values())
            before.append([file, a, b])
            if remains:
                after.append([file, a, b])
    return before, after
