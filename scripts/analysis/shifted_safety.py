"""Session 142 (experiments 0830 and up): what `identify --shifted-windows`
costs where records share material, and whether its answers hold when
unrelated files are added to or removed from the library.

Systems. L: the ladder's default matcher (240 hits in 3 windows of 10 s),
the first grid of windows; the reports' detections. L+S: the product's
option, the first grid merged with a second grid shifted by 5 s
(`search::merged_grids`); the harness writes, per render, the first grid's
detections and in `second` only what the merge adds
(`--ladder-second-grid PATH --ladder-grid-shifted`), so L+S's confident
files are the first grid's confident files and `second`'s. The two grids'
hits are never added.

shared: the shared panels' passages after 0-9 s of silence
(`shared --silence-offsets`, rebuilding 0146's queries). A result is one
query against one index; a passage is (scenario, cut, index), its ten
results its offsets. A detection is wrong when it is confident and its
role is not `played` (span_offsets.py's scoring: `shared_outcomes.py`'s
roles with CLUSTERS' rips of the played recording). Units, both systems
alike: result-file pairs (0148's "wrong answers"), passage-file pairs,
recording-file pairs (the scenario's played file and the file named) and
passages wrong at any offset. Right: the played recording confident, in
the indexes that hold it (everything, source left out).

grid: 0285's perturbation panel (`grid --seed 2026`) searched against a
base index and a perturbed one, both with the shifted grid. A query's
confident answer is the set of corpus files confident anywhere in it
(the other library's files are counted apart, as perturbation.py does);
the event is a query whose confident answer differs between the two
runs, per system.

usage:
  shifted_safety.py shared CLUSTERS RUN_CLUSTERS PANEL OUT RUN...
      RUN is INDEX=REPORT:LINES, one per index searched (each report from
      `--only-index INDEX`); PANEL holds the families (shared_outcomes.py);
      RUN_CLUSTERS the clusters the harness gave roles with (checked
      against every first-grid detection, then used for the second's)
  shifted_safety.py first REPORT RUN...
      every result of REPORT (the reproduction, all indexes) found in the
      runs with the same first-grid detections
  shifted_safety.py grid CLUSTERS OUT BASE_REPORT:BASE_LINES PERTURBED_REPORT:PERTURBED_LINES
  shifted_safety.py adviser OFFSETS_JSON [PANEL_KEY]
      the adviser's arithmetic (an offset or its partner 5 s away) on a
      span_offsets.py output, today's rule

Refuses any path naming the held-out test set.
"""

import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import devscore  # noqa: E402
import shared_outcomes  # noqa: E402

RULE_HITS = 240
RULE_WINDOWS = 3
OFFSETS = 10
SHIFT = 5
# Registered in 0831: L+S may add at most this share of a panel's results
# in wrong result-file pairs (0763's proposed bar for the validation halves).
ADDED_SHARE = 0.02
# Registered in 0831: stability's tolerance, a share of the queries read.
FLIP_SHARE = 0.01
STABILITY_LENGTHS = (10.0, 15.0, 20.0, 25.0)

NAME = re.compile(r"^(?P<scenario>.+)-silence-(?P<offset>\d+)s-alone-(?P<length>\d+)s$")
GRID_NAME = re.compile(r"^(?P<brief>\d+)-(?P<seconds>\d+)s-(?P<offset>\d+)$")
HOLDS_PLAYED = ("everything", "source left out")
# Roles of a related version (the recommendation's caveat covers only these).
RELATED = ("related", "version", "unjudged")


def load(path):
    devscore.refuse_test_set(path)
    return devscore.load_json(path)


def write(out, result):
    devscore.refuse_test_set(out)
    with open(out, "w") as file:
        json.dump(result, file, indent=1, sort_keys=True)


def read_lines(path):
    devscore.refuse_test_set(path)
    with open(path) as file:
        return [json.loads(line) for line in file if line.strip()]


def confident(d):
    return d["hits"] >= RULE_HITS and d["windows"] >= RULE_WINDOWS


def stem(label):
    return os.path.splitext(os.path.basename(label))[0]


def lines_by_stem(lines, what):
    out = {}
    for line in lines:
        key = stem(line["label"])
        if key in out:
            sys.exit(f"{what}: two lines for {key}")
        if not line.get("shifted") or line["lead_seconds"] != 0:
            sys.exit(f"{what}: {key} is not the product's shifted grid")
        out[key] = line
    return out


def first_matches(line, detections, what):
    """The line's first grid is the report's detections, in order."""
    a = [(d["asset"], d["hits"], d["windows"], d["confident"]) for d in line["first"]]
    b = [(d["asset"], d["hits"], d["windows"], d["level"] == "confident") for d in detections]
    if a != b:
        sys.exit(f"{what}: the line's first grid is not the report's")


def check_levels(detections, what):
    for d in detections:
        level = d.get("level")
        is_confident = d["confident"] if level is None else level == "confident"
        if is_confident != confident(d):
            sys.exit(f"{what}: {d['asset']} is not at 240 hits in 3 windows")


# --- shared ---------------------------------------------------------------


class Roles:
    """Each scenario's roles as `shared.rs` gives them from the run's
    clusters and the plan's files (`harness`), then re-roled with CLUSTERS'
    rips and the panel's families as span_offsets.py does (`of`)."""

    def __init__(self, report, panel, cluster_of, run_cluster_of):
        self.recordings = shared_outcomes.expanded(report, cluster_of)
        self.panel = shared_outcomes.roles_of(panel)
        self.run_cluster_of = run_cluster_of
        partner = report.get("blend_partner")
        self.partner = set(run_cluster_of(partner["file"])) if partner else set()

    def harness(self, scenario, asset):
        played = set(self.run_cluster_of(scenario["played"])) | set(scenario.get("played_recording", []))
        if asset in played:
            return "played"
        related = set(self.run_cluster_of(scenario["related"])) | set(scenario.get("related_recording", []))
        if asset in related:
            return "related"
        if asset in self.partner:
            return "partner"
        return "other"

    def of(self, scenario, d):
        _, versions, unjudged, _ = self.panel[scenario]
        d = dict(d, role=shared_outcomes.reroled(d, self.recordings.get(scenario)))
        return shared_outcomes.role(d, versions, unjudged)


def wrong_files(detections):
    return sorted({d["asset"] for d in detections if confident(d) and d["role"] != "played"})


def played_confident(detections):
    return any(confident(d) and d["role"] == "played" for d in detections)


def shared_results(report, lines, roles, index, what):
    """One row per result: offset, cut, scenario, and each system's wrong
    files and whether the played recording is confident."""
    scenarios = {s["name"]: s for s in report["scenarios"]}
    rows = []
    seen = set()
    for r in report["results"]:
        if r["index"] != index:
            sys.exit(f"{what}: {r['query']} holds index {r['index']}, not {index}")
        match = NAME.match(r["query"])
        if match is None:
            sys.exit(f"{what}: {r['query']} is not a silence-led query")
        if r.get("error"):
            sys.exit(f"{what}: {r['query']} was not rendered ({r['error']})")
        line = lines.get(r["query"])
        if line is None:
            sys.exit(f"{what}: no line for {r['query']}")
        seen.add(r["query"])
        first_matches(line, r["detections"], f"{what} {r['query']}")
        check_levels(r["detections"], f"{what} {r['query']}")
        check_levels(line["second"], f"{what} {r['query']} (second)")
        scenario = scenarios[r["scenario"]]

        def judged(d, grid):
            role = roles.harness(scenario, d["asset"])
            if grid == 1 and role != d["role"]:
                sys.exit(f"{what} {r['query']}: the derived role of {d['asset']} is not the report's")
            return dict(asset=d["asset"], hits=d["hits"], windows=d["windows"],
                        start=round(d["start_seconds"], 2), end=round(d["end_seconds"], 2),
                        grid=grid, role=roles.of(r["scenario"], dict(d, role=role)))

        both = [judged(d, 1) for d in r["detections"]], [judged(d, 2) for d in line["second"]]
        # The blend partner is set aside as in 0148 and counted apart: a
        # silence-led cut holds no partner, so naming it is a wrong answer.
        first, second = ([d for d in ds if d["role"] != "partner"] for ds in both)
        partner_l = sorted({d["asset"] for d in both[0] if d["role"] == "partner" and confident(d)})
        partner_ls = sorted(set(partner_l) | {d["asset"] for d in both[1] if d["role"] == "partner" and confident(d)})
        added_files = {d["asset"] for d in second if confident(d)}
        first_files = {d["asset"] for d in first if confident(d)}
        if added_files & first_files:
            sys.exit(f"{what} {r['query']}: the merge added a file the first grid has confident")
        wrong, right = wrong_files, played_confident
        rows.append(dict(
            query=r["query"], index=index, scenario=r["scenario"],
            played=scenario["played"],
            offset=int(match["offset"]), length=int(match["length"]),
            wrong_l=wrong(first), wrong_ls=sorted(set(wrong(first)) | set(wrong(second))),
            right_l=right(first), right_ls=right(first) or right(second),
            partner_l=partner_l, partner_ls=partner_ls,
            roles={d["asset"]: d["role"] for d in first + second},
            added=[d for d in second if confident(d)],
        ))
    if seen != set(lines) or len(seen) != len(rows):
        sys.exit(f"{what}: the lines are not one per result")
    return rows


def count_shared(rows):
    """Both systems' counts on one panel, in every unit, both directions."""
    out = {"results": len(rows), "by_index": dict(Counter(r["index"] for r in rows))}
    passages = defaultdict(list)
    for r in rows:
        passages[(r["scenario"], r["length"], r["index"])].append(r)
    out["passages"] = len(passages)
    for system in ("l", "ls"):
        key = f"wrong_{system}"
        out[system] = {
            "wrong_result_file": sum(len(r[key]) for r in rows),
            "wrong_by_offset": {o: sum(len(r[key]) for r in rows if r["offset"] == o)
                                for o in range(OFFSETS)},
            "wrong_by_index": dict(Counter(r["index"] for r in rows for _ in r[key])),
            "results_wrong": sum(bool(r[key]) for r in rows),
            "passage_file": sorted({(r["scenario"], r["length"], r["index"], f)
                                    for r in rows for f in r[key]}),
            "recording_file": sorted({(r["played"], f) for r in rows for f in r[key]}),
            "passages_wrong": sorted({p for p, cell in passages.items() if any(c[key] for c in cell)}),
        }
        held = [r for r in rows if r["index"] in HOLDS_PLAYED]
        right = f"right_{system}"
        out[system]["right"] = sum(r[right] for r in held)
        out[system]["right_by_offset"] = {o: sum(r[right] for r in held if r["offset"] == o)
                                          for o in range(OFFSETS)}
        out[system]["right_of"] = len(held)
    l, ls = out["l"], out["ls"]
    added_pairs = [dict(query=r["query"], index=r["index"], file=f, role=r["roles"][f],
                        detections=[d for d in r["added"] if d["asset"] == f])
                   for r in rows for f in r["wrong_ls"] if f not in r["wrong_l"]]
    dropped_pairs = [dict(query=r["query"], index=r["index"], file=f)
                     for r in rows for f in r["wrong_l"] if f not in r["wrong_ls"]]
    out["partner_l"] = sum(len(r.get("partner_l", [])) for r in rows)
    out["partner_ls"] = sum(len(r.get("partner_ls", [])) for r in rows)
    out["partner_added"] = [dict(query=r["query"], index=r["index"], file=f)
                            for r in rows for f in r.get("partner_ls", []) if f not in r.get("partner_l", [])]
    new_passage_file = sorted(set(ls["passage_file"]) - set(l["passage_file"]))
    roles = {(r["scenario"], r["length"], r["index"], f): r["roles"][f]
             for r in rows for f in r["wrong_ls"]}
    out["added_result_file"] = added_pairs
    out["dropped_result_file"] = dropped_pairs
    out["new_passage_file"] = [dict(passage=list(p[:3]), file=p[3], role=roles[p]) for p in new_passage_file]
    out["new_recording_file"] = sorted(set(ls["recording_file"]) - set(l["recording_file"]))
    out["dropped_recording_file"] = sorted(set(l["recording_file"]) - set(ls["recording_file"]))
    out["new_passages"] = sorted(set(ls["passages_wrong"]) - set(l["passages_wrong"]))
    held = [r for r in rows if r["index"] in HOLDS_PLAYED]
    out["right_gained"] = sorted(r["query"] + " | " + r["index"] for r in held if r["right_ls"] and not r["right_l"])
    out["right_lost"] = sorted(r["query"] + " | " + r["index"] for r in held if r["right_l"] and not r["right_ls"])
    out["right_gained_recordings"] = sorted({r["played"] for r in held if r["right_ls"] and not r["right_l"]})
    # Registered reading (0831), per panel.
    n1 = not out["new_passages"]
    n2 = not [p for p in out["new_passage_file"] if p["role"] == "other"] and not out["partner_added"]
    n3 = len(added_pairs) <= ADDED_SHARE * len(rows)
    out["reading"] = {"N1 no passage newly wrong": n1, "N2 no unrelated file newly named": n2,
                      "N3 added wrong pairs within 2% of results": n3,
                      "added_limit": ADDED_SHARE * len(rows), "no worse": n1 and n2 and n3,
                      "added pairs of role other": sum(p["role"] == "other" for p in added_pairs),
                      "related only": all(p["role"] in RELATED for p in added_pairs)
                      and not out["partner_added"]}
    for system in ("l", "ls"):
        for k in ("passage_file", "recording_file", "passages_wrong"):
            out[system][k] = [list(x) for x in out[system][k]]
    out["new_recording_file"] = [list(x) for x in out["new_recording_file"]]
    out["dropped_recording_file"] = [list(x) for x in out["dropped_recording_file"]]
    out["new_passages"] = [list(x) for x in out["new_passages"]]
    return out


def adviser_rows(rows):
    """The adviser's arithmetic on the first grid: a result is wrong with a
    file when it or its passage's result 5 s away is (offsets mod 10)."""
    cells = defaultdict(dict)
    for r in rows:
        cells[(r["scenario"], r["length"], r["index"])][r["offset"]] = set(r["wrong_l"])
    total = 0
    for offsets in cells.values():
        for o, files in offsets.items():
            total += len(files | offsets.get((o + SHIFT) % OFFSETS, set()))
    return total


def cmd_shared(clusters_path, run_clusters_path, panel_path, out_path, *runs):
    panel = load(panel_path)
    cluster_of = shared_outcomes.clusters_of(clusters_path)
    run_cluster_of = shared_outcomes.clusters_of(run_clusters_path)
    rows = []
    for run in runs:
        index, paths = run.split("=", 1)
        report_path, lines_path = paths.split(":", 1)
        report = load(report_path)
        roles = Roles(report, panel, cluster_of, run_cluster_of)
        lines = lines_by_stem(read_lines(lines_path), index)
        rows += shared_results(report, lines, roles, index, index)
    keys = [(r["query"], r["index"]) for r in rows]
    if len(set(keys)) != len(keys):
        sys.exit("a result is in two runs")
    cells = Counter((r["scenario"], r["length"], r["index"]) for r in rows)
    if set(cells.values()) != {OFFSETS}:
        sys.exit("a passage lacks some of its ten offsets")
    out = count_shared(rows)
    out["adviser_arithmetic_l"] = adviser_rows(rows)
    out["runs"] = list(runs)
    write(out_path, out)
    l, ls = out["l"], out["ls"]
    print(f"{out['results']} results ({out['by_index']}), {out['passages']} passages")
    print(f"  wrong result-file pairs: L {l['wrong_result_file']} by offset {list(l['wrong_by_offset'].values())}")
    print(f"                           L+S {ls['wrong_result_file']} by offset {list(ls['wrong_by_offset'].values())}")
    print(f"  added {len(out['added_result_file'])}, dropped {len(out['dropped_result_file'])}; "
          f"adviser's arithmetic on L: {out['adviser_arithmetic_l']}")
    print(f"  passage-file pairs L {len(l['passage_file'])}, L+S {len(ls['passage_file'])}; "
          f"recording-file pairs L {len(l['recording_file'])}, L+S {len(ls['recording_file'])}; "
          f"passages wrong L {len(l['passages_wrong'])}, L+S {len(ls['passages_wrong'])}")
    print(f"  right confident of {l['right_of']}: L {l['right']}, L+S {ls['right']} "
          f"(gained {len(out['right_gained'])}, lost {len(out['right_lost'])})")
    print(f"  blend partner named (apart): L {out['partner_l']}, L+S {out['partner_ls']}")
    print(f"  reading: {out['reading']}")


def cmd_first(reproduction_path, *runs):
    """The registered runs' first grid equals the reproduction's."""
    old = load(reproduction_path)
    found = {}
    for run in runs:
        index, paths = run.split("=", 1)
        report_path = paths.split(":", 1)[0]
        for r in load(report_path)["results"]:
            if (r["query"], r["index"]) in found:
                sys.exit(f"{r['query']} {r['index']} is in two runs")
            found[(r["query"], r["index"])] = r
    if set(found) != {(r["query"], r["index"]) for r in old["results"]}:
        print("  the runs do not hold exactly the reproduction's results")
        return False
    fields = ("asset", "role", "start_seconds", "end_seconds", "speed", "windows", "hits", "level")
    differences = 0
    for r in old["results"]:
        other = found.get((r["query"], r["index"]))
        if other is None or [[d.get(f) for f in fields] for d in r["detections"]] != \
                [[d.get(f) for f in fields] for d in other["detections"]]:
            differences += 1
            print("  DIFFERENT", r["query"], r["index"])
    print(f"first grid: {len(old['results'])} results of the reproduction, {differences} differ")
    return differences == 0


# --- grid (stability) -----------------------------------------------------


def followed(asset):
    return not asset.startswith(("second-library/", "padding-copy/"))


def grid_queries(report_path, lines_path, cluster_of):
    report = load(report_path)
    lines = lines_by_stem(read_lines(lines_path), lines_path)
    briefs = report["briefs"]
    out = {}
    for q in report["queries"]:
        key = (q["brief"], q["seconds"], q["offset_seconds"])
        name = f"{q['brief']:02d}-{q['seconds']:02.0f}s-{q['offset_seconds']}"
        line = lines.get(name)
        if line is None:
            sys.exit(f"{report_path}: no line for {name}")
        check_levels(line["first"], name)
        check_levels(line["second"], name)
        played = cluster_of(briefs[q["brief"]]["asset"])
        matched = {d["asset"] for d in q["matching"]}
        # The report's play level is its first grid's: check it.
        right_report = q["level"] == "confident"
        right_line = any(confident(d) and d["asset"] in matched for d in line["first"])
        if right_report != right_line:
            sys.exit(f"{name}: the report's level is not the line's")
        first = {d["asset"] for d in line["first"] if confident(d)}
        second = {d["asset"] for d in line["second"] if confident(d)}
        right_files = played | matched
        out[key] = dict(
            name=name,
            l={f for f in first if followed(f)},
            ls={f for f in first | second if followed(f)},
            apart_l=sorted(f for f in first if not followed(f)),
            apart_ls=sorted(f for f in first | second if not followed(f)),
            right=right_files,
            hits={d["asset"]: d["hits"] for d in line["first"] + line["second"] if confident(d)},
        )
    if len(out) != len(lines):
        sys.exit(f"{report_path}: the lines are not one per query")
    return report, out


def flip_counts(before, after, keys, system):
    """The queries of `keys` whose confident answer under `system` differs
    between the two runs, with what changed."""
    flips, plays = [], Counter()
    right_gained = right_lost = identity = 0
    for k in keys:
        a, b = before[k][system], after[k][system]
        if a == b:
            continue
        right = before[k]["right"] | after[k]["right"]
        ra, rb = a & right, b & right
        kind = []
        if ra and not rb:
            right_lost += 1
            kind.append("right lost")
        if rb and not ra:
            right_gained += 1
            kind.append("right gained")
        if a - right != b - right:
            kind.append("wrong changed")
        if a - b and b - a:
            identity += 1
            kind.append("a confident file replaced by another")
        plays[(k[0], k[1])] += 1
        flips.append(dict(query=before[k]["name"], before=sorted(a), after=sorted(b), kind=kind,
                          hits_before={f: before[k]["hits"].get(f) for f in a | b},
                          hits_after={f: after[k]["hits"].get(f) for f in a | b}))
    counts = dict(
        queries_flipped=len(flips), right_lost=right_lost, right_gained=right_gained,
        identity_changes=identity, plays_flipped=len(plays),
        confident_right_before=sum(bool(before[k][system] & before[k]["right"]) for k in keys),
        confident_right_after=sum(bool(after[k][system] & after[k]["right"]) for k in keys),
        apart_before=sum(len(before[k][f"apart_{system}"]) for k in keys),
        apart_after=sum(len(after[k][f"apart_{system}"]) for k in keys),
        flips=flips, by_play={f"{p[0]:02d}-{p[1]:02.0f}s": n for p, n in sorted(plays.items())})
    return counts, plays


def cmd_grid(clusters_path, out_path, base, perturbed):
    cluster_of = shared_outcomes.clusters_of(clusters_path)
    base_report, before = grid_queries(*base.split(":", 1), cluster_of)
    perturbed_report, after = grid_queries(*perturbed.split(":", 1), cluster_of)
    if before.keys() != after.keys() or base_report["briefs"] != perturbed_report["briefs"]:
        sys.exit("the two runs hold different queries")
    out = {"base": base, "perturbed": perturbed, "systems": {}}
    for length_set, lengths in (("10-25 s", STABILITY_LENGTHS), ("30-40 s", (30.0, 40.0))):
        keys = sorted(k for k in before if k[1] in lengths)
        expected = len(base_report["briefs"]) * len(lengths) * OFFSETS
        if len(keys) != expected:
            sys.exit(f"{length_set}: {len(keys)} queries, not {expected}")
        cell = {"queries": len(keys)}
        for system in ("l", "ls"):
            cell[system], _ = flip_counts(before, after, keys, system)
        l, ls = cell["l"], cell["ls"]
        cell["reading"] = {
            "added flips within 1% of queries": ls["queries_flipped"] - l["queries_flipped"] <= FLIP_SHARE * len(keys),
            "no identity change under L+S": ls["identity_changes"] == 0,
        }
        cell["reading"]["stable"] = all(cell["reading"].values())
        out["systems"][length_set] = cell
    write(out_path, out)
    for length_set, cell in out["systems"].items():
        print(f"{length_set}: {cell['queries']} queries")
        for system in ("l", "ls"):
            c = cell[system]
            print(f"  {system.upper():>3}: flipped {c['queries_flipped']} queries on {c['plays_flipped']} plays "
                  f"(right lost {c['right_lost']}, gained {c['right_gained']}, identity {c['identity_changes']}); "
                  f"right confident {c['confident_right_before']} -> {c['confident_right_after']}")
        print(f"  reading: {cell['reading']}")


def cmd_adviser(path, panel=None):
    data = load(path)
    if panel is not None:
        data = data[panel]
    rows = []
    for g in data["rules"]["3 windows"]["grid_dependence"]:
        for o in range(g["offsets"]):
            files = g["files"] if o in g["today_wrong_at"] else []
            rows.append(dict(scenario=g["scenario"], length=g["length"], index=g["index"],
                             offset=o, wrong_l=list(files)))
    print(f"{path}: today's wrong {data['rules']['3 windows']['wrong']}; "
          f"the adviser's arithmetic {adviser_rows(rows)} (one file per passage assumed)")


def main(argv):
    command, args = argv[1], argv[2:]
    if command == "shared":
        cmd_shared(*args)
    elif command == "first":
        sys.exit(0 if cmd_first(*args) else 1)
    elif command == "grid":
        cmd_grid(*args)
    elif command == "adviser":
        cmd_adviser(*args)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
