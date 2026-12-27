import unittest

from tables import complete_counts, mix
from verify import keys


def detection(i, start, end, source):
    return [i, start, end, source, source+end-start, 1., "Turntable", 4, 300, "Confident"]


class Recount(unittest.TestCase):
    def test_partial_original_and_complete_copy(self):
        ids = keys("copies")["full"]
        raw = [detection(ids.index("m"), 0, 40, 0),
               detection(ids.index("d"), 0, 40, 0),
               detection(ids.index("a"), 50, 90, 14),
               detection(ids.index("b"), 44, 100, 8),
               detection(ids.index("c"), 56, 94, 20)]
        self.assertEqual(complete_counts("copies", ids, raw), {"old": 1, "new": 2})

    def test_repeated_occurrence_and_duplicate(self):
        ids = keys("split")["added"]
        first = detection(ids.index("a"), 4, 56, 8)
        second = detection(ids.index("a"), 108, 160, 8)
        self.assertEqual(complete_counts("split", ids, [first, first, second]),
                         {"old": 0, "new": 2})

    def test_reused_mix_with_different_additions(self):
        updates = [mix(dict(seed=s, case=c)) for s in (1, 2)
                   for c in ("single", "copies", "version", "negative")]
        self.assertEqual(len(set(updates)), 4)


if __name__ == "__main__":
    unittest.main()
