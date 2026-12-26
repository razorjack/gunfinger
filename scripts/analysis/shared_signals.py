"""1150. Matched, non-musical shared passages at the ladder's sample rate."""

import hashlib
import io
import math
import sys
import wave
from array import array
from itertools import product

HZ = 8000
SECONDS = 84
START = {'a': 36 * HZ, 'b': 40 * HZ + 4000, 'c': 44 * HZ + 6016}
SHARED = 30 * HZ
SPLITS = {'calibration': range(192000, 192024), 'reserve': range(192100, 192124)}
BANDS = ((220, 3500), (200, 1900), (1650, 3600))
KINDS = ('before', 'after', 'identical', 'private', 'negative')
JOINS = ('cut', 'fade', 'blend')
ONSETS = (125 * 128, 437 * 128)
SINE = tuple(round(10000 * math.sin(math.tau * i / 4096)) for i in range(4096))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def signal(seed, role, seconds):
    """Two independent, short linear chirps per pulse. Integer phase in cycles / HZ."""
    lo, hi = BANDS[seed % len(BANDS)]
    n = HZ * seconds
    samples = array('h', [0]) * n
    key = f'1150/{seed}/{role}'.encode()
    random = iter(hashlib.shake_256(key).digest((n // 320 + 1) * 13))
    start = 0
    while start < n:
        width = 320 + next(random)
        for _ in range(2):
            frequency = lo + (256 * next(random) + next(random)) % (hi - lo)
            change = next(random) - 128
            phase = next(random) * HZ // 256
            amplitude = 128 + next(random) // 2
            for i in range(min(width, n - start)):
                envelope = min(i + 1, width - i)
                value = SINE[phase * 4096 // HZ] * amplitude * envelope
                samples[start + i] += value // (128 * width)
                phase = (phase + frequency + change * i // width) % HZ
        start += width
    return samples


def references(seed):
    files = {role: signal(seed, role, SECONDS) for role in 'abcd'}
    start = START['a']
    common = files['a'][start:start + SHARED]
    for role in 'bc':
        pos = START[role]
        files[role][pos:pos + SHARED] = common
    return files


def design():
    for length, kind, join, onset in product((15, 24), KINDS, JOINS, ONSETS):
        unique = {15: 3, 24: 6}[length] * HZ
        start = dict(before=START['a'] - unique,
                     after=START['a'] + SHARED - length * HZ + unique,
                     identical=START['a'], private=2 * HZ, negative=2 * HZ)[kind]
        left = max(start, START['a'])
        right = min(start + length * HZ, START['a'] + SHARED)
        yield dict(key=f'{kind}-{length}-{join}-{onset}', length=length, kind=kind,
                   join=join, onset=onset, source='n' if kind == 'negative' else 'a',
                   start=start, shared_start=onset + left - start if right > left else None,
                   shared_samples=max(0, right - left))


def render(clip, bed, join):
    if join == 'cut':
        return clip
    result = clip[:]
    ramp = 3 * HZ
    for i in range(ramp):
        for j in (i, len(clip) - 1 - i):
            other = bed[j] if join == 'blend' else 0
            result[j] = (clip[j] * i + other * (ramp - i)) // ramp
    return result


def wav(samples):
    if sys.byteorder == 'big':
        samples = samples[:]
        samples.byteswap()
    buffer = io.BytesIO()
    with wave.open(buffer, 'wb') as out:
        out.setparams((1, 2, HZ, 0, 'NONE', ''))
        out.writeframes(samples.tobytes())
    return buffer.getvalue()


def fixtures(seed):
    files = references(seed)
    for role, samples in files.items():
        yield f'present/{role}.wav', wav(samples)
        if role != 'a':
            yield f'missing/{role}.wav', wav(samples)
    files['n'] = signal(seed, 'n', 26)
    bed = signal(seed, 'bed', 24)
    for q in design():
        start, size, onset = q['start'], q['length'] * HZ, q['onset']
        source = files[q['source']][start:start + size]
        clip = render(source, bed, q['join'])
        require(len(clip) == size, 'short source')
        if q['shared_samples']:
            lo = q['shared_start'] - onset
            hi = lo + q['shared_samples']
            for role in 'bc':
                pos = START[role] + start - START['a']
                other = render(files[role][pos:pos + size], bed, q['join'])
                require(clip[lo:hi] == other[lo:hi], 'shared samples differ')
                require((clip == other) == (q['kind'] == 'identical'), 'wrong ambiguity')
        silence = array('h', [0]) * (8 * HZ)
        yield f"queries/{q['key']}.wav", wav(silence[:onset] + clip + silence[onset:])
