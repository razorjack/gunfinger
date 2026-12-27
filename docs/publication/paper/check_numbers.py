#!/usr/bin/env python3
"""Check the numbers in both papers and their companion pages against the sources their comments cite.

Each run of text between two source comments is a group. Its numbers must
appear in one of the files named by the group's "src:" comments, or equal a
"derived:" expression of the group. Numbers of a group that cites an
experiment the evidence bundle covers are also compared with the values
that `evidence_bundle.py check` recomputed from the bundle (its output
file, optional): a number printed with d decimals is confirmed when some
value recomputed on a passing line of a cited experiment rounds to it at d
decimals. A number printed with a minus sign needs a negative value; one
printed without a sign (or with a plus) is compared with the value's
magnitude, since prose writes "21.95 points fewer"; a number followed by
"%" is also compared with 100 times a recomputed share. A match is a pool
match within the cited experiments' lines, so a coincidence is not
excluded. The rest are checked against text only; they do not change the
exit status.

    python3 check_numbers.py [--bundle-check work/s152/check.txt] [--list]

Exits 1 if any number is not found in its sources.
"""

import argparse
import csv
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

from figures import comparisons

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent.parent
NUMBER = re.compile(r"(?<![\w.])[+-]?\d[\d,]*(?:\.\d+)?")
NOTES = {
    "rescues": "public-rescues",
    "reproduction": "public-reproduction",
    "fixed-hits": "fixed-hit-replay",
    "scoring": "scoring-audit",
    "sufficiency": "hit-sufficiency",
}
RESEARCH = {
    "window-repeat": "2026-12-27-window-repeat",
    "paired-starts": "2026-12-27-placement-stability",
    "diversity": "2026-12-27-window-diversity",
    "weights": "2026-12-27-engine-weights",
    "short-timing": "2026-12-26-short-timing",
    "length-study": "2026-12-26-shared-length",
    "placement": "2026-12-26-cue-placement",
    "boundary-study": "2026-12-26-boundary-hits",
    "listening": "2026-12-26-listening-audit",
    "signals": "2026-12-26-shared-signals",
    "passage-results": "2026-12-26-gain-passage-results",
    "gain": "2026-12-26-refinement-gain",
    "contrast": "2026-12-26-spectral-results",
    "paired": "2026-12-26-window-statistics",
    "blends": "2026-12-26-blend-diagnosis",
    "mixing": "2026-12-25-mixing-conditions",
    "stability": "2026-12-25-threshold-stability",
    "repeat": "2026-12-26-repeat-mixing",
}
CORE = DOCS.parent / "crates/gunfinger-core/src"
IMPLEMENTATION = {
    "profile": CORE / "profile.rs",
    "peaks": CORE / "peaks.rs",
    "hashes": CORE / "hash.rs",
    "speeds": CORE / "speed.rs",
    "chains": CORE / "search/chains.rs",
    "refine": CORE / "search/refine.rs",
    "counting": DOCS.parent / "scripts/analysis/window_rules.py",
    "grid-example": DOCS.parent / "website/tests/site.ts",
}
SOURCE = re.compile(
    r"(?<![\w.,-])(0[0-9]{3}|10(?:[12389][01]|[467][012])|11(?:[01458][01]|6[0-2]|7[0-3])|12(?:[02][01]|1[012]|[56][0-3]|7[0-4]|8[0-6]|9[0-4])|13(?:0[0-7]|5[0-4]|6[01]|7[0-4]|8[01])|1441|adr-[0-9]{4}|lit|design|prior-work|methods|"
    + "|".join(map(re.escape, [*NOTES, *RESEARCH, *IMPLEMENTATION]))
    + r")(?![\w-]|[.,][0-9])"
)
BUNDLE_COVERED = {"0712", "0742", "0760", "0761", "0802", "0803", "0793", "0794", "0851", "0906"}
# Small integers (windows, seconds, ranks) and years are not data.
IGNORED = {str(n) for n in range(13)} | {
    "2003", "2011", "2014", "2016", "2017", "2018", "2019", "2021", "2026",
}


def normalise(token):
    token = token.replace(",", "").lstrip("+")
    if "." in token:
        token = token.rstrip("0").rstrip(".") or "0"
    return "0" if token in ("-0", "") else token


def numbers_in(text):
    text = re.sub(r"(?m)^#+ .*$", " ", text)  # headings
    text = re.sub(r"Sections? \d(\.\d)?( (to|and) \d(\.\d)?)?", " ", text)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"\[[A-Z][^\]]*\d{4}[^\]]*\]", " ", text)  # citations
    return [normalise(m.group()) for m in NUMBER.finditer(text)]


def source_path(name):
    if name in RESEARCH:
        return DOCS / f"research/{RESEARCH[name]}.md"
    if name in IMPLEMENTATION:
        return IMPLEMENTATION[name]
    if name == "methods":
        return HERE / "methods.md"
    if name == "sufficiency":
        return DOCS / "research/2026-12-22-hit-sufficiency.md"
    if name == "prior-work":
        return HERE / "prior-work.md"
    if name in NOTES:
        return DOCS / f"research/2026-12-21-{NOTES[name]}.md"
    if name == "lit":
        return DOCS / "research/2026-12-17-literature-review-notes.md"
    if name == "design":
        return DOCS / "research/2026-12-05-invariant-engine-design.md"
    folder, stem = ("adr", name[4:]) if name.startswith("adr-") else ("experiments", name)
    found = sorted((DOCS / folder).glob(f"{stem}-*.md"))
    if not found:
        raise SystemExit(f"no file for source {name}")
    return found[0]


def groups(draft):
    body = re.sub(r"\A<!--.*?-->", "", draft, flags=re.S).split("\n## References")[0]
    parts = re.split(r"(<!--.*?-->)", body, flags=re.S)
    text, comments = "", []
    for part in parts:
        if part.startswith("<!--"):
            comments.append(part)
            continue
        if part.strip():
            if comments:
                yield text, comments
            text, comments = part, []
        else:
            text += part
    yield text, comments


def bundle_values(path):
    """{experiment: [recomputed numbers, signed]} from the passing lines of the
    bundle check's output (`ok  NAME: published P, recomputed R`)."""
    values = {}
    if not path:
        return values
    for line in Path(path).read_text().splitlines():
        match = re.match(r"ok\s+(\S+) .*: published .*, recomputed (.*)$", line)
        if not match:
            continue
        found = [float(m.group().replace(",", "")) for m in NUMBER.finditer(match.group(2))]
        for exp in re.findall(r"\d{4}", match.group(1)):
            values.setdefault(exp, []).extend(found)
    return values


def signed_numbers(text):
    """The numbers of `text` as printed: (token, negative, percent), in the
    order of `numbers_in`."""
    text = re.sub(r"(?m)^#+ .*$", " ", text)
    text = re.sub(r"Sections? \d(\.\d)?( (to|and) \d(\.\d)?)?", " ", text)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"\[[A-Z][^\]]*\d{4}[^\]]*\]", " ", text)
    out = []
    for m in NUMBER.finditer(text):
        raw = m.group()
        negative = raw.startswith("-") or text[max(0, m.start() - 1):m.start()] in ("\u2212",)
        out.append((normalise(raw), negative, text[m.end():m.end() + 1] == "%"))
    return out


def recomputed(number, negative, percent, pool):
    digits = len(number.partition(".")[2])
    want = abs(float(number))
    for v in pool:
        candidates = [v] + ([100.0 * v] if percent and abs(v) <= 1.0 else [])
        for c in candidates:
            if negative and c >= 0:
                continue
            if round(abs(c), digits) == want:
                return True
    return False


def table(markdown, heading):
    lines = markdown.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("| " + heading + " |"))
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip().replace("**", "").replace("−", "-")
                     for cell in line.strip("|").split("|")])
    return rows


def check_tables(paper, engines, window):
    """Compare whole rows so a swap of two supported counts still fails."""
    errors = []

    def compare(label, actual, expected):
        if actual != expected:
            errors.append((label, f"got {actual}, expected {expected}"))

    def source(name, heading):
        return table(source_path(name).read_text(), heading)

    def headers(markdown):
        lines = markdown.splitlines()
        return [line for line, following in zip(lines, lines[1:])
                if line.startswith("|") and following.startswith("|--")]

    compare("Study columns", headers(paper), [
        "| Plays | First study | Extension |",
        "| Hits available or selected | First study | Extension |",
        "| Method | Both starts | Earlier only | Later only | Neither | Changed |",
    ])
    compare("Methods columns", headers(window), [
        "| Play | Original | Search | Recount | Misses | Both | Search only | Recount only | Neither | Strict |",
        "| Join | Original | Search | Recount | Both | Search only | Recount only | Neither |",
        "| Signal | Of 916 | Of 936 |",
        "| Plays, hits | Both | Two only | Pool only | Neither |",
        "| Rule, threshold | Related | Seen | New | Public | Margin, new | Margin, 3,000 |",
        "| Rule, hits | Pairs | Affected | Correct / 660 | Second panel correct / 470 |",
        "| Rule, hits | Any flagged file | Added | Beside target | Added versions |",
    ])
    compare("Engine columns", headers(engines), [
        "| Pair H | Triplet k | Related queries, pair / triplet | Pair | Triplet | Difference |",
        "| Pair H | Triplet k | Pair | Triplet | Difference |",
        "| Ceilings, related / other | H / k | Related | Other | 30 s difference | 60 s difference |",
    ])

    def transpose(records, labels):
        counts = [[f"{int(n):,}" for n in row[1:]] for row in records]
        return [list(row) for row in zip(labels, *counts, strict=True)]

    designs = source("paired", "Design")
    compare("Paired plays", table(paper, "Plays"), transpose(designs[:2], [
        "Generated", "Original found", "Search found", "Recount found",
        "Both recovered", "Search only", "Recount only", "Neither",
    ]))
    # A source also contains unsigned magnitudes. Recompute the signed gaps
    # and keep the two registered populations in the order of the article.
    gaps = []
    for _, total, _, search, recount, *_ in designs:
        difference = 100 * (int(recount) - int(search)) / int(total)
        gaps.append(f"{difference:+.2f}".replace("-", "−"))
    compare("Recount minus Search",
            re.findall(r"(?:Recount minus Search came to|The recall difference was) (\S+) points", paper),
            gaps)
    recorded = source_path("1081").read_text()
    intervals = re.findall(r"[−+]\d+\.\d+ (\[[−+]\d+\.\d+, [−+]\d+\.\d+\])", recorded)
    compare("Registered recall intervals", len(intervals), 2)
    compare("Recount minus Search intervals",
            re.findall(r"The recall difference was \S+ points (\[[^\]]+\])", paper),
            intervals)

    absolute = re.search(r"(\d+) heavy 15 s plays, L found (\d+), L\+S and L2r (\d+) each, (\d+) in union",
                         source_path("1111").read_text())
    total, original, each, union = absolute.groups()
    compare("Long fades in the opening", re.findall(r"each method found just \*\*(.*?)\*\*", paper),
            [f"{each} of {total}"])
    compare("Long fades at 15 s",
            re.findall(r"original rule found (\d+) of (\d+) plays\. Search and Recount found "
                       r"(\d+) each, \*\*(\d+) between them", paper),
            [(original, total, each, union)])

    stages = source("1101", "Population")[:2]
    compare("Recovery denominators", [row[1] for row in stages], ["96", "691"])
    compare("Replay", table(paper, "Hits available or selected"),
            transpose([row[1:] for row in stages], [
                "All available hits", "Only hits inside the play", "Earlier winners alone suffice",
                "All earlier winners survive", "Recount chose exactly those winners",
            ]))
    compare("Extension", table(window, "Join"),
            [[label, *[f"{int(n):,}" for n in counts]]
             for label, *counts in source("1081", "Join")])
    controls = source("blends", "Input or change")
    expected = []
    for label, index in [("Mixture", 0), ("Remove overlap inside play", 3),
                         ("Faded target alone", 5), ("Flat target alone", 6)]:
        row = controls[index]
        expected.append([label, row[1].split()[0], row[2].split()[0]])
    compare("Blend controls", table(window, "Signal"), expected)

    paired = source("1011", "Play")
    strict = source("1031", "Play")
    expected = []
    for row, retained in zip(paired[:-1], strict[:-1], strict=True):
        compare("strict join", row[0], retained[0])
        label = "All 702" if row[0] == "Plays" else row[0]
        expected.append([label, *row[1:], retained[-1]])
    compare("Public recoveries", table(window, "Play"), expected)

    expected = []
    for label, hits, *counts in source("1072", "Panel")[:4]:
        if label:
            panel = label.split(",")[0].replace("4000", "4,000")
        expected.append([panel + ", " + hits.replace("/", " / "), *[f"{int(n):,}" for n in counts]])
    compare("Two windows and pooling", sorted(table(window, "Plays, hits")), sorted(expected))

    points = json.loads((HERE / "figures/figure-2-points.json").read_text())["points"]
    operating = table(window, "Rule, threshold")
    compare("Figure 2 and operating points",
            [[row[0], row[3], row[5]] for row in operating],
            [[p["rule"], f"{p['plays_found_of_4000']:,}", f"{p['margin']:+d}"] for p in points])
    original = source("0795", "Rule at H (related named, of 419)")
    by_rule = {row[0].split(" (")[0]: row for row in original}
    brief = source("0761", "Brief plays found (of 150 each)")

    totals = source("0851", "Plays found, any overlap (117 per cell)")[-1][1:]
    keys = "L@240 L+S@240 L2r@240 V3@200 W2@187 A15@187 S15@187 Z20@114 L@187"
    public = dict(zip(keys.split(), totals, strict=True))
    public["L2r@198"] = source_path("0851").read_text().split("at its matched 198, ")[1].split(".")[0]
    _, _, both, two, pool, _ = source("1072", "Panel")[0]
    public["W2@240"] = str(int(both) + int(two))
    public["V3@240"] = str(int(both) + int(pool))
    for point, row in zip(points, operating):
        compare(point["data_key"] + " public", row[4], public[point["data_key"]])
        key = point["data_key"].replace("@", " ")
        if key == "L 187":
            compare(key, row[1:3] + row[6:], [brief[-1][2], brief[-2][2], "-"])
        else:
            label, seen, fresh, margin, older = by_rule[key]
            related = label.split("(")[1].rstrip(")")
            compare(key, row[1:4] + row[5:],
                    [related, seen, fresh, margin.split(", ")[1], older.split(", ")[1]])

    # Map the audit's joint W240/V242 row to each of the two published rules.
    shared = source("scoring", "First panel")
    expected = []
    for label, index in [("Default, 240", 0), ("Second search, 240 (historical)", None),
                         ("Shifted decision, 240", 1), ("Two windows, 240", 2),
                         ("Pooling, 242 with fallback", 2), ("Pooling, 240", 3),
                         ("Pooling, 200", 4), ("Two windows, 187", 5)]:
        if index is None:
            expected.append([label, "179", "–", "415", "306"])
        else:
            row = shared[index]
            expected.append([label, row[1], row[3], row[8], row[9]])
    compare("Shared passages", table(window, "Rule, hits"), expected)

    labels = ["Default, 240", "Second search, 240", "Shifted decision, 240",
              "Two windows, 240", "Pooling, 200", "Pooling, 242 with fallback"]
    # The absent arm is in prose. Present column 5 happens to agree, but
    # measures a different outcome and cannot establish the absent count.
    absent_arm = source_path("0941").read_text().split("**Absent arm")[1]
    additions = absent_arm.split("Newly over today: ")[1].split(". (d1)")[0]
    expected = []
    for label, absent, present, added in zip(labels, source("0921", "Rule"),
                                      source("0941", "Rule")[:6], additions.split("; "), strict=True):
        compare("Rule in 0921 and 0941", absent[0], present[0])
        counts = [absent[1], absent[2], present[4], "–" if label == labels[0] else added]
        expected.append([label, *[cell.split()[0].replace("-", "–") for cell in counts]])
    compare("New recordings", table(window, "Rule, hits | Any flagged file"), expected)

    budgets = source("0802", "Budget (related / other per h)")
    expected = []
    for budget, reading, rules, related, other, _, short, long in budgets:
        if reading == "strict":
            thresholds = rules.split(" / ")[0] + " / " + rules.split("(")[1].rstrip(")")
            expected.append([budget[3:], thresholds, related, other,
                             short.split("]")[0] + "]", long.split("]")[0] + "]"])
    compare("Joint ceilings", table(engines, "Ceilings, related / other"), expected)
    private = source("0741", "Material")[0]
    expected = []
    for h, k, related, index in [("240", "0", "105 / 181", 1),
                                 ("131", "0", "181 / 181", 2),
                                 ("240", "+21", "105 / 105", 4)]:
        counts, difference = private[index].split(", ", 1)
        expected.append([h, k, related, *counts.split(" / "), difference])
    # The lower point on the same cost plateau is in the prose of 0741.
    expected.append(["220", "+21", "105 / 105", "645", "676", "+2.9"])
    compare("Private engines", table(engines, "Pair H | Triplet k | Related queries, pair / triplet"),
            expected)

    public = source("0853", "Effect (audible plays)")[-1]
    own = source_path("0853").read_text().split("lead at the engines' own rules (")[1].split(")")[0].replace(" points", "")
    compare("Public engines", table(engines, "Pair H | Triplet k | Pair"), [
        ["240", "0", public[1], public[3], own],
        ["131", "0", public[2], public[3], public[5]],
        ["240", "+21", public[1], public[4], public[6]],
    ])

    for heading, total, digits in [("Related queries, pair / triplet", 1080, 1),
                                    ("Pair", 3542, 2)]:
        for row in table(engines, "Pair H | Triplet k | " + heading):
            pair, triplet, difference = row[-3:]
            net = int(triplet.replace(",", "")) - int(pair.replace(",", ""))
            compare(f"Triplet minus pair, {total}, {row[:2]}", difference.split()[0],
                    f"{100 * net / total:+.{digits}f}")
    return errors


def check_passages(note, engines, paper, findings):
    """Check outcomes by rule, including small counts skipped by the text scan."""
    errors = []

    def compare(label, actual, expected):
        if actual != expected:
            errors.append((label, f"got {actual}, expected {expected}"))

    results = source_path("passage-results").read_text()
    present = table(results, "Index")[:2]
    compare("Partial rules", [row[:2] for row in present], [["Present", "L"], ["Present", "B"]])
    outcomes = [list(map(int, row[2:6])) for row in present]
    totals = [sum(row) for row in outcomes]
    compare("Queries per rule", totals, [576, 576])
    compare("Partial cue denominators", re.findall(r"same (\d+) queries with the source", note),
            [str(totals[0])])
    compare("Partial headers", [line for line in note.splitlines() if line.startswith("| ")
                                and "Default" in line], [
        "| Files named | Default | Shifted |", "| Cue and result | Default | Shifted |"])
    labels = ["Source alone", "Source and relatives", "Relatives alone", "None"]
    compare("Partial outcomes", table(note, "Files named"),
            [[label, str(left), str(right)] for label, left, right in zip(labels, *outcomes, strict=True)])

    durations = table(results, "Condition")[:2]
    compare("Duration denominators", re.findall(r"Each duration has (\d+) queries", note),
            list(dict.fromkeys(row[1] for row in durations)))
    expected, changes = [], []
    for duration, _, left, right, _ in durations:
        for index, label in enumerate(["found", "clean"]):
            a, b = left.split(" / ")[index], right.split(" / ")[index]
            expected.append([f"{duration} {label}", a, b])
            if index == 1:
                changes.append(f"{int(b) - int(a):+d}".replace("-", "−"))
    compare("Duration breakdown", table(note, "Cue and result"), expected)
    compare("Clean changes", re.findall(r"\*\*([+−]\d+)\*\*", note), changes)
    default, shifted = outcomes
    sources = [sum(row[:2]) for row in outcomes]
    compare("Source totals", re.findall(
        r"The source appeared on (\d+) queries by default and (\d+) with the shift", note),
        [tuple(map(str, sources))])
    gain = sources[1] - sources[0]
    headline = [(str(totals[0]), str(gain), "six")]
    compare("Paper headline", re.findall(
        r"On (\d+) synthetic queries with the source indexed, Recount gained \*\*(\d+) source credits"
        r".*?net gain was \*\*(\w+)\*\*", paper), headline)
    compare("Findings headline", re.findall(
        r"On (\d+) queries the shift found the source (\d+) more times. It gave us just (\w+) more",
        findings), headline)
    compare("Source and clean gains", re.findall(
        r"(\d+) more source credits but only (\w+) more clean answers", note), [(str(gain), "six")])
    compare("Net clean gain", shifted[0] - default[0], 6)

    # Count queries with any relative separately from the files they returned.
    affected = [sum(row[1:3]) for row in outcomes]
    pairs = [int(row[-1]) for row in present]
    compare("Additional pairs and queries",
            re.findall(r"added (\d+) such pairs across (\d+) newly affected queries", note),
            [(str(pairs[1] - pairs[0]), str(affected[1] - affected[0]))])
    compare("Affected queries", re.findall(
        r"A relative appeared on (\d+) queries by default and (\d+) with the shift", note),
        [tuple(map(str, affected))])
    compare("Wrong pairs", re.findall(r"gives (\d+) and (\d+) wrong query-file pairs", note),
            [tuple(map(str, pairs))])
    other = table(source_path("listening").read_text(), "Rule | d2 recording-file pairs")
    compare("Other files and affected queries",
            re.findall(r"([0-9]+) “other” query-file pairs on (\d+) queries and triplets had (\d+) on (\d+)",
                       engines), [tuple(other[2][2:4] + other[3][2:4])])
    contrast = table(source_path("1173").read_text(), "Addition to B")[0]
    compare("Contrast tie", contrast[1], contrast[2])
    compare("Contrast pilot", re.findall(r"score, \*\*([0-9/]+)\*\*.*?gained \*\*zero of (\d+)", note),
            [(contrast[1], "240")])
    mixed = table(source_path("1141").read_text(), "15 s play")[-1]
    compare("Gain on mixed plays", re.findall(
        r"batch of (\d+) blends lasting 15 seconds, two searches went from (\d+) to (\d+) credits", note),
        [tuple(mixed[1:4])])

    replay = source_path("1181").read_text()
    primary = table(replay, "Rule | Source | Clean")[0]
    compare("Default gain replay", [primary[0], primary[-1]], ["Default L", "0 / 0"])
    compare("Default clean answers with gain", re.findall(
        r"gain clean answers on the (\d+) partial cues with the source indexed\. It stayed at (\d+)", note),
        [(str(totals[0]), primary[2])])
    counts = re.findall(r"(\w+) new wrong query-file pairs across two catalogues,\s+"
                        r"(\w+) new ambiguous assertions", replay)
    compare("Full-copy source counts", len(counts), 1)
    compare("Full-copy errors and assertions per rule", re.findall(
        r"(\w+) new wrong query-file pairs per rule across the two catalogues\. "
        r"Counting the source too gives (\w+) new assertions per rule", note), counts)
    return errors


def check_placement(note, study):
    """Match both states to the source-present rows, including the zero cells."""
    errors = []

    def compare(label, actual, expected):
        if actual != expected:
            errors.append((label, f"got {actual}, expected {expected}"))

    def claim(label, pattern, *expected):
        compare(label, re.findall(pattern, note), [tuple(map(str, expected))])

    lengths = table(source_path("1201").read_text(), "Copied")
    affected = {length: int(count) for length, rule, _, count, *_ in lengths if rule == "Shifted"}
    sides = table(source_path("length-study").read_text(), "Condition")[:4]
    total = sum(int(row[1]) for row in sides)
    compare("Unique before, then unique after", [row[0] for row in sides],
            ["Before, 2 s", "Before, 6.992 s", "After, 2 s", "After, 6.992 s"])
    counts = [int(row[-1].split()[0]) for row in sides]
    compare("Shared last only", [sum(counts[:2]), sum(counts[2:])], [affected["12 s"], 0])
    claim("Length comparison", r"same (\d+) queries with (\d+)-second cues and changed only the two relatives"
          r".*?from (\d+) to (\d+) seconds.*?all (\d+) queries to \*\*(\d+) of (\d+)\*\*"
          r".*?\(2 and 6.992 seconds\), all (\d+) had the shared part at the end",
          total, 24, 18, 12, affected["18 s"], affected["12 s"], total, affected["12 s"])

    placement = source_path("placement").read_text()
    paired = [row for row in table(placement, "Rule with A") if row[0] == "Shifted"]
    compare("Paired changes with source", [r[:3] + r[4:8] for r in paired],
            table(source_path("1212").read_text(), "Rule")[:2])
    n = int(re.findall(r"Each row below follows (\d+) queries", placement)[0])
    compare("Queries per side", n, 24 * 3)
    claim("Design", r"kept the (\d+)-second copies.*?in a (\d+)-second recording.*?different (\d+)-second cue"
          r".*?same (\d+) families.*?giving (\d+) queries per strip", 12, 32, 24, 24, n)

    # Read the two cells per side independently of the paired change totals.
    rows = table(placement, "Duration (s)")
    states = []
    for durations, onset, last, first, grid in rows:
        if "32" in durations.split(", ") and onset in ("2", "4"):
            states.append(dict(onset=int(onset), last=int(last.split()[0]), first=int(first.split()[0])))
            compare("Grid with two interior boundaries", grid, "Additional, " + ("last" if onset == "2" else "first"))
    compare("Figure data", study, dict(querySeconds=32, cueSeconds=24, copySeconds=12,
            original=list(range(10, 32, 10)), additional=list(range(5, 32, 10)),
            queriesPerSide=n, placements=states))
    before, after = states
    for row, side in zip(paired, ["last", "first"], strict=True):
        compare("Order and direction", row[1:4],
                ["2 → 4", side.title(), f"{before[side]} → {after[side]}"])
    claim("Figure caption", r"Under the shifted rule, move the start from (\d+) to (\d+) seconds. With the copy last,"
          r".*?falls from \*\*(\d+) to (\d+)\*\*. With the copy first, it rises from \*\*(\d+) to (\d+)\*\*."
          r" Each count is out of (\d+)",
          before["onset"], after["onset"], before["last"], after["last"], before["first"], after["first"], n)
    claim("Shared intervals", r"ending moved from (\d+)–(\d+) s to (\d+)–(\d+) s.*?"
          r"opening moved from (\d+)–(\d+) s to (\d+)–(\d+) s", 14, 26, 16, 28, 2, 14, 4, 16)
    cleared, added = int(paired[0][4]), int(paired[1][5])
    compare("Net increase", added - cleared, 6)
    claim("Paired effects", r"We saw \*\*(\d+) changed answers\*\*. On (\d+) queries the extra names disappeared."
          r" On (\d+) others a relative appeared. The net increase was only \*\*(\w+) affected queries",
          cleared + added, cleared, added, "six")
    claim("File effects", r"dropped (\d+) wrong names with the copy last and added (\d+) with the copy first",
          paired[0][6], paired[1][7])

    edge = table(source_path("1221").read_text(), "Copy")[1]
    compare("Exceptions per index", edge[:5], ["Last", "3.008", "6", "9", "2"])
    claim("Mapped splice", r"In a (\d+)-second recording the cue started at ([\d.]+) s. With the copy last,"
          r".*?lined up with \*\*([\d.]+) s", 36, edge[1], 15.008)
    claim("Boundary exceptions", r"Yet (\w+) queries in (\w+) families produced (\w+) wrong query-file pairs",
          "six", "two", "nine")
    hits = table(source_path("boundary-study").read_text(), "Window on additional grid")
    compare("Crossing hits", hits[0], ["[5,15)", "4", "No qualifying line"])
    claim("Frame and window", r"Two peaks just before (\d+) s each paired with the same two later peaks."
          r" Those \*\*(\w+) hits\*\*.*?in the (\d+)–(\d+) s window.*?one (\d+) ms analysis frame",
          15, "four", 5, 15, 128)
    claim("Fixed fits", r"All (\w+) still had at least (\d+) hits, but only (\w+) windows qualified",
          "nine", 240, "two")
    return errors


def check_timing(note):
    """Check directions and denominators, including counts shared by several studies."""
    errors = []

    def require(text):
        if text not in note:
            errors.append(("Timing", f"missing {text!r}"))

    def rows(name, heading):
        return table(source_path(name).read_text(), heading)

    pairs = 24 * 2 * 3 * 2
    require("24 families of pulsed tones")
    require("15-second play, or *cue*, shared 12 seconds")
    require(f"2 or 6.992 seconds. That gave us **{pairs} pairs**")
    require("extended each 23-second recording to 33 seconds")
    require("within the 33-second recording")
    require("only at the end changed no reported segment")
    require("lost hits on 140 of 144 pairs")
    require("stayed confident throughout")

    answers = rows("1261", "A indexed")
    fits = rows("1262", "File")
    exchange = rows("1273", "Phase")
    outcomes = rows("short-timing", "Index | Rule | Phase | A alone")
    winners = source_path("1272").read_text()
    neighbouring, = re.findall(r"In (\d+)/28 and 33/39 misses", winners)
    for rule, phase, changed, _, early, late, gains, losses, _ in answers:
        early, late, gains, losses = map(int, (early, late, gains, losses))
        outcome, = [r for r in outcomes if r[:3] == ["With A", rule, phase]]
        counts = [list(map(int, cell.split(" → "))) for cell in outcome[3:7]]
        if [sum(column) for column in zip(*counts)] != [pairs, pairs]:
            errors.append(("Timing", f"{rule} {phase} answers do not cover the paired cues"))
        if [sum(column) for column in zip(*counts[:2])] != [early, late] or outcome[9] != changed:
            errors.append(("Timing", f"{rule} {phase} disagrees with the answer breakdown"))
        if early + gains - losses != late:
            errors.append(("Timing", f"{rule} {phase} source credits do not reconcile"))
        if rule == "Default":
            if phase == "0":
                require(f"default changed {changed} answers and went from {early} source credits to {late}")
            continue

        source = gains + losses
        fit, = [r for r in fits if r[:3] == ["A", rule, phase]]
        one_chain = int(fit[3]) + int(fit[4])
        if phase == "64":
            require(f"{source} source changes under shifted in the repeat, {one_chain} lacked a chain")
            require(f"All {one_chain}, like the original 28")
            continue

        require(f"With shifted, the set of confident files changed in **{changed} of {pairs} pairs**")
        require(f"In four, only the unplayed files changed. In the other **{source}**")
        require(f"appeared {gains} times and disappeared {losses} times")
        require(f"from {early} answers to {late}")
        require(f"**{one_chain} of the {source}** had a source chain at only one placement")
        require(f"Of the remaining {source - one_chain}, ten had equivalent alignments")
        require("The other two had different alignments")
        if int(changed) != source + 4 or int(fit[-1]) != source - one_chain - 2:
            errors.append(("Timing", "copy-only changes or recoveries do not reconcile"))

        # Only the one-sided chains with a shifted source gain or loss enter this test.
        selected = [r for r in exchange if r[0] == phase and r[1] in ("Gain", "Loss")]
        if [r[2] for r in selected] != fit[3:5]:
            errors.append(("Timing", "exchange disagrees with late-only and early-only chains"))
        both = sum(int(r[5]) for r in selected)
        require(f"won successive windows in **{neighbouring} of {one_chain} cases**")
        require(f"In **{both} of {one_chain} pairs** the chain appeared where it had been missing")
        require("and disappeared where it had formed")

    require("before selecting lines in each window. All other lines stayed in place")
    require("half a normal frame step (64 samples)")
    require("source frames on the first pass at normal speed")
    require("every 128 samples. Ten seconds is 80,000 samples, exactly 625 steps")
    slow, fast = 0.996, 1.004
    require(f"At speeds of {slow} and {fast} the steps are {round(128/slow)} and {round(128/fast)}")
    require("| Lines | First window | Next window |")
    require("Would link</span> | 1.000<br>10 hits | 1.000<br>10 hits |")
    require(f"Cannot link</span> | **{slow}**<br>11 hits | **{fast}**<br>11 hits |")
    require("0.4% slow and the other 0.4% fast")
    require(f"differ by **{fast - slow:.3f}**. The limit is **{1.5 * 0.004:.3f}**")
    return errors


def check_recipe(recipe):
    expected = [
        ["`v2`", "`fdc117ce`", "`lines-chains-v2`", "No"],
        ["`v3`", "`35ba5311`", "`lines-chains-v3`", "No"],
        ["`current`", "Pinned after the shared identification change", "`lines-chains-v3`",
         "Yes, for either matcher"],
    ]
    errors = []
    if table(recipe, "Package") != expected:
        errors.append(("Recipe", "package revisions, matchers or checker availability differ"))
    steps = [
        'tool="$PWD/scripts/analysis/window_package.py"',
        'package=current', 'src="$scratch/$package"', 'run="$scratch/$package-run"',
        *[f'python3 -IB "$tool" {action} "$package" "$src"'
          for action in ("export", "verify", "attach", "check")],
        'cd "$src"', 'export CARGO_NET_OFFLINE=true',
        'python3 -IB scripts/analysis/reproduce_mixing.py --archives-dir "$archives" --out "$run" --jobs 8',
        'python3 -IB scripts/analysis/hit_sufficiency.py public "$run/control" > "$scratch/$package-sufficiency.json"',
        'python3 -IB "$tool" check "$package" "$src"',
        'python3 -IB "$tool" export current "$scratch/current"',
        'python3 -IB "$tool" verify current "$scratch/current"',
        'cd "$scratch/current"',
    ]
    section = recipe.partition("## Run from a local source package")[2].split("\n## ")[0]
    lines = iter(section.splitlines())
    for step in steps:
        if step not in lines:
            errors.append(("Recipe", f"missing or out of order: {step}"))
            break
    section = recipe.partition("## Check the paper against the results")[2].split("\n## ")[0]
    tool = "python3 -IB docs/publication/paper/check_results.py "
    expected = [tool + flags for flags in ('--v2 "$run"', '--v3 "$run"', '--v2 "$v2" --v3 "$v3"')]
    if [line for line in section.splitlines() if line.startswith("python3 ")] != expected:
        errors.append(("Recipe", "paper check commands or order differ"))
    return errors


def check_revision(paper, methods, timing, shared, engines, links, weights):
    """Check the selected cohorts, paired margins and both figure inputs."""
    errors = []

    def compare(label, actual, expected):
        if actual != expected:
            errors.append((label, f"got {actual}, expected {expected}"))

    def require(article, *claims):
        for claim in claims:
            if claim not in article:
                errors.append(("Revision", f"missing {claim!r}"))

    def rows(name):
        with (DOCS / f"research/2026-12-27-{name}.csv").open(newline="") as stream:
            return list(csv.DictReader(stream))

    def totals(group, fields):
        return [sum(int(row[field]) for row in group) for field in fields.split()]

    compare("Version changes",
            [row[5:7] for row in table(source_path("window-repeat").read_text(), "Population")[:2]],
            [["48 to 49", "33 to 33"], ["366 to 365", "272 to 271"]])
    require(paper, "**563 to 562**", "**48 to 49 of 96**", "**366 to 365 of 691**",
            "allowing losses still gave 94", "exactly the frozen set on 33")
    require(methods, "49 of 96 [40.5%, 61.3%]", "365 of 691 [47.0%, 58.7%]",
            "271 instead of 272", "Recount alone five and neither 138")

    pairs = [r for r in rows("placement-stability") if r["cell"] == "all"]
    compare("Paired policies", [r["policy"] for r in pairs], ["default", "search", "recount"])
    paired = []
    for label, row in zip(["Original", "Search", "Recount"], pairs):
        counts = totals([row], "twice early_only late_only neither once")
        compare(label, [sum(counts[:4]), sum(counts[1:3])], [2808, counts[-1]])
        paired.append([label, *[f"{n:,}" for n in counts]])
    compare("Both starts", table(paper, "Method"), paired)
    changes = table(source_path("paired-starts").read_text(), "Change")[4:8]
    compare("Double misses to both", changes[0][-1], "0")
    complete = int(changes[1][-1]) + int(changes[2][-1])
    reached = int(changes[0][3]) + int(changes[0][4])
    require(paper, f"**{complete + reached} extra credits** from Recount, **{complete}**",
            f"other **{reached}** reached")

    search = pairs[1]
    twice, neither = totals([search], "twice neither")
    require(methods, f"With Search, {twice + neither:,} blends gave the same answer twice.",
            f"Only {twice:,} were successes at both starts", f"{neither:,} double misses")
    require(paper, f"the {complete + reached} extra credits split")
    compare("Reader replay", table(source_path("1441").read_text(), "Method"), paired)
    recipe = (HERE / "../unmixdb-window-test.md").read_text()
    errors.extend(check_recipe(recipe))
    require(" ".join(recipe.split()), f"Of {complete + reached} extra Recount credits, {complete} complete a pair "
            f"and {reached} reach a double miss once.", "No double miss gains both starts.")
    for version in ("v2", "v3"):
        require(recipe, f'python3 -IB scripts/analysis/check_paired_starts.py --matcher {version} "$run"')

    first = [r for r in rows("first-windows") if r["rule"] == "shifted"]
    for phase in ["0", "64"]:
        for cohort in ["prior", "new"]:
            cell = [r for r in first if r["phase"] == phase and r["errors"] == cohort]
            compare("First-window roles", [r["role"] for r in cell], ["error", "source"])
            compare("No equal counts", int(cell[0]["max_n"]) < int(cell[1]["min_n"]), True)
    cases = [r for r in first if r["role"] == "error"]
    controls = [r for r in first if r["role"] == "source"]
    compare("First-window limits", [max(int(r["max_n"]) for r in cases),
            max(int(r["max_frames"]) for r in cases), min(int(r["min_n"]) for r in controls),
            min(int(r["min_frames"]) for r in controls)], [4, 2, 17, 11])
    windows = {(r["cohort"], r["unit"]): r for r in rows("window-diversity")}
    for cohort, count, single, hits, frames in [
        ("complete", complete, 2, 28, 13), ("reach", reached, 1, 6, 5)
    ]:
        row = windows[f"music/shifted/{cohort}", "weak"]
        compare(cohort, totals([row], "n one_frame median_n median_frames"), [count, single, hits, frames])
    for arm in ["present", "missing"]:
        row = windows[f"shifted/64/{arm}/error/new", "first"]
        compare("New errors", totals([row], "n one_frame"), [9, 6])
    compare("Dropped windows", int(windows["music/shifted/ordinary", "all_windows"]["one_frame"]), 30)
    compare("Lost files", int(windows["music/shifted/lost", "first"]["n"]), 7)
    require(shared, "No controls matched on hit count", "at least 17 hits in at least 11 frames",
            "30 winning windows", "20 that failed", "13 times", "Seven correct answers disappeared",
            "three of the nine survived", "28 hits from 13 frames", "six hits and five frames")

    clean, wrong = [table(source_path(name).read_text(), "Rule")[0] for name in ("1281", "1282")]
    compare("Report selections", (clean[:2], wrong[:2]), (["Shifted", "0"], ["Shifted", "0"]))
    compare("Omission", wrong[5:7], wrong[7:9])
    compare("Placements", links["placements"], 288 * 2)
    for field, cell in [("clean", clean[4]), ("wrong", wrong[5]), ("affected", wrong[6])]:
        compare(field, [links[key][field] for key in ("ordinary", "compatible")],
                [int(n) for n in cell.split(" → ")])
    require(timing, "45 answers became clean and one stopped being clean", "425 to 469",
            "43 to 50, affecting 46 reports instead of 39", "same seven appeared")

    counts = [r for r in rows("engine-counts") if r["setting"] == "B4-joint"]
    compare("Thresholds", {(r["H"], r["k"], r["original_risk"]) for r in counts},
            {("75", "-55", "within")})
    rest = [r for r in counts if r["group"] == "rest"]
    interruptions = [r for r in counts if r["group"] in ("fixed", "drawn")]
    speed = [r for r in rest if r["condition"] == "pitch-ride-2pct"]
    compare("Conditions", [len(rest), len(interruptions), len(speed)], [12, 6, 1])
    for key, group, wins in [("interrupted", interruptions, [238, 0]),
                             ("other", rest, [88, 116]), ("speed", speed, [0, 54])]:
        compare(key, totals(group, "queries pair triplet pair_only triplet_only"),
                [*(weights[key][field] for field in ("queries", "pair", "triplet")), *wins])
    scenarios = {r["scenario"]: r for r in rows("engine-weights") if r["setting"] == "B4-joint"}

    def gap(group):
        total, pair, triplet = totals(group, "queries pair triplet")
        return Fraction(triplet - pair, total)

    for name, group in [("observed", rest), ("omit pitch-ride-2pct", [r for r in rest if r not in speed])]:
        row = scenarios[name]
        a, b = gap(group), gap(interruptions)
        x = Fraction(536, 2200)
        compare(name, [str(a), str(b), str((1-x)*a+x*b), str(a/(a-b)) if a > 0 else ""],
                [row[key] for key in ("rest_gap", "interrupted_gap", "at_536_of_2200", "tie")])
        if name != "observed":
            compare("Remaining frequencies", str(gap(group + interruptions)), row["after_deletion"])
    require(engines, "**238** of the 536", "pairs alone answered 88 and triplets alone 116",
            "**67/1835**", "24.36%", "+1.68 points", "−9.55", "−44.40",
            "pairs lead by 26 on 1,526", "536 of 2,062")
    for name, render, data in [("search-links", comparisons.links, links),
                               ("engine-weights", comparisons.weights, weights)]:
        if (HERE / f"figures/{name}.svg").read_text() != render(data):
            errors.append((name, "redraw the Markdown figure"))
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle-check")
    parser.add_argument("--list", action="store_true", help="list the numbers checked against text only")
    args = parser.parse_args()
    papers = ["draft.md", "engines.md", "methods.md", "../findings.md", "open-questions.md",
              "shared-passages.md", "search-timing.md"]
    covered = bundle_values(args.bundle_check)
    cache, missing, checked, confirmed, text_only_covered = {}, [], 0, 0, []
    for paper in papers:
        draft = (HERE / paper).read_text()
        for text, comments in groups(draft):
            printed = [x for x in signed_numbers(text) if x[0] not in IGNORED]
            if not printed:
                continue
            names, allowed = set(), set()
            for comment in comments:
                for line in comment.splitlines():
                    if "src:" in line:
                        names.update(SOURCE.findall(line.split("src:", 1)[1]))
                    if "derived:" in line:
                        expr, _, shown = line.split("derived:", 1)[1].rstrip(" ->").rpartition("=")
                        value = eval(expr, {"__builtins__": {}})  # expressions written in this file
                        digits = len(shown.strip().partition(".")[2])
                        if round(value, digits) != float(shown):
                            missing.append((text.strip()[:60], f"derived {expr.strip()} = {value}, shown {shown.strip()}"))
                        allowed.add(normalise(shown.strip()))
            pool = set(allowed)
            for name in names:
                if name not in cache:
                    found = numbers_in(source_path(name).read_text())
                    cache[name] = set(found) | {n.lstrip("-") for n in found}
                pool |= cache[name]
            cited = names & BUNDLE_COVERED
            bundle_pool = [v for n in cited for v in covered.get(n, [])]
            for number, negative, percent in printed:
                checked += 1
                if bundle_pool and recomputed(number, negative, percent, bundle_pool):
                    confirmed += 1
                elif cited:
                    text_only_covered.append((number, sorted(cited), text.strip()[:50]))
                if number not in pool:
                    missing.append((text.strip()[:60], f"{number} not in {sorted(names) or 'no source'}"))
    missing.extend(check_tables(*[(HERE / name).read_text() for name in papers[:3]]))
    missing.extend(check_passages((HERE / "shared-passages.md").read_text(),
                                  (HERE / "engines.md").read_text(),
                                  (HERE / "draft.md").read_text(),
                                  (HERE / "../findings.md").read_text()))
    missing.extend(check_placement((HERE / "shared-passages.md").read_text(),
                                   json.loads((HERE / "figures/cue-placement.json").read_text())))
    missing.extend(check_timing((HERE / "search-timing.md").read_text()))
    missing.extend(check_revision(
        *[(HERE / name).read_text() for name in
          ("draft.md", "methods.md", "search-timing.md", "shared-passages.md", "engines.md")],
        *[json.loads((HERE / f"figures/{name}.json").read_text())
          for name in ("search-links", "engine-weights")]))
    for where, what in missing:
        print(f"MISSING  {what}  [{where!r}]")
    if args.list:
        for number, cited, where in text_only_covered:
            print(f"TEXT     {number}  {cited}  [{where!r}]")
    print(f"{checked} numbers checked, {len(missing)} not found in their sources; "
          f"{confirmed} also equal to a value the bundle check recomputed; "
          f"{len(text_only_covered)} more cite a covered experiment but match no recomputed value; "
          f"{checked - confirmed - len(text_only_covered)} cite no covered experiment (text only)")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
