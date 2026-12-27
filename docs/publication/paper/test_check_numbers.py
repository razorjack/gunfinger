import copy
import json
import unittest

from check_numbers import HERE, check_recipe, check_revision, check_passages, check_placement, check_tables, check_timing, NOTES, SOURCE, source_path


class Sources(unittest.TestCase):
    def test_records(self):
        names = "0794 0851 1010 1011 1020 1021 1030 1031 1040 1041 1042 1060 1061 1062 1070 1071 1072 1080 1081 1090 1091 1100 1101 1110 1111 1140 1141 1150 1151 1160 1161 1162 1170 1171 1172 1173 1180 1181 1200 1201 1210 1211 1212 1220 1221 1250 1251 1252 1253 1260 1261 1262 1263 1270 1271 1272 1273 1274 short-timing length-study placement boundary-study methods adr-0028 lit design prior-work".split()
        self.assertEqual(SOURCE.findall(", ".join(names) + "."), names)
        for name in names + ["1441"] + list(NOTES):
            with self.subTest(name=name):
                self.assertEqual(SOURCE.findall(name), [name])
                self.assertTrue(source_path(name).is_file())

    def test_lookalikes(self):
        for text in ("1442 1024 2003 2026 1043 1063 1073 1082 1092 1102 1112", "0.1042 1,010 1,0110 1011.5 1042,000",
                     "x0794 1031s 01011 10110 adr-10110", "literal redesign re-scoring"):
            with self.subTest(text=text):
                self.assertEqual(SOURCE.findall(text), [])


class Tables(unittest.TestCase):
    window = (HERE / "draft.md").read_text()
    methods = (HERE / "methods.md").read_text()
    engines = (HERE / "engines.md").read_text()

    def test_package_recipe(self):
        recipe = (HERE / "../unmixdb-window-test.md").read_text()
        self.assertEqual(check_recipe(recipe), [])
        for old, new in [("fdc117ce", "35ba5311"), ("lines-chains-v3", "lines-chains-v2"),
                         ('attach "$package"', 'check "$package"'),
                         ('--v2 "$v2" --v3 "$v3"', '--v2 "$v3" --v3 "$v2"'),
                         ('check_results.py --v3', 'check_results.py --v2'),
                         ('"$run/control"', '"$run"'), ("export current", "export v2")]:
            with self.subTest(old=old):
                self.assertTrue(check_recipe(recipe.replace(old, new)))

    def test_shared_passages(self):
        note = (HERE / "shared-passages.md").read_text()
        findings = (HERE / "../findings.md").read_text()
        self.assertEqual(check_passages(note, self.engines, self.window, findings), [])
        for old, new in [("Default | Shifted", "Shifted | Default"),
                         ("576 synthetic queries", "521 synthetic queries"),
                         ("576 queries the shift", "521 queries the shift"),
                         ("105 source credits", "104 source credits"),
                         ("net gain was **six**", "net gain was **five**"),
                         ("416 queries by default and 521", "521 queries by default and 416"),
                         ("204 queries by default and 308", "308 queries by default and 204"),
                         ("396 and 598", "598 and 396"),
                         ("212 | 218", "218 | 212"), ("0 | 5", "5 | 0"),
                         ("same 576 queries", "same 288 queries"),
                         ("duration has 288", "duration has 576"),
                         ("116 | 218", "128 | 233"), ("96 | 0", "0 | 96"),
                         ("+102", "−102"), ("−96", "+96"),
                         ("105 more source", "104 more source"), ("six more clean", "five more clean"),
                         ("202 such pairs across 104", "104 such pairs across 202"),
                         ("82 on 48", "48 on 82"), ("9/28", "5/12"),
                         ("stayed at 212", "stayed at 218"),
                         ("two new wrong query-file pairs", "three new wrong query-file pairs"),
                         ("three new assertions", "two new assertions"),
                         ("zero of 240", "zero of 936"), ("18 to 28 credits", "28 to 18 credits")]:
            with self.subTest(old=old):
                self.assertTrue(check_passages(note.replace(old, new), self.engines.replace(old, new),
                                               self.window.replace(old, new), findings.replace(old, new)))

    def test_placement(self):
        note = (HERE / "shared-passages.md").read_text()
        study = json.loads((HERE / "figures/cue-placement.json").read_text())
        self.assertEqual(check_placement(note, study), [])
        for old, new in [
            ("93 of 288", "93 of 72"), ("all 93 had", "all 47 had"),
            ("part at the end", "part at the start"), ("32-second recording", "36-second recording"),
            ("72 queries per strip", "144 queries per strip"), ("2 to 4 seconds", "4 to 2 seconds"),
            ("Under the shifted rule", "Under the default rule"),
            ("47 to 0", "0 to 47"), ("0 to 53", "0 to 47"), ("out of 72", "out of 288"),
            ("14–26", "16–28"), ("copy first, it rises", "copy last, it rises"),
            ("100 changed", "six changed"), ("net increase", "net decrease"),
            ("dropped 75", "added 75"), ("added 83", "added 53"),
            ("3.008 s", "2.992 s"), ("15.008 s", "14.992 s"),
            ("six queries in two families", "nine queries in six families"),
            ("four hits", "two hits"), ("5–15 s", "15–25 s"), ("128 ms", "16 ms"),
            ("only two windows", "only three windows"),
        ]:
            with self.subTest(old=old):
                self.assertTrue(check_placement(note.replace(old, new), study))
        for key in ("cueSeconds", "copySeconds", "querySeconds", "queriesPerSide",
                    "original", "additional", "placements"):
            with self.subTest(key=key):
                self.assertTrue(check_placement(note, {**study, key: None}))
        for index in (0, 1):
            for key in ("onset", "last", "first"):
                with self.subTest(index=index, key=key):
                    changed = copy.deepcopy(study)
                    changed["placements"][index][key] += 1
                    self.assertTrue(check_placement(note, changed))

    def test_search_timing(self):
        note = (HERE / "search-timing.md").read_text()
        self.assertEqual(check_timing(note), [])
        for old, new in [
            ("23-second recording", "33-second recording"),
            ("before selecting lines", "after selecting lines"),
            ("first pass at normal speed", "second pass at normal speed"),
            ("44 of 288", "40 of 288"), ("44 of 288", "44 of 144"),
            ("appeared 13 times and disappeared 27", "appeared 27 times and disappeared 13"),
            ("233 answers to 219", "219 answers to 233"), ("17 answers", "44 answers"),
            ("140 of 144", "140 of 288"), ("28 of the 40", "28 of the 44"),
            ("remaining 12, ten", "remaining 12, two"),
            ("0.996**<br>11", "1.004**<br>11"), ("1.000<br>10", "1.000<br>11"),
            ("0.4% slow", "0.4% fast"), ("**0.008**", "**0.006**"),
            ("129 and 127", "127 and 129"), ("26 of 28", "25 of 28"),
            ("25 of 28", "26 of 28"), ("25 of 28", "25 of 40"),
            ("55 source changes", "63 source changes"), ("39 lacked", "28 lacked"),
        ]:
            with self.subTest(old=old):
                self.assertIn(old, note)
                self.assertTrue(check_timing(note.replace(old, new)))

    def test_revision(self):
        articles = [(HERE / name).read_text() for name in
                    ("draft.md", "methods.md", "search-timing.md", "shared-passages.md", "engines.md")]
        links, weights = [json.loads((HERE / f"figures/{name}.json").read_text())
                          for name in ("search-links", "engine-weights")]
        self.assertEqual(check_revision(*articles, links, weights), [])
        for i, old, new in [(0, "394 | 296", "296 | 394"), (0, "48 to 49", "49 to 48"),
                            (0, "the 660 extra credits split", "the 611 extra credits split"),
                            (1, "2,737 blends", "2,808 blends"), (1, "Only 1,511", "Only 1,226"),
                            (1, "1,226 double misses", "1,511 double misses"),
                            (1, "271 instead of 272", "272 instead of 271"),
                            (2, "43 to 50", "39 to 46"), (3, "20 that failed", "13 that failed"),
                            (4, "−9.55", "+9.55")]:
            changed = articles.copy()
            changed[i] = changed[i].replace(old, new)
            with self.subTest(old=old):
                self.assertTrue(check_revision(*changed, links, weights))
        for obj, key, field in [(links, "ordinary", "affected"), (links, "compatible", "clean"),
                                (weights, "interrupted", "triplet"), (weights, "speed", "pair")]:
            with self.subTest(key=key):
                obj[key][field] += 1
                self.assertTrue(check_revision(*articles, links, weights))
                obj[key][field] -= 1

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
