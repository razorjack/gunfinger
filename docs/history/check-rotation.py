"""Check one contiguous rotation of the two session summaries from the repo root."""
import argparse
from pathlib import Path
import re
import subprocess


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def records(text, pattern, numbers):
    matches = list(re.finditer(pattern, text, re.M))
    selected = [m for m in matches if m[1] and int(m[1]) in numbers]
    require(sorted(int(m[1]) for m in selected) == list(numbers),
            "missing or repeated session in base")
    start = selected[0].start()
    end = next((m.start() for m in matches if m.start() > selected[-1].start()), None)
    require(end is not None, "expected a later live record")
    require(all(int(m[1]) in numbers for m in matches if start <= m.start() < end and m[1]),
            "range includes a session that must stay live")
    return text[start:end]


def rebase(match):
    target = match[1]
    if target.startswith(("#", "/", "https:", "http:")):
        return match[0]
    if target.startswith("session-notes.md#") and target.partition("#")[2] in handoffs:
        return "](" + notes_archive + "#" + target.partition("#")[2] + ")"
    return "](../" + target + ")"


def check(name, base, moved, anchors):
    live = Path("docs", name + ".md").read_bytes().decode()
    archive = Path("docs/history", name + suffix).read_bytes().decode()
    # The blank separator before the next live entry is absent at EOF.
    expected = re.sub(r"\]\(([^)]+)\)", rebase, moved.removesuffix("\n"))
    require(archive.endswith(expected), name + ": archive differs from base")
    prefix = archive.removesuffix(expected)
    require(not re.search(r"^## (?!Index$)|^- \[\d+\]", prefix, re.M),
            name + ": extra archived entry")
    fragment = "#index" if name == "session-notes" else ""
    link = f"](history/{name}{suffix}{fragment})"
    require(live.count("\n## Index\n") == 1, name + ": missing or repeated live index")
    index = live.split("\n## Index\n", 1)[1].split("\n## ", 1)[0]
    require(index.count(link) == 1, name + ": missing or repeated range link")
    if fragment:
        require(prefix.count("\n## Index\n") == 1, "missing or repeated archive index")
    for anchor in anchors:
        pointer = f'<a name="{anchor}"></a>'
        require(pointer in index and live.count(pointer) == 1, name + ": missing or repeated pointer")

    # A rewritten title or index description can still repeat the same session.
    if name == "session-notes":
        pattern = r"^(?:## Session |- \[(?=\d+\]\(#session-))(\d+)\b"
    else:
        pattern = r"^## \d{4}-\d\d-\d\d, session (\d+)\b"
    require(not any(int(n) in numbers for n in re.findall(pattern, live, re.M)),
            name + ": archived session still live")
    moved_headings = set(re.findall(r"^## .+$", moved, re.M))
    require(moved_headings.isdisjoint(live.splitlines()), name + ": archived heading still live")
    if name == "session-notes":
        base, live = (s[s.index("## Index"):].split("\n## ", 1)[0] for s in (base, live))
    old, new = len(base.split()), len(live.split())
    print(name, "words:", old, "to", new, "saved", old - new)


def before(name):
    return subprocess.check_output(["git", "show", args.base + ":docs/" + name + ".md"]).decode()


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("base")
parser.add_argument("first", type=int)
parser.add_argument("last", type=int)
args = parser.parse_args()
require(args.first <= args.last, "empty session range")
numbers = range(args.first, args.last + 1)
suffix = f"-{args.first}-{args.last}.md"
notes_archive = "session-notes" + suffix
handoffs = {f"session-{n}" for n in numbers}
notes = before("session-notes")
rows = records(notes, r"^- \[(\d+)\]\(#session-\1\), ", numbers)
bodies = records(notes, r"^## Session (\d+)$", numbers)
check("session-notes", notes, rows + "\n" + bodies, handoffs)
status = before("status")
log = records(status, r"^## \d{4}-\d\d-\d\d, (?:session (\d+), )?", numbers)
headings = re.findall(r"^## (.+)$", log, re.M)
anchors = [h.lower().replace(",", "").replace(" ", "-") for h in headings]
check("status", status, log, anchors)
print(len(numbers), "handoffs and rows,", len(headings), "dated entries")
