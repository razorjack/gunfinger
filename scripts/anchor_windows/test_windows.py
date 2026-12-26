"""Only fabricated inputs. Run after building the scratch release executable."""
import json
from pathlib import Path
import random
import subprocess
import tempfile
import unittest
import wave

from collect import S, verify_members
BINARY = S / 'probe'
from stages import compare, emitted, survivors
from tally import changes, events, historical, outcome, timing


class Windows(unittest.TestCase):
    def test_suppression(self):
        rows = [[0, 0., 10., 1., 50], [1, 5., 15., 1.004, 40], [2, 5., 15., 1.008, 40],
                [3, 5., 15., 1., 39], [4, 10., 20., 1., 38]]
        self.assertEqual(survivors(rows, [0,0,0,1,0]), [0,2,3,4])
        with self.assertRaises(ValueError):
            survivors(rows[::-1], [0,0,0,1,0])

    def test_identical_delay(self):
        row = timing(({'a'},{'a'},True,True), ({'b'},{'a'},False,True), True)
        self.assertFalse(row['base_source'])
        self.assertTrue(row['resolved_any'])

    def test_unexpected_before_digest(self):
        with self.assertRaisesRegex(ValueError, 'membership'):
            verify_members(S, [S/'unknown'], {'missing': None}, False)

    def test_release(self):
        with tempfile.TemporaryDirectory(dir=S) as directory:
            root = Path(directory)
            noise = random.Random(209).randbytes(8000*33*2)
            for sub in ('library', 'query'):
                (root / sub).mkdir()
                for i in range(1 if sub == 'library' else 3):
                    with wave.open(str(root / sub / f'{i}.wav'), 'wb') as audio:
                        audio.setparams((1, 2, 8000, 0, 'NONE', ''))
                        audio.writeframes(noise if i != 2 else bytes(len(noise)))
            def run(n):
                return subprocess.check_output([BINARY, root/'library', root/'query', str(n)])
            one = run(1)
            self.assertEqual(one, run(3))
            _, a, b, control = one.splitlines()
            self.assertEqual(json.loads(a)['rows'], json.loads(b)['rows'])
            counts, _, data = compare(json.loads(a)['rows'], 1)
            self.assertEqual(counts['rungs'], 82)
            for rows in data.values():
                for rule in ('B', 'L'):
                    self.assertTrue(events(rows, rule, True))
            empty, _, data = compare(json.loads(control)['rows'], 1)
            self.assertEqual(empty['anchors'], 0)
            self.assertFalse(any(data.values()))

    def test_unexplained_line(self):
        empty = [[[0]*5, [0]*5], [], [], []]
        rungs = [empty]*82
        rungs[0] = [empty[0], [], [], [[0, 1, False, .92, 0., 4, 625., 628.]]]
        with self.assertRaisesRegex(ValueError, 'outside moved'):
            emitted(rungs, 1)

    def test_extra_posting_not_extra_anchor(self):
        rungs = [[[[0]*5, [0]*5], [], [], []]]*82
        moved = [[2, 574.9, h, 1, 0, assets] for h, assets in [(3, [0,0]), (4, [])]]
        rungs[0] = [[[2,3,1,2,1],[1,2,1,2,1]], moved, [], []]
        counts, _, _ = emitted(rungs, 1)
        self.assertEqual([counts['moved_'+k] for k in ('anchors','pairs','posted','entries')],
                         [1,2,1,2])

    def test_restoration_and_new_delay_loss(self):
        row = timing((set(),{'a'},False,True,True,True,(False,)*3,'B'),
                     ({'a'},{'a'},True,True,True,True,(True,)*3,'B'))
        self.assertTrue(row['restored_chain'] and row['restored_name'] and row['resolved_source'])
        row = timing(({'a'},{'a'},True,True), ({'a'},set(),True,True))
        self.assertTrue(row['new_source'] and row['direct_loss'])
        self.assertFalse(row['one'])

    def test_co_report_swap_and_omission(self):
        a, b, c = [[k, 0., 1.] for k in 'abc']
        calls = dict(base=[a,b], direct=[a,c])
        row = changes(calls, {k: outcome(v, True, False) for k,v in calls.items()})
        self.assertEqual((row['add_wrong_pairs'],row['drop_wrong_pairs'],row['base_co']), (1,1,1))
        self.assertEqual(outcome([b], False, False)[0]['substitution'], 1)
        self.assertEqual(outcome([b], False, True)[0]['pairs'], 0)

    def test_duplicate_events_and_overlap(self):
        calls = dict(base=[[0,0,10]], direct=[[0,1,11],[0,11,12],[1,1,4]])
        row = changes(calls, {k: historical.outcome(v, 0, (0,10), {1}) for k,v in calls.items()})
        self.assertTrue(row['drop_clean'] and row['add_co'])
        self.assertEqual(row['add_wrong_events'], 2)
        self.assertEqual(row['direct_timing'], 1)
        x = historical.outcome([[0,0,2]], 0, (0,10), set())[0]
        self.assertTrue(x['any'] and not x['raw'])

    def test_event_rules(self):
        d = dict(B=True,L=False,file=0,span=[2,9])
        grid = [{'n': 80}]*3
        data = [(d, [([],None), (grid,[1,10])])]
        self.assertEqual(events(data,'B',True), [[0,1,10]])
        self.assertEqual(events(data,'B',False), [[0,2,9]])
        self.assertEqual(events(data,'L',True), [])
