"""Enforce the registered comparisons after saving the diagnostic score."""
import json
import sys

from check import FRESH, HISTORY, REPRESENTATIVE, require


def accept_trial(row):
    trial = row["seed"], row["case"]
    comparisons = row["comparisons"]
    for name in ("forward", "reverse", "open", "new", "novel_old"):
        diff = comparisons[name]
        require(diff["ordered"] and not diff["files"], f"{trial} {name} detections")
        require(not diff["lines"] and not diff["chains"], f"{trial} {name} trace")
    if trial == REPRESENTATIVE:
        diff = comparisons["permuted"]
        require(not diff["files"] and not diff["lines"] and not diff["chains"],
                f"{trial} permuted per-file comparison")
    require(row["groups"]["updated"]["exact"], f"{trial} regrouping")
    require(not row["retention"]["violations"], f"{trial} retained evidence")
    require(row["groups"]["hybrid"], f"{trial} retained groups")
    if row["case"] == "isolated":
        require(row["retention"]["discriminates"], f"{trial} isolated fixture")


def accept(rows):
    require([(r["seed"], r["case"]) for r in rows] == HISTORY + FRESH, "score matrix")
    for row in rows:
        accept_trial(row)
    historical = rows[:len(HISTORY)]
    changes = [r["comparisons"]["baseline"]["files"] for r in historical]
    stale = [r["groups"]["stale"] for r in historical]
    require(sum(map(len, changes)) == 30 and sum(map(bool, changes)) == 18,
            "historical old changes")
    require(sum(len(g["target"]) for g in stale) == 12
            and sum(len(g["copies"]) for g in stale) == 6
            and sum(g["exact"] for g in stale) == 4, "historical regrouping")


if __name__ == "__main__":
    with open(sys.argv[1]) as source:
        accept(json.load(source))
