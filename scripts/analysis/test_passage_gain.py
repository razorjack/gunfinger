"""Isolated examples for 1180. No historical inputs."""
from array import array
import os
import random
from pathlib import Path
import tempfile
import unittest

import passage_score as ps
from shared_signals import digest, wav


def row(file, hits=240, windows=3, shift=(0, 0), span=(1, 16)):
    native = [hits, windows]
    return dict(id=file, file=file, native=native, shift=list(shift), span=list(span),
                track=[0, 15], speed=1., locked=False, fitted=True,
                L=ps.passes(native), B=ps.passes(native) or ps.passes(shift))


def grid(left, right):
    def measurement(rows):
        return dict(rows=rows, kept=[r['id'] for r in rows], elapsed=.1)

    files = sorted({d['id'] for d in left+right})
    fits = [dict(id=i, file=i, speed=1., locked=False, slice=[0, 200000], pivot=[1.,2.]) for i in files]
    g = dict(fits=fits, ordinary=measurement(left), gain=measurement(right))
    ps.validate(g, 4, 280000)
    return g


def pair(left, right):
    return dict(first=grid(left, right), second=grid([], []), scale=.1, default=[.1,.2], samples=280000)


LABEL = dict(file=0, copies={1:'b', 2:'c'}, ambiguous=False)


class Study(unittest.TestCase):
    def test_wrong_role_swap_does_not_cancel(self):
        p = pair([row(0),row(1)], [row(0),row(2)])
        r = ps.compare(p, 'L', LABEL)
        for k in ('co>co','add_pairs','drop_pairs','add_role_c','drop_role_b','add_affected_before'):
            self.assertEqual(r[k], 1)
        self.assertEqual(r['newly_affected'], 0)

    def test_co_report_costs_a_clean_answer(self):
        p = pair([row(0), row(1,239)], [row(0), row(1)])
        r = ps.compare(p, 'B', LABEL)
        for k in ('source>co','drop_clean','add_wrong_hits'):
            self.assertEqual(r[k], 1)
        self.assertEqual(r['drop_raw'], 0)

    def test_recount_uses_original_span(self):
        p = pair([row(0,240,2)], [row(0,230,2,(240,3),(20,28))])
        self.assertEqual(ps.compare(p,'L',LABEL)['gain_raw'], 0)
        self.assertEqual(ps.compare(p,'B',LABEL)['add_raw'], 1)
        r = ps.compare(p,'B',dict(LABEL, onset=1))
        self.assertEqual((r['gain_timing'],r['add_pairs']), (1,1))

    def test_disjoint_survivor_does_not_explain_credit(self):
        p = pair([row(0, span=(20,28))], [row(0, span=(20,28))])
        p['second'] = grid([row(0,239)], [row(0)])
        r = ps.compare(p,'L+S',dict(LABEL,onset=1))
        self.assertEqual((r['add_source_hits'],r['gain_timing']), (1,1))

    def test_linked_inputs_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root/'file').touch()
            (root/'alias').symlink_to(root)
            with self.assertRaises(ValueError):
                ps.study.checked(root/'alias'/'file')

    def test_overlapping_evidence_checked(self):
        d = dict(row(0),overlap=[250,4])
        p = pair([d], [])
        p['samples'] = 23*8000
        seg = dict(start_seconds=1,end_seconds=16,track_start_seconds=0,track_end_seconds=15,
                   speed=1.,playback='turntable',hits=240,windows=3,
                   overlapping=dict(shifted_hits=0,shifted_windows=0,hits=250,windows=4))
        q = dict(length=15,arm='present',source='a',files={'a':[seg]})
        q['default'] = q['shifted'] = ps.shared.outcome(q,'present',{'a':[dict(confidence='confident')]})
        ps.check_signals(p,q,'abcd')
        d['overlap'][0] += 1
        with self.assertRaises(ValueError):
            ps.check_signals(p,q,'abcd')

    def test_union_is_per_treatment(self):
        p = pair([row(0)], [])
        p['second'] = grid([row(0)], [row(1)])
        r = ps.compare(p,'L+S',dict(LABEL,onset=1))
        self.assertEqual((r['source>sub'],r['drop_clean'],r['ordinary_wrong']), (1,1,0))

    def test_identical_origin_also_unsafe(self):
        p = pair([row(0,250,2)], [row(0)])
        r = ps.compare(p,'B',dict(LABEL,ambiguous=True))
        self.assertEqual((r['add_ambiguous'],r['add_pairs'],r['add_source_windows']), (1,0,1))

    def test_unrelated_on_omission(self):
        r = ps.compare(pair([], [row(3)]),'L',dict(LABEL,file=None))
        self.assertEqual((r['add_role_unrelated'],r['gain_raw'],r['blank>other']), (1,0,1))

    def test_disjoint_and_split_events(self):
        before = [[1,0,9],[2,4,8]]
        after = [[1,1,3],[1,4,8],[2,8,12]]
        self.assertEqual(ps.additions(before, after), after[1:])

    def test_reject_kept_or_attempt_mismatch(self):
        g = grid([row(0)], [])
        g['gain']['kept'] = [0]
        with self.assertRaises(ValueError):
            ps.validate(g, 3, 280000)
        with self.assertRaises(ValueError):
            grid([dict(row(0), speed=.99)], [])

    def test_historical_checks_include_pivots_and_shift(self):
        p = pair([row(0)], [])
        d = dict(row(0),fit=dict(slice=[0,200000],pivot=[1.,2.]))
        ps.check_pilot(p, [d])
        with self.assertRaises(ValueError):
            ps.check_pilot(p, [dict(d,shift=[1,2])])
        d['fit']['pivot'][0] = 3
        with self.assertRaises(ValueError):
            ps.check_pilot(p, [d])

    def test_all_denominators_and_veto(self):
        summaries = []
        for is_music in (False,True):
            s = ps.Summary()
            keys = ps.study.ARMS if is_music else [
                a+'/'+k for a in ps.shared.ARMS for k in ('negative','private','partial','identical','positive')]
            for key in keys:
                n = 240 if is_music else 576 if key.endswith('partial') else 48 if key.endswith('positive') else 288
                for i in range(n):
                    if key.endswith('partial') and i < 24:
                        p = pair([row(1)], [row(1)])
                    elif key in ('present/partial', 'source'):
                        p = pair([], [row(0)])
                    else:
                        p = pair([row(0)], [row(0)])
                    list(s.add([key], i % (60 if is_music else 24), p, LABEL))
            summaries.append(s.finish())
        for rule in ps.RULES:
            self.assertTrue(ps.decision(*summaries,rule)['passed'])
            summaries[1]['only15/'+rule]['add_ambiguous'] = 1
            self.assertFalse(ps.decision(*summaries,rule)['passed'])

    @unittest.skipUnless(os.getenv('PASSAGE_PROBE'), 'set PASSAGE_PROBE for release check')
    def test_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rng = random.Random(195)
            data = wav(array('h', (rng.randrange(-28000, 28000) for _ in range(32*8000))))
            for folder in ('1','0'):
                (root/folder).mkdir()
                (root/folder/'000.wav').write_bytes(data)
            path = root/'test.jsonl'
            files = {'000.wav':digest(data)}
            ps.study.search(Path(os.environ['PASSAGE_PROBE']), root/'1', root/'0', (files,files), path)
            (_, p), = ps.trace(path, {path.name:ps.study.checked(path)}, files,files)
            for arm in ps.ARMS:
                for side in ('first','second'):
                    self.assertTrue(any(d['L'] for d in p[side][arm]['output']))
