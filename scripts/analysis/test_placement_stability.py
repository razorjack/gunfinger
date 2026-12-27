import itertools
import unittest

import placement_stability as ps


class Pairing(unittest.TestCase):
    def setUp(self):
        self.rows = []
        for i in (2, 1):
            start = i * ps.mc.FLANK + 1
            self.rows.append(dict(name=str(i), sha256=str(i), length_seconds=15, seconds=35,
                                  start_sample=start, start_seconds=start / ps.mc.HZ,
                                  end_seconds=(start + 15 * ps.mc.HZ) / ps.mc.HZ,
                                  phase_seconds=start % (10 * ps.mc.HZ) / ps.mc.HZ,
                                  surroundings='bed', context_sample=10, speed=1, join='cut'))

    def test_sort_by_sample_not_phase(self):
        a, b = ps.ordered(self.rows, 1)
        self.assertGreater(a['phase_seconds'], b['phase_seconds'])
        self.assertEqual(b['start_sample'] - a['start_sample'], 220500)

    def test_reject_broken_pairs(self):
        for k, value in dict(start_sample=1, end_seconds=25, phase_seconds=0, context_sample=9,
                             speed=.97, join='fade', sha256='1', name='1').items():
            with self.subTest(field=k), self.assertRaises(ValueError):
                ps.ordered([dict(self.rows[0], **{k: value}), self.rows[1]], 1)
        with self.assertRaises(ValueError):
            ps.ordered(self.rows * 2, 1)

    def test_archive_replay_uses_own_side(self):
        q = dict(name='example')
        def check(value, version):
            archive = {('example', 'present'): dict(design=q, before={}, after={'key': 1})}
            with self.assertRaisesRegex(ValueError, 'disagrees'):
                ps.check_archive(archive, q, 'present', value, version, {})
        check({}, ps.recipe.CURRENT)
        check({'key': 1}, ps.recipe.ORIGINAL)


class Outcomes(unittest.TestCase):
    def test_blank_wrong_and_co_report(self):
        wrong = {'b': [(1, 15)]}
        blank = ps.outcomes({}, wrong, 'a', (1, 15))
        self.assertTrue(blank['blank'] and blank['omitted'])
        self.assertFalse(blank['wrong'] or blank['clean'])
        only = ps.outcomes(wrong, {}, 'a', (1, 15))
        self.assertTrue(only['wrong'])
        self.assertFalse(only['name'] or only['blank'] or only['event'])
        both = ps.outcomes(dict(wrong, a=[(1, 15)]), {}, 'a', (1, 15))
        self.assertTrue(both['wrong'] and both['event'] and both['false_event'])
        self.assertFalse(both['clean'])

    def test_name_is_not_interval_credit(self):
        for spans, positive, event, extra in [
                ([(0, 5)], False, False, True),
                ([(4, 6)], True, False, True),
                ([(5, 8)], True, True, False),
                ([(5, 8), (9, 12)], True, True, True)]:
            row = ps.outcomes({'a': spans}, {}, 'a', (5, 15))
            self.assertTrue(row['name'] and row['clean'])
            self.assertEqual((row['any'], row['event'], row['false_event']), (positive, event, extra))

    def test_wrong_file_swap_without_presence_change(self):
        q = dict(target='t', surroundings='s', length_seconds=15, speed=1, join='cut',
                 start_seconds=1, end_seconds=16)
        plays = [dict(q, name=n) for n in ('a', 'b')]
        answers = {}
        for n in ('a', 'b'):
            data = {k: dict(events={n: [(1, 16)]}) for k in ps.RULES.values()}
            answers[n] = {True: data, False: data}
        result = ps.blend(plays, answers)['search']
        self.assertEqual(result['wrong'], '11')
        self.assertTrue(result['files_changed'] and result['omitted_files_changed'])


class Comparisons(unittest.TestCase):
    def test_move_both_ways_and_count_two_credit_gains(self):
        t = ps.transition(['00', '10', '01'], ['11', '01', '10'])
        self.assertEqual(t['matrix']['00']['11'], 1)
        for side in t['moves'].values():
            self.assertEqual((side['10'], side['01']), (1, 2))

    def test_iou_margins_hide_replacement(self):
        rows = [dict(target='a', context='b', default=dict(any='11', event=s),
                     search=dict(any='11', event=t), recount=dict(any='11', event=s))
                for s, t in [('11', '10'), ('10', '11')]]
        tr = 'default_to_search'
        self.assertEqual(ps.table(rows)['transitions'][tr]['moves']['late']['11'], 2)
        table = ps.table(rows, 'event')
        self.assertEqual(table['counts']['search'], table['counts']['default'])
        late = table['transitions'][tr]['moves']['late']
        self.assertEqual((late['10'], late['01']), (1, 1))

    def test_component_mismatch_can_be_hidden_by_union(self):
        rows = [dict(default=dict(any='10'), second=dict(any='11'), search=dict(any='11'),
                     shifted=dict(any='00'), recount=dict(any='10'))]
        exchange = ps.exchange_reference(rows)
        self.assertEqual(exchange['second']['matrix']['01']['11'], 1)
        self.assertEqual(exchange['search']['matrix']['11']['11'], 1)
        self.assertEqual(exchange['recount']['matrix']['11']['10'], 1)

    def test_structural_zeros_and_losses(self):
        for value in ('00', '01', '11'):
            self.assertEqual(ps.reference([value], ['11']),
                             dict(minimum=1, maximum=1, expected=1, observed=1))
        with self.assertRaises(ValueError):
            ps.reference(['11'], ['10'])

    def test_reference_matches_all_reallocations(self):
        for before in itertools.combinations_with_replacement(ps.STATES, 4):
            after = [x for x in itertools.product(ps.STATES, repeat=4)
                     if all(a <= b for a, b in zip(''.join(before), ''.join(x)))]
            for options in ps.group(after, lambda x: tuple(col.count('1') for col in zip(*x))).values():
                counts = [x.count('11') for x in options]
                r = ps.reference(before, options[0])
                self.assertEqual((r['minimum'], r['maximum']), (min(counts), max(counts)))
                self.assertAlmostEqual(r['expected'], sum(counts) / len(counts))

    def test_zero_blocks_and_crossed_contexts(self):
        rows = [dict(target=t, context=c, default=dict(any='00'), search=dict(any='11'),
                     recount=dict(any='11' if t == 'a' else '00'))
                for t in 'abc' for c in (t, t.upper())]
        rows[2]['context'] = 'a'
        result = ps.sensitivity(rows, draws=100)
        self.assertEqual(result['pairs_left'], [2, 4])
        change = result['metrics']['search_to_recount.twice']
        self.assertEqual(change['target_histogram'], {-2: 2, 0: 1})
        self.assertEqual(change['drop_tenth_counts'], [-4, -2])
        self.assertEqual(change['drop_context_rates'], [-1, -.5])
        self.assertEqual(result['metrics']['default.twice']['target_95_counts'], [0, 0])
