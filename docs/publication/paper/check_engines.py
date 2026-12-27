"""Check the historical engine article against the pinned aggregate, offline."""

import hashlib
import json
import re
from fractions import Fraction as F
from math import ceil, floor
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[1]
DIGEST = "e3ed753796c625aea533fd15c1efb2193fc662fe7e50af45ac7f0dabf8e720fa"
BUDGETS = ((0.5, 0.05), (1, 0.1), (2, 0.2), (4, 0.5))
KINDS = ("related", "other")
LENGTHS = ("present 30", "present 60")
SPEED = "pitch-ride-2pct"


def require(ok, label):
    if not ok:
        raise ValueError(label)


def load(raw):
    require(hashlib.sha256(raw).hexdigest() == DIGEST, "0803 checksum")
    return json.loads(raw)


def band(value, digits):
    half = F(1, 2 * 10**digits)
    return F(str(value)) - half, F(str(value)) + half


def unique(low, high):
    require(ceil(low) == floor(high), "ambiguous or impossible count")
    return ceil(low)


def answers(cell):
    n = cell["queries"]
    require(type(n) is int and n > 0, "empty recall cell")
    p, t = (unique(*(v * n / 100 for v in band(cell[e], 2))) for e in "LR")
    a, b = cell["only_L"], cell["only_R"]
    require(all(type(i) is int and i >= 0 for i in (a, b))
            and p - a == t - b >= 0 and p + b <= n, "paired margins")
    gap = F(100 * (b - a), n)
    if "R_minus_L" in cell:
        lo, hi = band(cell["R_minus_L"], 2)
        require(lo <= gap <= hi, "reported difference")
    return n, p, t, a, b


def gap(counts):
    n, _, _, a, b = counts
    return F(100 * (b - a), n)


def exposure(side, rates):
    """Intersect rounded hours with each integer event count divided by its rate."""
    lo, hi = band(side["hours"], 2)
    require(lo > 0 and set(side["by_arm"]) == {"present", "absent", "relatives"}
            and sum(side["by_arm"].values()) == side["queries"], "exposure")
    for rate in rates:
        a, b = band(rate, 4)
        n = unique(max(0, a * lo), b * hi)
        require(n <= side["queries"], "event count")
        if n:
            lo, hi = max(lo, n / b), min(hi, n / a)
            require(lo <= hi, "inconsistent query hours")
    return lo, hi


def events(rate, hours):
    a, b = band(rate, 4)
    return unique(max(0, a * hours[0]), b * hours[1])


def within(count, hours, limit):
    lo, hi = hours
    require(count <= limit * lo or count > limit * hi, "uncertain ceiling")
    return count <= limit * lo


def tolerance(pair, triplet, hours, limit):
    limit = F(str(limit))
    return (within(max(pair, triplet), hours, 3 * limit / 2)
            and within(abs(pair - triplet), hours, limit / 2))


def fixed(value, digits, sign=False):
    scaled = round(value * 10**digits)
    prefix = "-" if scaled < 0 else "+" if sign else ""
    whole, part = divmod(abs(scaled), 10**digits)
    return f"{prefix}{whole}.{part:0{digits}d}"


def rate_text(count, hours, digits):
    a, b = (fixed(count / h, digits) for h in hours)
    require(a == b, "ambiguous printed rate")
    return a if count else "0"


def interval(cell, passed):
    delta = gap(answers(cell))
    low, high = cell["interval"]
    # The endpoints survive only to hundredths. Check the decision away from ties.
    require(all(abs(x) > 0.005 and abs(abs(x) - 5) > 0.005 for x in (low, high))
            and low <= high, "uncertain interval decision")
    decision = ("R leads" if delta >= 5 and low > 0 else
                "the ladder leads" if delta <= -5 and high < 0 else
                "no difference" if low >= -5 and high <= 5 else "inconclusive")
    require(cell["reading"] == decision and
            cell["claim"] == (decision if passed else
                              "no ranking claimed (risks not matched on the test side)"),
            "interval interpretation")
    return fixed(delta, 1, True), (low, high)


def difference(text, result):
    point, ends = result
    match = re.fullmatch(r"([+\-]\d+\.\d) \[([+\-]\d+\.\d), ([+\-]\d+\.\d)\]", text)
    require(match and match[1] == point, "point or sign")
    for printed, saved in zip(match.groups()[1:], ends, strict=True):
        # At x.x5 either neighbouring tenth can come from the original endpoint.
        require(abs(F(printed) - F(str(saved))) <= F(1, 20), "interval endpoint")


def table(article, number, header):
    require(article.count(f"**Table {number}.**") == 1, "table number")
    caption, body = article.split(f"**Table {number}.**")[1].split("\n\n", 1)
    lines = body.split("\n\n")[0].splitlines()
    require(lines[0] == "| " + header + " |", "column roles")
    return caption, [line.split(" | ") for line in
                     (line.strip("| ").replace("−", "-") for line in lines[2:])]


def contains(text, *phrases):
    for phrase in phrases:
        require(text.count(phrase) == 1, "missing or repeated claim: " + phrase)


def historical(article):
    """Documentary counts from 0740-43 and 0853. No underlying query records."""
    caption, rows = table(article, 1, "Pair H | Triplet k | Related queries, pair / triplet | Pair | Triplet | Difference")
    contains(caption, "1,080 private 30 s queries", "**triplet minus pair** in percentage points",
             "whole clusters 10,000 times with the thresholds fixed")
    contains(article.split("## Two ways")[0],
             "On 1,080 thirty-second excerpts", "triplet search found 739",
             "pair search found 621", "pair search name as many related versions on that test, it found 763")
    settings = [("240", "0", "105 / 181", 621, 739), ("131", "0", "181 / 181", 763, 739),
                ("240", "+21", "105 / 105", 621, 676), ("220", "+21", "105 / 105", 645, 676)]
    for row, (h, k, cost, p, t) in zip(rows, settings, strict=True):
        require(row[:-1] == [h, k, cost, str(p), str(t)]
                and row[-1].split()[0] == fixed(F(100 * (t - p), 1080), 1, True),
                "Table 1 setting or arithmetic")
    _, _, _, pair, triplet = settings[1]
    require(pair - 187 == triplet - 163 and pair + 163 <= 1080, "single-count margins")
    contains(article, "419 queries from 22 recordings in nine families",
             "pairs gave 105 positives and triplets 181", "primary comparison was the second row",
             "We required a lead of at least five points and an interval excluding zero, "
             "or an interval entirely within ±5 to call the difference small.",
             "**Neither criterion held.** Pairs alone answered 187 queries and triplets alone 163",
             "981 answers for pairs and 919 for triplets out of 1,080, a difference of "
             + fixed(F(100 * (919 - 981), 1080), 1, True).replace("-", "−"),
             "six unresolved recording-file pairs and triplets three",
             "35 and 16 query-file pairs", "94 and 80 recording-file pairs")
    caption, rows = table(article, 2, "Pair H | Triplet k | Pair | Triplet | Difference")
    contains(caption, "3,542 audible plays at the transferred thresholds", "10,000 resamples of recordings")
    contains(article, "3,542 audible whole plays of 117 recordings", "63 clipped and 31 silent plays",
             "too few related versions to establish comparable error rates")
    # None, bass, compressor and distortion in 0853, in that order.
    by_effect = [(909, 806, 848, 852, 850), (909, 682, 792, 810, 789),
                 (815, 748, 772, 765, 761), (909, 132, 397, 368, 272)]
    n, p, lower, t, raised = map(sum, zip(*by_effect))
    require(n == 3542 == 1212 * 3 - 63 - 31 and
            sum(by_effect[i][4] - by_effect[i][1] for i in (1, 3)) * 2 > raised - p,
            "transfer sample or effect contribution")
    for row, (h, k, a, b) in zip(rows, [("240", "0", p, t), ("131", "0", lower, t),
                                        ("240", "+21", p, raised)], strict=True):
        require(row[:-1] == [h, k, f"{a:,}", f"{b:,}"]
                and row[-1].split()[0] == fixed(F(100 * (b - a), n), 2, True),
                "Table 2 setting or arithmetic")

def calibration(curves, engine, threshold, rates, limits, hours):
    def feasible(row):
        return all(within(events(row[k], hours), hours, F(str(limit)))
                   for k, limit in limits.items())

    require(feasible(rates), "development ceilings")
    # A sampled point at t-1 can certify minimality by monotonicity.
    lower = []
    for row in curves[engine]:
        t = row["threshold"]
        dev = row["development"]["all"]
        require(feasible(dev) == (t >= threshold), "sampled development curve")
        if t == threshold:
            # The sampled curves omit the union of both error classes.
            require(dev == {k: v for k, v in rates.items() if k != "wrong"},
                    "development rates at selected rule")
        if t < threshold:
            lower.append(t)
    return max(lower) + 1 if lower else (20 if engine == "L" else 12)


def comparison(data, entry, hours, bounds):
    rule, k = entry["rule"], entry["k"]
    require(20 <= rule["L"] <= 1500 and 12 <= rule["R"] == 72 + k <= 1072
            and entry["met"] and entry["draws_unmet"] == entry["draws_unmet_share"] == 0,
            "threshold or feasibility")
    joint = entry["reading"] == "strict"
    limits = dict(zip(KINDS, entry["budget"]))
    if not joint:
        del limits["related"]
    for engine in "LR":
        start = calibration(data["curves"], engine, rule[engine],
                            entry["achieved_development"][engine], limits, hours["development"])
        bounds.append((engine, start, rule[engine]))
    rates = entry["achieved_test"]
    h = hours["test"]
    printed = []
    passed = True
    for kind, limit in limits.items():
        a, b = (events(rates[e][kind], h) for e in "LR")
        ok = tolerance(a, b, h, limit)
        require(ok == entry["tolerance"][kind]["within"], "class tolerance")
        passed &= ok
        if kind == "other":
            for e, count in zip("LR", (a, b)):
                sample = entry["per_opportunity_test"][e]
                require(sample["queries"] == data["sides"]["test"]["queries"]
                        and count == sample["other_events"], "other query count")
        printed.append(" / ".join(rate_text(c, h, 2 if kind == "related" else 3) for c in (a, b)))
    require(passed == entry["tolerance"]["all_within"], "joint tolerance")
    # Exact-cluster credit is a subset, so equal integer counts imply no lost query.
    present = 0
    for key in (*LENGTHS, "present 90", "present brief"):
        cell = entry["recall"][key]
        n, p, t, *_ = answers(cell)
        present += n
        for e, count in zip("LR", (p, t)):
            require(unique(*(v * n / 100 for v in band(cell["exact_cluster_only"][e], 2))) == count,
                    "credit change")
    require(present == data["sides"]["test"]["by_arm"]["present"], "present denominator")
    results = []
    for key, n, clusters in zip(LENGTHS, (2200, 482), (307, 60)):
        cell = entry["recall"][key]
        require(cell["queries"] == n and cell["clusters"] == clusters, "recall population")
        results.append(interval(cell, passed))
    if passed:
        for name in (SPEED, SPEED + "-throughout"):
            cell = entry["recall"]["present 30 / " + name]
            interval(cell, passed)
            require(cell["claim"] == "R leads", "speed comparison")
    return passed, [f"{rule['L']} / {k:+}", *printed], results


def conditions(recall, figure, article):
    cells = {key.split(" / ")[1]: answers(cell) for key, cell in recall.items()
             if key.startswith("present 30 / ")}
    fixed_breaks = {"cue+64b-at15s", "loop8bx2-at15s", "needle-skip-2s", "skip+2s-at9s"}
    drawn = {"cue-drawn", "skip2s-drawn"}
    rest = cells.keys() - fixed_breaks - drawn

    def pool(group):
        return tuple(map(sum, zip(*(cells[key] for key in group))))

    require(len(rest) == 12 and pool(cells) == answers(recall["present 30"]), "30 s partition")
    interrupted, other, speed = pool(fixed_breaks | drawn), pool(rest), cells[SPEED]
    for key, group in zip(("interrupted", "other", "speed"), (interrupted, other, speed)):
        require(figure[key] == dict(zip(("queries", "pair", "triplet"), group)), "figure counts")
    require(interrupted[3:] == (238, 0) and other[3:] == (88, 116) and speed[3:] == (0, 54),
            "condition margins")
    a, b = gap(other), gap(interrupted)
    tie = a / (a - b)
    x = F(interrupted[0], pool(cells)[0])
    require((1 - x) * a + x * b == gap(pool(cells)) and tie == F(67, 1835)
            and fixed(100 * tie, 2) == "3.65" and fixed(100 * x, 2) == "24.36", "mixture")
    require([fixed(gap(pool(group)), 2, True) for group in
             (rest, cells, fixed_breaks | drawn, rest | fixed_breaks, rest | drawn)] ==
            ["+1.68", "-9.55", "-44.40", "-6.33", "-3.02"], "group exclusions")
    cut = pool(rest - {SPEED})
    require(cut[0] == 1526 and cut[3] - cut[4] == 26 and b < 0 and
            cut[0] + interrupted[0] == 2062, "speed exclusion")
    require(cells["control"][0] == cells["control"][1] == cells["control"][2]
            and all(gap(cells[key]) < 0 for key in fixed_breaks | drawn |
                    {"broadcast", "high-pass-1khz"}), "condition direction")
    speed_claims = (
        (SPEED, r"On 30 s excerpts with a change of playback speed, triplets led by "
                r"\*\*(.*?) points (\[.*?\])\*\* at the primary joint ceilings\."),
        (SPEED + "-throughout", r"With speed changing throughout, the lead was (.*?) (\[.*?\])\."),
    )
    for key, pattern in speed_claims:
        result = interval(recall["present 30 / " + key], True)
        match = re.search(pattern, article)
        require(match, "missing speed claim")
        difference(" ".join(match.groups()), result)
    contains(article, "removed 536 queries. On the remaining 1,664 the difference changed from −9.5 to +1.7",
             "pairs alone answered **238** of the 536 interrupted queries. Triplets alone answered **none**",
             "pairs alone answered 88 and triplets alone 116", "100 × [(1 − x) × 28/1664 − x × 238/536]",
             "zero at **67/1835**, about **3.65%**", "536 of 2,200, or 24.36%",
             "The lead changes hands at about 3.65% interruptions with the original mix within each group.](figures/engine-weights.svg)",
             "**Figure 1.** Reweighting the 30 s queries in Table 3",
             "zero interruption weight the gap is +1.68 points, at the observed share −9.55 and with interruptions alone −44.40",
             "Positive values favour triplets", "original interval applies only to the original comparison",
             "On 138 queries with a speed change, triplets alone found 54 and pairs alone found none",
             "pairs lead by 26 on 1,526", "536 of 2,062. Pairs now lead at every weight",
             "keeps both thresholds fixed", "Both engines found every intact control at that setting",
             "Pairs did better on broadcast processing, high-pass filtering and interruptions")


def audit(data, article, figure):
    historical(article)
    sides = data["sides"]
    dev, test = sides["development"], sides["test"]
    excluded = data["excluded_partner_other_side"]["queries"]
    require((dev["queries"], dev["families"], test["queries"], test["families"], excluded) ==
            (9629, 2328, 9777, 2379, 2924) and dev["queries"] + test["queries"] + excluded == 22330
            and dev["clusters"] + test["clusters"] == 4720 and test["hours"] == 97.90, "split")
    hours = {name: exposure(side, (v for item in [*data["budgets"], data["own_rules"]]
                                   for rates in item["achieved_" + name].values() for v in rates.values()))
             for name, side in sides.items()}
    caption, rows = table(article, 3, "Ceilings, related / other | H / k | Related | Other | 30 s difference | 60 s difference")
    contains(caption, "observed test rates in queries per hour", "pairs first, then triplets",
             "most lenient ceilings both engines met on development data",
             "All four settings met the test tolerances",
             "last two columns give triplet minus pair recall in percentage points")
    contains(article, "“usual” means the settings of those searches",
             "We add the same offset *k* to 80 and 72, leaving the ten-hit minimum alone",
             "At *k* = +21 the totals become 101 and 93",
             "triplet rule to match the pair search’s count, triplets kept a lead",
             "integer pair thresholds from 20 to 1,500 and triplet totals for the second clause from 12 to 1,072",
             "An unresolved file without such a link counted as **other**",
             "A correct answer and either error can occur together",
             "For recall we counted only queries with the target present, separately at each length",
             "22,330 queries from 4,720 recording clusters", "excluded 2,924 queries",
             "9,629 development queries from 2,328 families and 9,777 test queries from 2,379 families",
             "queries containing at least one error per hour of query audio, including queries with the target absent",
             "play duration plus 15 s", "test denominator was 97.90 hours",
             "1.5 times its ceiling and the engines’ gap within half the ceiling",
             "repeat calibration in each of 1,000 draws, resampling development and test families separately",
             "Every draw had feasible settings", "At 60 s the interval fell inside ±5 points",
             "482 queries came from only 60 recordings")
    require(len(data["budgets"]) == 8, "eight settings")
    own = data["own_rules"]
    for engine, threshold in zip("LR", (240, 72)):
        point, = [r for r in data["curves"][engine] if r["threshold"] == threshold]
        for length, n in zip(LENGTHS, (2200, 482)):
            cell = own["recall_test"][length]
            require(answers(cell)[0] == n and cell[engine] == point["recall_test"][length],
                    "historical settings")
        rate = point["test"]["all"]["other"]
        require(rate == own["achieved_test"][engine]["other"]
                and events(rate, hours["test"]) == own["per_opportunity_test"][engine]["other_events"],
                "usual error counts")
    bounds = []
    for ceilings, row in zip(BUDGETS, rows, strict=True):
        for reading in ("strict", "user"):
            item, = [v for v in data["budgets"] if tuple(v["budget"]) == ceilings and v["reading"] == reading]
            passed, fields, results = comparison(data, item, hours, bounds)
            if reading == "strict":
                require(passed and row[:4] == [" / ".join(map(str, ceilings)), *fields], "Table 3 rates or rule")
                for printed, result in zip(row[4:], results, strict=True):
                    difference(printed, result)
            else:
                require(passed == (ceilings[0] in (1, 4)), "other-only failures")
                if passed:
                    section = article.split("**What if a related version is acceptable?**")[1].split("\n\n")[0]
                    before, after = section.replace("−", "-").split("At 0.1 ")
                    if ceilings[0] == 4:
                        match = re.search(r"The 30 s difference was (.*?) and the 60 s difference (.*?)\. $", before)
                    else:
                        match = re.match(r"the respective differences were (.*?) and (.*?)\. At ", after)
                    require(match, "other-only durations")
                    for text, result in zip(match.groups(), results, strict=True):
                        difference(text, result)
            if ceilings[0] == 4:
                require(data["primary"][reading]["rule"] == item["rule"], "primary rule")
                if reading == "strict":
                    primary = item
                else:
                    require(fields[0] == "58 / -55", "secondary rule")
    require(primary["rule"] == {"L": 75, "R": 17}, "B4 thresholds")
    require(answers(primary["recall"]["present 30"]) == (2200, 1825, 1615, 326, 116)
            and answers(primary["recall"]["present 60"])[3:] == (8, 7), "primary margins")
    require(primary["recall"]["present 30"]["claim"] == "the ladder leads"
            and primary["recall"]["present 60"]["claim"] == "no difference", "primary decision")
    require(primary["rule_interval"]["L"] == [54, 120], "reported threshold interval")
    for e, count, files, usual, upper in zip("LR", (25, 48), (28, 82), (1, 2), ("3.64", "2.58")):
        require(primary["per_opportunity_test"][e]["other_events"] == count and
                primary["pairs_test"][e]["query_file"]["d2"] == files and
                data["own_rules"]["per_opportunity_test"][e]["other_events"] == usual,
                "queries versus files")
        n = events(primary["achieved_test"][e]["unresolved"], hours["test"])
        require(rate_text(n, hours["test"], 2) == upper, "unresolved bound")
    contains(article, "pairs had one test query with an “other” error and triplets had two",
             "In the last row at 30 s, pairs found 82.95% and triplets 73.41% of 2,200 queries from 307 recordings",
             "Pairs alone found 326 and triplets alone 116. That puts pairs ahead by 210 queries, "
             "enough for a lead by our five-point rule.",
             "25 versus 48 test queries had an other error",
             "3.64 and 2.58 per hour", "95% interval of 54 to 120", "0.5 per hour selected H = 58 and *k* = −55",
             "At 0.05 and 0.2 the test rates failed the tolerances",
             "B4 joint, H = 75 and *k* = −55", "28 “other” query-file pairs on 25 queries and triplets had 82 on 48")
    conditions(primary["recall"], figure, article)
    return bounds


if __name__ == "__main__":
    data = load((DOCS / "experiments/data/0803-risk-curves.json").read_bytes())
    bounds = audit(data, (HERE / "engines.md").read_text(),
                   json.loads((HERE / "figures/engine-weights.json").read_text()))
    print("Tables 1 and 2: documentary arithmetic. Table 3: aggregate rates, margins and decisions.")
    print("Feasible threshold ranges from sampled curves (joint then other-only, H then 72+k):")
    print(" ".join(f"{e}[{lo},{hi}]" for e, lo, hi in bounds))
    print("Figure 1: fixed rules, tie 67/1835. No searches, label checks or bootstrap replay.")
