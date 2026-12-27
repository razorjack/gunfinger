from collections import Counter
from copy import deepcopy
import unittest

from audit import accounting, changed_fields, compare


class AuditTests(unittest.TestCase):
    def setUp(self):
        weak = [0, 0., 11., 1., 12., 1., "Turntable", 2, 38, "Fitted", "Weak"]
        cell = dict(keys=["x", "y"], skipped=[3], result=dict(raw=[weak], groups=[]),
                    lines=[[0, i, 0., 1., 2., 1., "Turntable", 10] for i in range(2)],
                    chains=[[0, 1]])
        self.row = dict(reference=cell, candidate=deepcopy(cell))
        self.cell = self.row["candidate"]
        compare(self.row, ["x", "y"], {3})

    def test_weak_clock_hidden_by_grouping(self):
        self.cell["result"]["raw"][0][4] += 1e-12
        with self.assertRaisesRegex(ValueError, "ordered search"):
            compare(self.row, ["x", "y"], {3})

    def test_absence(self):
        self.cell["result"]["raw"].clear()
        self.cell["chains"].clear()
        with self.assertRaisesRegex(ValueError, "ordered search"):
            compare(self.row, ["x", "y"], {3})

    def test_changed_fields_follow_the_key_across_renumbering(self):
        self.cell["keys"].reverse()
        row = self.cell["result"]["raw"][0]
        row[0] = 1
        row[4] += 1e-12
        row[8] += 1
        counts = Counter()
        changed_fields(self.row["reference"], self.cell, ["x", "y"], counts)
        self.assertEqual(+counts, Counter(with_detection=1, changed_files=1, source_end=1, hits=1))

    def test_changed_fields_distinguish_loss_from_a_clock_change(self):
        self.cell["result"]["raw"].clear()
        counts = Counter()
        changed_fields(self.row["reference"], self.cell, ["x"], counts)
        self.assertEqual(+counts, Counter(changed_files=1, different_row_count=1))

    def test_wrong_boundary_tie(self):
        self.cell["skipped"].append(4)
        with self.assertRaisesRegex(ValueError, "scan"):
            compare(self.row, ["x", "y"], {3})

    def test_asset_order(self):
        self.cell["keys"].reverse()
        with self.assertRaisesRegex(ValueError, "mapping"):
            compare(self.row, ["x", "y"], {3})

    def test_same_size_replacement_is_not_reuse(self):
        work = dict(kept=5, inserted=0, removed=0, renumbered=0, records_kept=2, hashed=0)
        files = {"b": 2, "c": 3}
        with self.assertRaisesRegex(ValueError, "posting accounting"):
            accounting(work, files, files, "replace")


if __name__ == "__main__":
    unittest.main()
