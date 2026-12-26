"""Run or audit just the frozen Linux development sweep. See docs/evaluation.md."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

SWEEP = "sweep-seed-2026.json"
SPEEDS = (-8, -5, -3, -1, 0, 1, 3, 5, 8)
# Independent listings from the two 1320 staging logs, including provenance.
BASELINES = {
    "small": "cc6252eb02e8bde0970b67cef368c5ddd9780c908e40c6269a19c1b584290f7e",
    "nas": "23927e4e2f13e5bda2d64f77c6906a93849b897dd852f02e7052eb5d80e8fd4e",
}
# Session 211 measured these exact parent sweeps before adoption. The
# December reference still defines every allowed error and credit.
WINDOW_SWEEPS = {
    "small": "605416ee350958b6758d6f27f58aecbf86d2b0f7e3e561fa844fa213e58aab51",
    "nas": "7125aa5c26f16ef96e7bcb2a5118c1b56a3082980ef05ddee48ea6c612c97150",
}
SMALL_CLUSTERS = "2500e14c9cda4569137486849ef0d6ed0b9382218af34cb57c53963cf1c2d948"
MAP = "b556ddb32575c31dbb795f9697caf09913519e87fe368a708e92275742aa6be4"
INDEX = "1c69f5d5c1b3ee79b10c1d45c9dc712a9a195f935508161535505acff12ac82c"
RENDERS = "b46de4b5fa5d3d49f1a16bf14ecf70e1eb174698202b89e8a0fea3e7cccc3bad"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def unique(items):
    result = dict(items)
    require(len(items) == len(result), "duplicate JSON key")
    return result


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def digest(path):
    require(path.is_file() and not path.is_symlink(), "missing or linked input")
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(root):
    require(root.is_dir() and not root.is_symlink(), "missing or linked directory")
    files = {}
    for path in sorted(root.rglob("*")):
        require(not path.is_symlink(), "linked input")
        if not path.is_dir():
            files[path.relative_to(root).as_posix()] = digest(path)
    return files


def listing(root):
    text = "".join(f"{name}\t{sha}\n" for name, sha in inventory(root).items())
    return hashlib.sha256(text.encode()).hexdigest()


def check_store(path, expected):
    tool = Path(__file__).with_name("store_revision.py")
    revision = subprocess.check_output([sys.executable, "-B", tool, path], text=True)
    require(revision.strip() == f"{expected['records']} records, revision {expected['revision']}",
            "store revision changed")


def inputs(work, scale, peaks, other):
    nas = scale == "nas"
    require(nas == (other is not None), "wrong stores for scale")
    name = "listening-2026-12-15-linux" + ("-nas" if nas else "")
    frozen = work / "baselines" / name
    require(listing(frozen) == BASELINES[scale], "unverified frozen reports or provenance")
    p = read(frozen / "provenance.json")
    reports = work / "reports"
    require(digest(reports / "duplicate-clusters.json") == SMALL_CLUSTERS, "small clusters changed")
    if nas:
        require(other.name == "nas-dnb-peaks", "wrong second store")
        reports /= "library-nas-dnb-peaks"
        require(digest(reports / "library-map.json") == MAP, "library map changed")
        require(digest(work / "indexes/library-nas-dnb-peaks.index") == INDEX, "index changed")
        check_store(other, p["other_store"])
    check_store(peaks, p["corpus_store"])
    require(digest(reports / "duplicate-clusters.json") == p["clusters"], "clusters changed")
    require(digest(work / "pair-verdicts.txt") == p["pair_verdicts"], "verdicts changed")
    require(digest(work / "same-titles.txt") == p["same_titles"], "credits changed")
    require(listing(work / "panels") == p["panels"], "panels changed")
    return frozen / SWEEP, reports / SWEEP


def number(value):
    return type(value) in (float, int) and math.isfinite(value)


def integer(value):
    return type(value) is int and 0 <= value < 2**32


def check_detection(d):
    required = {"asset", "correct", "confident", "windows", "hits", "speed_percent"}
    require(required <= d.keys() <= required | {"same_title", "fitted"}, "unexpected detection")
    require(isinstance(d["asset"], str) and d["asset"].strip(), "missing file")
    for field in ("correct", "same_title", "confident", "fitted"):
        require(type(d.get(field, False)) is bool, "invalid detection flag")
    require(number(d["speed_percent"]) and d["speed_percent"] > -100, "invalid playback ratio")
    require(integer(d["hits"]) and integer(d["windows"])
            and 1 <= d["windows"] <= 3 and d["hits"] >= d["windows"], "invalid evidence")
    require(d["confident"] == (d["hits"] >= 240 and d["windows"] >= 3), "confidence changed")
    return d["correct"], d.get("same_title", False)


def summarize(report, frozen):
    # Ordered equality with the pinned questions includes all omission flags and starts.
    require(report.keys() == frozen.keys() and integer(report["seed"]) and report["seed"] == 2026
            and all(integer(report[k]) and report[k] == frozen[k]
                    for k in ("indexed_assets", "held_out_clusters")), "wrong sweep or scale")
    require(len(report["queries"]) == 720 and len(report["per_speed"]) == 9, "incomplete sweep")
    credits = {(q["asset"], d["asset"]): (d["correct"], d.get("same_title", False))
               for q in frozen["queries"] for d in q["detections"]}
    wrong = Counter()
    errors = {speed: [] for speed in SPEEDS}
    indexed = Counter()
    titles = Counter()
    counts = Counter()
    for i, (q, ref) in enumerate(zip(report["queries"], frozen["queries"], strict=True)):
        require(q.keys() == ref.keys() and type(q["held_out"]) is bool
                and number(q["start_seconds"]) and number(q["speed_percent"])
                and all(q[k] == ref[k] for k in ref if k != "detections"), "query changed")
        speed = q["speed_percent"]
        indexed[speed] += not q["held_out"]
        require(type(q["detections"]) is list, "invalid detections")
        first = None
        for d in q["detections"]:
            credit = check_detection(d)
            require(credit == credits.get((q["asset"], d["asset"]), (False, False)),
                    "unverified credit")
            if not d["confident"]:
                continue
            if any(credit):
                require(not q["held_out"], "credit on omission")
                titles[speed] += credit[1]
                if first is None:
                    first = abs(d["speed_percent"] - speed)
            else:
                wrong[i, d["asset"]] += 1
                counts[speed] += 1
        if first is not None:
            errors[speed].append(first)
    for speed, row in zip(SPEEDS, report["per_speed"], strict=True):
        values = errors[speed]
        n = len(values)
        expected = dict(indexed_excerpts=60, recalled=n, wrong_answers=counts[speed])
        if "same_title" in row or titles[speed]:
            expected["same_title"] = titles[speed]
        # Rust accumulates in query order. Python 3.12 changed float sum.
        total = 0.0
        for value in values:
            total += value
        numeric = dict(speed_percent=speed, recall=n / 60,
                       mean_speed_error_percent=total / max(n, 1),
                       max_speed_error_percent=max(values, default=0))
        require(indexed[speed] == 60 and row.keys() == expected.keys() | numeric.keys()
                and all(integer(row[k]) and row[k] == v for k, v in expected.items())
                and all(number(row[k]) and row[k] == v for k, v in numeric.items()),
                f"summary mismatch at {speed}%")
        require(abs(speed) > 5 or n >= 57, f"recall below 95% at {speed}%")
    return wrong


def check_parent(scale, reference, parent):
    require(digest(parent) in (digest(reference), WINDOW_SWEEPS[scale]),
            "parent did not reproduce the original or corrected sweep")


def compare(scale, reference, current, parent):
    check_parent(scale, reference, parent)
    frozen = read(reference)
    known = summarize(frozen, frozen)
    require(known.total() == (7 if scale == "nas" else 0), "unexpected reference errors")
    report = read(current)
    wrong = summarize(report, frozen)
    require(not wrong - known, "new, substituted or repeated confident error")
    for i, asset in wrong:
        def evidence(source):
            return next(d for d in source["queries"][i]["detections"]
                        if d["confident"] and d["asset"] == asset)

        before, after = evidence(frozen), evidence(report)
        for key in ("hits", "windows", "speed_percent", "fitted"):
            if before.get(key, False) != after.get(key, False):
                print("Retained error at query", i, key, before.get(key, False), "->",
                      after.get(key, False))
    for row in report["per_speed"]:
        print(row["speed_percent"], row["recalled"], row["wrong_answers"],
              row["mean_speed_error_percent"], row["max_speed_error_percent"])
    print("Sweep", "FAILED" if wrong else "passed", "-", wrong.total(), "wrong answers")
    print("Disappeared errors:", (known - wrong).total(),
          "at query indices", sorted(i for i, _ in (known - wrong).elements()))
    print("Eligible for frozen development regression only")


def run(args, build):
    work = args.root / build / args.scale
    binary = args.root / "bin" / build / "gunfinger-eval"
    paths = work, args.scale, args.peaks, args.other
    reference, current = inputs(*paths)
    receipt = work / "development-sweep.json"
    command = [binary, "--work", work, "--corpus", args.corpus, "--peaks-dir", args.peaks,
               "--jobs", str(args.jobs), "--panels", work / "panels",
               "--verdicts", work / "pair-verdicts.txt", "--same-titles", work / "same-titles.txt",
               "--saved-index", "use"]
    if args.other:
        command.extend(["--other-peaks-dir", args.other])
    command.extend(["sweep", "--seed", "2026"])
    record = dict(command=list(map(str, command)), binary=digest(binary))
    fresh = args.action == "run" and build == args.build
    if fresh:
        require(not current.exists() and not current.is_symlink() and not receipt.exists()
                and not (work / "sweep").exists(), "use an empty run directory")
        subprocess.run(command, check=True)
        inputs(*paths)
        require(record["binary"] == digest(binary), "binary changed during sweep")
    files = inventory(work / "sweep/seed-2026")
    require(hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest() == RENDERS,
            "render or receipt changed")
    record["report"] = digest(current)
    if not fresh:
        require(read(receipt) == record, "sweep command, binary or report changed")
    return reference, current, receipt, record


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=["run", "audit"])
    parser.add_argument("build", choices=["base", "candidate"])
    parser.add_argument("scale", choices=BASELINES)
    parser.add_argument("root", type=Path)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("peaks", type=Path)
    parser.add_argument("--other", type=Path)
    parser.add_argument("--jobs", type=int, required=True)
    args = parser.parse_args()
    try:
        require(args.jobs > 0, "invalid worker count")
        ref, parent, receipt, record = run(args, "base")
        current = parent
        if args.build == "candidate":
            check_parent(args.scale, ref, parent)
            ref, current, receipt, record = run(args, "candidate")
        if args.action == "run":
            with receipt.open("x") as stream:
                json.dump(record, stream)
        compare(args.scale, ref, current, parent)
    except (ValueError, KeyError, TypeError, AttributeError, OSError, OverflowError,
            RecursionError, subprocess.CalledProcessError) as error:
        detail = str(error) if type(error) is ValueError else "invalid or missing data or failed command"
        sys.exit(f"STOP development regression: {detail}")


if __name__ == "__main__":
    main()
