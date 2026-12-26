"""Synthetic fixtures only. No inputs from a listening session or saved run."""

from collections import Counter
import hashlib
import json
import random
import unittest

import listening_audit as audit


def question():
    files = ['A', 'B']
    return dict(id=audit.question_id(files), title='1. example', files=files, kind='relation',
                choices=[dict(value=v) for v in audit.CHOICES], effect=dict(type='log'),
                lanes=[dict(pieces=[dict(file='/fixture/' + a)]) for a in files])


def log(values):
    q = question()
    rows = []
    for i, v in enumerate(values, 1):
        row = dict(seq=i, time='now', question=q['id'], files=q['files'], title=q['title'],
                   kind=q['kind'], action='answer', choice=v)
        if v == 'undo':
            row.update(action='undo', choice=values[i-2], undoes=i-1, verdicts='none')
        rows.append(json.dumps(row).encode() + b'\n')
    return b''.join(rows)


def checkpoint(raw):
    return f'log prefix {len(raw)} {hashlib.sha256(raw).hexdigest()} last seq {len(raw.splitlines())}'


class Listening(unittest.TestCase):
    def test_undo_restores_previous_and_amendment_stays_separate(self):
        raw = log(['unsure', 'shared', 'undo'])
        full = log(['unsure', 'shared', 'undo', 'same'])
        answers, history, later = audit.replay(full, checkpoint(raw), audit.questions({1: [question()]}))
        self.assertEqual(answers, {('A', 'B'): 'unsure'})
        self.assertEqual(len(history[0][3]), 3)
        self.assertEqual(later['effective'], [(1, 1, 'same')])
        self.assertEqual(len(later['events']), 1)

    def test_only_matching_questions_and_latest_answer(self):
        raw = log(['same', 'shared', 'chance']).replace(question()['id'].encode(), b'other', 1)
        answers, history, _ = audit.replay(raw, checkpoint(raw), audit.questions({1: [question()]}))
        self.assertEqual(audit.response(answers, 'B', 'A'), 'chance')
        self.assertEqual(len(history[0][3]), 2)

    def test_wrong_bytes_and_wrong_file_order(self):
        raw = log(['same'])
        changed = raw.replace(b'["A", "B"]', b'["B", "A"]')
        for cut in (raw, changed):
            with self.assertRaises(ValueError):
                audit.replay(changed, checkpoint(cut), audit.questions({1: [question()]}))

    def test_bad_lane_or_duplicate_id(self):
        q = question()
        with self.assertRaises(ValueError):
            audit.questions({1: [q], 2: [q]})
        q['lanes'][1]['pieces'][0]['file'] = '/fixture/A'
        with self.assertRaises(ValueError):
            audit.questions({1: [q]})

    def test_direct_and_indirect_contradictions(self):
        prior = [(('A', 'B'), 'same'), (('C', 'D'), 'different'), (('B', 'C'), 'same-title')]
        for p, v in [(('C', 'D'), 'same'), (('A', 'C'), 'shared'), (('A', 'B'), 'chance')]:
            self.assertTrue(audit.conflicts(prior, {p: v}))
        self.assertFalse(audit.conflicts(prior, {('A', 'C'): 'different'}))

    def test_title_edges_do_not_chain(self):
        prior = [(('A', 'B'), 'same-title'), (('B', 'C'), 'same-title')]
        self.assertFalse(audit.conflicts(prior, {('A', 'C'): 'different-version'}))

    def test_missing_and_unsure_have_separate_weight(self):
        shares = audit.band_share([30, 10], [Counter(same=1, missing=1), Counter(unsure=2)])
        self.assertEqual([shares[k] for k in ('same', 'missing', 'unsure')], [.375, .375, .25])

    def test_selection_as_text(self):
        source = "L='a'\nCANDIDATES=[('1',L+'b','c'),('2','x','y')]\nraise Exception()"
        audit.selection(source, '1\topen\n2\tdropped', "obj.attribute=True\nWHY=[('b','c','fixture')]",
                        [dict(files=['ab', 'c'])])

    def test_multiple_sources_do_not_identify_a_query(self):
        group = dict(pairs=[['A', 'X'], ['B', 'X']], recording_file=2,
                     query_pairs=[['1', 'X'], ['2', 'X']], query_file=2)
        out = audit.window_errors({'L@240': {'present d': group, 'absent d': group}},
                                  {('A', 'X'): 'same'})
        self.assertEqual(out['L@240']['present']['queries'], {'ambiguous': 2})

    def test_control_addition_on_an_already_affected_recording(self):
        rows = [dict(played='A', file='X', query='1', condition='control', group='d2',
                     strengths=dict(L=240, V3=0, **{'L+S': 240}, W2=240, L2r=240),
                     rules=[k for k in audit.RULES if k != 'overlapping-200']),
                dict(played='A', file='Y', query='1', condition='control', group='d1',
                     strengths=dict(L=20, V3=0, **{'L+S': 241}, W2=20, L2r=20), rules=['second-grid'])]
        totals = dict(named=1, query_file_pairs=2, recording_file_pairs=2, beyond_today=1,
                      beyond_today_recordings=['A'])
        score = dict(readings=[], named=rows, counts={'control': {'second-grid': totals}})
        counts = audit.control_errors(score, {('A', 'Y'): 'same-title'})['control']['second-grid']
        self.assertEqual(counts['extra'], {'same-title': 1})
        rows[0]['rules'].remove('overlapping-242')
        with self.assertRaises(ValueError):
            audit.control_errors(score, {})

    def test_placement_counts_one_added_play_with_two_files(self):
        row = dict(pairs=[('A', 'X', 'r-version'), ('A', 'Y', 'r-version')],
                   added_relative_pairs=[('q', 'X'), ('q', 'Y')], added_relative=dict(plays=1, labels=['q']),
                   wrong=dict(plays=0), beside=dict(plays=1), relative=dict(plays=1),
                   same_name=dict(plays=0), added_wrong=dict(plays=0))
        out = audit.placement_errors(dict(readings=[], tables={'present': {'today': row}}), {('A', 'X'): 'shared'})
        self.assertEqual(out['present']['today']['additions'], {'shared': 1, 'unlinked': 1})

    def test_strongest_is_one_row_even_when_another_d2_file_passes(self):
        pair = dict(played='A', named='B', level=250)
        strongest = [dict(pair, engine='L', side='test', cls='d2'),
                     dict(pair, engine='L', side='development', cls='d2')]
        pairs = {e: dict(d2_named=[pair], recording_file=dict(d2=1), query_file=dict(d2=2))
                 for e in ('L', 'R')}
        events = {e: dict(other_events=2) for e in pairs}
        score = dict(strongest_wrong=strongest, own_rules=dict(pairs=pairs, per_opportunity=events),
                     budgets=[dict(reading='strict', budget=[4, .5], rule=dict(L=75, R=17),
                                   pairs_test=pairs, per_opportunity_test=events)])
        out = audit.risk_errors(score, {('A', 'B'): 'chance'})
        self.assertEqual(out['ownL']['strongest']['d2'], {'chance': 1})
        self.assertEqual(out['B4R']['strongest']['d2'], {})

    def test_sample_retains_missing_even_if_answered_elsewhere(self):
        sizes = [169, 46, 16, 103]
        sample = dict(bands=[[.25, .5], [.5, .75], [.75, 1.], [1., None]],
                      per_band=13, seed=2381, frame_by_band={str(i): n for i, n in enumerate(sizes)},
                      sampled=[], on_purpose=[])
        strongest, delivered, answers = [], [], {}
        rng = random.Random(2381)
        for i, (n, h) in enumerate(zip(sizes + [3950], [60, 120, 180, 240, 1])):
            positions = sorted(rng.sample(range(n), 13)) if i < 4 else []
            for j in range(n):
                b = f'B{i}-{j:04}'
                r = dict(played='A', named=b, engine='L', level=h, strength=round(h / 240, 4), cls='d1')
                strongest.append(r)
                if j in positions:
                    sample['sampled'].append(dict(r, band=i, band_size=n, probability=round(13/n, 6),
                                                  delivered=j != positions[0]))
                    answers['A', b] = 'shared'

        for i in range(10):
            b = f'C{i}'
            sample['on_purpose'].append(dict(played='A', named=b, probability=1, delivered=True))
        order = sample['sampled'] + sample['on_purpose']
        random.Random(2382).shuffle(order)
        delivered = [dict(files=['A', r['named']]) for r in order if r['delivered']]
        result = audit.sample_audit(sample, strongest, delivered, answers)
        self.assertEqual(result['weighted']['missing'], round(1/13, 6))
        with self.assertRaises(ValueError):
            audit.sample_audit(sample, strongest, delivered[::-1], answers)
        sample['sampled'][0]['probability'] = 1
        with self.assertRaises(ValueError):
            audit.sample_audit(sample, strongest, delivered, answers)

    def test_post_cut_undo_restores_frozen_answer(self):
        raw = log(['same'])
        _, _, later = audit.replay(log(['same', 'chance', 'undo']), checkpoint(raw),
                                   audit.questions({1: [question()]}))
        self.assertEqual(len(later['events']), 2)
        self.assertFalse(later['effective'])

    def test_floor_counts_union_of_recordings(self):
        added = dict(plays=3, clusters=['A', 'B', 'C'])
        reading = dict(arm='absent', rule='one', against='two', value=3, against_value=3,
                       recordings_with_an_addition=6, tested=True)
        tables = {'absent': {k: dict(added_relative=added) for k in ('one', 'two')}}
        with self.assertRaisesRegex(ValueError, 'floor'):
            audit.placement_errors(dict(readings=[reading], tables=tables), {})

    def test_blend_partner_requires_exact_next_source_in_chunk(self):
        rows = [dict(played='A', file='X', query='a#165', condition='blend'),
                dict(played='B', file='X', query='a#0', condition='blend'),
                dict(played='C', file='X', query='b#1', condition='blend'),
                dict(played='D', file='Y', rules=['grid'], condition='control')]
        links = audit.control_links(rows, {('B', 'X'): 'same-title'}, [(('D', 'Y'), 'same-title')])
        self.assertEqual(links['pending_titles'], {'grid': 1})
        self.assertEqual(links['target_and_partner'], {'unlinked / same-title': 1,
                                                       'same-title / unavailable': 1,
                                                       'unlinked / unavailable': 1})

    def test_case_description_requires_an_exact_scored_pair(self):
        row = dict(pairs=[('A', 'B', 'r-version')], wrong=dict(plays=1), relative=dict(recordings=1),
                   same_name=dict(recordings=0), added_relative_pairs=[], added_relative=dict(labels=[]))
        score = dict(tables={arm: {'today': row} for arm in ('present', 'absent')})
        text = "WHY=[('a','b','synthetic example')]"
        markers = ('synthetic', 'example')
        result = audit.placement_links(score, text, [dict(files=['B', 'A'])],
                                       {('A', 'B'): 'shared'}, markers)
        self.assertEqual(result['alone'], 'shared')
        with self.assertRaises(ValueError):
            audit.placement_links(score, text, [dict(files=['B', 'C'])], {}, markers)

    def test_no_credit_excludes_titles_without_assigning_a_reason(self):
        prior = [(('A', 'B'), 'same'), (('A', 'C'), 'different')]
        self.assertTrue(audit.conflicts(prior, {('B', 'C'): 'same-title'}, no_credit=('A', 'C')))
        self.assertFalse(audit.conflicts(prior, {('B', 'C'): 'shared'}, no_credit=('A', 'C')))
