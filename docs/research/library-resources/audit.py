"""Require byte equality of the complete captures, including the ungrouped rows."""
import collections
import hashlib
import json
from pathlib import Path
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def records(data, count):
    parts = data.split(b"\nend\n")
    require(len(parts) == count + 1 and not parts[-1], "incomplete capture")
    for part in parts[:-1]:
        detail, durations, lists = part.split(b"\n", 2)
        row = json.loads(detail)
        require(len(row["keys"]) == len(json.loads(durations)), "missing key")
        require(len(row["chains"]) == len(row["raw"]), "missing chain")
        require(lists and row["lines"], "missing postings or lines")
        yield row


def compare(reference, data):
    require(reference == data, "ordered capture differs")


def audit(path):
    reference = (path / "reference").read_bytes()
    rows = list(records(reference, 8))
    for mode in ("one", "three"):
        compare(reference, (path / mode).read_bytes())
    short = b"\nend\n".join(reference.split(b"\nend\n")[:2]) + b"\nend\n"
    compare(short, (path / "stress").read_bytes())
    grades = collections.Counter(d[-1] for r in rows for d in r["raw"])
    copies = sum(bool(g[1]) for r in rows for g in r["groups"])
    require(grades["Weak"] and grades["Confident"] and copies, "missing coverage")
    print("states", len(rows), "files", sum(len(r["keys"]) for r in rows),
          "lines", sum(len(r["lines"]) for r in rows),
          "groups", sum(len(r["groups"]) for r in rows), "copies", copies, dict(grades))
    print("capture", hashlib.sha256(reference).hexdigest())
    print("stress", hashlib.sha256(short).hexdigest())


def fault(path):
    data = (path / "three").read_bytes()
    for row in records(data, 8):
        for d in row["raw"]:
            if d[-1] == "Weak":
                def encode(value):
                    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()
                before = encode(row)
                d[4] += 1
                require(data.count(before) == 1, "fault location")
                changed = data.replace(before, encode(row))
                list(records(changed, 8))
                (path / "fault").write_bytes(changed)
                return
    raise ValueError("no weak detection")


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if len(sys.argv) == 2:
        audit(path)
    elif sys.argv[2] == "fault":
        fault(path)
    elif sys.argv[2] == "reject":
        compare((path / "reference").read_bytes(), (path / "fault").read_bytes())
    else:
        raise ValueError("unknown mode")
