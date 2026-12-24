"""Draw both paper figures with the standard library.

Pass --bundle-check path/to/check.txt (or check.json) from the 0931 bundle
check. Figure 2 combines its recomputed strongest candidates with the
committed play counts. The website reads the same counts and points.
"""

import argparse
import json
import pathlib
import re
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
FRESH = REPO / "docs/experiments/data/0794-window-rules-figure.json"
PUBLIC = HERE / "figure-1-bins.json"

RULES = [
    ("L@240", "three-window, 240", "#222", "circle"),
    ("L+S@240", "second search, 240", "#ac5600", "square"),
    ("L2r@240", "shifted decision, 240", "#0066a1", "triangle"),
    ("V3@200", "overlapping-window, 200", "#007354", "diamond"),
]


def canvas(title, description, height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" '
            f'viewBox="0 0 1000 {height}" font-family="sans-serif" font-size="16" fill="#222">',
            f'<title>{title}</title><desc>{description}</desc>',
            '<rect width="100%" height="100%" fill="white"/>']


def label(x, y, text, anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}">{text}</text>'


def marker(x, y, colour, shape, title):
    symbols = {
        "circle": '<circle r="4"/>',
        "square": '<rect x="-4" y="-4" width="8" height="8"/>',
        "triangle": '<path d="M0 -5 L4.5 4 H-4.5Z"/>',
        "diamond": '<path d="M0 -5 L5 0 L0 5 L-5 0Z"/>',
    }
    return (f'<g transform="translate({x:.2f} {y:.2f})" fill="{colour}">'
            f'<title>{title}</title>{symbols[shape]}</g>')


def fresh_by_onset(rows, rule, seconds):
    found = defaultdict(int)
    plays = defaultdict(int)
    for r in rows:
        if r["rule"] == rule and r["seconds"] == seconds:
            found[r["onset_in_window"]] += r["found"]
            plays[r["onset_in_window"]] += r["plays"]
    xs = sorted(plays)
    return xs, [found[x] / plays[x] for x in xs], [plays[x] for x in xs]


def public_by_phase(plays, rule, seconds):
    found = defaultdict(int)
    count = defaultdict(int)
    for p in plays:
        if p["length_seconds"] == seconds:
            b = p["second"]
            found[b] += p["found"][rule]
            count[b] += p["plays"]
    xs = sorted(count)
    return xs, [found[x] / count[x] for x in xs], [count[x] for x in xs]


def public_bins(data):
    if set(data) != {"bins"} or not isinstance(data["bins"], list):
        raise ValueError("unexpected phase document")
    public = data["bins"]
    expected = {(n, s) for n in (15, 20) for s in range(10)}
    for row in public:
        if (set(row) != {"length_seconds", "second", "plays", "found"}
                or set(row["found"]) != {rule[0] for rule in RULES}):
            raise ValueError("unexpected phase fields")
        n, second, count = row["length_seconds"], row["second"], row["plays"]
        if (type(second) is not int or (n, second) not in expected or type(count) is not int or count < 1
                or any(type(v) is not int or not 0 <= v <= count for v in row["found"].values())):
            raise ValueError("invalid phase bin")
        expected.remove((n, second))
    if expected:
        raise ValueError("missing phase bin")
    return public


def figure_1(out):
    fresh = json.loads(FRESH.read_text())["fresh"]["rows"]
    public = public_bins(json.loads(PUBLIC.read_text()))
    svg = canvas("Share of plays found by start time",
                 "Symbols for four rules are spaced within each one-second bin. "
                 "The dashed divider marks five seconds.", 690)
    for i, (_, name, colour, shape) in enumerate(RULES):
        svg.extend([marker(25 + i * 235, 26, colour, shape, name), label(38 + i * 235, 31, name)])
    counts = {}
    for row, seconds in enumerate((15, 20)):
        for col, (title, getter, data) in enumerate((
            ("Private", fresh_by_onset, fresh), ("Public", public_by_phase, public)
        )):
            left, bottom = 54 + 490 * col, 290 + 300 * row
            for tick in range(6):
                y = bottom - tick * 38
                svg.append(label(left - 10, y + 5, f"{tick / 5:.1f}", "end"))
                svg.append(f'<path d="M{left} {y}h430" stroke="#ddd"/>')
            svg.append(f'<path d="M{left + 215} {bottom}v-190" stroke="#666" stroke-dasharray="4 4"/>')
            for second in range(10):
                svg.append(label(left + (second + 0.5) * 43, bottom + 24, second, "middle"))
            for index, (key, name, colour, shape) in enumerate(RULES):
                xs, ys, ns = getter(data, key, seconds)
                assert xs == list(range(10))
                if index == 0:
                    denominators = ns
                    counts[col, seconds] = min(ns), max(ns)
                    svg.append(label(left, bottom - 215,
                                     f"{title}, {seconds} s plays · {min(ns)}-{max(ns)} per bin"))
                assert ns == denominators
                for second, share, total in zip(xs, ys, ns, strict=True):
                    x = left + (second + (index + 0.5) / 4) * 43
                    y = bottom - 190 * share
                    note = f"{name}, [{second}, {second + 1}) s, {round(share * total)} of {total}"
                    svg.append(marker(x, y, colour, shape, note))
    svg.append(label(500, 654, "Share found by start phase in one-second bins (labels give lower bounds)", "middle"))
    out.write_text("\n".join([*svg, "</svg>", ""]))
    return counts


FIG2 = [
    # (label, rule key in the 0794 figure data, bundle table key that holds
    # the strongest unresolved file under this rule's count, threshold)
    ("three-window, 240", "L@240", "L 240", 240),
    ("three-window, 187", "L@187", "L 187", 187),
    ("second search, 240", "L+S@240", "L+S 240", 240),
    ("shifted decision, 240", "L2r@240", "L2r 198", 240),
    ("shifted decision, 198", "L2r@198", "L2r 198", 198),
    ("two-window, 240", "W2@240", "W2 187", 240),
    ("two-window, 187", "W2@187", "W2 187", 187),
    ("overlapping-window, 240", "V3@240", "V3 200", 240),
    ("overlapping-window, 200", "V3@200", "V3 200", 200),
    ("span, 187", "A15@187", "A15 187", 187),
    ("supported-seconds, 187", "S15@187", "S15 187", 187),
    ("gridless, 114", "Z20@114", "Z20 114", 114),
]


def bundle_table(path):
    report = pathlib.Path(path).read_text()
    if report.lstrip().startswith("{"):
        return json.loads(report)["0794"]["table"]
    table = defaultdict(dict)
    for line in report.splitlines():
        match = re.match(r"ok\s+0794 (\S+ \d+) (plays |absent \(d\) pairs;).*?, recomputed (.*)$", line)
        if not match:
            continue
        key, field, raw = match.groups()
        values = json.loads(raw)
        if field.startswith("plays"):
            table[key]["cells"] = {"brief": values[0]}
        else:
            table[key]["strongest d2 absent"] = values[1]
            table[key]["margin"] = values[2]
    return table


def figure_2(out, bundle_check, points_out):
    rows = json.loads(FRESH.read_text())["fresh"]["rows"]
    table = bundle_table(bundle_check)
    points = []
    for name, rule, bundle_key, threshold in FIG2:
        plays = sum(r["found"] for r in rows
                    if r["rule"] == rule and 11.0 <= r["seconds"] <= 25.0)
        strongest = table[bundle_key]["strongest d2 absent"]
        if bundle_key.replace(" ", "@") == rule:
            assert table[bundle_key]["cells"]["brief"] == plays, (rule, plays)
            assert table[bundle_key]["margin"] == threshold - strongest
        points.append({"rule": name, "data_key": rule, "plays_found_of_4000": plays,
                       "strongest_unresolved_without_name_link": strongest,
                       "threshold": threshold, "margin": threshold - strongest})
    pathlib.Path(points_out).write_text(json.dumps({
        "about": "Figure 2. Plays of 11.0-25 s found on the fresh panel (4,000 plays, "
                 "400 recordings; summed from 0794-window-rules-figure.json) and the "
                 "margin of the threshold over the strongest unresolved file without a "
                 "name link on its 200 absent recordings, under the rule's own count "
                 "(recomputed by evidence_bundle.py check on work/release/2026-12-20-b/, "
                 "0931). Margins of rules at 240 not in the bundle's table use the "
                 "strongest file under the same count at the matched threshold.",
        "points": points}, indent=1) + "\n")

    svg = canvas("Plays found and margin in hits",
                 "At zero or below, the strongest unresolved candidate without a name link passes.", 565)
    svg.extend([label(32, 38, "Rule, threshold"), label(410, 38, "Found of 4,000", "end"),
                label(670, 38, "Margin from zero (hits)", "middle")])
    for index, point in enumerate(points):
        y = 75 + 37 * index
        margin = point["margin"]
        length = abs(margin) * 3.8
        x = 670 if margin >= 0 else 670 - length
        colour = "#0066a1" if margin >= 0 else "#ac5600"
        svg.extend([label(32, y, point["rule"]),
                    label(410, y, f"{point['plays_found_of_4000']:,}", "end"),
                    f'<rect x="{x:.2f}" y="{y - 14}" width="{length:.2f}" height="16" fill="{colour}"/>',
                    label(956, y, f"{margin:+d}", "end")])
    svg.extend(['<path d="M670 50v440" stroke="#222"/>',
                label(32, 531, "At zero or below, the strongest unresolved candidate without a name link passes.")])
    out.write_text("\n".join([*svg, "</svg>", ""]))
    return points


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bundle-check", required=True)
    args = ap.parse_args()
    counts = figure_1(HERE / "figure-1-phase.svg")
    points = figure_2(HERE / "figure-2-risk.svg", args.bundle_check,
                      HERE / "figure-2-points.json")
    print(json.dumps({str(k): v for k, v in counts.items()}))
    for p in points:
        print(p["rule"], p["plays_found_of_4000"], p["margin"])


if __name__ == "__main__":
    main()
