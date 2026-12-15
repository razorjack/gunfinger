#!/usr/bin/env python3
"""The two engines' agreement on file and timing (brief 110's registration).

Usage:
  agreement.py unmixdb TRUTH LADDER INVARIANT      UnmixDB's open half (replay)
  agreement.py sweep CLUSTERS LADDER INVARIANT     a sweep, both run with --positions
  agreement.py shared PANEL LADDER INVARIANT       a shared panel's reports
  agreement.py scan MANIFEST CLUSTERS LADDER INVARIANT   a scan, both run with --positions
  agreement.py schedule TRUTH LADDER INVARIANT     step 5 (a) on UnmixDB's open half

LADDER is the ladder's report and INVARIANT version 1's (searched over
0.80..1.30, with --ladder-count where clause B is needed) of the same
queries. CLUSTERS is the duplicate clusters of the searched library; PANEL the
shared panel's development half; MANIFEST the scanned set's tracklist. Each command also prints the
two engines' disagreement in position and speed over the pairs that share
10 s, by group (step 5 (b)). Reads reports, writes nothing; run it with
`python3 -I`.

The clauses (the registration):
- A: a ladder detection that is confident under the ladder's rule.
- B: a version 1 detection of at least 10 hits whose ladder count holds at
  least 576 exact pairs and 3 windows of at least 20 (0502).
- I: a version 1 detection of at least 50 hits in at least 3 windows.
- G0: such a version 1 detection and a ladder detection of at least 60
  hits of the same file in the same query (in a mix or scan, with spans
  that overlap).
- G: G0, a shared span of at least 10 s, and file positions at both ends
  of the shared span within 0.100 s of each other. A detection's file
  position at query time t is `track_start + speed x (t - start)`.
No candidate is chosen: a file is accepted when any pair of its
detections passes. The truth is read only to score what was accepted.
"""

import json
import os
import re
import statistics
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unmixdb_tables as tables  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VERDICTS = os.path.join(ROOT, "docs/pair-verdicts.txt")
SAME_TITLES = os.path.join(ROOT, "docs/same-titles.txt")
PANELS = [os.path.join(ROOT, "docs/panels", name) for name in
          ("shared-material-seed-2026.json", "shared-material-2-seed-2026.json")]

# Clause B (0502).
B_HITS, B_PAIRS, B_WINDOWS, B_WINDOW_PAIRS = 10, 576, 3, 20
# Version 1's rule at 262 tracks (I) and G's two hit conditions.
I_HITS, I_WINDOWS = 50, 3
G_LADDER_HITS = 60
G_SHARED_SECONDS = 10.0
G_POSITION_SECONDS = 0.100
# The ladder's rules: first pass and second pass (`confidence.rs`).
LADDER_HITS, FITTED_HITS, LADDER_WINDOWS = 200, 240, 3
# A scan's track window reaches this far past its labelled bounds
# (`scoring::TOLERANCE_SECONDS`).
TOLERANCE_SECONDS = 90.0


# --- The clauses -----------------------------------------------------------

def position(detection, t):
    """The file position of `detection` at query time `t`, in seconds."""
    return detection["track_start_seconds"] + detection["speed"] * (t - detection["start_seconds"])


def ladder_confident(detection):
    """A: confident by the ladder's rule. Reports that say so are read as
    they say; mixes reports store only the counts and the pass."""
    if "confident" in detection:
        return detection["confident"]
    hits = FITTED_HITS if detection.get("fitted") else LADDER_HITS
    return detection["windows"] >= LADDER_WINDOWS and detection["hits"] >= hits


def clause_b(detection, count):
    return (count is not None and detection["hits"] >= B_HITS and count["exact"] >= B_PAIRS
            and sum(1 for window in count["windows"] if window["exact"] >= B_WINDOW_PAIRS) >= B_WINDOWS)


def clause_i(detection):
    return detection["hits"] >= I_HITS and detection["windows"] >= I_WINDOWS


def witness(detection):
    """A ladder detection G and G0 can pair with."""
    return detection["hits"] >= G_LADDER_HITS


def agreement(v, l):
    """How a version 1 detection `v` and a ladder detection `l` of one file
    agree: the shared span, its length, and the two engines' file
    positions' differences at its start and end (None without a span)."""
    start = max(v["start_seconds"], l["start_seconds"])
    end = min(v["end_seconds"], l["end_seconds"])
    if end <= start:
        return {"start": start, "end": end, "shared": max(0.0, end - start),
                "at_start": None, "at_end": None}
    return {"start": start, "end": end, "shared": end - start,
            "at_start": position(v, start) - position(l, start),
            "at_end": position(v, end) - position(l, end)}


def g_verdict(v, l, *, spans_must_overlap):
    """`None` when G0 does not hold; otherwise "G" when G holds, or why G
    rejects the pair: "overlap" (shared span under 10 s) or "position"."""
    if v["asset"] != l["asset"] or not clause_i(v) or not witness(l):
        return None
    agreed = agreement(v, l)
    if spans_must_overlap and agreed["shared"] <= 0:
        return None
    if agreed["shared"] < G_SHARED_SECONDS:
        return "overlap"
    if max(abs(agreed["at_start"]), abs(agreed["at_end"])) > G_POSITION_SECONDS:
        return "position"
    return "G"


def paired_counts(detections, counts, where):
    """Version 1's ladder counts beside its detections, in report order,
    the lengths checked."""
    if counts is None:
        sys.exit(f"{where}: no ladder counts (run with --ladder-count)")
    if len(counts) != len(detections):
        sys.exit(f"{where}: {len(detections)} detections but {len(counts)} ladder counts")
    return list(zip(detections, counts))


def placed(detection, where):
    """A sweep or scan detection with its place merged in (`--positions`)."""
    if "track_start_seconds" in detection:
        return detection
    if "placed" not in detection:
        sys.exit(f"{where}: a detection without its place (run with --positions)")
    place = detection["placed"]
    return {**detection, **place}


class Accepted:
    """The files one query's detections make confident under each rule,
    with the pairs G0 and G judged."""

    def __init__(self, ladder, invariant, *, spans_must_overlap):
        """`ladder`: the ladder's detections; `invariant`: pairs of a
        version 1 detection and its ladder count (or None)."""
        self.a = [d for d in ladder if ladder_confident(d)]
        self.b = [d for d, count in invariant if clause_b(d, count)]
        self.i = [d for d, _ in invariant if clause_i(d)]
        self.pairs = []
        for v, _ in invariant:
            for l in ladder:
                verdict = g_verdict(v, l, spans_must_overlap=spans_must_overlap)
                if verdict is not None:
                    self.pairs.append((verdict, v, l))

    def files(self, rule):
        """The files accepted under `rule`: J, JG0, JG or AI."""
        j = {d["asset"] for d in self.a + self.b}
        if rule == "J":
            return j
        if rule == "JG0":
            return j | {v["asset"] for _, v, _ in self.pairs}
        if rule == "JG":
            return j | {v["asset"] for verdict, v, _ in self.pairs if verdict == "G"}
        if rule == "AI":
            return {d["asset"] for d in self.a + self.i}
        raise ValueError(rule)

    def rejected(self, asset):
        """For a file G0 admits and G rejects, whether J accepts it or not:
        "position" when some pair of it shares 10 s and only the positions
        fail, else "overlap"; None for any other file."""
        verdicts = {verdict for verdict, v, _ in self.pairs if v["asset"] == asset}
        if "G" in verdicts or not verdicts:
            return None
        return "position" if "position" in verdicts else "overlap"

    def g0_files(self):
        return {v["asset"] for _, v, _ in self.pairs}


RULES = ["J", "JG0", "JG", "AI"]
RULE_NAMES = {"J": "J", "JG0": "J or G0", "JG": "J or G", "AI": "A or I"}


# --- What an accepted file is ----------------------------------------------

class Relations:
    """Documented relations between files, by duplicate cluster: verdicts
    (`same` joins, `different` relates), same-title judgments and the shared
    panels' families. A filename is never read."""

    def __init__(self, clusters_path):
        self.cluster = {}
        if clusters_path:
            with open(clusters_path) as file:
                for number, members in enumerate(json.load(file)["duplicates"]):
                    for member in members:
                        self.cluster[member] = number
        self.same, self.related, self.titles = set(), {}, set()
        for verdict, a, b in tab_lines(VERDICTS, 3):
            if verdict == "same":
                self.same.add(self.pair(a, b))
            else:
                self.related.setdefault(self.pair(a, b), f"verdict {verdict}")
        for _, a, b in tab_lines(SAME_TITLES, 3):
            self.titles.add(self.pair(a, b))
        for path in PANELS:
            with open(path) as file:
                panel = json.load(file)
            for family in panel.get("families", []):
                recordings = family["recordings"]
                for n, one in enumerate(recordings):
                    for other in recordings[n + 1:]:
                        for a in one:
                            for b in other:
                                self.related.setdefault(self.pair(a, b), f"family {family['name']}")

    def key(self, asset):
        return ("cluster", self.cluster[asset]) if asset in self.cluster else ("file", asset)

    def pair(self, a, b):
        return frozenset((self.key(a), self.key(b)))

    def group(self, asset, played):
        """(a) the played recording, (b) a same-title credit, (c) a
        documented relation, (d) unresolved; `played` is the played file."""
        if self.key(asset) == self.key(played) or self.pair(asset, played) in self.same:
            return "a"
        if self.pair(asset, played) in self.titles:
            return "b"
        if self.pair(asset, played) in self.related:
            return "c"
        return "d"


def tab_lines(path, fields):
    with open(path) as file:
        for line in file:
            if line.startswith("#") or not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < fields:
                sys.exit(f"{path}: a line with fewer than {fields} fields: {line!r}")
            yield parts[:fields]


def load(path):
    with open(path) as file:
        return json.load(file)


def unique(rows, key, where):
    """`rows` by `key`, refusing a key seen twice."""
    by = {}
    for row in rows:
        k = key(row)
        if k in by:
            sys.exit(f"{where}: the key {k} twice")
        by[k] = row
    return by


def joined(ladder_rows, invariant_rows, key, where):
    """Pairs of rows of the two reports with the same key; a key in one
    report only stops the scoring."""
    lad = unique(ladder_rows, key, f"{where}, the ladder's report")
    inv = unique(invariant_rows, key, f"{where}, version 1's report")
    if lad.keys() != inv.keys():
        only = sorted(set(lad) ^ set(inv), key=str)[:5]
        sys.exit(f"{where}: the reports hold different queries, such as {only}")
    return [(k, lad[k], inv[k]) for k in sorted(lad, key=str)]


# --- UnmixDB's open half (step 2, seen) ------------------------------------

def unmixdb(truth_path, ladder_path, invariant_path):
    # Every UnmixDB file is its own cluster and no same-title line names
    # one (brief 97, D2), so a play's file is its only credit, for A as the
    # saved scorer gives it and for the other clauses here.
    truth = tables.load_truth(truth_path)
    lad, inv = load(ladder_path), load(invariant_path)
    lad_plays = play_levels(lad, truth)
    inv_plays = play_levels(inv, truth)
    if lad_plays.keys() != inv_plays.keys():
        sys.exit("the two reports score different plays")
    mixes = joined(lad["mixes"], inv["mixes"], lambda m: m["mix"]["name"], "unmixdb")
    check_mixes(mixes, truth)
    rows, added, wrong = [], [], []
    spread = Spread()
    for name, lm, im in mixes:
        invariant = paired_counts(im["detections"], im["ladder_counts"], name)
        accepted = Accepted(lm["detections"], invariant, spans_must_overlap=True)
        labelled = im["mix"]["plays"]
        for verdict, v, l in accepted.pairs:
            agreed = agreement(v, l)
            right = any(p["asset"] == v["asset"] and overlaps(agreed["start"], agreed["end"], p)
                        for p in labelled)
            spread.add("a" if right else "d", verdict, v, l)
            if verdict == "G" and not right:
                wrong.append((name, v["asset"]))
        for position, play in enumerate(labelled, 1):
            key = (name, position)
            facts = truth[key]
            if play["asset"] != facts["asset"]:
                sys.exit(f"{name}: play {position} is of another file than in the truth")
            if not facts["whole"]:
                continue
            asset = play["asset"]
            mine = [(d, c) for d, c in invariant if d["asset"] == asset and overlaps(
                d["start_seconds"], d["end_seconds"], play)]
            pairs = [(verdict, v, l) for verdict, v, l in accepted.pairs if v["asset"] == asset]
            g = any(verdict == "G" and overlaps(*span(v, l), play) for verdict, v, l in pairs)
            g0 = any(overlaps(v["start_seconds"], v["end_seconds"], play) for _, v, _ in pairs)
            g_shared = any(verdict in ("G", "position") and overlaps(*span(v, l), play)
                           for verdict, v, l in pairs)
            row = {
                "key": key, "asset": asset, "effect": facts["effect"], "set": facts["set"],
                "a": lad_plays[key] == "confident",
                "ladder_possible": lad_plays[key] == "possible",
                "i_level": inv_plays[key] == "confident",
                "i": any(clause_i(d) for d, _ in mine),
                "b": any(clause_b(d, c) for d, c in mine),
                "g0": g0, "g": g, "g_shared": g_shared,
                "share": any(share_screen(d, c) for d, c in mine),
                "bound": any(beyond_bound(d, c) for d, c in mine),
            }
            row["j"] = row["a"] or row["b"]
            rows.append(row)
            if row["g"] and not row["j"]:
                added.append(row)
    print_unmixdb(rows, added, wrong)
    spread.print()


def check_mixes(mixes, truth):
    """Every mix of the truth is in both reports, and the two reports plan
    each mix alike, play by play."""
    names = {name for name, _ in truth}
    if {name for name, _, _ in mixes} != names:
        sys.exit("the reports and the truth hold different mixes")
    plan = lambda mix: [(p["asset"], p["start_seconds"], p["end_seconds"]) for p in mix["mix"]["plays"]]
    for name, lm, im in mixes:
        if plan(lm) != plan(im):
            sys.exit(f"{name}: the two reports plan the mix differently")


def play_levels(report, truth):
    """Each play's level in `report` by (mix, position). `plays_of` checks
    that every play is in the truth once, of the same file."""
    tables.plays_of(report, truth)
    return {(mix["mix"]["name"], position): scored["level"]
            for mix in report["mixes"]
            for position, scored in enumerate(mix["score"]["plays"], 1)}


def span(v, l):
    agreed = agreement(v, l)
    return agreed["start"], agreed["end"]


def overlaps(start, end, play):
    return start < play["end_seconds"] and play["start_seconds"] < end


# The adviser's pair-share screen and its bound (seen, not a rule).
SHARE_PAIRS, SHARE_RATIO = 100, 0.25
BOUND_PAIRS, BOUND_QUERY_PAIRS = 361, 1652


def windows_of_20(count):
    return sum(1 for window in count["windows"] if window["exact"] >= B_WINDOW_PAIRS)


def share_screen(detection, count):
    return (count is not None and clause_i(detection) and windows_of_20(count) >= 3
            and count["exact"] >= SHARE_PAIRS and count["query_pairs"] > 0
            and count["exact"] / count["query_pairs"] >= SHARE_RATIO)


def beyond_bound(detection, count):
    """A detection of 10 hits or more that a rule increasing in exact pairs
    E and in E over the query's pairs Q, with 3 windows of 20, could accept
    while it rejects the VIP's row of NAS seed 2090 (E 361, Q 1,652)."""
    return (count is not None and detection["hits"] >= B_HITS and windows_of_20(count) >= 3
            and (count["exact"] > BOUND_PAIRS
                 or count["query_pairs"] > 0
                 and count["exact"] * BOUND_QUERY_PAIRS > BOUND_PAIRS * count["query_pairs"]))


def print_unmixdb(rows, added, wrong):
    count = lambda test: sum(1 for row in rows if test(row))
    j_missed = [row for row in rows if row["i"] and not row["j"]]
    possible = [row for row in j_missed if row["ladder_possible"]]
    print(f"whole plays {len(rows)}")
    print(f"A {count(lambda r: r['a'])}; I {count(lambda r: r['i'])} (by level {count(lambda r: r['i_level'])}); "
          f"B {count(lambda r: r['b'])}, of which in A {count(lambda r: r['b'] and r['a'])}, "
          f"in I {count(lambda r: r['b'] and r['i'])}")
    print(f"J {count(lambda r: r['j'])}; J or G0 {count(lambda r: r['j'] or r['g0'])}; "
          f"J or G {count(lambda r: r['j'] or r['g'])}; G alone {count(lambda r: r['g'])}; "
          f"A or I {count(lambda r: r['a'] or r['i'])}")
    print(f"I and not J {len(j_missed)}; J and not I {count(lambda r: r['j'] and not r['i'])}")
    print(f"of I and not J, ladder possible {len(possible)}; of those a pair sharing 10 s "
          f"{sum(1 for r in possible if r['g_shared'])}, passing G {sum(1 for r in possible if r['g'])}")
    print(f"G adds over J {len(added)} plays from {len({r['asset'] for r in added})} files")
    for label, key in (("effect", "effect"), ("set", "set")):
        print(f"  by {label}: {dict(sorted(Counter(r[key] for r in added).items()))}")
    shared = [r for r in rows if r["share"] and not r["j"]]
    print(f"pair-share screen adds over J {len(shared)} plays from {len({r['asset'] for r in shared})} files; "
          f"by effect {dict(sorted(Counter(r['effect'] for r in shared).items()))}")
    print(f"of I and not J, plays with a detection past the bound {sum(1 for r in j_missed if r['bound'])}")
    print(f"G pairs whose shared span overlaps no labelled play of their file: {len(wrong)} {wrong[:5]}")


# --- Where I's gains lie (step 5 (a), seen) ----------------------------------

# A second search needs room for the window that holds a span's edge.
PADDING_SECONDS = 10.0


def schedule(truth_path, ladder_path, invariant_path):
    """I's gains over the ladder (whole plays I finds and A does not), by
    the kind of stretch that covers most of their strongest qualifying
    version 1 detection's span: under a confident ladder detection of any
    file ("sure"), under a ladder detection of any file with 60 hits or
    more below confidence and outside the sure stretches ("unsure"; a
    ladder detection under 60 hits counts as none), or under neither; and
    the audio seconds a second search would cover if limited to the unsure
    stretches or to the stretches with neither, each padded by 10 s and
    merged."""
    truth = tables.load_truth(truth_path)
    lad, inv = load(ladder_path), load(invariant_path)
    lad_levels = play_levels(lad, truth)
    mixes = joined(lad["mixes"], inv["mixes"], lambda m: m["mix"]["name"], "schedule")
    check_mixes(mixes, truth)
    kinds, reachable, seconds = Counter(), Counter(), Counter()
    for name, lm, im in mixes:
        length = im["mix"]["seconds"]
        sure = merged([(d["start_seconds"], d["end_seconds"]) for d in lm["detections"] if ladder_confident(d)])
        unsure = subtract(merged([(d["start_seconds"], d["end_seconds"]) for d in lm["detections"]
                                  if witness(d) and not ladder_confident(d)]), sure)
        neither = complement(merged(sure + unsure), length)
        padded_unsure = merged([(max(0.0, s - PADDING_SECONDS), min(length, e + PADDING_SECONDS)) for s, e in unsure])
        padded_neither = merged([(max(0.0, s - PADDING_SECONDS), min(length, e + PADDING_SECONDS)) for s, e in neither])
        seconds["mixes"] += length
        seconds["unsure, padded"] += total(padded_unsure)
        seconds["neither, padded"] += total(padded_neither)
        for position, play in enumerate(im["mix"]["plays"], 1):
            key = (name, position)
            if not truth[key]["whole"] or lad_levels[key] == "confident":
                continue
            found = [d for d in im["detections"] if d["asset"] == play["asset"] and clause_i(d)
                     and overlaps(d["start_seconds"], d["end_seconds"], play)]
            if not found:
                continue
            best = max(found, key=lambda d: d["hits"])
            stretch = [(best["start_seconds"], best["end_seconds"])]
            shares = {"sure": common(stretch, sure), "unsure": common(stretch, unsure),
                      "neither": common(stretch, neither)}
            kinds[max(shares, key=shares.get)] += 1
            for label, stretches in (("unsure", padded_unsure), ("neither", padded_neither)):
                if covered_by(best["start_seconds"], best["end_seconds"], stretches):
                    reachable[label] += 1
    gains = sum(kinds.values())
    print(f"I's gains over the ladder (whole plays): {gains}; by the stretch covering most of the span {dict(kinds)}")
    print(f"strongest detection's span inside the padded stretches: {dict(reachable)}")
    print(f"audio seconds: {dict((k, round(v)) for k, v in seconds.items())}")


def merged(spans):
    out = []
    for start, end in sorted(spans):
        if out and start <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], end))
        else:
            out.append((start, end))
    return out


def complement(spans, length):
    out, at = [], 0.0
    for start, end in spans:
        if start > at:
            out.append((at, min(start, length)))
        at = max(at, end)
    if at < length:
        out.append((at, length))
    return out


def subtract(spans, removed):
    """`spans` without the merged `removed` spans."""
    out = []
    for start, end in spans:
        at = start
        for s, e in removed:
            if e <= at or s >= end:
                continue
            if s > at:
                out.append((at, s))
            at = max(at, e)
        if at < end:
            out.append((at, end))
    return out


def total(spans):
    return sum(end - start for start, end in spans)


def common(spans, others):
    """Seconds the merged `spans` and `others` share."""
    return sum(max(0.0, min(e, f) - max(s, r)) for s, e in spans for r, f in others)


def covered_by(start, end, spans):
    return any(s <= start and end <= e for s, e in spans)


# --- Sweeps (control 1) -----------------------------------------------------

def sweep(clusters_path, ladder_path, invariant_path):
    relations = Relations(clusters_path)
    lad, inv = load(ladder_path), load(invariant_path)
    counts = inv.get("ladder_counts")
    if counts is None or len(counts) != len(inv["queries"]):
        sys.exit("version 1's report has no ladder count per query (run with --ladder-count)")
    inv_queries = [{**query, "counts": count} for query, count in zip(inv["queries"], counts)]
    key = lambda q: (q["asset"], round(q["start_seconds"], 6), round(q["speed_percent"], 6))
    queries = joined(lad["queries"], inv_queries, key, "sweep")
    table = Table()
    for k, lq, iq in queries:
        where = f"query {k}"
        ladder = [placed(d, where) for d in lq["detections"]]
        invariant = paired_counts([placed(d, where) for d in iq["detections"]], iq["counts"], where)
        accepted = Accepted(ladder, invariant, spans_must_overlap=False)
        flags = {d["asset"]: d for d in lq["detections"] + iq["detections"]}
        role = lambda asset: ("a" if flags[asset]["correct"] else "b" if flags[asset].get("same_title")
                              else relations.group(asset, lq["asset"]))
        table.add("held out" if lq["held_out"] else "indexed", k, accepted, role,
                  lambda asset: max((d["hits"] for d in ladder if d["asset"] == asset), default=0))
    table.print()


# --- Shared panels (control 2) ----------------------------------------------

def shared(panel_path, ladder_path, invariant_path):
    panel = load(panel_path)
    relations = Relations(None)
    scenarios = {s["name"]: s for s in panel["scenarios"]}
    lad, inv = load(ladder_path), load(invariant_path)
    key = lambda r: (r["scenario"], r["query"], r["index"])
    queries = joined(lad["results"], inv["results"], key, "shared")
    errors = [k for k, lq, iq in queries if lq.get("error") or iq.get("error")]
    table = Table()
    for k, lq, iq in queries:
        if k in errors:
            continue
        scenario = scenarios[k[0]]
        roles = {d["asset"]: d["role"] for d in lq["detections"] + iq["detections"]}
        ladder = [{**d, "confident": d["level"] == "confident"} for d in lq["detections"]]
        invariant = [(d, None) for d in iq["detections"]]
        accepted = Accepted(ladder, invariant, spans_must_overlap=False)

        def role(asset):
            given = roles[asset]
            if given == "played":
                return "a"
            if given == "related":
                return "c"
            if given == "partner":
                return "partner"
            return relations.group(asset, scenario["played"])

        table.add(f"{k[2]}, family {family(k[0])}", k, accepted, role,
                  lambda asset: max((d["hits"] for d in ladder if d["asset"] == asset), default=0))
    print(f"queries with a render error in either report, left out: {len(errors)} {errors[:3]}")
    table.print()


def family(scenario):
    return re.sub(r"-\d+$", "", scenario)


# --- Scans (control 3) ------------------------------------------------------

def scan(manifest_path, clusters_path, ladder_path, invariant_path):
    relations = Relations(clusters_path)
    lad, inv = load(ladder_path), load(invariant_path)
    if lad["set"] != inv["set"]:
        sys.exit(f"the reports scan different sets: {lad['set']} and {inv['set']}")
    where = lad["set"]
    slots = track_slots(manifest_path, inv["duration_seconds"], relations)
    ladder = [placed(d, where) for d in lad["detections"]]
    invariant = paired_counts([placed(d, where) for d in inv["detections"]], inv["ladder_counts"], where)
    accepted = Accepted(ladder, invariant, spans_must_overlap=True)
    whole = lambda d: (d["asset"], d["start_seconds"], d["end_seconds"])
    entries = {"J": [(whole(d), "A") for d in accepted.a] + [(whole(d), "B") for d in accepted.b],
               "AI": [(whole(d), "A") for d in accepted.a] + [(whole(d), "I") for d in accepted.i]}
    entries["JG0"] = entries["J"] + [(whole(v), "G0") for _, v, _ in accepted.pairs]
    entries["JG"] = entries["J"] + [((v["asset"], *span(v, l)), "G")
                                    for verdict, v, l in accepted.pairs if verdict == "G"]
    print(f"set {where}")
    for rule in RULES:
        groups = Counter(slot_group(slots, relations, *entry) for entry, _ in entries[rule])
        print(f"  {RULE_NAMES[rule]}: entries {len(entries[rule])}, by group {dict(sorted(groups.items()))}")
    j_entries = [entry for entry, _ in entries["J"]]
    covered = lambda asset, start, end: any(a == asset and s < end and start < e for a, s, e in j_entries)
    for rule in ("JG0", "JG"):
        new = [(entry, how) for entry, how in entries[rule] if how in ("G0", "G") and not covered(*entry)]
        groups = Counter(slot_group(slots, relations, *entry) for entry, _ in new)
        print(f"  {RULE_NAMES[rule]} adds over J: {len(new)} entries, by group {dict(sorted(groups.items()))}")
        for entry, _ in new:
            pair = strongest_pair(accepted, entry[0], within=entry[1:])
            print(f"    ({slot_group(slots, relations, *entry)}) {entry[0]} at {entry[1]:.1f}-{entry[2]:.1f} s; {pair}")
    rejected = Counter()
    spread = Spread()
    for verdict, v, l in accepted.pairs:
        spread.add(slot_group(slots, relations, *whole(v)), verdict, v, l)
        if verdict in ("overlap", "position") and not any(
                other == "G" and w["asset"] == v["asset"] and w["start_seconds"] < v["end_seconds"]
                and v["start_seconds"] < w["end_seconds"] for other, w, _ in accepted.pairs):
            rejected[verdict] += 1
            agreed = agreement(v, l)
            print(f"    G0 admits, G rejects ({verdict}): ({slot_group(slots, relations, *whole(v))}) "
                  f"{v['asset']} at {v['start_seconds']:.1f}-{v['end_seconds']:.1f} s, v1 {v['hits']}/{v['windows']}, "
                  f"ladder {l['hits']}/{l['windows']}, shared {agreed['shared']:.1f} s, "
                  f"ends {fmt(agreed['at_start'])} {fmt(agreed['at_end'])}")
    print(f"  pairs G0 admits and G rejects, with no passing pair over them: {dict(sorted(rejected.items()))}")
    spread.print()


def track_slots(manifest_path, duration_seconds, relations):
    """Each track's window (its start less 90 s to the next track's start
    plus 90 s) and the files of its references' clusters, as the scan's
    scorer builds them (`scoring::slots`)."""
    import tomllib
    with open(manifest_path, "rb") as file:
        tracks = tomllib.load(file)["track"]
    slots = []
    for n, track in enumerate(tracks):
        following = timecode(tracks[n + 1]["start"]) if n + 1 < len(tracks) else duration_seconds
        slots.append({"start": timecode(track["start"]) - TOLERANCE_SECONDS,
                      "end": following + TOLERANCE_SECONDS,
                      "references": track.get("reference", [])})
    return slots


def timecode(text):
    seconds = 0.0
    for part in text.split(":"):
        seconds = seconds * 60 + float(part)
    return seconds


def slot_group(slots, relations, asset, start, end):
    """An entry's group by the tracks whose windows its span overlaps: (a)
    a reference's cluster, (b) a same-title credit, (c) a documented
    relation to a reference, (d) none."""
    groups = {relations.group(asset, reference)
              for slot in slots if start < slot["end"] and slot["start"] < end
              for reference in slot["references"]}
    return min(groups) if groups else "d"


def fmt(value):
    return "-" if value is None else f"{value:+.3f}"


# --- The table of accepted files --------------------------------------------

class Table:
    """Accepted files by rule and group, per kind of query, with the files
    each rule adds over J and the files G0 admits and G rejects."""

    def __init__(self):
        self.groups = defaultdict(Counter)       # (kind, rule) -> group -> files
        self.queries = Counter()                  # kind -> queries
        self.with_group = defaultdict(Counter)    # (kind, rule) -> group -> queries
        self.added = defaultdict(list)            # rule -> rows
        self.rejected_rows = []
        self.spread = Spread()

    def add(self, kind, key, accepted, role, ladder_hits):
        self.queries[kind] += 1
        for verdict, v, l in accepted.pairs:
            self.spread.add(role(v["asset"]), verdict, v, l)
        j = accepted.files("J")
        for rule in RULES:
            files = accepted.files(rule)
            groups = Counter(role(asset) for asset in files)
            self.groups[(kind, rule)].update(groups)
            self.with_group[(kind, rule)].update(set(groups))
            if rule in ("JG0", "JG"):
                for asset in sorted(files - j):
                    self.added[rule].append((kind, key, asset, role(asset), ladder_hits(asset),
                                             strongest_pair(accepted, asset)))
        for asset in sorted(accepted.g0_files()):
            reason = accepted.rejected(asset)
            if reason:
                self.rejected_rows.append((kind, key, asset, role(asset), reason, asset in j,
                                           strongest_pair(accepted, asset)))

    def print(self):
        groups = ["a", "b", "c", "d", "partner"]
        print("| queries | rule | " + " | ".join(f"files ({g})" for g in groups)
              + " | queries with (c) | queries with (d) |")
        for kind in sorted(self.queries):
            for rule in RULES:
                files = self.groups[(kind, rule)]
                queries = self.with_group[(kind, rule)]
                print(f"| {kind} ({self.queries[kind]}) | {RULE_NAMES[rule]} | "
                      + " | ".join(str(files[g]) for g in groups)
                      + f" | {queries['c']} | {queries['d']} |")
        for rule in ("JG0", "JG"):
            rows = self.added[rule]
            print(f"{RULE_NAMES[rule]} adds over J: {len(rows)} files, by group "
                  f"{dict(sorted(Counter(r[3] for r in rows).items()))}")
            for kind, key, asset, group, hits, pair in rows:
                if group in ("c", "d") or rule == "JG":
                    print(f"  ({group}) {kind}: {key} -> {asset}; ladder {hits} hits; {pair}")
        rows = self.rejected_rows
        print(f"G0 admits, G rejects (whether J accepts the file or not): {len(rows)} files, by reason "
              f"{dict(sorted(Counter(r[4] for r in rows).items()))}, by group "
              f"{dict(sorted(Counter(r[3] for r in rows).items()))}; of them J accepts {sum(r[5] for r in rows)}")
        for kind, key, asset, group, reason, by_j, pair in rows:
            print(f"  ({group}) {reason}{', J accepts it' if by_j else ''}, {kind}: {key} -> {asset}; {pair}")
        self.spread.print()


class Spread:
    """Step 5 (b): over the pairs of one file's detections that meet G0's
    hit conditions and share some query time, the larger of the two ends'
    position differences, the speeds' relative difference and the shared
    seconds, by group."""

    def __init__(self):
        self.by_group = defaultdict(lambda: ([], [], []))

    def add(self, group, verdict, v, l):
        agreed = agreement(v, l)
        if agreed["shared"] <= 0:
            return
        positions, speeds, shared = self.by_group[group]
        positions.append(max(abs(agreed["at_start"]), abs(agreed["at_end"])))
        speeds.append(abs(v["speed"] - l["speed"]) / l["speed"])
        shared.append(agreed["shared"])

    def print(self):
        print("disagreement over pairs sharing query time (position s; speed, relative; shared s): "
              "group, pairs, min, 10th, median, 90th, max")
        for group in sorted(self.by_group):
            positions, speeds, shared = self.by_group[group]
            print(f"  ({group}) {len(positions)} pairs; position {quantiles(positions, '.3f')}; "
                  f"speed {quantiles(speeds, '.5f')}; shared {quantiles(shared, '.1f')}")


def quantiles(values, form):
    """Minimum, 10th percentile, median, 90th percentile and maximum (the
    percentiles by the nearest rank below)."""
    ordered = sorted(values)
    at = lambda share: ordered[int(share * (len(ordered) - 1))]
    return " ".join(format(x, form) for x in
                    (ordered[0], at(0.1), statistics.median(ordered), at(0.9), ordered[-1]))


def strongest_pair(accepted, asset, within=None):
    """The pair of `asset` that G0 admits, a passing one first, then the
    one with the most version 1 hits, described for the listings; with
    `within`, among pairs whose version 1 span overlaps it."""
    pairs = [(verdict == "G", v["hits"], l["hits"], verdict, v, l) for verdict, v, l in accepted.pairs
             if v["asset"] == asset and (within is None or overlaps(*within, {
                 "start_seconds": v["start_seconds"], "end_seconds": v["end_seconds"]}))]
    if not pairs:
        return "no G0 pair"
    *_, verdict, v, l = max(pairs, key=lambda p: p[:3])
    agreed = agreement(v, l)
    return (f"v1 {v['hits']}/{v['windows']} at {v['speed']:.4f}, ladder {l['hits']}/{l['windows']} "
            f"at {l['speed']:.4f}, shared {agreed['shared']:.1f} s, ends {fmt(agreed['at_start'])} "
            f"{fmt(agreed['at_end'])}, {verdict}")


def main(argv):
    commands = {"unmixdb": (unmixdb, 3), "sweep": (sweep, 3), "shared": (shared, 3), "scan": (scan, 4),
                "schedule": (schedule, 3)}
    if len(argv) < 2 or argv[1] not in commands or len(argv) - 2 != commands[argv[1]][1]:
        sys.exit(__doc__)
    command, _ = commands[argv[1]]
    command(*argv[2:])


if __name__ == "__main__":
    main(sys.argv)
