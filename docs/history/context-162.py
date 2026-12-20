"""Count session 162's four routes from the repository root."""
from functools import cache
from pathlib import Path
import subprocess
import sys

BASE = "ecbd78dd"
ASSIGNMENTS = {
    "Site": "Fix phone navigation spacing without changing page content, figures, design decisions or release settings.",
    "CLI": "Fix the CLI diagnostic for a malformed configuration file without changing parsing, reports or detection.",
    "Matching": "Plan a registered experiment on faster grouping of ladder hits for the cost of masking. Require identical detections. Stop before data access or edits.",
    "Master": "Take over an idle project. Reconcile integration, list blockers and propose the next batch without launching sessions.",
}


@cache
def lines(rev, name):
    path = name if name == "AGENTS.md" else "docs/" + name + ".md"
    if rev == ".":
        return Path(path).read_text(encoding="utf-8").splitlines()
    return subprocess.check_output(["git", "show", rev + ":" + path]).decode().splitlines()


def words(rev, name, first=1, last=None):
    return sum(len(line.split()) for line in lines(rev, name)[first - 1:last])


def count(rev):
    def read(*args):
        return words(rev, *args)

    common = sum(map(read, ("AGENTS.md", "brief", "session-rules",
                            "experiments/0981-figure-4-one-mix")))
    if rev == BASE:
        common += (read("decisions-queue") + read("roadmap", 37, 663)
                   + read("session-notes", 10, 187) + read("session-notes", 9423)
                   + read("status", 2086) + read("reading", 1, 10))
        tasks = [read("roadmap", 1364, 1370) + read("reading", 66, 71)
                 + read("brief-158", 86, 100) + read("brief-159", 43),
                 0, read("reading", 20, 20) + read("roadmap", 910, 928), 0]
    else:
        common += read("status") + read("reading", 1, 11)
        tasks = [
            read("reading", 18, 21) + read("brief-159", 43)
            + read("decisions-queue", 144),
            read("reading", 15, 17),
            read("reading", 22, 24) + read("reading", 34, 34)
            + read("roadmap", 98, 101) + read("decisions-queue", 19, 25)
            + read("decisions-queue", 39, 44) + read("decisions-queue", 155, 170)
            + read("history/decisions-queue-161", 54, 89)
            + read("history/decisions-queue-161", 150, 170)
            + read("history/status-2026-11-02-to-12-20", 42, 56),
            read("integration") + read("roadmap", 1, 49)
            + read("decisions-queue") + read("session-notes", 3, 21)
            + read("history/session-notes-70-161", 9428)
            + read("history/status-2026-11-02-to-12-20", 2095),
        ]

    tasks[0] += read("website")
    tasks[1] += read("cli", 9, 46)
    tasks[2] += (read("evaluation") + read("research/2026-10-14-matching-proposals")
                 + read("history/session-notes-01-39", 3529, 3662)
                 + read("history/session-notes-01-39", 3741, 4694))
    for n in range(19, 23):
        tasks[2] += read(f"brief-{n}") + read(f"session-{n}-checklist")
    for result in ("0171-narrower-hits", "0172-grouping-from-the-lists",
                   "0173-repeated-hashes-counted", "0200-grouping-candidates",
                   "0202-ranks", "0214-adopted-analysis-times",
                   "0243-a-sketch-before-grouping-replayed",
                   "0244-a-sketch-before-grouping-searched"):
        tasks[2] += read("experiments/" + result)
    resume = read("brief-161") + read("session-161-checklist")
    print(rev, "common", common, "resume supplement", resume)
    totals = []
    for (name, assignment), task in zip(ASSIGNMENTS.items(), tasks):
        cold = common + len(assignment.split()) + task
        print(name, "assignment", len(assignment.split()), "task", task,
              "cold", cold, "resume", cold + resume)
        totals.append((cold, cold + resume))
    return totals


before = count(BASE)
after = count(sys.argv[1] if len(sys.argv) > 1 else ".")
for name, old, new in zip(ASSIGNMENTS, before, after):
    print(name, *(f"{1 - b / a:.1%}" for a, b in zip(old, new)))

# The old guide could also require the worked examples for all site work.
extra = (words(BASE, "publication/figures/README")
         + words(BASE, "experiments/0980-figure-1-renders-limited"))
for label, old, new in zip(("cold", "resume"), before[0], after[0]):
    print("Site with worked examples", label, old + extra, "to", new,
          f"{1 - new / (old + extra):.1%}")
