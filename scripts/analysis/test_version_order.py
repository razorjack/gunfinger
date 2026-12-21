import unittest

from version_order import evidence


class TestOrder(unittest.TestCase):
    def test_repeat(self):
        self.assertEqual(evidence("abc", "ababc", {"abxbc"}), (True, False, True))
        self.assertEqual(evidence("ab", "ababc", {"xxab"}), (True, False, False))

    def test_gap(self):
        self.assertEqual(evidence("a-c", "abc", set()), (False, False, False))

    def test_decks(self):
        self.assertEqual(evidence(["az", "bx"], "ab", {"ax"}), (True, True, True))

    def test_copy(self):
        self.assertEqual(evidence("abc", "abc", {"abc"}), (True, False, False))
