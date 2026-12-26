"""Fabricated 1270 traces. No recordings or archives."""

from collections import Counter
import json
import unittest

import chain_evidence as e
import chain_model as m
import chain_score as s


def line(w, speed=1., hits=6, offset=0., playback='Turntable', asset='0.wav'):
    return m.Line(asset, w, playback, speed, offset, hits, 625.*w, 625.*w+100)


def trace(period=0):
    def event(tag, row):
        return tag.encode() + b' ' + json.dumps(row).encode()

    rows = [b'@query []']
    for p, speed in m.LADDER:
        rows.append(event('@rung', [p, speed]))
        rows.append(event('@points', [round(128/speed), 3, 5120000*period, 1, 2]))
        unit = speed == 1 and p == 'Turntable'
        if unit:
            for w in range(period, period+2):
                hits = [[i, 625*w+i, 625*(w-period)+i] for i in range(6)]
                rows.append(event('@post', [w, hits]))
            for w in range(period, period+2):
                rows.append(event('@raw', [0, w, -625*period, 6, 625*w, 625*w+5]))
        rows.append(event('@bins', [period, 1, 0, 2 if unit else 0]))
    rows.append(b'@proposed [0,1]')
    for w in range(period, period+2):
        rows.append(event('@candidate', ['0.wav', w, 'Turntable', 1., -625*period, 6, 625*w, 625*w+5]))
    return rows + [b'@selected [0,1]', b'@chain ["0.wav",[0,1]]', b'@end []']


class Model(unittest.TestCase):
    def test_clusters(self):
        hits = [(1, 100, 103), (2, 101, 102)]
        self.assertEqual(m.clusters(hits, 0, 'Turntable', 1), (2, []))
        best, lines = m.clusters(hits+[(3, 102, 104)], 0, 'Turntable', 1)
        self.assertEqual((best, lines[0].offset, lines[0].first, lines[0].last), (3, 2, 100, 102))

    def test_overlap_then_cap(self):
        hits = [(i, 0, x) for i, x in enumerate([0, 1, 2, 3]+[6]*3+[9]*3+[12]*3)]
        self.assertEqual([x.offset for x in m.clusters(hits, 2, 'KeyLocked', 1)[1]], [1, 6, 9])

    def test_predicate(self):
        first = line(0, hits=10)
        self.assertEqual(m.failures(first, line(1, offset=6.5)), [])
        self.assertEqual(m.failures(first, line(1, offset=6.51)), ['time'])
        self.assertEqual(m.failures(first, line(1, 1.008)), ['speed'])
        self.assertEqual(m.failures(first, line(2, hits=9)), ['weak_gap'])
        self.assertEqual(m.failures(first, line(3, hits=10)), [])
        self.assertEqual(m.failures(first, line(4, hits=10)), ['distance'])
        self.assertEqual(m.failures(line(0, 1.004), line(1, offset=-5)), ['time'])
        self.assertEqual(m.failures(first, line(1, 1.004, playback='KeyLocked')), [])

    def test_displaced_by_tie(self):
        raw = [line(0, .992), line(0), line(1)]
        kept = m.distinct(raw)[0]
        self.assertEqual(kept, [raw[0], raw[2]])
        self.assertEqual(s.barrier(raw, kept), 'distinct')
        self.assertEqual(s.barrier(kept, kept), 'unlinked')
        self.assertEqual(s.barrier(raw[:2], raw[:2]), 'single')
        self.assertEqual(s.barrier([], []), 'empty')
        self.assertEqual(m.distinct([raw[1], raw[0]])[0], [raw[1]])

    def test_reversed_tie_and_taken(self):
        result = m.discover([line(0, offset=-4), line(0, offset=4), line(1), line(1, offset=5)])
        self.assertEqual(result.ties, Counter(end=2, predecessor=1))
        self.assertEqual(result.proposed, [(1, 2)])
        with self.assertRaises(ValueError):
            m.verify(result.lines, [(0, 2)], [(0, 2)])

    def test_suppression(self):
        lines = [line(0), line(0, offset=100), line(1), line(1, offset=100)]
        self.assertEqual(m.discover(lines).selected, [(0, 2)])
        self.assertEqual(m.discover(lines).proposed, [(0, 2), (1, 3)])

    def test_neighbour_only(self):
        donor = [line(0, .992), line(1, 1.004, offset=-3)]
        receiver = [m.translate(line(0), 1)]
        swap = m.transplant(receiver, donor, 1)
        self.assertEqual(swap.proposed, [(0, 1)])
        self.assertEqual(swap.lines, receiver+[m.translate(donor[1], 1)])
        self.assertEqual(m.transplant(donor, receiver, -1).lines, donor[:1])
        self.assertEqual(sum(m.neighbour(v) for _, v in m.LADDER), 4)

    def test_unused_edge_changes_on_translation(self):
        raw = [line(0, .996, hits=8, offset=-500), line(0, .996, offset=-506.5000000000001),
               line(1, .996, offset=-500)]
        original = m.discover(raw)
        moved = m.discover([m.translate(x, 1) for x in raw])
        self.assertEqual(original.proposed, moved.proposed)
        self.assertNotEqual(s.graph(raw), s.graph(moved.lines))
        with self.assertRaisesRegex(ValueError, 'link graph'):
            s.check_translation(e.Evidence(original, {}, raw, {}, {}, []), 1)

    def test_trace_and_stable_pair(self):
        a, b = [e.parse(trace(i), True) for i in (0, 1)]
        s.check_translation(a, 1)
        counts = s.rungs(a, b)
        self.assertEqual((counts['unit/n'], counts['divides/n'], counts['remainder/n']), (2, 6, 74))
        self.assertEqual(counts['unit/posting_diff'], 0)
        self.assertEqual(s.diagnose(a, b)['swap/both'], 1)
        self.assertEqual(s.history(a, b, '0.wav')['chains_changed'], 0)

    def test_trace_mismatch(self):
        for tag in (b'@raw', b'@post', b'@candidate', b'@proposed', b'@selected', b'@rung'):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                e.parse([x for x in trace() if not x.startswith(tag)], True)
        with self.assertRaises(ValueError):
            list(e.groups(b'@query []\n'))

    def test_one_sided(self):
        a, b = [e.parse(trace(i), True) for i in (0, 1)]
        b.search = m.discover(b.raw[:1])
        b.raw = b.raw[:1]
        b.maxima.clear()
        counts = s.diagnose(a, b)
        self.assertEqual(counts['barrier/single'], 1)
        self.assertEqual(counts['counterpart/unit/below_three'], 2)
        self.assertEqual(counts['swap/loss'], 1)
        self.assertEqual(counts['both_directions'], 0)
        self.assertEqual(s.diagnose(b, a)['swap/gain'], 1)


if __name__ == '__main__':
    unittest.main()
