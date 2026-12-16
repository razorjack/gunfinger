#!/usr/bin/env python3
"""The ladder's rungs chosen window by window from the invariant engine's
answers (brief 118).

Usage:
  rung_schedule.py make REPORT CHAINS OUT [--margin M] [--spread E] [--quota Q] [--every]
                        [--relabel OLD=NEW]
  rung_schedule.py one-rung REPORT CHAINS OUT
  rung_schedule.py ceiling LADDER REPORT CHAINS [--spread E] [--quota Q]
  rung_schedule.py compare FULL SCHEDULED [--clusters CLUSTERS]

`make` reads an invariant report (a `scan`, `mixes` or `external-mixes`
report) and the `--chain-windows` file of the same run, and writes the
schedule `gunfinger-eval --rung-schedule` reads, for the ladder of 82 rungs (41 turntable speeds
0.92 to 1.08, then the same 41 tempos key-locked). Only the invariant
engine's detections that the union "A58 or T3-44" makes confident at
quota Q (40) are used, decided on their chain lines (a scan report's own
flags must agree); no truth and no ladder result is read. Each query is
named by its chain lines' label; `--relabel OLD=NEW` replaces the prefix
OLD by NEW, for a ladder run that reads the same renders through another
work directory.

The schedule (brief 118, decisions D2-D4): a detection's counted windows
are its chain's windows of at least a quarter of the quota in hits (the
union's `Counted`); in each, its speed's nearest rung and M either side
on both ladders (M = 3: at most 14 of 82), in its counted windows and in
the windows within E of one (E = 3, the spread), so that a track entering
or leaving under another keeps its rungs where the ladder sees it before
or after the invariant engine counts it. A window takes the union of the
rungs of every detection that reaches it. A detection whose rungs all
lie outside the ladder counts no window. Every window no detection counts
is searched on every rung, and so are the first and last windows of every
run of counted windows (one window into the covered stretch at either
edge). Each confident detection with a counted window is a proposal: its
file and its counted windows, searched again on every rung where the
ladder finds no confident detection of that file there.

`--every` writes the same queries with every window on every rung and no
proposal (the identity check). `one-rung` writes every window of every
query on the rung at 1.0 alone, for a timing of the search's part that
does not grow with the rungs.

`ceiling` reads the full ladder's report beside the invariant report and
chains, and prints for k = 0..3 how many of the ladder's confident
detections and of their windows lie where the schedule with margin k
still searches the rung nearest the detection's speed (or every rung).
A detection's windows are those its span touches (the report keeps no
chain lines for the ladder), so a window inside the span where its chain
has no line counts too.

`compare` reads two reports of the ladder on the same queries (both
`scan`, or both `mixes` or `external-mixes`), the full ladder's and the
scheduled one's, and prints what the schedule keeps of the full ladder's
confident answers (under the ladder's rule: 240 hits in 3 windows on the
second pass, 200 without it): the pairs of a query and a file; each
confident detection, kept when a confident detection of the same file
overlaps it; and the seconds of the full ladder's confident spans per
query and file that the scheduled confident spans of that file cover.
It lists every loss and every addition (a confident detection of a file
overlapping no confident detection of that file in the full ladder's
report), each marked by whether its file shares a cluster of CLUSTERS
(the library's duplicate clusters) with a file the full ladder confidently
names at that time, and, for mixes, with a file the mix plays there.
Reads reports; run it with `python3 -I`.
"""

import json
import sys
from collections import defaultdict

SLOWEST = 0.92
STEP = 0.004
TURNTABLE = 41
WINDOW = 10.0


def ladder():
    speeds = [round(SLOWEST + STEP * i, 6) for i in range(TURNTABLE)]
    return [{"speed": s, "playback": "turntable"} for s in speeds] + [
        {"speed": s, "playback": "key-locked"} for s in speeds
    ]


def nearest_rung(speed):
    return round((speed - SLOWEST) / STEP)


def rungs_of(speed, margin):
    """The places of the rungs within `margin` of `speed`'s nearest, on both
    ladders, inside the ladder."""
    centre = nearest_rung(speed)
    turntable = [i for i in range(centre - margin, centre + margin + 1) if 0 <= i < TURNTABLE]
    return turntable + [i + TURNTABLE for i in turntable]


def union_confident(lines, quota):
    """The union "A58 or T3-44" on a chain's lines ([window, hits, ...]),
    decided in exact arithmetic as the harness's `--invariant-rule
    a58-or-t3-44` decides it (`window_rule.py`'s `passes`)."""
    hits = [line[1] for line in lines]
    counted = [h for h in hits if 4 * h >= quota]
    a58 = len(hits) >= 3 and 20 * sum(hits) >= 58 * quota
    t3 = len(counted) >= 3 and 20 * sum(counted) >= 44 * quota
    return a58 or t3


def queries_of(report, chains_path, quota):
    """(label, duration or None, confident detections each with its chain
    lines) per query of the chain file. The union is decided on the chain
    lines; for a scan, the report's own `confident` flags must agree."""
    queries = []
    with open(chains_path) as handle:
        for line in handle:
            entry = json.loads(line)
            confident = [d for d in entry["detections"] if union_confident(d["lines"], quota)]
            queries.append((entry["label"], None, confident))
    labels = [label for label, _, _ in queries]
    if len(set(labels)) != len(labels):
        raise SystemExit(f"{chains_path}: a query is named twice")
    if "mixes" not in report:
        if len(queries) != 1:
            raise SystemExit(f"a scan's chains name {len(queries)} queries")
        label, _, confident = queries[0]
        flagged = sorted((d["asset"], d["start_seconds"], d["hits"]) for d in report["detections"] if d.get("confident"))
        decided = sorted((d["asset"], d["start_seconds"], d["hits"]) for d in confident)
        if flagged != decided:
            raise SystemExit(f"{label}: the report's confident detections differ from the union on the chain lines")
        queries = [(label, report["duration_seconds"], confident)]
    else:
        # A generated mix's audio is `<name>.mp3`; each mix's detections must
        # be those of the chain lines that carry its name, so that a report
        # and chains of different runs never pair.
        by_name = {label.rsplit("/", 1)[-1].rsplit(".", 1)[0]: label for label in labels}
        chains_of = {}
        with open(chains_path) as handle:
            for line in handle:
                entry = json.loads(line)
                chains_of[entry["label"]] = entry["detections"]
        if sorted(by_name) != sorted(mix["mix"]["name"] for mix in report["mixes"]):
            raise SystemExit(f"{chains_path}: the chain lines name other mixes than the report")
        for mix in report["mixes"]:
            listed = sorted((d["asset"], d["start_seconds"], d["end_seconds"], d["hits"]) for d in mix["detections"])
            traced = sorted((d["asset"], d["start_seconds"], d["end_seconds"], d["hits"])
                            for d in chains_of[by_name[mix["mix"]["name"]]] if d["windows"] >= 2)
            if listed != traced:
                raise SystemExit(f"{mix['mix']['name']}: the report's detections differ from its chain lines")
    return queries


def window_count(duration, confident):
    """The windows a schedule lists: the query's, or for a query of unknown
    length one past the last window of its confident chains (windows past
    the list are searched on every rung)."""
    if duration is None:
        return max((line[0] for d in confident for line in d["lines"]), default=0) + 2
    return int(duration // WINDOW) + 1


def schedule_of(duration, confident, margin, quota, spread):
    """The rung lists per window (None for every rung) and the proposals."""
    windows = window_count(duration, confident)
    counted_by = []
    proposals = []
    for detection in confident:
        rungs = rungs_of(detection["speed"], margin)
        if not rungs:
            continue
        counted = [w for w, hits, *_ in detection["lines"] if 4 * hits >= quota]
        if not counted:
            continue
        counted_by.append((set(counted), rungs))
        proposals.append({"file": detection["asset"], "windows": counted})
    covered = set().union(*(counted for counted, _ in counted_by)) if counted_by else set()
    restricted = {w for w in covered if w - 1 in covered and w + 1 in covered}
    chosen = defaultdict(set)
    for counted, rungs in counted_by:
        near = {w + d for w in counted for d in range(-spread, spread + 1)}
        for window in near & restricted:
            chosen[window].update(rungs)
    listed = [sorted(chosen[w]) if w in restricted else None for w in range(windows)]
    return listed, proposals


def make(args):
    report_path, chains_path, out_path = args[:3]
    margin = int(option(args, "--margin", 3))
    quota = int(option(args, "--quota", 40))
    spread = int(option(args, "--spread", 3))
    every = "--every" in args
    relabel = option(args, "--relabel", None)
    report = json.load(open(report_path))
    queries = []
    totals = [0, 0]
    for label, duration, confident in queries_of(report, chains_path, quota):
        if relabel:
            old, new = relabel.split("=", 1)
            if not label.startswith(old):
                raise SystemExit(f"{label} does not start with {old}")
            label = new + label[len(old):]
        listed, proposals = schedule_of(duration, confident, margin, quota, spread)
        if every:
            listed, proposals = [None] * len(listed), []
        totals[0] += sum(82 if rungs is None else len(rungs) for rungs in listed)
        totals[1] += 82 * len(listed)
        queries.append({"query": label, "windows": listed, "proposals": proposals})
    with open(out_path, "x") as handle:
        json.dump({"ladder": ladder(), "queries": queries}, handle)
    print(f"{out_path}: {len(queries)} queries, {totals[0]} of {totals[1]} window-rungs ({100 * totals[0] / totals[1]:.1f}%)")


def one_rung(args):
    report_path, chains_path, out_path = args[:3]
    report = json.load(open(report_path))
    at_one = nearest_rung(1.0)
    queries = []
    for label, duration, confident in queries_of(report, chains_path, 40):
        windows = window_count(duration, confident)
        queries.append({"query": label, "windows": [[at_one]] * windows, "proposals": []})
    with open(out_path, "x") as handle:
        json.dump({"ladder": ladder(), "queries": queries}, handle)


def ceiling(args):
    ladder_path, report_path, chains_path = args[:3]
    quota = int(option(args, "--quota", 40))
    spread = int(option(args, "--spread", 3))
    ladder_report = json.load(open(ladder_path))
    report = json.load(open(report_path))
    (label, duration, confident), = queries_of(report, chains_path, quota)
    confident_ladder = [d for d in ladder_report["detections"] if d.get("confident")]
    print(f"{label}: {len(confident_ladder)} confident ladder detections, {len(confident)} invariant")
    for k in range(4):
        listed, _ = schedule_of(duration, confident, k, quota, spread)
        kept = reachable = windows_kept = windows_all = windows_total = 0
        lost = []
        for detection in confident_ladder:
            rung = nearest_rung(detection["speed"])
            first = int(detection["start_seconds"] // WINDOW)
            last = int(detection["end_seconds"] // WINDOW)
            ok = True
            own = 0
            for window in range(first, last + 1):
                windows_total += 1
                rungs = listed[window] if window < len(listed) else None
                if rungs is None:
                    windows_all += 1
                    windows_kept += 1
                    own += 1
                elif 0 <= rung < TURNTABLE and (rung in rungs or rung + TURNTABLE in rungs):
                    windows_kept += 1
                    own += 1
                else:
                    ok = False
            kept += ok
            reachable += own >= 3
            if not ok:
                lost.append(f"{detection['asset']} {detection['start_seconds']:.0f}-{detection['end_seconds']:.0f} s at {detection['speed']:.4f}: {own} of {last - first + 1} windows")
        searched = sum(82 if rungs is None else len(rungs) for rungs in listed)
        print(f"  k={k}: detections whole {kept}/{len(confident_ladder)}, with 3 windows or more {reachable}, windows kept {windows_kept}/{windows_total} ({windows_all} on every rung); schedule searches {searched}/{82 * len(listed)} window-rungs ({100 * searched / (82 * len(listed)):.1f}%)")
        for item in lost:
            print(f"    lost: {item}")


def ladder_confident(detection):
    if "confident" in detection:
        return detection["confident"]
    need = 240 if detection.get("fitted") else 200
    return detection["windows"] >= 3 and detection["hits"] >= need


def per_query(report):
    """{query: (confident detections, truth plays or [])}."""
    if "mixes" in report:
        return {mix["mix"]["name"]: ([d for d in mix["detections"] if ladder_confident(d)], mix["mix"].get("plays", []))
                for mix in report["mixes"]}
    return {report["set"]: ([d for d in report["detections"] if ladder_confident(d)], [])}


def overlaps(a, b):
    return a["start_seconds"] < b["end_seconds"] and b["start_seconds"] < a["end_seconds"]


def union_seconds(spans):
    total, end = 0.0, None
    for start, stop in sorted(spans):
        if end is None or start > end:
            total += stop - start
            end = stop
        elif stop > end:
            total += stop - end
            end = stop
    return total


def covered_seconds(spans, by):
    """Seconds of the union of `spans` that the union of `by` covers."""
    pieces = []
    for start, stop in spans:
        for b_start, b_stop in by:
            lo, hi = max(start, b_start), min(stop, b_stop)
            if lo < hi:
                pieces.append((lo, hi))
    return union_seconds(pieces)


def compare(args):
    full_path, scheduled_path = args[:2]
    clusters_path = option(args, "--clusters", None)
    cluster_of = {}
    if clusters_path:
        clusters = json.load(open(clusters_path))
        groups = clusters["clusters"] if isinstance(clusters, dict) and "clusters" in clusters else clusters
        for number, group in enumerate(groups):
            members = group["members"] if isinstance(group, dict) and "members" in group else group
            for member in members:
                cluster_of[member if isinstance(member, str) else member["path"]] = number
    same = lambda a, b: a == b or (a in cluster_of and cluster_of.get(a) == cluster_of.get(b))
    full = per_query(json.load(open(full_path)))
    scheduled = per_query(json.load(open(scheduled_path)))
    if set(full) != set(scheduled):
        raise SystemExit("the reports hold different queries")
    pairs = [0, 0, 0]
    detections = [0, 0]
    seconds = [0.0, 0.0]
    identical = 0
    lost, added = [], []
    for query in sorted(full):
        f, truth = full[query]
        g, _ = scheduled[query]
        keys = lambda ds: {(d["asset"], d["start_seconds"], d["end_seconds"], d["hits"]) for d in ds}
        identical += len(keys(f) & keys(g))
        f_files = {d["asset"] for d in f}
        g_files = {d["asset"] for d in g}
        pairs[0] += len(f_files)
        pairs[1] += len(f_files & g_files)
        pairs[2] += len(g_files - f_files)
        for d in f:
            detections[0] += 1
            if any(e["asset"] == d["asset"] and overlaps(d, e) for e in g):
                detections[1] += 1
            else:
                lost.append((query, d))
        for asset in f_files:
            spans = [(d["start_seconds"], d["end_seconds"]) for d in f if d["asset"] == asset]
            by = [(e["start_seconds"], e["end_seconds"]) for e in g if e["asset"] == asset]
            seconds[0] += union_seconds(spans)
            seconds[1] += covered_seconds(spans, by)
        for e in g:
            if not any(d["asset"] == e["asset"] and overlaps(d, e) for d in f):
                beside = any(same(e["asset"], d["asset"]) and overlaps(d, e) for d in f)
                played = any(same(e["asset"], p["asset"]) and overlaps(p, e) for p in truth)
                added.append((query, e, beside, played))
    print(f"pairs of a query and a file: full {pairs[0]}, kept {pairs[1]}, added {pairs[2]}")
    print(f"confident detections: full {detections[0]}, kept {detections[1]} ({100 * detections[1] / max(detections[0], 1):.2f}%); identical {identical}")
    print(f"confident seconds: full {seconds[0]:.1f}, covered {seconds[1]:.1f} ({100 * seconds[1] / max(seconds[0], 1e-9):.2f}%)")
    for query, d in lost:
        print(f"  lost: {query}: {d['asset']} {d['start_seconds']:.1f}-{d['end_seconds']:.1f} s, {d['hits']} hits in {d['windows']} windows at {d['speed']:.4f}")
    for query, e, beside, played in added:
        print(f"  added: {query}: {e['asset']} {e['start_seconds']:.1f}-{e['end_seconds']:.1f} s, {e['hits']} hits in {e['windows']} windows at {e['speed']:.4f}; cluster of a full-ladder answer there: {beside}; of a played file: {played}")


def option(args, name, default):
    return args[args.index(name) + 1] if name in args else default


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    command, args = sys.argv[1], sys.argv[2:]
    {"make": make, "one-rung": one_rung, "ceiling": ceiling, "compare": compare}.get(command, lambda _: sys.exit(__doc__))(args)


if __name__ == "__main__":
    main()
