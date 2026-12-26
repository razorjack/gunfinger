import unittest

from check_numbers import HERE, check_tables, NOTES, SOURCE, source_path


class Sources(unittest.TestCase):
    def test_records(self):
        names = "0794 0851 1010 1011 1020 1021 1030 1031 1040 1041 1042 1060 1061 1062 1070 1071 1072 1080 1081 1090 1091 1100 1101 1110 1111 methods adr-0028 lit design prior-work".split()
        self.assertEqual(SOURCE.findall(", ".join(names) + "."), names)
        for name in names + list(NOTES):
            with self.subTest(name=name):
                self.assertEqual(SOURCE.findall(name), [name])
                self.assertTrue(source_path(name).is_file())

    def test_lookalikes(self):
        for text in ("1024 2003 2026 1043 1063 1073 1082 1092 1102 1112", "0.1042 1,010 1,0110 1011.5 1042,000",
                     "x0794 1031s 01011 10110 adr-10110", "literal redesign re-scoring"):
            with self.subTest(text=text):
                self.assertEqual(SOURCE.findall(text), [])


class Tables(unittest.TestCase):
    window = (HERE / "draft.md").read_text()
    methods = (HERE / "methods.md").read_text()
    engines = (HERE / "engines.md").read_text()

    def test_papers(self):
        self.assertEqual(check_tables(self.window, self.engines, self.methods), [])

    def test_mutations(self):
        for old, new in [("−0.55", "+0.55"), ("−0.21", "−0.55"), ("+0.57", "−0.57"),
                         ("−0.96", "+0.96"), ("−0.16", "+0.16"),
                         ("−0.71", "+0.71"), ("+0.28", "−0.28"),
                         ("20 between them", "19 between them"), ("19 of 936", "20 of 936"),
                         ("10 of 936", "19 of 936"), ("94 | 619", "94 | 622"), ("33 | 272", "33 | 366"),
                         ("First study | Extension", "Extension | First study"),
                         ("631 | 60 | 29", "631 | 29 | 60"), ("222 | 238", "224 | 244"),
                         ("94 | 2 | 6", "94 | 6 | 2"),
                         ("| 463 | +43 | +24 |", "| 559 | +43 | +24 |"),
                         ("| 107 | 637 |", "| 105 | 636 |"),
                         ("shifted decision, 198 |", "shifted decision, 240 |"),
                         ("| 6 | 0 | 7 | 1 |", "| 6 | 1 | 7 | 0 |"),
                         ("Original | Search", "Search | Original"),
                         ("[+7.8, +14.1]", "[+1.9, +8.2]"),
                         ("[+8.84, +15.52]", "[+5.25, +12.17]"),
                         ("+10.9 [", "−10.9 ["), ("−18.1 [", "+18.1 [")]:
            with self.subTest(old=old):
                self.assertTrue(check_tables(self.window.replace(old, new),
                                             self.engines.replace(old, new),
                                             self.methods.replace(old, new)))


if __name__ == "__main__":
    unittest.main()
