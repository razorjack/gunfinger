#!/usr/bin/env python3
"""A second search limited to the ladder's unsure stretches (brief 113).

Usage:
  schedule.py spans LADDER S1_OUT S2_OUT (--truth TRUTH | --renders DIR | --query PATH)
  schedule.py score LADDER FULL [--truth TRUTH] [--clusters CLUSTERS] [--first N]
                    --arm NAME REPORT SPANS_OR_- WORK_OR_- ...
  schedule.py score-scan MANIFEST CLUSTERS LADDER --arm NAME REPORT SPANS_OR_- WORK_OR_- ...

`spans` reads only the ladder's report of each mix (an `external-mixes` or
`mixes` report, or a scan) and writes the two schedules as files of spans
for `gunfinger-eval --stretches`: S1, the unsure stretches (the ladder's
detections of at least 60 hits below confidence, any file, the sure
stretches taken out), and S2, every stretch the sure stretches (the
ladder's confident detections) do not cover; each padded by 10 s on
either side, cut to the mix and merged. Each query is named by the path
the harness searches: the truth file's `audio` for UnmixDB, `DIR/<mix
name>.mp3` for generated mixes, PATH for a scan. Neither the truth's plays
nor any result of the invariant engine is read.

`score` reads mixes reports (`external-mixes` or `mixes`): the ladder's,
the full invariant search's and each arm's (a restricted search; its spans file, or `-` for the
full search) with its `--search-work` file, and prints, per arm, the plays
found jointly ("the ladder confident, or a detection meeting I of the
play's file overlapping it"), the gains over the ladder kept and lost by
cause, the accepted entries by group and the work. TRUTH (UnmixDB) limits
the plays to its whole plays; without it, every play of an indexed track
counts. CLUSTERS is the searched library's duplicate clusters (generated
mixes). `--first N` scores the first N mixes of the ladder's report only. Reads
reports, writes nothing; run it with `python3 -I`.
"""

import json
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agreement  # noqa: E402
import unmixdb_tables as tables  # noqa: E402

PADDING_SECONDS = 10.0
WINDOW_SECONDS = 10.0
# The chains link lines up to this many windows apart (`search::chains`),
# so the harness also searches runs of this many windows between two
# searched ones (`stretches.rs`).
MAX_GAP_WINDOWS = 2
GROUPS = "abcd"


# --- The schedules ----------------------------------------------------------

def stretches(detections, length):
    """The sure and unsure stretches of one mix, and S1 and S2, from the
    ladder's detections and the mix's length."""
    sure = agreement.merged([(d["start_seconds"], d["end_seconds"]) for d in detections
                             if agreement.ladder_confident(d)])
    unsure = agreement.subtract(agreement.merged(
        [(d["start_seconds"], d["end_seconds"]) for d in detections
         if agreement.witness(d) and not agreement.ladder_confident(d)]), sure)
    s1 = padded(unsure, length)
    s2 = padded(agreement.complement(sure, length), length)
    return {"sure": sure, "unsure": unsure, "S1": s1, "S2": s2}


def padded(spans, length):
    """`spans` padded by 10 s on either side, cut to the mix and merged; a
    span with nothing left inside the mix is dropped. Times are rounded to
    the millisecond, so that the harness's parser and Python read the same
    number at a window's edge."""
    out = agreement.merged([(max(0.0, s - PADDING_SECONDS), min(length, e + PADDING_SECONDS))
                            for s, e in spans])
    return [(round(s, 3), round(e, 3)) for s, e in out if round(s, 3) < round(e, 3)]


def touched(start, end):
    """The windows of query time that share time with [start, end)."""
    if end <= start:
        return set()
    first = math.floor(start / WINDOW_SECONDS)
    last = math.ceil(end / WINDOW_SECONDS) - 1
    return set(range(first, last + 1))


def searched_windows(spans, length):
    """The windows the harness searches for `spans` in a mix of `length`
    (`stretches.rs`): each span cut to the mix, then the gaps filled."""
    chosen = set()
    for s, e in spans:
        chosen |= touched(s, min(e, length))
    ordered = sorted(chosen)
    for earlier, later in zip(ordered, ordered[1:]):
        if later - earlier - 1 <= MAX_GAP_WINDOWS:
            chosen |= set(range(earlier + 1, later))
    return chosen


def audio_seconds(windows, length):
    return sum(max(0.0, min(length, (w + 1) * WINDOW_SECONDS) - w * WINDOW_SECONDS) for w in windows)


def mixes_of(report):
    """Each mix of a report (or the one query of a scan) as (name, length,
    detections)."""
    if "mixes" in report:
        return [(m["mix"]["name"], m["mix"]["seconds"], m["detections"]) for m in report["mixes"]]
    return [(report["set"], report["duration_seconds"], report["detections"])]


def spans(ladder_path, s1_out, s2_out, how, where):
    report = agreement.load(ladder_path)
    if how == "--truth":
        audio = {m["mix"]["name"]: m["audio"] for m in agreement.load(where)["mixes"]}
        query = lambda name: audio[name]
    elif how == "--renders":
        query = lambda name: os.path.join(where, f"{name}.mp3")
    elif how == "--query":
        query = lambda name: where
    else:
        sys.exit(f"unknown option {how}")
    files = {"S1": [], "S2": []}
    seconds = Counter()
    for name, length, detections in mixes_of(report):
        made = stretches(detections, length)
        seconds["mixes"] += length
        for arm in files:
            files[arm].append({"query": query(name), "spans": made[arm]})
            seconds[arm] += agreement.total(made[arm])
            seconds[f"{arm} windows"] += audio_seconds(searched_windows(made[arm], length), length)
    for arm, path in (("S1", s1_out), ("S2", s2_out)):
        with open(path, "x") as file:
            json.dump({"queries": files[arm]}, file, indent=1)
    print(f"mixes {len(files['S1'])}, {seconds['mixes']:.0f} s; "
          + "; ".join(f"{arm} spans {seconds[arm]:.0f} s, windows {seconds[arm + ' windows']:.0f} s"
                      for arm in files))


# --- The scoring ------------------------------------------------------------

def clause_i(detection):
    return agreement.clause_i(detection)


def overlaps(d, play):
    return agreement.overlaps(d["start_seconds"], d["end_seconds"], play)


def group_of(detection, plays, relations):
    """The detection's group against the plays its span overlaps: the
    first of a, b, c that any of them gives, else d."""
    found = {relations.group(detection["asset"], p["asset"]) for p in plays if overlaps(detection, p)}
    return next((g for g in GROUPS if g in found), "d")


class Mix:
    """One mix in the ladder's, the full search's and an arm's reports."""

    def __init__(self, name, ladder, full, arm, windows, relations, whole):
        self.name = name
        self.plays = ladder["mix"]["plays"]
        self.levels = [p["level"] for p in ladder["score"]["plays"]]
        self.ladder = ladder["detections"]
        self.full = full["detections"]
        self.arm = arm["detections"]
        self.windows = windows
        self.relations = relations
        self.whole = whole
        made = stretches(self.ladder, ladder["mix"]["seconds"])
        self.sure = made["sure"]

    def credited(self, detection, play):
        """A detection credits a play as the harness's scorer credits it:
        the played file's cluster or a same-title credit (brief D6)."""
        return self.relations.group(detection["asset"], play["asset"]) in "ab"

    def found_i(self, detections, play):
        return [d for d in detections if clause_i(d) and overlaps(d, play) and self.credited(d, play)]

    def counted_plays(self):
        return [(n, p) for n, p in enumerate(self.plays) if self.whole(self.name, n, p)]

    def entries(self, detections):
        """Each accepted detection, the ladder's confident ones and those
        of `detections` meeting I, with its group."""
        accepted = [d for d in self.ladder if agreement.ladder_confident(d)] + \
                   [d for d in detections if clause_i(d)]
        return [(d["asset"], group_of(d, self.plays, self.relations)) for d in accepted]

    def lost_cause(self, play):
        """Why the arm misses a gain of the full search (brief 113, step 1)."""
        best = max(self.found_i(self.full, play), key=lambda d: d["hits"])
        span = touched(best["start_seconds"], best["end_seconds"])
        inside = span & self.windows
        if inside == span:
            return "inside"
        if inside:
            return "edge"
        stretch = [(best["start_seconds"], best["end_seconds"])]
        sure = agreement.common(stretch, self.sure)
        return "confident" if sure > agreement.total(stretch) - sure else "gap"


def by_name(report, names=None):
    """The report's mixes by name; with `names`, those only."""
    mixes = agreement.unique(report["mixes"], lambda m: m["mix"]["name"], "score")
    if names is None:
        return mixes
    if not set(names) <= set(mixes):
        sys.exit(f"a report lacks the mixes {sorted(set(names) - set(mixes))[:3]}")
    return {name: mixes[name] for name in names}


def score(ladder_path, full_path, arms, truth_path, clusters_path, first):
    relations = agreement.Relations(clusters_path)
    truth = tables.load_truth(truth_path) if truth_path else None
    if truth:
        whole = lambda name, n, play: unmixdb_whole(truth, name, n, play)
    else:
        whole = lambda name, n, play: not play["held_out"]
    ladder_report = agreement.load(ladder_path)
    names = [m["mix"]["name"] for m in ladder_report["mixes"]]
    names = names[:first] if first else names
    ladder = by_name(ladder_report, names)
    full = by_name(agreement.load(full_path), names)
    if first == 0 and len(agreement.load(full_path)["mixes"]) != len(names):
        sys.exit("the full search's report holds other mixes than the ladder's")
    for name, report_path, spans_path, work_path in arms:
        arm_report = agreement.load(report_path)
        if first == 0 and len(arm_report["mixes"]) != len(names):
            sys.exit(f"{name}: the report holds other mixes than the ladder's")
        arm = by_name(arm_report, names)
        windows = load_windows(spans_path, ladder) if spans_path != "-" else None
        totals, causes, groups, wrong_pairs = Counter(), Counter(), Counter(), set()
        full_accepted, full_wrong = set(), set()
        for mix_name in sorted(ladder):
            lm, fm, am = ladder[mix_name], full[mix_name], arm[mix_name]
            plan = lambda m: [(p["asset"], p["start_seconds"], p["end_seconds"]) for p in m["mix"]["plays"]]
            if not (plan(lm) == plan(fm) == plan(am)):
                sys.exit(f"{mix_name}: the reports plan the mix differently")
            mix_windows = windows[mix_name] if windows is not None else touched(0.0, lm["mix"]["seconds"])
            mix = Mix(mix_name, lm, fm, am, mix_windows, relations, whole)
            for n, play in mix.counted_plays():
                a = mix.levels[n] == "confident"
                in_full = bool(mix.found_i(mix.full, play))
                in_arm = bool(mix.found_i(mix.arm, play))
                totals["plays"] += 1
                totals["ladder"] += a
                totals["full joint"] += a or in_full
                totals["arm joint"] += a or in_arm
                if in_full and not a:
                    totals["gains"] += 1
                    if in_arm:
                        totals["kept"] += 1
                    else:
                        causes[mix.lost_cause(play)] += 1
                if in_arm and not in_full and not a:
                    totals["arm only"] += 1
            for asset, group in mix.entries(mix.arm):
                groups[group] += 1
                if group in "cd":
                    wrong_pairs.add((mix_name, asset))
            full_entries = mix.entries(mix.full)
            full_accepted |= {(mix_name, asset) for asset, _ in full_entries}
            full_wrong |= {(mix_name, asset) for asset, group in full_entries if group in "cd"}
        print_arm(name, totals, causes, groups, wrong_pairs - full_accepted, wrong_pairs - full_wrong,
                  work(work_path, ladder))


def stem(path):
    """A mix's name from the audio path the harness searched."""
    return os.path.splitext(os.path.basename(path))[0]


def load_windows(spans_path, ladder):
    """The windows searched in each mix of `ladder`, by mix name, from the
    spans file."""
    queries = agreement.unique(agreement.load(spans_path)["queries"], lambda q: stem(q["query"]), spans_path)
    if not set(ladder) <= set(queries):
        sys.exit(f"{spans_path}: no stretches for {sorted(set(ladder) - set(queries))[:3]}")
    return {name: searched_windows([tuple(s) for s in queries[name]["spans"]], ladder[name]["mix"]["seconds"])
            for name in ladder}


def work(path, ladder):
    """The sums of the arm's work lines over the mixes of `ladder`: one
    line per mix searched."""
    if path == "-":
        return None
    with open(path) as file:
        lines = [json.loads(line) for line in file if line.strip()]
    by = agreement.unique(lines, lambda line: stem(line["label"] or ""), path)
    if not set(ladder) <= set(by):
        sys.exit(f"{path}: no work line for {sorted(set(ladder) - set(by))[:3]}")
    keep = [by[name] for name in ladder]
    fields = ["query_seconds", "windows", "windows_searched", "audio_seconds_searched",
              "fingerprints", "fingerprints_searched", "postings_read", "analysis_seconds",
              "search_seconds"]
    sums = {field: sum(line[field] for line in keep) for field in fields}
    sums["searches"] = len(keep)
    return sums


def unmixdb_whole(truth, name, n, play):
    """Whether play n of a mix is whole, from UnmixDB's truth, checked to
    be of the same file."""
    facts = truth.get((name, n + 1))
    if facts is None or facts["asset"] != play["asset"]:
        sys.exit(f"{name}: play {n + 1} is not in the truth, or of another file there")
    return facts["whole"]


def print_arm(name, totals, causes, groups, new_wrong, new_wrong_strict, sums):
    gains = totals["gains"]
    kept = totals["kept"]
    share = f"{100 * kept / gains:.1f}%" if gains else "no gains"
    print(f"== {name}")
    print(f"plays {totals['plays']}; ladder {totals['ladder']}; jointly found: full {totals['full joint']}, "
          f"this arm {totals['arm joint']}")
    print(f"gains of the full search over the ladder {gains}; kept {kept} ({share}); lost by cause "
          f"{dict(sorted(causes.items()))}; found by this arm and not the full search {totals['arm only']}")
    print(f"accepted entries by group {dict((g, groups[g]) for g in GROUPS)}; (mix, file) pairs of group c or d "
          f"the full search's joint answer does not accept (F3): {len(new_wrong)} {sorted(new_wrong)[:5]}; "
          f"that it does not accept as c or d: {len(new_wrong_strict)} {sorted(new_wrong_strict)[:5]}")
    if sums:
        share_of_audio = sums["audio_seconds_searched"] / sums["query_seconds"]
        print(f"work: searches {sums['searches']}; audio {sums['audio_seconds_searched']:.0f} of "
              f"{sums['query_seconds']:.0f} s ({100 * sums['audio_seconds_searched'] / sums['query_seconds']:.1f}%); "
              f"windows {sums['windows_searched']} of {sums['windows']}; fingerprints {sums['fingerprints_searched']} "
              f"of {sums['fingerprints']}; postings read {sums['postings_read']}; "
              f"analysis {sums['analysis_seconds']:.1f} s measured over whole mixes, "
              f"{sums['analysis_seconds'] * share_of_audio:.1f} s in proportion to the audio searched; "
              f"search {sums['search_seconds']:.1f} s (summed over searches)")


# --- A scan of a development mix (NAS scale) ----------------------------------

def score_scan(manifest_path, clusters_path, ladder_path, arms):
    """Per arm: the entries "A or I" holds (the ladder's confident
    detections and the arm's meeting I), by group against the tracklist's
    windows, those the arm adds over the ladder (an I entry overlapping no
    confident ladder entry of its file), and its work."""
    relations = agreement.Relations(clusters_path)
    lad = agreement.load(ladder_path)
    ladder = [d for d in lad["detections"] if agreement.ladder_confident(d)]
    slots = agreement.track_slots(manifest_path, lad["duration_seconds"], relations)
    entry = lambda d: (d["asset"], d["start_seconds"], d["end_seconds"])
    group = lambda d: agreement.slot_group(slots, relations, *entry(d))
    covered = lambda d: any(l["asset"] == d["asset"] and agreement.overlaps(
        d["start_seconds"], d["end_seconds"], l) for l in ladder)
    print(f"set {lad['set']}: ladder entries {len(ladder)}, by group {dict(sorted(Counter(map(group, ladder)).items()))}")
    for name, report_path, spans_path, work_path in arms:
        arm = agreement.load(report_path)
        if arm["set"] != lad["set"]:
            sys.exit(f"{name}: another set than the ladder's")
        added = [d for d in arm["detections"] if clause_i(d) and not covered(d)]
        groups = Counter(map(group, added))
        print(f"== {name}: adds {len(added)} entries over the ladder, by group {dict(sorted(groups.items()))}")
        for d in added:
            print(f"    ({group(d)}) {d['asset']} at {d['start_seconds']:.1f}-{d['end_seconds']:.1f} s, "
                  f"{d['hits']} hits in {d['windows']} windows")
        if work_path != "-":
            with open(work_path) as file:
                lines = [json.loads(line) for line in file if line.strip()]
            if len(lines) != 1:
                sys.exit(f"{work_path}: {len(lines)} work lines for one scan")
            w = lines[0]
            print(f"    work: audio {w['audio_seconds_searched']:.0f} of {w['query_seconds']:.0f} s; windows "
                  f"{w['windows_searched']} of {w['windows']}; fingerprints {w['fingerprints_searched']} of "
                  f"{w['fingerprints']}; postings read {w['postings_read']}; analysis {w['analysis_seconds']:.1f} s, "
                  f"search {w['search_seconds']:.1f} s")


def main(argv):
    if len(argv) >= 6 and argv[1] == "spans":
        return spans(argv[2], argv[3], argv[4], argv[5], argv[6] if len(argv) > 6 else None)
    if len(argv) >= 4 and argv[1] == "score":
        ladder_path, full_path = argv[2], argv[3]
        rest = argv[4:]
        truth = clusters = None
        first = 0
        arms = []
        while rest:
            flag = rest.pop(0)
            if flag == "--truth":
                truth = rest.pop(0)
            elif flag == "--clusters":
                clusters = rest.pop(0)
            elif flag == "--first":
                first = int(rest.pop(0))
            elif flag == "--arm":
                arms.append(tuple(rest[:4]))
                del rest[:4]
            else:
                sys.exit(f"unknown option {flag}")
        if not arms:
            sys.exit("no --arm given")
        return score(ladder_path, full_path, arms, truth, clusters, first)
    if len(argv) >= 5 and argv[1] == "score-scan":
        manifest, clusters, ladder_path, rest = argv[2], argv[3], argv[4], argv[5:]
        arms = []
        while rest and rest[0] == "--arm":
            arms.append(tuple(rest[1:5]))
            del rest[:5]
        if rest or not arms:
            sys.exit(__doc__)
        return score_scan(manifest, clusters, ladder_path, arms)
    sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
