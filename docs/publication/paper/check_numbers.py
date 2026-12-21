#!/usr/bin/env python3
"""Check every number in draft.md against the sources its comments cite.

Each run of text between two source comments is a group. Its numbers must
appear in one of the files named by the group's "src:" comments, or equal a
"derived:" expression of the group. Numbers of a group that cites an
experiment the evidence bundle covers are also compared with the values
that `evidence_bundle.py check` recomputed from the bundle (its output
file, optional): a number printed with d decimals is confirmed when some
value recomputed on a passing line of a cited experiment rounds to it at d
decimals. A number printed with a minus sign needs a negative value; one
printed without a sign (or with a plus) is compared with the value's
magnitude, since prose writes "21.95 points fewer"; a number followed by
"%" is also compared with 100 times a recomputed share. A match is a pool
match within the cited experiments' lines, so a coincidence is not
excluded. The rest are checked against text only; they do not change the
exit status.

    python3 check_numbers.py [--bundle-check work/s152/check.txt] [--list]

Exits 1 if any number is not found in its sources.
"""

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent.parent
NUMBER = re.compile(r"(?<![\w.])[+-]?\d[\d,]*(?:\.\d+)?")
NOTES = {
    "rescues": "public-rescues",
    "reproduction": "public-reproduction",
    "fixed-hits": "fixed-hit-replay",
    "scoring": "scoring-audit",
}
SOURCE = re.compile(
    r"(?<![\w.,-])(0[0-9]{3}|10(?:[123][01]|4[012])|adr-[0-9]{4}|lit|design|prior-work|"
    + "|".join(map(re.escape, NOTES))
    + r")(?![\w-]|[.,][0-9])"
)
BUNDLE_COVERED = {"0712", "0742", "0760", "0761", "0802", "0803", "0793", "0794", "0851", "0906"}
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
    if name == "prior-work":
        return HERE / "prior-work.md"
    if name in NOTES:
        return DOCS / f"research/2026-12-21-{NOTES[name]}.md"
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
    """{experiment: [recomputed numbers, signed]} from the passing lines of the
    bundle check's output (`ok  NAME: published P, recomputed R`)."""
    values = {}
    if not path:
        return values
    for line in Path(path).read_text().splitlines():
        match = re.match(r"ok\s+(\S+) .*: published .*, recomputed (.*)$", line)
        if not match:
            continue
        found = [float(m.group().replace(",", "")) for m in NUMBER.finditer(match.group(2))]
        for exp in re.findall(r"\d{4}", match.group(1)):
            values.setdefault(exp, []).extend(found)
    return values


def signed_numbers(text):
    """The numbers of `text` as printed: (token, negative, percent), in the
    order of `numbers_in`."""
    text = re.sub(r"(?m)^#+ .*$", " ", text)
    text = re.sub(r"Sections? \d(\.\d)?( (to|and) \d(\.\d)?)?", " ", text)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"\[[A-Z][^\]]*\d{4}[^\]]*\]", " ", text)
    out = []
    for m in NUMBER.finditer(text):
        raw = m.group()
        negative = raw.startswith("-") or text[max(0, m.start() - 1):m.start()] in ("\u2212",)
        out.append((normalise(raw), negative, text[m.end():m.end() + 1] == "%"))
    return out


def recomputed(number, negative, percent, pool):
    digits = len(number.partition(".")[2])
    want = abs(float(number))
    for v in pool:
        candidates = [v] + ([100.0 * v] if percent and abs(v) <= 1.0 else [])
        for c in candidates:
            if negative and c >= 0:
                continue
            if round(abs(c), digits) == want:
                return True
    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle-check")
    parser.add_argument("--list", action="store_true", help="list the numbers checked against text only")
    args = parser.parse_args()
    draft = (HERE / "draft.md").read_text()
    covered = bundle_values(args.bundle_check)
    cache, missing, checked, confirmed, text_only_covered = {}, [], 0, 0, []
    for text, comments in groups(draft):
        printed = [x for x in signed_numbers(text) if x[0] not in IGNORED]
        wanted = [x[0] for x in printed]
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
        cited = names & BUNDLE_COVERED
        bundle_pool = [v for n in cited for v in covered.get(n, [])]
        for number, negative, percent in printed:
            checked += 1
            if bundle_pool and recomputed(number, negative, percent, bundle_pool):
                confirmed += 1
            elif cited:
                text_only_covered.append((number, sorted(cited), text.strip()[:50]))
            if number not in pool:
                missing.append((text.strip()[:60], f"{number} not in {sorted(names) or 'no source'}"))
    for where, what in missing:
        print(f"MISSING  {what}  [{where!r}]")
    if args.list:
        for number, cited, where in text_only_covered:
            print(f"TEXT     {number}  {cited}  [{where!r}]")
    print(f"{checked} numbers checked, {len(missing)} not found in their sources; "
          f"{confirmed} also equal to a value the bundle check recomputed; "
          f"{len(text_only_covered)} more cite a covered experiment but match no recomputed value; "
          f"{checked - confirmed - len(text_only_covered)} cite no covered experiment (text only)")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
