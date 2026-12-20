#!/usr/bin/env python3
"""Check every number in draft.md against the sources its comments cite.

Each run of text between two source comments is a group. Its numbers must
appear in one of the files named by the group's "src:" comments, or equal a
"derived:" expression of the group. Numbers whose experiment the evidence
bundle covers are also looked up among the published values that
`evidence_bundle.py check` compared (its output file, optional).

    python3 check_numbers.py [--bundle-check work/s150/bundle-check.txt]

Exits 1 if any number is not found.
"""

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent.parent
NUMBER = re.compile(r"(?<![\w.])[+-]?\d[\d,]*(?:\.\d+)?")
SOURCE = re.compile(r"(?<![\d.,])(0\d{3}|adr-\d{4}|lit|design)(?!\d)")
BUNDLE_COVERED = {"0712", "0742", "0760", "0761", "0802", "0803"}
# Small integers (windows, seconds, ranks) and years are not data.
IGNORED = {str(n) for n in range(13)} | {
    "2003", "2011", "2014", "2016", "2017", "2018", "2019", "2021", "2026",
}


def normalise(token):
    token = token.replace(",", "").lstrip("+")
    if "." in token:
        token = token.rstrip("0").rstrip(".") or "0"
    return "0" if token in ("-0", "") else token


def numbers_in(text):
    text = re.sub(r"(?m)^#+ .*$", " ", text)  # headings
    text = re.sub(r"Sections? \d(\.\d)?( (to|and) \d(\.\d)?)?", " ", text)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"\[[A-Z][^\]]*\d{4}[^\]]*\]", " ", text)  # citations
    return [normalise(m.group()) for m in NUMBER.finditer(text)]


def source_path(name):
    if name == "lit":
        return DOCS / "research/2026-12-17-literature-review-notes.md"
    if name == "design":
        return DOCS / "research/2026-12-05-invariant-engine-design.md"
    folder, stem = ("adr", name[4:]) if name.startswith("adr-") else ("experiments", name)
    found = sorted((DOCS / folder).glob(f"{stem}-*.md"))
    if not found:
        raise SystemExit(f"no file for source {name}")
    return found[0]


def groups(draft):
    body = re.sub(r"\A<!--.*?-->", "", draft, flags=re.S).split("\n## References")[0]
    parts = re.split(r"(<!--.*?-->)", body, flags=re.S)
    text, comments = "", []
    for part in parts:
        if part.startswith("<!--"):
            comments.append(part)
            continue
        if part.strip():
            if comments:
                yield text, comments
            text, comments = part, []
        else:
            text += part
    yield text, comments


def bundle_values(path):
    values = {}
    if not path:
        return values
    for line in Path(path).read_text().splitlines():
        match = re.match(r"ok\s+(\S+) (.*): published (.*), recomputed", line)
        if not match:
            continue
        for exp in re.findall(r"\d{4}", match.group(1)):
            values.setdefault(exp, set()).update(numbers_in(match.group(3)))
            values[exp].update(numbers_in(match.group(2)))
    return values


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle-check")
    args = parser.parse_args()
    draft = (HERE / "draft.md").read_text()
    covered = bundle_values(args.bundle_check)
    cache, missing, checked, confirmed = {}, [], 0, 0
    for text, comments in groups(draft):
        wanted = [n for n in numbers_in(text) if n not in IGNORED]
        if not wanted:
            continue
        names, allowed = set(), set()
        for comment in comments:
            for line in comment.splitlines():
                if "src:" in line:
                    names.update(SOURCE.findall(line.split("src:", 1)[1]))
                if "derived:" in line:
                    expr, _, shown = line.split("derived:", 1)[1].rstrip(" ->").rpartition("=")
                    value = eval(expr, {"__builtins__": {}})  # expressions written in this file
                    digits = len(shown.strip().partition(".")[2])
                    if round(value, digits) != float(shown):
                        missing.append((text.strip()[:60], f"derived {expr.strip()} = {value}, shown {shown.strip()}"))
                    allowed.add(normalise(shown.strip()))
        pool = set(allowed)
        for name in names:
            if name not in cache:
                found = numbers_in(source_path(name).read_text())
                cache[name] = set(found) | {n.lstrip("-") for n in found}
            pool |= cache[name]
        bundle_pool = set().union(*(covered.get(n, set()) for n in names & BUNDLE_COVERED))
        for number in wanted:
            checked += 1
            if number in bundle_pool:
                confirmed += 1
            if number not in pool:
                missing.append((text.strip()[:60], f"{number} not in {sorted(names) or 'no source'}"))
    for where, what in missing:
        print(f"MISSING  {what}  [{where!r}]")
    print(f"{checked} numbers checked, {len(missing)} not found; "
          f"{confirmed} also among the bundle check's published values")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
