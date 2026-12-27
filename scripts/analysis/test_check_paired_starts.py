from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import check_paired_starts as check
from test_unmixdb_window import record


class Inputs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_nested_json_fails_without_a_traceback(self):
        control = self.root / 'control'
        control.mkdir()
        (control / 'versions.json').write_text('[' * 10000 + '0' + ']' * 10000)
        result = subprocess.run([sys.executable, '-IB', check.__file__, '--matcher', 'v3', self.root],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        # Some JSON decoders accept deep arrays. The metadata must still be an object.
        self.assertRegex(result.stderr, r'^Failed while checking the matcher and pinned files '
                         r'\((RecursionError|TypeError|JSONDecodeError)\)\. Check the matcher and '
                         r'use one intact, successful extended run\.\n$')

    def test_bad_arguments_hide_private_paths(self):
        errors = StringIO()
        with patch('sys.argv', ['private', '--matcher', 'v3', 'one', 'private']), \
                redirect_stderr(errors), self.assertRaises(SystemExit):
            check.main()
        self.assertNotIn('private', errors.getvalue())

    def test_versions_and_score_must_agree(self):
        control = self.root / 'control'
        control.mkdir()
        (control / 'score.json').write_text('{}')
        for actual, other in [('v2', 'v3'), ('v3', 'v2')]:
            info = dict(revision='a' * 40)
            if actual == 'v3':
                info['matching'] = check.VERSIONS[actual]
            (control / 'versions.json').write_text(json.dumps(info))
            with self.assertRaisesRegex(ValueError, 'wrong matcher'):
                check.inputs(self.root, check.VERSIONS[other])
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                check.inputs(self.root, check.VERSIONS[actual])

    def test_cli_failure_omits_paths_and_labels(self):
        for error in (KeyError('private'), SystemExit('private'), OSError('private'),
                      RecursionError('private')):
            output = StringIO()
            with patch('sys.argv', ['check', 'private', '--matcher', 'v2']), \
                    patch.object(check, 'inputs', side_effect=error), redirect_stdout(output), \
                    self.assertRaises(SystemExit) as caught:
                check.main()
            self.assertNotIn('private', str(caught.exception))
            self.assertEqual(output.getvalue(), '')


class Batch(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.rows = [dict(name=name, target='t', fold=0, seconds=35, speed=1,
                          start_seconds=t, end_seconds=t + 15, reference_start_seconds=0,
                          fade_seconds=0) for name, t in [('early', 5), ('late', 10)]]
        self.libraries = [('present', ['t', 'u']), ('fold-0', ['u'])]
        for arm, members in self.libraries:
            directory = self.base / 'R' / arm
            (directory / 'reports').mkdir(parents=True)
            truth = check.ps.mc.truth(self.base, self.rows, arm)
            (self.base / f'truth-{arm}.json').write_text(json.dumps(truth))
            mixes = [dict(mix=q['mix'], detections=[], score=dict(plays=[dict(level='miss')]))
                     for q in truth['mixes']]
            report = dict(mixes=mixes, indexed_assets=len(members))
            path = directory / 'reports' / f'external-mixes-truth-{arm}.json'
            path.write_text(json.dumps(report))
            (directory / 'evidence.jsonl').write_text(
                ''.join(json.dumps(record(q['name'], [])) + '\n' for q in self.rows))

    def replay(self):
        return check.replay_batch(self.base, self.rows, self.libraries,
                                  dict(present=Counter(), held=Counter()))

    def test_evidence_line_order_and_json_spacing_are_immaterial(self):
        path = self.base / 'R/present/evidence.jsonl'
        before = self.replay()
        lines = path.read_text().splitlines()
        path.write_text(''.join(json.dumps(json.loads(line), sort_keys=True, separators=(',', ':'))
                                + '\n' for line in reversed(lines)))
        self.assertEqual(self.replay(), before)

    def test_fit_counts_must_match_the_pinned_version(self):
        (self.base / 'result.json').write_text('{"audit":{"present":{"measured":1},"held":{}}}')
        with patch.object(check, 'BATCHES', ()), self.assertRaisesRegex(ValueError, 'fit totals'):
            list(check.replay(self.base, {}))

    def test_two_blanks_survive_with_both_omissions(self):
        row = check.ps.blend([dict(q, surroundings='bed', length_seconds=15, join='cut')
                              for q in self.rows], self.replay())
        for policy in check.ps.POLICIES:
            check.check_outcome(row[policy])
            self.assertEqual(row[policy]['any'], '00')

    def test_missing_duplicate_or_mislabelled_omission(self):
        path = self.base / 'R/fold-0/evidence.jsonl'
        first, last = path.read_text().splitlines(keepends=True)
        for data, error in [(first, ValueError), (first * 2, SystemExit),
                            (first + last.replace('late', 'other'), KeyError)]:
            path.write_text(data)
            with self.assertRaises(error):
                self.replay()

    def test_swapped_report_order(self):
        path = self.base / 'R/present/reports/external-mixes-truth-present.json'
        report = json.loads(path.read_text())
        report['mixes'].reverse()
        path.write_text(json.dumps(report))
        with self.assertRaisesRegex(ValueError, 'order'):
            self.replay()


class Counts(unittest.TestCase):
    def test_double_gain_is_two_credits_on_one_blend(self):
        transitions = check.ps.transition(['00', '00', '00', '00', '01', '10'],
                                          ['00', '01', '10', '11', '11', '11'])
        self.assertEqual(check.additions(transitions['matrix']), (2, 2, 1))

    def test_margins_alone_cannot_tell_which_blend_gained_twice(self):
        def additions(states):
            return check.additions(check.ps.transition(['00', '10'], states)['matrix'])
        self.assertEqual(additions(['11', '10']), (0, 0, 1))
        self.assertEqual(additions(['10', '11']), (1, 1, 0))

    def test_wrong_extra_omitted_and_out_of_label_names(self):
        target = {'t': [(1, 12)]}
        other = {'u': [(1, 12)]}
        for events, held in [(other, {}), (target | other, {}), (target, other),
                             ({'t': [(13, 14)]}, {}), ({'t': [(1, 2)]}, {})]:
            values = check.ps.outcomes(events, held, 't', (1, 12))
            with self.assertRaises(ValueError):
                check.check_outcome({k: check.ps.bits(v, False) for k, v in values.items()})

    def test_missing_double_miss_preserves_all_positive_counts(self):
        rows = []
        for i in range(2808):
            row = dict(target=i % 117, context=i % 24)
            for name, cutoffs in [('default', (856, 1250, 1546)), ('search', (1511, 1548, 1582)),
                                  ('recount', (1467, 1533, 1595))]:
                state = ('11', '10', '01', '00')[sum(i >= n for n in cutoffs)]
                row[name] = dict(any=state, event=state, name=state, clean=state, wrong='00',
                                 blank=state.translate(str.maketrans('01', '10')),
                                 false_event='00', omitted='00')
            rows.append(row)
        with self.assertRaisesRegex(ValueError, 'denominator'):
            check.summary(rows[:-1])
        with self.assertRaisesRegex(ValueError, 'transitions'):
            check.summary(rows)
