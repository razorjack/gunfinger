"""Blind waveform test, followed by scoring and a separate oracle diagnostic."""

from collections import Counter, defaultdict
from pathlib import Path
import sys

from real_versions import material, read, save


def strength(detection):
    scores = sorted(detection["support"], reverse=True)
    return scores[4] if len(scores) >= 5 else 0


def calibrate(rows, recordings):
    scores = []
    for row in rows:
        if row["arm"] == "rip":
            found = [strength(d) for d in row["detections"]
                     if recordings[d["asset"]] == row["truth"][0]]
            if found:
                scores.append(max(found))
    if not scores:
        raise ValueError("No confident alternate copy for calibration")
    return dict(pilot=scores, threshold=max(.25, min(scores)))


def spans(references, recordings):
    # Oracle only. Union across offsets, including repeats, in file time.
    links = defaultdict(list)
    for result in references:
        asset = result["mix"]["name"]
        for d in result["detections"]:
            if d["hits"] >= 60:
                links[asset, recordings[d["asset"]]].append((d["start_seconds"], d["end_seconds"]))
    return links


def outside(d, intervals, threshold):
    for i, score in enumerate(d["support"]):
        start = d["track_start_seconds"] + i * d["speed"]
        end = start + .35 * d["speed"]
        start -= .10 * d["speed"]
        if score >= threshold and all(end < a or start > b for a, b in intervals):
            yield start


def relations(directions):
    # Frozen plan order. Weak passage controls and pairs with shared music
    # but no verified version relationship stay outside the primary cost.
    roles = {}
    for i, (_, a, b, _, _) in enumerate(directions):
        role = "related"
        if i in (8, 9, 20, 21):
            role = "control"
        elif i in (10, 11, 14, 15):
            role = "shared"
        roles[frozenset((a, b))] = role
    return roles


def observations(row, recordings, threshold, links, direct):
    truth = row["truth"]
    source = truth[0]
    indexed = set(truth[1:] if row["arm"] == "absent" else truth)
    by_record = defaultdict(list)
    for d in row["detections"]:
        by_record[recordings[d["asset"]]].append(d)
    counts = Counter(q=1, eligible=len(indexed), miss=len(indexed - by_record.keys()))
    if not by_record:
        counts["empty"] = 1
    names = []
    for record, matches in by_record.items():
        right = record in indexed
        roles = {r: direct.get(frozenset((r, record))) for r in truth}
        role = "true" if right else next(
            (k for k in ("related", "shared", "control") if k in roles.values()), "other")
        passed = [d for d in matches if strength(d) >= threshold]
        counts[role] += 1
        counts[role + "_held"] += int(not passed)
        if right and record == source:
            counts["source"] += 1
            counts["source_held"] += int(not passed)
        if right and record != source:
            counts["partner"] += 1
            counts["partner_held"] += int(not passed)
        files = {d["asset"] for d in matches}
        counts[role + "_files"] += len(files)
        counts[role + "_files_held"] += len(files - {d["asset"] for d in passed})
        names.append((role, max(d["hits"] for d in matches)))
        if record == source or role == "related":
            compare = [row["relative"]] if record == source else [r for r in truth if roles[r]]
            mapped = []
            for d in matches:
                paths = [links[d["asset"], r] for r in compare]
                if all(paths):
                    mapped.append((d, [span for path in paths for span in path]))
            counts[role + "_mapped"] += int(bool(mapped))
            counts[role + "_outside"] += int(any(
                sum(1 for _ in outside(d, spans, threshold)) >= 5 for d, spans in mapped))
    counts["unresolved"] = counts["miss"] + counts["true_held"]
    counts["blank"] = int(not any(strength(d) >= threshold for d in row["detections"]))
    counts["relative_queries"] = int(counts["related"] > 0)
    counts["avoided_queries"] = int(0 < counts["related"] == counts["related_held"])
    return counts, names


def equal_cost(names, budget):
    # Give hits every correct name available at the same or lower cost.
    wrong = sorted((h for r, h in names if r == "related"), reverse=True)
    cuts = [240]
    if budget < len(wrong):
        cut = wrong[budget]
        cuts = [cut + 1]
        if budget and wrong[budget - 1] == cut:
            cuts.append(cut)
    return [dict(min_hits=t, **Counter(r for r, h in names if h >= t)) for t in cuts]


def score(rows, recordings, directions, threshold, links):
    direct = relations(directions)
    groups = defaultdict(Counter)
    names = defaultdict(list)
    for row in rows:
        c, n = observations(row, recordings, threshold, links, direct)
        keys = ["all", row["family"], row["arm"], row["kind"],
                row["family"] + "/" + row["arm"], row["kind"] + "/" + row["arm"]]
        if direct[frozenset((row["truth"][0], row["relative"]))] == "control":
            keys.append("weak")
        for key in keys:
            groups[key].update(c)
            names[key].extend(n)
    totals = groups["all"]
    omit = {}
    for family in {r["family"] for r in rows}:
        c = totals - groups[family]
        omit[family] = [c[k + "_held"] / c[k] if c[k] else None for k in ("related", "true")]
    matched = {key: equal_cost(names[key], c["related"] - c["related_held"])
               for key, c in groups.items() if key in ("all", "present", "absent", "rip")}
    return dict(groups=groups, omit=omit, matched=matched)


def main(root, phase):
    _, recordings, directions, _ = material(root)
    rows = read(root / f"{phase}-rows.json")
    links = defaultdict(list)
    if phase == "pilot":
        save(root / "calibration.json", calibrate(rows, recordings))
    else:
        references = read(root / "reports/external-mixes-references.json")["mixes"]
        links = spans(references, recordings)
    threshold = read(root / "calibration.json")["threshold"]
    result = score(rows, recordings, directions, threshold, links)
    result["threshold"] = threshold
    result["directions"] = Counter(len(links[a, b]) for f, a, b, _, _ in directions
                                   if (f == "A") == (phase == "pilot"))
    save(root / f"{phase}-aggregate.json", result)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
