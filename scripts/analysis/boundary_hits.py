"""1220. Reconstruct query coordinates and check the recorded winners of each fit."""

from collections import defaultdict
from dataclasses import dataclass, field
import json
from math import floor

from shared_signals import require, HZ

FPS = 62.5
HOP = 128
WIDTH = 625
PLAYBACK = {'Turntable': 'turntable', 'KeyLocked': 'key-locked'}


@dataclass(frozen=True)
class Point:
    index: int
    sample: float
    start: int
    end: int

    def crosses(self, edge):
        return self.start < edge < self.end


@dataclass(frozen=True)
class Hit:
    anchor: Point
    target: Point
    frame: float
    deviation: float


@dataclass
class Fit:
    start: int
    end: int
    speed: float
    pivot: float
    reference: float
    shift: float
    playback: str
    hop: int
    hits: list = field(default_factory=list)
    lines: dict = field(default_factory=dict)

    def __post_init__(self):
        require(0 <= self.start < self.end <= 36*HZ and self.shift == 0
                and self.playback in PLAYBACK and self.speed > 0
                and self.hop == floor(HOP/self.speed + .5), 'fit geometry')

    def point(self, index, scaled):
        # Undo speed.rs's frame scale before recovering the integer STFT index.
        scale = self.hop * self.speed / HOP
        peak = round(scaled / scale * 64) / 64
        frame = round(peak)
        require(peak * scale == scaled and abs(peak - frame) <= 31/64, 'peak interpolation')
        start = self.start + frame * self.hop
        size = 1024 if self.playback == 'KeyLocked' else floor(1024/self.speed + .5)
        require(self.start <= start <= self.end - size, 'frame outside analysis')
        return Point(index, self.start + peak * self.hop, start, start + size)

    def add(self, i, a, t, anchor, target, code, posting, frame, deviation, window):
        require(i == len(self.hits) and 0 <= a < t and 1 <= (code & 63) ==
                floor(target - anchor + .5), 'pair identity')
        require(frame == self.start / HZ * FPS + anchor / self.speed
                and window == int(frame / WIDTH), 'query frame')
        require(deviation == posting - (self.reference + self.speed * (frame - self.pivot))
                and abs(deviation) <= 24, 'posting residual')
        self.hits.append(Hit(self.point(a, anchor), self.point(t, target), frame, deviation))

    def select(self, grid, exclude=None):
        bins = defaultdict(list)
        for i, hit in enumerate(self.hits):
            if exclude is None or not hit.anchor.crosses(exclude):
                bins[int((hit.frame + grid * WIDTH/2) / WIDTH)].append(i)
        return {w: run for w, ids in sorted(bins.items())
                if len(run := densest(self.hits, ids)) >= 3}

    def verify(self, measured, shifted):
        first = self.select(0)
        require([[w, len(ids)] for w, ids in first.items()] == measured, 'native measurement')
        expected = {(g, w): ids for g in range(2 if shifted else 0)
                    for w, ids in self.select(g).items()}
        require(expected == self.lines, 'winning IDs')
        self.first = first
        self.second = {w: ids for (g, w), ids in self.lines.items() if g == 1}

    def segment(self, kept, shifted):
        start, end, left, right, speed, windows, hits = kept
        times = [self.hits[i].frame for i in entries(self.first)]
        require((windows, hits) == totals(self.first) and self.speed == speed and times
                and start == min(times)/FPS and end == max(times)/FPS, 'surviving fit')
        seg = dict(start_seconds=start, end_seconds=end, track_start_seconds=left,
                   track_end_seconds=right, speed=speed, playback=PLAYBACK[self.playback],
                   windows=windows, hits=hits)
        if shifted:
            n, count = totals(self.second)
            seg['overlapping'] = dict(windows=windows + n, shifted_windows=n, shifted_hits=count,
                                      hits=len(entries(self.first) | entries(self.second)))
        if passes(self.first) or passes(self.second):
            return dict(seg, confidence='confident')
        if hits >= 60:
            return dict(seg, confidence='possible')
        return None


def densest(hits, ids):
    # Equal deviations enter or leave as a block. Keep the first maximum.
    ordered = sorted(ids, key=lambda i: hits[i].deviation)
    best = size = end = 0
    for start, i in enumerate(ordered):
        while end < len(ordered) and hits[ordered[end]].deviation - hits[i].deviation <= 2:
            end += 1
        if end - start > size:
            best, size = start, end - start
    return frozenset(ordered[best:best + size])


def entries(lines):
    return frozenset().union(*lines.values())


def totals(lines):
    return len(lines), sum(map(len, lines.values()))


def passes(lines):
    windows, hits = totals(lines)
    return windows >= 3 and hits >= 240


def bind(kept, plays):
    # The report expands exact same-audio groups. Each asset must supply its own fit.
    groups = defaultdict(list)
    for name, seg, fit in kept:
        groups[name].append((seg, fit))
    for group in groups.values():
        group.sort(key=lambda pair: pair[0]['start_seconds'])
    result = defaultdict(list)
    for play in plays:
        for name in [play['asset'], *play['same_audio']]:
            for seg in play['segments']:
                require(groups[name], 'missing surviving fit')
                expected, fit = groups[name].pop(0)
                require(expected == seg, 'reported segment differs')
                result[name].append(fit)
    require(not any(groups.values()), 'unreported survivor')
    return result


def events(raw):
    for line in raw.splitlines():
        if line.startswith(b'@'):
            tag, values = line.split(b' ', 1)
            yield tag.decode(), json.loads(values)


def query(stream, path, shifted, plays, stats):
    require(next(stream) == ('@query', [str(path), shifted]), 'query order')
    fits = {}
    kept = []
    tag, values = next(stream)
    while tag == '@chain':
        name, chain = values
        key = name, tuple(chain)
        require(chain and key not in fits, 'duplicate fit')
        tag, values = next(stream)
        require(tag == '@fit', 'missing fit')
        fit = Fit(*values)
        tag, values = next(stream)
        while tag == '@hit':
            fit.add(*values)
            tag, values = next(stream)
        while tag == '@line':
            grid, window, ids = values
            require((grid, window) not in fit.lines and len(set(ids)) == len(ids), 'repeated IDs')
            fit.lines[grid, window] = frozenset(ids)
            tag, values = next(stream)
        require(tag == '@measured', 'missing measurement')
        fit.verify(values, shifted)
        fits[key] = fit
        stats['fits'] += 1
        stats['hits'] += len(fit.hits)
        stats['empty'] += not fit.first
        tag, values = next(stream)
    while tag == '@keep':
        name, chain, *fields = values
        fit = fits.pop((name, tuple(chain)))
        segment = fit.segment(fields, shifted)
        if segment:
            kept.append((name, segment, fit))
        else:
            stats['weak'] += 1
        tag, values = next(stream)
    require((tag, values) == ('@end', []), 'incomplete search')
    stats['suppressed'] += sum(bool(f.first) for f in fits.values())
    stats['reported'] += len(kept)
    return bind(kept, plays)
