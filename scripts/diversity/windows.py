"""Within-fit support. Keep the two grids and their competing maxima separate."""
from collections import Counter, defaultdict
from math import floor


def runs(entries):
    """Enumerate all longest closed residual bands, in first-winner order."""
    ordered = sorted(entries)
    size = left = 0
    best = []
    for right, (d, _) in enumerate(ordered, 1):
        while d - ordered[left][0] > 2:
            left += 1
        if right - left > size:
            size = right - left
            best.clear()
        if right - left == size:
            best.append((left, right))
    return [[i for _, i in ordered[a:b]] for a, b in best] if size >= 3 else []


def describe(points):
    # One row per posting. Frequency levels are the anchor field in the hash.
    frames, anchors, targets, levels = zip(*points, strict=True)
    by_frame = Counter(frames)
    by_level = Counter(levels)
    pairs = set(zip(anchors, targets))
    n = len(points)
    return dict(n=n, frames=len(by_frame), anchors=len(set(anchors)), targets=len(set(targets)),
                pairs=len(pairs), repeat=n-len(pairs), reuse=len(pairs)-len(set(targets)),
                span=max(frames)-min(frames), levels=len(by_level),
                low=sum(k < 50 for k in levels), high=sum(k >= 100 for k in levels),
                frame_share=max(by_frame.values())/n, level_share=max(by_level.values())/n,
                frame_hhi=sum(x*x for x in by_frame.values())/(n*n))


def grid(raw, points, index, label, expected):
    by_window = defaultdict(list)
    for i, (frame, deviation) in enumerate(raw):
        by_window[max(0, floor((frame + index*312.5)/625))].append((deviation, i))
    winners = {}
    windows = []
    for w, entries in sorted(by_window.items()):
        candidates = runs(entries)
        if not candidates:
            continue
        winners[w] = frozenset(candidates[0])
        left = w*10 - index*5
        overlap = max(0, min(left+10, label[1])-max(left, label[0]))
        support = [describe([points[i] for i in ids]) for ids in candidates]
        windows.append(dict(w=w, exposure=overlap, ties=len(support),
                            alternatives=support[1:], **support[0]))
    if expected != winners:
        raise ValueError('winner identity')
    return windows


def passed(windows):
    return len(windows) >= 3 and sum(w['n'] for w in windows) >= 240


def annotate(segments, grids):
    """A window can decide its grid without deciding the file."""
    passing = [(s, i, g) for s, seg in enumerate(segments)
               for i, g in enumerate(seg[:grids]) if passed(g)]
    result = []
    for s, i, g in passing:
        total = sum(w['n'] for w in g)
        weakened = [w for w in g if w['frames'] > 1]
        for j, w in enumerate(g):
            needed = len(g) == 3 or total - w['n'] < 240
            alternatives = [w, *w['alternatives']]
            result.append(dict(**w, segment=s, grid=i, position=j, count=len(g), total=total,
                               weakest=w['n'] == min(t['n'] for t in g),
                               decisive=needed and len(passing) == 1, needed=needed,
                               min_frames=min(t['frames'] for t in alternatives),
                               max_frames=max(t['frames'] for t in alternatives),
                               grid_loss=not passed(weakened)))
    return result


def summarize(segments, grids):
    rows = annotate(segments, grids)
    if not rows:
        raise ValueError('missing pass')
    leads = [w for w in rows if not w['position']]
    changes = [w for w in rows if w['frames'] == 1]
    return dict(windows=rows, segments=len({w['segment'] for w in leads}), grids=len(leads),
                lost_grids=sum(w['grid_loss'] for w in leads),
                lost=all(w['grid_loss'] for w in leads),
                dropped=len(changes), removed=sum(w['n'] for w in changes),
                ties_any=any(w['ties'] > 1 for w in rows),
                tie_rescue=any(passed([w for w in rows if w['segment'] == lead['segment']
                                      and w['grid'] == lead['grid'] and w['max_frames'] >= 2])
                               for lead in leads),
                tie_robust=any(passed([w for w in rows if w['segment'] == lead['segment']
                                      and w['grid'] == lead['grid'] and w['min_frames'] >= 2])
                               for lead in leads))
