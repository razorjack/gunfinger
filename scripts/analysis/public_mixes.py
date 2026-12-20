#!/usr/bin/env python3
"""Session 145: both engines on the two development public mixes
(docs/brief-145.md, registration docs/experiments/0870-*.md).

`lists` builds the file lists and a scratch corpus from session 140's
manifest, for the development mixes only ("Break the Mixter" volume 1,
B1, and "Toucan Music presents 2010", T10). It refuses every row and
path of a kept mix (B2, B3, T17) and leaves out any source track that a
kept mix also plays (same SHA-256, or the same artist and title). The
corpus holds `library/<mix>/<position>/<file>` (copies of the source
tracks, both candidate files where the manifest has two) and
`sets/<mix>/` with the mix and a `tracklist.toml` whose `start` values
are placeholders: the tracklists are untimed, and `gunfinger-eval scan`
needs increasing starts but does not search with them.

`score` reads one report per mix and system (`identify --format json`
of the product, or `gunfinger-eval scan` of the harness for either
engine) and scores each by identity and order (the registration):

- a system's plays are its confident detections, merged per file when
  two of them overlap or lie within MERGE_GAP seconds;
- a tracklist position is found when a play names one of its files;
- the order: the plays sorted by start, each mapped to its position
  (consecutive plays of one position counted once), against the
  tracklist's order 1..n; the longest common subsequence is the longest
  strictly increasing run of positions. A play outside it is out of
  order: a `repeat` when its position is also in the subsequence (the
  track heard again, or its material again), otherwise `displaced`.
  Neither is an error; both are listed for listening;
- a play of a file that is not on the mix's tracklist (the other mix's
  track, or with the collection around it a collection file) is a
  wrong name, listed by name;
- for a position not found, the strongest candidate below the confident
  level among every detection the report holds for its files, with
  hits, windows and span.

`times` writes the proposed annotations, one TSV per mix, from a score
of runs at the public index only (it refuses collection files).

    public_mixes.py lists OUT_DIR
    public_mixes.py score --corpus DIR --run MIX SYSTEM KIND REPORT ... OUT
    public_mixes.py times SCORE OUT_DIR
"""

import argparse
import csv
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAIN = "/home/razorjack/Projects/opensource/gunfinger"
DATASET = os.path.join(MAIN, "work", "datasets", "public-mixes")
MANIFEST = os.path.join(ROOT, "docs", "experiments", "data", "0820-public-mixes-manifest.tsv")

DEVELOPMENT = ("B1", "T10")
KEPT = ("B2", "B3", "T17")
MERGE_GAP = 20.0
SHORT_PLAY = 30.0
LONG_GAP = 45.0
AGREE_START = 30.0
# The registered systems, in the order the proposed times draw on them;
# other runs (the harness's ladder scan) are scored but neither compared
# nor drawn on.
SYSTEMS = ("L", "L+shift", "L+under", "R", "P2")
COLLECTION_PREFIX = "second-library/"
# The rules the reports' confident flags apply: the ladder 240 hits in 3
# windows; R and P2 A40 or T3-36 (80 hits in 3 windows, or 3 windows of
# at least 10 hits summing to 72).
LADDER_HITS, LADDER_WINDOWS = 240, 3
INVARIANT_HITS, INVARIANT_WINDOWS = 80, 3
T3_HITS, T3_WINDOW_HITS = 72, 10
LADDER_SCAN = "L-scan"


class KeptMaterial(Exception):
    """A row or path of a kept mix reached the development lists."""


def kept_reason(dataset, row):
    """Why a manifest row must not be used, or None."""
    if row["mix"] in KEPT or row["role"] != "development":
        return f"row {row['mix']} {row['position']} is kept ({row['role']})"
    if row["mix"] not in DEVELOPMENT:
        return f"row {row['mix']} {row['position']} is not a development mix"
    rel = row["file"]
    if not rel:
        return None
    first = rel.split("/", 1)[0]
    if first != row["mix"]:
        return f"path {rel} lies outside its mix {row['mix']}"
    return kept_path_reason(dataset, os.path.join(dataset, rel))


def kept_path_reason(dataset, path):
    """Why a path must not be read: it resolves into a kept mix's directory."""
    real = os.path.realpath(path)
    for mix in KEPT:
        kept_dir = os.path.realpath(os.path.join(dataset, mix))
        if real == kept_dir or real.startswith(kept_dir + os.sep):
            return f"{path} lies under the kept mix {mix}"
    return None


def refuse_kept(dataset, path):
    reason = kept_path_reason(dataset, path)
    if reason:
        raise KeptMaterial(reason)


def clean(text):
    return text.replace('\\"', '"').strip()


def read_manifest(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def position_number(position):
    return int(position.split("-", 1)[0])


def development_rows(rows, dataset):
    """The development rows to index, the rows left out as shared with a
    kept mix, and the kept rows refused on the way."""
    kept_hashes = {r["sha256"] for r in rows if r["mix"] in KEPT and r["sha256"]}
    kept_names = {
        (clean(r["page_artist"]).lower(), clean(r["page_title"]).lower())
        for r in rows
        if r["mix"] in KEPT and r["kind"] != "mix"
    }
    chosen, shared, refused = [], [], []
    for row in rows:
        if row["mix"] not in DEVELOPMENT:
            refused.append(f"{row['mix']} {row['position']}")
            continue
        reason = kept_reason(dataset, row)
        if reason:
            raise KeptMaterial(reason)
        if row["status"] != "fetched":
            continue
        name = (clean(row["page_artist"]).lower(), clean(row["page_title"]).lower())
        if row["kind"] == "mix" and row["sha256"] in kept_hashes:
            raise KeptMaterial(f"{row['mix']} mix has the SHA-256 of a kept file")
        if row["kind"] != "mix" and (row["sha256"] in kept_hashes or name in kept_names):
            shared.append(row)
            continue
        chosen.append(row)
    return chosen, shared, refused


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def toml_string(text):
    return json.dumps(text, ensure_ascii=False)


def copy_checked(dataset, source, target, sha256):
    refuse_kept(dataset, source)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    if not os.path.exists(target):
        subprocess.run(["cp", "--reflink=auto", source, target], check=True)
    if sha256_of(target) != sha256:
        raise SystemExit(f"{target}: SHA-256 differs from the manifest")


def check_corpus(corpus, expected):
    """Refuse a corpus that holds any file the lists did not put there,
    such as a copy left by an earlier run with other rows."""
    found = set()
    for top in ("library", "sets"):
        for dirpath, _, names in os.walk(os.path.join(corpus, top)):
            for name in names:
                found.add(os.path.relpath(os.path.join(dirpath, name), corpus))
    extra = sorted(found - set(expected))
    if extra:
        raise KeptMaterial(f"the corpus holds files the lists do not name: {extra[:5]}")


def build_lists(out_dir, rows, dataset):
    chosen, shared, refused = development_rows(rows, dataset)
    corpus = os.path.join(out_dir, "corpus")
    lists = os.path.join(out_dir, "lists")
    os.makedirs(lists, exist_ok=True)
    positions = {}
    expected = []
    for mix in DEVELOPMENT:
        mix_rows = [r for r in chosen if r["mix"] == mix]
        mix_row = next(r for r in mix_rows if r["kind"] == "mix")
        audio_name = os.path.basename(mix_row["file"])
        audio = os.path.join(corpus, "sets", mix, audio_name)
        copy_checked(dataset, os.path.join(dataset, mix_row["file"]), audio, mix_row["sha256"])
        expected += [os.path.join("sets", mix, audio_name), os.path.join("sets", mix, "tracklist.toml")]
        tracks = {}
        files = [mix_row["file"]]
        for row in mix_rows:
            if row["kind"] == "mix":
                continue
            number = position_number(row["position"])
            rel = f"{mix}/{row['position']}/{os.path.basename(row['file'])}"
            copy_checked(
                dataset, os.path.join(dataset, row["file"]),
                os.path.join(corpus, "library", rel), row["sha256"],
            )
            files.append(row["file"])
            expected.append(os.path.join("library", rel))
            entry = tracks.setdefault(number, {
                "position": number, "artist": None, "title": None, "files": [],
            })
            if row["kind"] == "track":
                entry["artist"] = clean(row["page_artist"])
                entry["title"] = clean(row["page_title"])
            entry["files"].append({
                "path": rel, "kind": row["kind"], "sha256": row["sha256"],
                "duration_s": float(row["duration_s"]),
            })
        ordered = [tracks[n] for n in sorted(tracks)]
        for entry in ordered:
            if entry["artist"] is None:
                raise SystemExit(f"{mix} {entry['position']}: an alternate without its track")
        lines = [
            f"title = {toml_string(clean(mix_row['page_title']))}",
            f"audio = {toml_string(audio_name)}",
            "",
            "# Session 145. The tracklist is the public page's, untimed. The",
            "# start values are placeholders that only keep the order: the",
            "# harness needs increasing starts and does not search with them.",
        ]
        for index, entry in enumerate(ordered):
            refs = ", ".join(toml_string(f["path"]) for f in entry["files"])
            lines += [
                "",
                "[[track]]",
                f"position  = {entry['position']}",
                f"artist    = {toml_string(entry['artist'])}",
                f"title     = {toml_string(entry['title'])}",
                f'start     = "{index // 60}:{index % 60:02d}:00"',
                f"reference = [{refs}]",
            ]
        with open(os.path.join(corpus, "sets", mix, "tracklist.toml"), "w", encoding="utf-8") as h:
            h.write("\n".join(lines) + "\n")
        with open(os.path.join(lists, f"{mix}-files.txt"), "w", encoding="utf-8") as h:
            h.write("\n".join(files) + "\n")
        positions[mix] = {
            "title": clean(mix_row["page_title"]),
            "audio": audio,
            "sha256": mix_row["sha256"],
            "duration_s": float(mix_row["duration_s"]),
            "positions": ordered,
        }
    check_corpus(corpus, expected)
    summary = {
        "manifest_sha256": sha256_of(MANIFEST) if os.path.exists(MANIFEST) else None,
        "development": list(DEVELOPMENT),
        "kept": list(KEPT),
        "shared_with_kept": [f"{r['mix']} {r['position']}" for r in shared],
        "kept_rows_not_read": refused,
        "mixes": positions,
    }
    with open(os.path.join(out_dir, "positions.json"), "w", encoding="utf-8") as h:
        json.dump(summary, h, indent=1, ensure_ascii=False)
    return summary


# Reading reports.

def detection(file, d, confident, under=False, aliases=(), counted=None):
    counted = counted or {}
    return {
        "file": file, "aliases": list(aliases), "start": d["start_seconds"],
        "end": d["end_seconds"], "speed": d["speed"], "hits": d["hits"],
        "windows": d["windows"], "counted_hits": counted.get("hits"),
        "counted_windows": counted.get("windows"), "confident": confident, "under": under,
    }


def detections_of(kind, report):
    """Every detection a report holds. For `identify`, each segment of
    each play is a detection with its own confidence (a play groups
    segments up to 90 s apart, possible ones included), and files with
    identical audio (`same_audio`) are kept as aliases; `--under` plays
    are marked."""
    out = []
    if kind == "identify":
        under = report.get("under") or []
        for play, is_under in [(p, False) for p in report["plays"]] + [(p, True) for p in under]:
            segments = play.get("segments") or [play]
            for seg in segments:
                out.append(detection(play["asset"], seg, seg["confidence"] == "confident",
                                     is_under, play.get("same_audio") or ()))
        return out
    if kind != "scan":
        raise SystemExit(f"unknown report kind {kind}")
    seen = set()
    # The ladder's scan keeps its per-track fields under `score`, the
    # invariant engine's at the top level.
    containers = [report, report.get("score") or {}]
    found = [d for c in containers for f in ("detections", "false_candidates") for d in c.get(f, [])]
    found += [t["strongest_candidate"] for c in containers for t in c.get("tracks", [])
              if t.get("strongest_candidate")]
    for d in found:
        key = (d["asset"], round(d["start_seconds"], 3), round(d["end_seconds"], 3), d["hits"])
        if key in seen:
            continue
        seen.add(key)
        out.append(detection(d["asset"], d, bool(d.get("confident")), counted=d.get("counted")))
    return out


def merge_plays(detections):
    """Confident detections merged per file (and apart for `--under`
    plays) when they overlap or lie within MERGE_GAP seconds; hits and
    windows summed, the speed of the strongest part."""
    by_file = {}
    for d in detections:
        if d["confident"]:
            by_file.setdefault((d["file"], d["under"]), []).append(d)
    plays = []
    for (file, under), parts in by_file.items():
        parts.sort(key=lambda d: d["start"])
        current = None
        for d in parts:
            if current and d["start"] <= current["end"] + MERGE_GAP:
                current["end"] = max(current["end"], d["end"])
                current["hits"] += d["hits"]
                current["windows"] += d["windows"]
                current["parts"] += 1
                current["aliases"] = sorted(set(current["aliases"]) | set(d["aliases"]))
                if d["hits"] > current["strongest"]:
                    current["strongest"] = d["hits"]
                    current["speed"] = d["speed"]
            else:
                current = {
                    "file": file, "aliases": sorted(set(d["aliases"])), "start": d["start"],
                    "end": d["end"], "speed": d["speed"], "hits": d["hits"],
                    "windows": d["windows"], "parts": 1, "strongest": d["hits"], "under": under,
                }
                plays.append(current)
    plays.sort(key=lambda p: (p["start"], p["file"]))
    for p in plays:
        del p["strongest"]
    return plays


def position_for(p, position_of):
    """The position whose file a play or detection names, through its
    file or an identical-audio alias."""
    for name in [p["file"]] + list(p.get("aliases") or []):
        if name in position_of:
            return position_of[name], name
    return None, None


def longest_increasing(sequence):
    """Indices of one longest strictly increasing subsequence (not
    necessarily contiguous); among equal lengths the one that ends
    earliest, built from the earliest predecessors (deterministic)."""
    n = len(sequence)
    if n == 0:
        return []
    length = [1] * n
    previous = [-1] * n
    for i in range(n):
        for j in range(i):
            if sequence[j] < sequence[i] and length[j] + 1 > length[i]:
                length[i] = length[j] + 1
                previous[i] = j
    best = max(range(n), key=lambda i: (length[i], -i))
    chain = []
    while best != -1:
        chain.append(best)
        best = previous[best]
    return chain[::-1]


def order_score(plays, position_of):
    """The order of the confident plays against the tracklist's. Plays of
    files off the tracklist are left out first, so they do not separate
    two plays of one position, which then count once."""
    named = []
    for p in plays:
        pos, _ = position_for(p, position_of)
        if pos is None:
            continue
        if named and named[-1]["position"] == pos:
            named[-1]["plays"].append(p)
            continue
        named.append({"position": pos, "start": p["start"], "plays": [p]})
    sequence = [n["position"] for n in named]
    chain = longest_increasing(sequence)
    in_chain = set(chain)
    chain_positions = {sequence[i] for i in chain}
    out_of_order = []
    for i, entry in enumerate(named):
        if i in in_chain:
            continue
        out_of_order.append({
            "position": entry["position"], "start": round(entry["start"], 1),
            "kind": "repeat" if entry["position"] in chain_positions else "displaced",
        })
    return {
        "sequence": sequence,
        "lcs": len(chain),
        "lcs_positions": [sequence[i] for i in chain],
        "out_of_order": out_of_order,
        "repeats": sum(1 for o in out_of_order if o["kind"] == "repeat"),
        "displaced": sum(1 for o in out_of_order if o["kind"] == "displaced"),
    }


def quartiles(values):
    if not values:
        return None
    values = sorted(values)
    if len(values) == 1:
        q = [values[0]] * 3
    else:
        q = statistics.quantiles(values, n=4, method="inclusive")
    return {"n": len(values), "min": round(values[0], 2), "q1": round(q[0], 2),
            "median": round(q[1], 2), "q3": round(q[2], 2), "max": round(values[-1], 2)}


def contents(plays, duration):
    """Lengths, speeds, the overlap of successive plays (by start: the
    seconds both cover, negative for the gap between them) and stretches
    without a confident play, from one system's merged confident plays."""
    lengths = [p["end"] - p["start"] for p in plays]
    speeds = [(p["speed"] - 1.0) * 100.0 for p in plays]
    ordered = sorted(plays, key=lambda p: p["start"])
    overlaps = []
    for a, b in zip(ordered, ordered[1:]):
        overlaps.append(round(min(a["end"], b["end"]) - b["start"], 2))
    gaps = []
    covered_to = 0.0
    for p in ordered:
        if p["start"] > covered_to:
            gaps.append((round(covered_to, 1), round(p["start"], 1)))
        covered_to = max(covered_to, p["end"])
    if duration > covered_to:
        gaps.append((round(covered_to, 1), round(duration, 1)))
    gap_lengths = [b - a for a, b in gaps]
    return {
        "plays": len(plays),
        "length_s": quartiles(lengths),
        "shorter_than_30s": sum(1 for x in lengths if x < SHORT_PLAY),
        "speed_pct": quartiles(speeds),
        "abs_speed_pct": quartiles([abs(s) for s in speeds]),
        "successive_overlap_s": quartiles(overlaps),
        "overlapping_pairs": sum(1 for o in overlaps if o > 0),
        "gaps": [{"start": a, "end": b, "length": round(b - a, 1)} for a, b in gaps],
        "gap_length_s": quartiles(gap_lengths),
        "gaps_45s_or_more": sum(1 for g in gap_lengths if g >= LONG_GAP),
        "unmatched_s": round(sum(gap_lengths), 1),
    }


def why_not_confident(system, candidate):
    """What a detection below the confident level lacked, by its own
    figures (a segment for the ladder's product, a detection otherwise)."""
    if system.startswith("L"):
        reasons = []
        if candidate["hits"] < LADDER_HITS:
            reasons.append(f"hits {candidate['hits']} < {LADDER_HITS}")
        if candidate["windows"] < LADDER_WINDOWS:
            reasons.append(f"windows {candidate['windows']} < {LADDER_WINDOWS}")
        return "; ".join(reasons) or "met the figures but not confident"
    hits, windows = candidate["hits"], candidate["windows"]
    counted_hits, counted_windows = candidate.get("counted_hits"), candidate.get("counted_windows")
    rule = (f"rule: {INVARIANT_HITS} hits in {INVARIANT_WINDOWS} windows, or {T3_HITS} in "
            f"{INVARIANT_WINDOWS} windows of at least {T3_WINDOW_HITS}")
    counted = "not reported" if counted_hits is None else f"{counted_hits} in {counted_windows} windows"
    return f"hits {hits} in {windows} windows, counted {counted} ({rule})"


def score_run(mix_info, all_files, system, kind, report):
    position_of = {}
    for entry in mix_info["positions"]:
        for f in entry["files"]:
            position_of[f["path"]] = entry["position"]
    detections = detections_of(kind, report)
    plays = merge_plays(detections)
    found = {}
    wrong = []
    for p in plays:
        pos, name = position_for(p, position_of)
        if pos is None:
            wrong.append({**round_play(p), "other_mix_position": all_files.get(p["file"]),
                          "collection": p["file"].startswith(COLLECTION_PREFIX)})
            continue
        found.setdefault(pos, []).append({**round_play(p), "file": name})
    missing = []
    for entry in mix_info["positions"]:
        if entry["position"] in found:
            continue
        candidates = [d for d in detections
                      if not d["confident"] and position_for(d, position_of)[0] == entry["position"]]
        best = max(candidates, key=lambda d: (d["hits"], d["windows"]), default=None)
        missing.append({
            "position": entry["position"],
            "artist": entry["artist"], "title": entry["title"],
            "strongest": None if best is None else {
                **round_play(best), "span_s": round(best["end"] - best["start"], 1),
                "why": why_not_confident(system, best),
            },
        })
    candidates_named = {}
    for entry in mix_info["positions"]:
        if len(entry["files"]) < 2:
            continue
        per_file = {}
        for f in entry["files"]:
            ds = [d for d in detections if f["path"] in [d["file"]] + d["aliases"]]
            strongest = max(ds, key=lambda d: d["hits"], default=None)
            confident = [d for d in ds if d["confident"]]
            per_file[f["path"]] = {
                "strongest_hits": None if strongest is None else strongest["hits"],
                "strongest_confident": bool(strongest and strongest["confident"]),
                "confident_detections": len(confident),
                "confident_hits": sum(d["hits"] for d in confident),
            }
        candidates_named[str(entry["position"])] = per_file
    return {
        "system": system,
        "positions": len(mix_info["positions"]),
        "found": len(found),
        "found_positions": {str(k): v for k, v in sorted(found.items())},
        "missing": missing,
        "wrong": wrong,
        "order": order_score(plays, position_of),
        "candidates": candidates_named,
        "contents": contents(plays, mix_info["duration_s"]),
        "plays": [round_play(p) for p in plays],
    }


def round_play(p):
    out = {"file": p["file"], "start": round(p["start"], 1), "end": round(p["end"], 1),
           "speed": round(p["speed"], 5), "hits": p["hits"], "windows": p["windows"]}
    for key in ("aliases", "parts", "counted_hits", "counted_windows", "under", "confident"):
        if p.get(key) not in (None, []):
            out[key] = p[key]
    return out


def disagreements(mix_info, runs):
    """Positions where the registered systems disagree: found by some and
    not others, found with first starts more than AGREE_START seconds
    apart, or found under different files of the position."""
    out = []
    systems = [s for s in SYSTEMS if s in runs]
    for entry in mix_info["positions"]:
        key = str(entry["position"])
        plays = {s: runs[s]["found_positions"].get(key, []) for s in systems}
        found_by = [s for s in systems if plays[s]]
        firsts = [min(p["start"] for p in v) for v in plays.values() if v]
        spread = (max(firsts) - min(firsts)) if firsts else 0.0
        files = {s: sorted({p["file"] for p in plays[s]}) for s in found_by}
        other_files = len({f for v in files.values() for f in v}) > 1
        if 0 < len(found_by) < len(systems) or spread > AGREE_START or other_files:
            out.append({
                "position": entry["position"], "artist": entry["artist"], "title": entry["title"],
                "found_by": found_by,
                "first_starts": {s: min(p["start"] for p in v) for s, v in plays.items() if v},
                "start_spread_s": round(spread, 1),
                "files": files if other_files else None,
            })
    return out


def refuse_tracked(out):
    """Scores may hold collection paths: they go to `work/`, never into
    the repository."""
    real = os.path.realpath(out)
    if real.startswith(os.path.realpath(ROOT) + os.sep):
        raise SystemExit(f"{out}: scores are written outside the repository (work/)")


def score(corpus_dir, runs, out):
    refuse_tracked(out)
    with open(os.path.join(corpus_dir, "positions.json"), encoding="utf-8") as h:
        summary = json.load(h)
    all_files = {}
    for mix, info in summary["mixes"].items():
        for entry in info["positions"]:
            for f in entry["files"]:
                all_files[f["path"]] = f"{mix} {entry['position']}"
    result = {"merge_gap_s": MERGE_GAP, "mixes": {}}
    for mix, system, kind, path in runs:
        if mix not in summary["mixes"]:
            raise SystemExit(f"{mix}: not a development mix")
        with open(path, encoding="utf-8") as h:
            report = json.load(h)
        scored = score_run(summary["mixes"][mix], all_files, system, kind, report)
        scored["report"] = path
        result["mixes"].setdefault(mix, {"runs": {}})["runs"][system] = scored
    for mix, entry in result["mixes"].items():
        entry["disagreements"] = disagreements(summary["mixes"][mix], entry["runs"])
        scan = entry["runs"].get(LADDER_SCAN)
        if scan is None:
            continue
        scan_missing = {m["position"]: m["strongest"] for m in scan["missing"]}
        for system, run in entry["runs"].items():
            if not system.startswith("L") or system == LADDER_SCAN:
                continue
            for m in run["missing"]:
                pos = m["position"]
                if str(pos) in scan["found_positions"]:
                    m["ladder_scan"] = "confident in the harness's ladder scan"
                else:
                    m["ladder_scan"] = scan_missing.get(pos) or "no detection of 2 windows or more"
    with open(out, "w", encoding="utf-8") as h:
        json.dump(result, h, indent=1, ensure_ascii=False)
    return result


def times(score_path, corpus_dir, out_dir):
    with open(score_path, encoding="utf-8") as h:
        scored = json.load(h)
    with open(os.path.join(corpus_dir, "positions.json"), encoding="utf-8") as h:
        summary = json.load(h)
    written = []
    for mix, entry in scored["mixes"].items():
        runs = entry["runs"]
        systems = [s for s in SYSTEMS if s in runs]
        rows = []
        for info in summary["mixes"][mix]["positions"]:
            key = str(info["position"])
            public = {f["path"] for f in info["files"]}
            for s in systems:
                for p in runs[s]["found_positions"].get(key, []):
                    if p["file"] not in public:
                        raise SystemExit(f"times: {mix} {key} names a file outside its public files")
            found_by = [s for s in systems if runs[s]["found_positions"].get(key)]
            source = next(iter(found_by), None)
            if source is None:
                rows.append([info["position"], info["artist"], info["title"], "", "", "", "",
                             "", "", "proposal, not checked by ear; no system named it"])
                continue
            plays = runs[source]["found_positions"][key]
            main = max(plays, key=lambda p: p["hits"])
            agreeing = [s for s in found_by
                        if any(abs(p["start"] - main["start"]) <= AGREE_START
                               for p in runs[s]["found_positions"][key])]
            note = "proposal, not checked by ear"
            if len(plays) > 1:
                note += f"; {len(plays)} plays named by {source}, the strongest given"
            # Named by position directory and file: two files of one
            # position can share a basename (T10 #15).
            other = sorted({p["file"].split("/", 1)[1] for s in agreeing
                            for p in runs[s]["found_positions"][key]} - {main["file"].split("/", 1)[1]})
            if other:
                note += "; other file of this position named: " + ", ".join(other)
            rows.append([
                info["position"], info["artist"], info["title"],
                f"{main['start']:.1f}", f"{main['end']:.1f}", f"{(main['speed'] - 1) * 100:+.2f}",
                os.path.basename(main["file"]), source, ",".join(agreeing), note,
            ])
        path = os.path.join(out_dir, f"0870-{mix}-proposed-times.tsv")
        with open(path, "w", newline="", encoding="utf-8") as h:
            w = csv.writer(h, delimiter="\t", lineterminator="\n")
            w.writerow(["position", "artist", "title", "proposed_start_s", "proposed_end_s",
                        "speed_pct", "file", "from_system", "systems_within_30s", "note"])
            w.writerows(rows)
        written.append(path)
    return written


def name_key(text):
    """Letters and digits only, lower case, parentheses dropped: the post
    hoc reading of names that `compare` uses."""
    text = re.sub(r"\(.*?\)", " ", clean(text).lower())
    return re.sub(r"[^a-z0-9]+", "", text)


def compare(corpus_dir, public_path, nas_path, pairs, out):
    """The public-index runs against the runs with the collection around:
    per mix and pair of systems, positions kept, gained and lost, and the
    distinct collection files named confidently, each read by name as
    holding a position's title or not. Written to `work/` only."""
    refuse_tracked(out)
    with open(os.path.join(corpus_dir, "positions.json"), encoding="utf-8") as h:
        summary = json.load(h)
    public = json.load(open(public_path, encoding="utf-8"))
    nas = json.load(open(nas_path, encoding="utf-8"))
    result = {}
    for mix, info in summary["mixes"].items():
        titles = {e["position"]: name_key(e["title"]) for e in info["positions"]}
        for nas_system, public_system in pairs:
            a = public["mixes"][mix]["runs"][public_system]
            b = nas["mixes"][mix]["runs"][nas_system]
            before, after = set(a["found_positions"]), set(b["found_positions"])
            files = {}
            for w in b["wrong"]:
                if not w["collection"]:
                    continue
                f = files.setdefault(w["file"], {"plays": 0, "hits": 0, "starts": []})
                f["plays"] += 1
                f["hits"] = max(f["hits"], w["hits"])
                f["starts"].append(w["start"])
            for path, f in files.items():
                key = re.sub(r"[^a-z0-9]+", "", path.lower())
                f["same_title_as"] = [pos for pos, t in titles.items() if len(t) >= 5 and t in key]
            result.setdefault(mix, {})[f"{nas_system} vs {public_system}"] = {
                "found_public": len(before), "found_with_collection": len(after),
                "kept": sorted(int(x) for x in before & after),
                "lost": sorted(int(x) for x in before - after),
                "gained": sorted(int(x) for x in after - before),
                "public_wrong": len(a["wrong"]),
                "collection_files": len(files),
                "collection_files_same_title": sum(1 for f in files.values() if f["same_title_as"]),
                "collection": files,
            }
    with open(out, "w", encoding="utf-8") as h:
        json.dump(result, h, indent=1, ensure_ascii=False)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("lists")
    p.add_argument("out_dir")
    p.add_argument("--manifest", default=MANIFEST)
    p.add_argument("--dataset", default=DATASET)
    p = sub.add_parser("score")
    p.add_argument("--corpus", required=True, help="the directory `lists` wrote")
    p.add_argument("--run", nargs=4, action="append", required=True,
                   metavar=("MIX", "SYSTEM", "KIND", "REPORT"))
    p.add_argument("out")
    p = sub.add_parser("times")
    p.add_argument("score")
    p.add_argument("--corpus", required=True)
    p.add_argument("out_dir")
    p = sub.add_parser("compare")
    p.add_argument("--corpus", required=True)
    p.add_argument("--pair", nargs=2, action="append", required=True,
                   metavar=("NAS_SYSTEM", "PUBLIC_SYSTEM"))
    p.add_argument("public_score")
    p.add_argument("nas_score")
    p.add_argument("out")
    args = parser.parse_args(argv)
    if args.command == "lists":
        summary = build_lists(args.out_dir, read_manifest(args.manifest), args.dataset)
        counts = {m: sum(len(e["files"]) for e in i["positions"]) for m, i in summary["mixes"].items()}
        print(json.dumps({"files": counts, "shared_with_kept": summary["shared_with_kept"]}))
    elif args.command == "score":
        score(args.corpus, args.run, args.out)
    elif args.command == "times":
        for path in times(args.score, args.corpus, args.out_dir):
            print(path)
    else:
        compare(args.corpus, args.public_score, args.nas_score, args.pair, args.out)


if __name__ == "__main__":
    main()
