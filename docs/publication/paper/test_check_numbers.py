import unittest

from check_numbers import NOTES, SOURCE, source_path


class Sources(unittest.TestCase):
    def test_records(self):
        names = "0794 0851 1010 1011 1020 1021 1030 1031 1040 1041 1042 adr-0028 lit design prior-work".split()
        self.assertEqual(SOURCE.findall(", ".join(names) + "."), names)
        for name in names + list(NOTES):
            with self.subTest(name=name):
                self.assertEqual(SOURCE.findall(name), [name])
                self.assertTrue(source_path(name).is_file())

    def test_lookalikes(self):
        for text in ("1024 2003 2026 1043", "0.1042 1,010 1,0110 1011.5 1042,000",
                     "x0794 1031s 01011 10110 adr-10110", "literal redesign re-scoring"):
            with self.subTest(text=text):
                self.assertEqual(SOURCE.findall(text), [])


if __name__ == "__main__":
    unittest.main()
