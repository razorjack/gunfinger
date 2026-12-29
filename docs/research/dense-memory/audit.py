"""Recount chronological ownership. No summing independent maxima."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

CASES = ("normal", "long", "gap", "wide", "skew")
ARMS = ("native1", "native3", "budget1", "budget3", "clean1", "clean3")
MARKS = set("start retire deny index first batch asset window cluster rung chain visits accepted recovery".split())
SCRATCH = set("part grouped aligned lists ends phases candidates local building points cache fit fit_points measures references fft ring extract peaks converting combine distinct kept replacement".split())
CHECKED = set("part grouped aligned candidates fit".split())


def require(test, reason):
    if not test:
        raise ValueError(reason)


def compare(left, right):
    require(left == right, "ordered capture differs")


def streams(lines):
    current = None
    for line in lines:
        fields = line.split()
        if fields[0] == "begin":
            require(current is None, "unfinished call")
            _, current, limit, tries = fields
            events = []
        elif fields[0] == "end":
            require(current == fields[1], "wrong call")
            yield current, int(limit), int(tries), events
            current = None
        else:
            require(current is not None, "unexpected event")
            role, name, a, b, live, charge = fields
            events.append((int(role), name, int(a), int(b), int(live), int(charge)))
    require(current is None, "truncated call")


def recount(case, limit, attempts, events, jobs):
    roles, active = set(), set()
    live = charge = admits = 0
    workers, maximum, per_role = Counter(), Counter(), Counter()
    by_role = defaultdict(Counter)
    totals, counts = Counter(), Counter()
    peaks = Counter()
    fitted, aligned, chained = Counter(), Counter(), set()
    work = []
    peak_mix = {}
    for role, name, old, new, recorded, reserved in events:
        counts[name] += 1
        if name == "start":
            require(role > 0 and role not in roles, "reused worker")
            active.add(role)
            roles.add(role)
        elif name == "retire":
            require(workers[role] == 0, "scratch survived worker")
            active.remove(role)
        elif name == "admit":
            charge += new
            admits += 1
        elif name == "release":
            charge -= old
        elif name not in MARKS:
            require(by_role[role][name] >= old, "release exceeds ownership")
            delta = new - old
            by_role[role][name] += delta
            totals[name] += delta
            live += delta
            maximum[name] = max(maximum[name], new)
            if name in SCRATCH:
                workers[role] += delta
                per_role[role] = max(per_role[role], workers[role])
            if not limit and name in CHECKED and new > old:
                peaks["risk"] = max(peaks["risk"], live + old)
        if name == "index":
            peaks["index"], peaks["pcm"] = old, new
        elif name == "window":
            sample = sum(by_role[role][k] for k in ("part","grouped","aligned","lists","ends")) - 4097
            require(sample == old, "independent window capacity")
            peaks["sample"] = max(peaks["sample"], old)
        elif name == "rung":
            if counts["recovery"]:
                counts["silent"] += 1
            if by_role[role]["part"]:
                counts["reuse"] += 1
        elif name == "asset":
            aligned[old] = max(aligned[old], new)
        elif name == "batch":
            peaks["gathered"] = max(peaks["gathered"], old)
        elif name == "cluster":
            peaks["clustered"] = max(peaks["clustered"], new)
        elif name == "chain":
            chained.add(old)
        elif name in ("accepted", "visits"):
            peaks[name] = max(peaks[name], new)
            work.append((name, old, new))
            if name == "accepted":
                fitted[old] = max(fitted[old], new)
        require(live == recorded and charge == reserved and 0 <= charge <= limit,
                "ownership ledger mismatch")
        if limit:
            require(sum(totals[k] for k in CHECKED) <= charge, "uncharged growth")
        if live > peaks["request"]:
            peaks["request"] = live
            peak_mix = +totals
        peaks["charge"] = max(peaks["charge"], charge)
        peaks["overlap"] = max(peaks["overlap"], sum(n > 0 for n in workers.values()))
        peaks["outside"] = max(peaks["outside"], live - sum(totals[k] for k in CHECKED) - totals["replacement"])
        if totals["rungs"] and totals["combine"]:
            counts["merge_overlap"] += 1
    require(not active and not live and not charge and admits == attempts and roles, "unbalanced request")
    peaks["worker"] = max(per_role.values(), default=0)
    peaks["aligned"] = max(aligned.values(), default=0)
    if case == "tight":
        require(counts["deny"] and limit == 1 << 20 and admits, "missing refusal")
    elif case == "cancel":
        require(counts["rung"] and not counts["deny"], "missing stop")
    else:
        require(not counts["deny"] and counts["reuse"] and counts["merge_overlap"], "missing discovery work")
        require(peaks["overlap"] == jobs, "worker overlap")
        require(counts["rung"] == (164 if case == "long" else 82), "missing rung")
        require(all(maximum[k] for k in ("points","extract","fft","rungs","lines","answer","pending","joined")), "missing capacity sample")
        if case == "gap":
            require(counts["silent"] == 41 and counts["recovery"] == 1, "silent recovery")
        if case == "wide":
            require(peaks["gathered"] >= 500_000 and not fitted and not chained, "wide work")
        if case == "skew":
            require(any(aligned[i] and fitted[i] >= 100_000 for i in chained), "skew chain")
        if case in ("normal", "long", "skew"):
            require(all(maximum[k] for k in ("fit","fit_points","chains","refined","groups","grouped_plays")), "missing fitted work")
    return (dict(peaks), dict(maximum), dict(per_role), dict(peak_mix), sorted(work))


def audit(run, arm, verbose=False):
    data = (run / (arm + ".answer")).read_bytes()
    compare(data, (run / "native1.answer").read_bytes())
    inputs = [s.split() for s in data.decode().splitlines() if s.startswith("input ")]
    require(tuple(s[1] for s in inputs) == CASES, "missing case")
    require(b"clock Weak " in data and b"clock Confident " in data, "missing grades")
    for row in inputs:
        if row[1] in ("wide", "skew"):
            require(int(row[6]) >= (512 if row[1] == "wide" else 256), "filter removed stress")
    logs = (run / (arm + ".events")).read_text().splitlines()
    if arm.startswith("clean"):
        require(not logs, "clean stderr")
        return {}
    calls = list(streams(logs))
    expected = list(CASES) if arm != "budget3" else ["cancel","normal","long","gap","tight","wide","skew"]
    require([c[0] for c in calls] == expected, "incomplete calls")
    results = {}
    for call in calls:
        case, limit, _, _ = call
        require(limit == (0 if arm.startswith("native") else (1<<20 if case=="tight" else 1<<30)), "wrong allowance")
        peaks, maximum, per_role, mix, fit = recount(*call, int(arm[-1]))
        if verbose:
            print(arm, case, peaks)
            print("largest single capacities", maximum)
            print("worker peaks", per_role, "request peak components", mix)
        if case in CASES:
            results[case] = fit
    return results


def controls(run):
    data = (run / "native1.answer").read_bytes()
    row = next(s for s in data.splitlines() if s.startswith(b"clock Weak "))
    altered = row[:-16] + f"{int(row[-16:],16)^1:016x}".encode()
    calls = list(streams((run / "budget3.events").read_text().splitlines()))
    call = next(c for c in calls if c[0] == "wide")
    events = call[-1]
    events.pop(next(i for i,e in enumerate(events) if e[1]=="part" and e[3]>e[2]))
    for check, reason in [
        (lambda: compare(data, data.replace(row, altered, 1)), "ordered capture differs"),
        (lambda: recount(*call, 3), "ownership ledger mismatch"),
    ]:
        try:
            check()
        except ValueError as exc:
            if str(exc) != reason:
                raise
            print("rejected", reason)
        else:
            raise ValueError("missed fault")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    if sys.argv[2] == "verify":
        reference = audit(root, "native1")
        for run in [root, *map(Path,sys.argv[3:])]:
            compare((run/"native1.answer").read_bytes(), (root/"native1.answer").read_bytes())
            for arm in ARMS:
                result = audit(run, arm)
                if not arm.startswith("clean"):
                    require(result == reference, "different fit work")
            controls(run)
            print("verified", run.name)
    else:
        audit(root, sys.argv[2], True)
