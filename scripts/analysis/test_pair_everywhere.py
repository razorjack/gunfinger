import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pair_everywhere as pe  # noqa: E402


def row(condition, diff, lo, hi=50.0, seconds=60.0, arm='present'):
    return {'arm': arm, 'condition': condition, 'seconds': seconds,
            'difference_points': diff, 'interval': [lo, hi]}


class Primary(unittest.TestCase):
    def rows(self, leads):
        return [row(c, 12.0 if c in leads else 3.0, 1.0 if c in leads else -2.0) for c in pe.PRIMARY]

    def test_counts_and_verdicts(self):
        self.assertEqual(pe.primary_reading(self.rows([]))['verdict'], 'the lead does not survive')
        one = pe.primary_reading(self.rows([pe.NOISE]))
        self.assertEqual((one['count'], one['leads']), (1, [pe.NOISE]))
        self.assertIn('does not change', one['verdict'])
        self.assertIn('adds that condition', pe.primary_reading(self.rows(['broadcast']))['verdict'])
        self.assertEqual(pe.primary_reading(self.rows(['broadcast', pe.NOISE]))['verdict'],
                         'the lead survives a minute of play')

    def test_lead_needs_margin_and_lower_end(self):
        rows = [row(c, 10.0, 0.0) for c in pe.PRIMARY]
        self.assertEqual(pe.primary_reading(rows)['count'], 0)
        rows = [row(c, 10.0, 0.1) for c in pe.PRIMARY]
        self.assertEqual(pe.primary_reading(rows)['count'], 6)
        rows = [row(c, 9.9, 5.0) for c in pe.PRIMARY]
        self.assertEqual(pe.primary_reading(rows)['count'], 0)

    def test_other_lengths_and_arms_ignored(self):
        rows = self.rows([]) + [row(c, 40.0, 30.0, seconds=30.0) for c in pe.PRIMARY]
        self.assertEqual(pe.primary_reading(rows)['count'], 0)
        self.assertIsNone(pe.primary_reading(self.rows([])[1:]))


class Deficit(unittest.TestCase):
    def test_readings(self):
        self.assertEqual(pe.deficit_reading(row('broadcast', -2.0, -6.0, 0.0), row('broadcast', 0.0, 0.0)), 'closed')
        self.assertEqual(pe.deficit_reading(row('broadcast', -8.0, -12.0, -3.0), row('broadcast', 5.0, 0.8)),
                         'narrowed')
        self.assertEqual(pe.deficit_reading(row('broadcast', -8.0, -12.0, -3.0), row('broadcast', 5.0, 0.0)),
                         'unchanged')
        self.assertEqual(pe.deficit_reading(row('broadcast', -8.0, -12.0, -3.0), row('broadcast', 4.9, 1.0)),
                         'unchanged')


class TimeOf(unittest.TestCase):
    def test_reads_figures(self):
        with tempfile.NamedTemporaryFile('w', suffix='.log', delete=False) as f:
            f.write('\tUser time (seconds): 10.5\n\tSystem time (seconds): 1.25\n'
                    '\tElapsed (wall clock) time (h:mm:ss or m:ss): 1:02.03\n'
                    '\tMaximum resident set size (kbytes): 2097152\nexit 0\n')
        try:
            t = pe.time_of(f.name)
        finally:
            os.unlink(f.name)
        self.assertEqual((t['cpu_seconds'], t['max_rss_gib'], t['wall'], t['exit']), (11.8, 2.0, '1:02.03', 'exit 0'))


if __name__ == '__main__':
    unittest.main()
