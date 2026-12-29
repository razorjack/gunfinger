"""Invented observations only."""
from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from audit import recount
from capture import detection, searches
from evaluate import evaluate, stages
from intake import capacity, inv
from nominate import Line, crop, nominate, primary, run


def line(i, windows=(0, 1, 2), hits=300, file=None, **changes):
    base = Line(i if file is None else file, i, hits,
                'Confident' if hits >= 240 and len(windows) >= 3 else 'Possible' if hits >= 60 else 'Weak',
                frozenset(windows), True, 1., 0., 800000)
    return replace(base, **changes)


def observed(lines, samples=800000):
    picks = {str(k): v for k, v in nominate(lines, samples).items()}
    rows = [vars(d) for d in lines]
    if picks != recount(rows, samples):
        raise ValueError('recount')
    return dict(lines=rows, nominations=picks, members=list('abcd'))


class Tests(unittest.TestCase):
    def test_endpoints_are_not_coverage(self):
        self.assertIsNone(observed([line(0), line(1, (0, 2, 4))])['nominations']['0'])

    def test_two_lines_cannot_form_one_run(self):
        lines = [line(0), line(1, (0, 3)), line(2, (1, 4), file=1)]
        self.assertIsNone(observed(lines)['nominations']['0'])

    def test_same_file_and_weak_lines(self):
        lines = [line(0), line(1, file=0), line(2, hits=59), line(3, (0, 1), hits=60)]
        self.assertEqual(observed(lines)['nominations']['0']['order'], 3)

    def test_earliest_longest(self):
        self.assertEqual(run([0, 2, 3, 5, 6]), (2, 2))

    def test_no_fallback(self):
        lines = [line(0), line(1, coupled=False), line(2, (0, 1), hits=900)]
        pick = observed(lines)['nominations']['0']
        self.assertFalse(pick['coupled'])
        self.assertEqual(pick['order'], 1)

    def test_ties(self):
        c = line(0, (0, 1, 2, 3))
        lines = [c, line(1, (1, 2), file=2), line(2, (0, 1), file=1)]
        self.assertEqual(observed(lines)['nominations']['0']['order'], 2)
        lines.append(line(3, (0, 1), file=1))
        self.assertEqual(observed(lines)['nominations']['0']['ties'], [True] * 4)
        lines[1] = replace(lines[1], hits=301)
        self.assertEqual(observed(lines)['nominations']['0']['order'], 1)

    def test_file_ordinal(self):
        self.assertEqual(observed([line(0), line(1, file=2), line(2, file=1)])
                         ['nominations']['0']['order'], 2)

    def test_crop(self):
        self.assertEqual(crop(line(0), line(1), 122880, 2, 0), (0, 480))
        self.assertEqual(crop(line(0), line(1), 122879, 2, 0), (0, 479))
        self.assertEqual(crop(line(0), line(1), 400000, 5, 0), (0, 960))
        self.assertEqual(crop(line(0, offset=-16000), line(1, speed=2, duration=256000), 160000, 2, 0),
                         (16000, 437))

    def test_primary_before_nomination(self):
        lines = [line(0, (1, 2, 3)), line(1, file=0)]
        self.assertEqual(primary(lines).order, 1)
        self.assertEqual(primary([lines[0], replace(lines[1], hits=299)]).order, 0)

    def test_copy_can_displace_intended_file(self):
        obs = observed([line(0), line(1), line(2, hits=400)])
        counts = stages(obs, 'a', 'b', dict(a='a', b='b', c='a'))
        self.assertEqual((counts['displaced_self_copy'], counts['adequate']), (1, 0))

    def test_missing_source(self):
        obs = observed([line(0), line(1)])
        recs = dict(a='a', b='b', x='x')
        self.assertEqual(stages(obs, 'x', 'a', recs), {'search': 1})
        self.assertEqual(stages(obs, 'a', 'x', recs)['other'], 1)

    def test_incomplete_trace(self):
        row = 'D 0 Turntable Fitted Possible 1 60 [1.0,0,1,0,1] Detection x'
        with self.assertRaises(ValueError):
            detection(row, {'Detection x': (0, [(0, [0] * 59)])}, 0, [1])

    def test_displacement_requires_comparison_with_the_intended_file(self):
        recs = dict(a='a', b='b', c='c', d='d')
        obs = observed([line(0), line(1, (0, 1), hits=500), line(2), line(3, hits=400)])
        counts = stages(obs, 'a', 'b', recs)
        self.assertEqual((counts['tie0'], counts['lost_on_run'], counts['lost_on_hits']), (1, 1, 0))
        self.assertEqual(stages(obs, 'a', 'c', recs)['lost_on_hits'], 1)

    def test_trace_intercept_preserves_exact_step_boundary(self):
        # A round trip through seconds shifts sample 2007 one sample to the right.
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            windows = [(i, [i * 625] * 80) for i in range(3)]
            trace = ['S 82 lines-chains-v3 rate=8000 hop=128', 'K Some(2)', 'I 4',
                     'A x 800000', 'A y 800000', 'Q cue 124887']
            for i, offset in enumerate((-2007, 0)):
                trace.append(f'F_samples Detection {i} | {offset} | {windows}')
                trace.append(f'D {i} Turntable Fitted Confident 3 240 [1.0,0,1,0,1] Detection {i}')
            (root / 'trace.txt').write_text('\n'.join(trace + ['E']))
            (_, _, _, _, samples, lines), = searches(root)
            pick = observed(lines, samples)['nominations']['0']
            self.assertEqual((pick['first'], pick['steps']), (2007, 480))

    def test_integer_boundary(self):
        lines = [line(0, offset=-5123), line(1)]
        pick = observed(lines, 128003)['nominations']['0']
        self.assertEqual(pick['steps'], 480)

    def test_saved_observations(self):
        rows, directions, recs = [], [], {}
        for i in range(26):
            c, a = str(i), str(i ^ 1)
            recs[c] = c
            directions.append(['f', c, a, 0, 30])
        for i, (family, c, a, *_) in enumerate(directions):
            for arm in ('both', 'present'):
                rows.append(dict(query=f'{i}-cue', arm=arm, kind='cue', family=family,
                                 members=[c, a], truth=[c], relative=a))
        for j in range(410):
            rows.append(dict(rows[0], query=f'0-render{j}', kind=f'render{j}', arm='extra'))
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'design.json').write_text(json.dumps(dict(rows=rows, recs=recs,
                                                               directions=directions)))
            with (root / 'blind.jsonl').open('w') as out:
                batches = {}
                for case in rows:
                    batches.setdefault((case['arm'], tuple(case['members'])), []).append(case)
                for batch in batches.values():
                    for case in batch:
                        obs = observed([line(0), line(1)])
                        obs.update(members=case['members'], query=case['query'], samples=800000, cutoff=2)
                        print(json.dumps(obs, default=sorted), file=out)
            self.assertEqual(evaluate(root)['paired'], 52)

    def test_connected_copies(self):
        graph = inv.ledger.Clusters()
        graph.union('a', 'b')
        graph.union('b', 'c')
        rows = [dict(query='a', found='b'), dict(query='b', found='c')]
        counts = capacity(rows, {}, {'a': ['a', 'd']}, graph)
        self.assertEqual((counts['families'], counts['linked_multiple'],
                          counts['represented_multiple']), (1, 1, 0))


if __name__ == '__main__':
    unittest.main()
