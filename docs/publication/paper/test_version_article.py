"""Check the draft against the written aggregates, without opening search evidence."""

from pathlib import Path
import re
import unittest


HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[1]
ARTICLE = (HERE / "which-record-played.md").read_text()
OPPORTUNITIES = (DOCS / "research/2026-12-29-version-opportunities.md").read_text()


def note(number):
    path, = (DOCS / "experiments").glob(f"{number}-*.md")
    return path.read_text()


def rows(text, heading):
    table, = [part for part in text.split("\n\n") if part.startswith(f"| {heading} |")]
    return [[cell.strip() for cell in line.strip("|").split("|")]
            for line in table.splitlines()[2:]]


def pair(cell):
    return tuple(map(int, cell.split("/")))


class VersionArticle(unittest.TestCase):
    def test_same_mix(self):
        self.assertIn("At sample 3 the vocal", ARTICLE)
        self.assertEqual(re.findall(r"\*\*Table (\d+)\.", ARTICLE), ["1", "2", "3"])
        self.assertIn("| Sample | Backing + vocal | Edit |", ARTICLE)
        samples = rows(ARTICLE, "Sample")
        self.assertEqual(len(samples), 4)
        for i, (sample, decks, edit) in enumerate(samples, 1):
            backing, vocal = (int(value.strip("()").replace("−", "-"))
                              for value in decks.split(" + "))
            stored = int(edit.replace("−", "-"))
            self.assertEqual(int(sample), i)
            self.assertEqual(backing + vocal, stored)
            self.assertEqual(stored - backing, vocal)
            if i == 3:
                self.assertLess(abs(stored), abs(backing))

    def test_speed_repeats(self):
        errors = [row[0] for row in rows(note(1422), "Speed (%)") if row[-1] == "1"]
        traces = rows(note(1511), "%")
        self.assertEqual([row[0] for row in traces], errors)
        self.assertEqual(len(errors), 7)
        self.assertIn("All seven answers are wrong", ARTICLE)
        hits = [int(row[2].split()[0]) for row in traces]
        self.assertIn(", ".join(map(str, hits[:-1])) + f" and {hits[-1]} hits", note(1422))
        self.assertIn(f"{min(hits)} to {max(hits)} hits in three windows", ARTICLE)
        self.assertGreaterEqual(min(hits), 240)
        self.assertIn("at least 240 hits across at least three 10-second windows", ARTICLE)
        self.assertIn("encoded 30 seconds", ARTICLE)
        self.assertEqual(max(abs(h - int(row[3].split()[0]))
                             for h, row in zip(hits, traces, strict=True)), 1)

    def test_anchored_excess(self):
        self.assertIn("| Seconds | Candidate | Query |", ARTICLE)
        seconds = rows(note(1515), "Offset (s)")
        thirds = rows(note(1512), "Seconds")
        self.assertEqual(len(seconds), 10)
        self.assertEqual(len(thirds), 3)
        expected = []
        for i, row in enumerate(thirds, 1):
            counts = [pair(s[i].split("/", 1)[1]) for s in seconds]
            totals = tuple(map(sum, zip(*counts)))
            self.assertEqual(totals, pair(row[4]))
            self.assertEqual(totals[0] > totals[1], i < 3)
            expected.append([row[0], *map(str, totals)])
        self.assertEqual(rows(ARTICLE, "Seconds"), expected)
        c, q = map(float, thirds[1][3].split("/"))
        self.assertLess(c, q)
        self.assertIn("Every speed has the same", note(1512))
        self.assertIn("Self had zero throughout", note(1512))
        self.assertIn("At 500 ms displacement", note(1513))
        self.assertIn("delayed copy", note(1513))
        self.assertIn("selected after measurement", note(1514))
        self.assertIn("No projection failed", note(1516))
        self.assertIn("at least 10 dB louder", ARTICLE)
        self.assertIn("agree within 3 dB", ARTICLE)
        self.assertIn("correlation of at least 0.6", ARTICLE)
        self.assertIn("standard deviation of at least 3 dB", ARTICLE)
        self.assertIn("log-power correlation ≥.6", note(1510))
        self.assertIn("SDs ≥3 dB", note(1510))

    def test_names_and_searches(self):
        main = [r for r in rows(note(1524), "Index") if r[1] == "Main"]
        original = rows(note(1001), "Index")
        for r, old in zip(main, original[:-1], strict=True):
            self.assertEqual([r[0], r[2], r[3], r[4]], [old[j] for j in (0, 1, 3, 5)])
        searches, right, lost, direct = [sum(int(r[j]) for r in original[:-1])
                                        for j in (1, 3, 4, 5)]
        alongside, affected = map(sum, zip(*(pair(r[6]) for r in main)))
        self.assertIn(f"Across {searches} searches", ARTICLE)
        self.assertIn(f"{direct} direct errors in four families", ARTICLE)
        self.assertIn(f"{affected} searches. **{alongside} of those searches", ARTICLE)
        self.assertIn(f"all {direct} direct errors", ARTICLE)
        self.assertIn(f"{lost} of {right} correct names", ARTICLE)
        self.assertIn("34 of 52 played recordings", OPPORTUNITIES)
        self.assertIn("34 of 52 played recordings", ARTICLE)

    def test_two_playbacks(self):
        self.assertIn("| Result | Pair | All |", ARTICLE)
        self.assertIn("fixed 30-second excerpts", ARTICLE)
        results = {r[0]: list(map(int, r[1:])) for r in rows(note(1523), "Index and order")}
        columns = []
        own_cues = re.search(r"(\d+)/18 choose A in Pair and (\d+)/18 in Crowded", note(1523))
        self.assertIsNotNone(own_cues)
        stages = rows(OPPORTUNITIES, "Stage on the 18 ordered comparisons")
        orders = []
        for i, index in enumerate(("Pair", "Crowded"), 1):
            first, reverse, both = [results[f"{index} {order}"]
                                    for order in ("first", "reverse", "union")]
            self.assertEqual([a + b for a, b in zip(first[:-1], reverse[:-1])], both[:-1])
            n, on_a, on_c, confident, eligible, chosen, usable, families = both
            orders.extend([first[-2], reverse[-2]])
            self.assertEqual(n, 18)
            # Every confident C on A also passes on C. Thus no other C on A
            # can add a nomination outside the intersection in this study.
            picks_on_a = int(stages[3][i])
            self.assertEqual([on_a, confident, eligible], [picks_on_a] * 3)
            self.assertEqual(chosen, usable)
            self.assertEqual(families, (3, 2)[i - 1])
            columns.append([on_a, on_c, confident, picks_on_a, int(own_cues[i]), usable])
        self.assertEqual(orders, [5, 4, 2, 0])
        self.assertIn("five and four with the pair, two and zero with all files", ARTICLE)
        self.assertIn("three of six families", ARTICLE)
        self.assertIn("two of six families", ARTICLE)
        expected = [["C confident on A", "C confident on C", "C confident on both",
                     "C picks A on A", "C picks A on C", "Usable on both"], *columns]
        self.assertEqual(rows(ARTICLE, "Result"), [list(map(str, r)) for r in zip(*expected)])
        self.assertIn("18 directions in each index", ARTICLE)
        self.assertIn("15 source recordings in six families", ARTICLE)
        self.assertIn("all 32 files", ARTICLE)
        self.assertIn("480 consecutive steps of 32 milliseconds", ARTICLE)
        self.assertIn("480 complete 32 ms steps", OPPORTUNITIES)

    def test_availability(self):
        families = rows(OPPORTUNITIES, "Families")
        self.assertEqual(sum(int(r[0]) for r in families), 6)
        self.assertEqual(sum(int(r[0]) * int(r[1]) for r in families), 18)
        for col, expected in [(2, (9, 3, 6)), (3, (2, 2, 1))]:
            counts = [int(r[col].split("→")[1]) for r in families for _ in range(int(r[0]))]
            self.assertEqual((sum(counts), sum(c > 0 for c in counts), max(counts)), expected)
        self.assertIn("six from one family alone", ARTICLE)
        self.assertIn("3/1/2 split", note(1525))
        self.assertIn("Three winners were copies of C, one was a copy of A and two", ARTICLE)
        self.assertIn("seven of ten confident version candidates", note(1524))
        self.assertIn("same 18 directions with the rest of the 32-file panel", ARTICLE)
        self.assertIn("ten unplayed candidates were confident and seven", ARTICLE)
        leads = rows(note(1521), "Required directions on a file pair")[0]
        self.assertEqual((leads[1], leads[5]), ("10", "3"))
        self.assertIn("10 / 10", note(1052))
        self.assertIn("ten groups to investigate", ARTICLE)
        self.assertIn("At most three had linked files", ARTICLE)
        self.assertIn("twelve fresh families including six", ARTICLE)


if __name__ == "__main__":
    unittest.main()
