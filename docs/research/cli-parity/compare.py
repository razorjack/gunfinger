"""Differential checks for two trusted release CLIs, using one set of new inputs."""
import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from checks import assess, require


@dataclass(frozen=True)
class Case:
    name: str
    audio: str = "mix"
    mode: str = "gaps"
    exclude: bool = False
    extra: tuple = ()
    jobs: int = 1

    @property
    def start(self):
        return 3 if self.audio in ("mix", "short") else 0

    def arguments(self):
        args = ["identify", self.audio + ".wav", "--library", "files",
                "--save-dir", "state/reports", "--format", "json"]
        if self.start:
            args.extend(["--start", str(self.start)])
        if self.mode != "both":
            args.extend(["--playback", self.mode])
        if self.exclude:
            args.extend(["--exclude-from", "omit"])
        return args + list(self.extra)


CASES = (
    Case("covered"),
    Case("reuse", jobs=2),
    Case("warm", extra=("--again",), jobs=2),
    Case("stale"),
    Case("open", exclude=True),
    Case("turn", mode="turntable", exclude=True),
    Case("key", mode="key-lock", exclude=True),
    Case("combined", mode="both", exclude=True),
    Case("single", mode="both", exclude=True, extra=("--single-pass",)),
    Case("all", mode="both"),
    Case("short", "short", "turntable"),
    Case("shift", "short", "turntable", extra=("--window-rule", "shifted")),
    Case("plain", "blend", "turntable"),
    Case("mask", "blend", "turntable", extra=("--under",), jobs=2),
    Case("negative", "absent", "both"),
)
COMMANDS = ["index", *(case.name for case in CASES), "show", "invalid", "missing"]


def environment(root):
    env = {key: str(root / "state" / key)
           for key in ("HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME")}
    env.update(TMPDIR=str(root / "state"), LC_ALL="C", NO_COLOR="1", OPENBLAS_NUM_THREADS="1",
               OMP_NUM_THREADS="1", PATH=str(root / "bin"))
    return env


def fresh(path):
    parent = path.parent.resolve(strict=True)
    if (not path.is_absolute() or path.name in ("", "..") or
            parent.stat().st_uid != os.getuid() or parent.stat().st_mode & 0o077):
        raise ValueError("use an absolute new directory under private scratch")
    root = parent / path.name
    root.mkdir(mode=0o700)
    root = root / "inputs"
    root.mkdir()
    (root / "bin").mkdir()
    for tool in ("ffmpeg", "ffprobe"):
        program = shutil.which(tool)
        if not program or not Path(program).is_absolute():
            raise ValueError(f"put {tool} on an absolute PATH")
        (root / "bin" / tool).symlink_to(program)
    (root / "empty.toml").touch(exist_ok=False)
    (root / "omit").write_text("cover.wav\n")
    return root


def capture(root, command, args):
    result = subprocess.run(["gunfinger", *args], executable=command, cwd=root,
                            stdin=subprocess.DEVNULL, capture_output=True,
                            env=environment(root), timeout=120)
    return dict(code=result.returncode, out=result.stdout.decode(), err=result.stderr.decode())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def snapshot(root):
    files = [root / name for name in ("mix.wav", "short.wav", "blend.wav", "absent.wav",
                                       "omit", "empty.toml")]
    require(set(root.iterdir()) == {*files, root / "bin", root / "files"}, "unexpected files")
    for folder in ("bin", "files"):
        require(not (root / folder).is_symlink(), "replaced directory")
    files.extend(sorted((root / "files").iterdir()))
    result = {"tools": {p.name: str(p.readlink()) for p in (root / "bin").iterdir()}}
    for path in files:
        require(path.is_file() and not path.is_symlink(), "invalid fixture")
        stat = path.stat()
        result[str(path.relative_to(root))] = dict(
            size=stat.st_size, modified_nanos=stat.st_mtime_ns,
            digest=digest(path))
    return result


def save(root, evidence):
    path = root.parent / "partial"
    path.write_text(json.dumps(evidence, indent=2))
    path.replace(root.parent / "evidence.json")


def side(root, command, label, evidence):
    (root / "state").mkdir()
    results = evidence[label] = {}

    def cli(name, args, jobs=1):
        evidence["phase"] = f"{label} {name}"
        save(root, evidence)
        row = capture(root, command, ["--config", "empty.toml", "--peaks-dir", "state/store",
                                      "--verbose", "--jobs", str(jobs), *args])
        results[name] = row
        save(root, evidence)
        return row

    cli("index", ["index", "files"])
    for case in CASES:
        path = root / "state/reports" / (case.audio + ".json")
        if case.name == "stale":
            evidence["phase"] = f"{label} invalidate stamp"
            save(root, evidence)
            report = json.loads(path.read_bytes())
            report["query"]["source"]["modified_nanos"] -= 1
            path.write_text(json.dumps(report))
        # Hold the old inode so an atomic replacement cannot reuse its number.
        old = path.open("rb") if path.exists() else None
        try:
            row = cli(case.name, case.arguments(), case.jobs)
            if path.is_file():
                row["saved"] = path.read_bytes().decode()
                row["replaced"] = old is None or not os.path.samestat(
                    os.fstat(old.fileno()), path.stat())
        finally:
            if old:
                old.close()
    cli("show", ["show", "state/reports/mix.json"])
    cli("invalid", ["identify", "mix.wav", "--library", "files",
                    "--single-pass", "--window-rule", "shifted"])
    cli("missing", ["identify", "missing.wav", "--library", "files",
                    "--save-dir", "state/reports"])
    require(not (root / "state/reports/missing.json").exists(), "saved failed query")
    (root / "state").rename(root.parent / label)
    require(snapshot(root) == evidence["inputs"], "changed inputs")


# Match only the elapsed fields of known progress lines, even in a path
# containing text like "in 1.0 s". Keep durations of searched audio intact.
ELAPSED = re.compile(
    r"^(built the index|(?:loaded the saved index|saved the index to) .+\.index|"
    r"index: \d+ assets \(\d+ excluded\), \d+ postings, \d+\.\d MB, ready|"
    r"matched the gaps against themselves|searched under \d+ confident tracks) in \d+\.\d s$",
    re.MULTILINE,
)
SEARCH = re.compile(r"^(searched [\d:]+ of audio) in \d+\.\d s \(decoding \d+\.\d s\)$", re.MULTILINE)
INDEX = re.compile(r"^done in \d+\.\d s(?=: \d+ extracted,)", re.MULTILINE)


def comparable(row):
    err = ELAPSED.sub(r"\1 in TIME", row["err"])
    err = SEARCH.sub(r"\1 in TIME (decoding TIME)", err)
    return dict(row, err=INDEX.sub("done in TIME", err))


def compare(left, right):
    require(list(left) == list(right) == COMMANDS, "missing or extra command")
    for name in COMMANDS:
        require(comparable(left[name]) == comparable(right[name]), f"{name}: CLI difference")


FIXTURES = {"mix.wav", "short.wav", "blend.wav", "absent.wav", "omit", "empty.toml",
            "files/a.wav", "files/b.wav", "files/cover.wav", "files/locked.wav",
            "files/loud.wav", "files/quiet.wav"}


def provenance(evidence):
    binaries = evidence.get("binaries", {})
    require(set(binaries) == {"fixture", "baseline", "candidate"}, "binary inventory")
    inputs = evidence.get("inputs", {})
    require(set(inputs) == FIXTURES | {"tools"}, "input inventory")
    require(set(inputs["tools"]) == {"ffmpeg", "ffprobe"} and
            all(Path(path).is_absolute() for path in inputs["tools"].values()), "decoder paths")
    hashes = list(binaries.values())
    for name in FIXTURES:
        stamp = inputs[name]
        require(isinstance(stamp.get("modified_nanos"), int) and
                isinstance(stamp.get("size"), int) and
                (stamp["size"] == 0 if name == "empty.toml" else stamp["size"] > 0),
                "input stamp")
        hashes.append(stamp.get("digest", ""))
    require(all(re.fullmatch("[0-9a-f]{64}", h) for h in hashes), "invalid digest")
    require(evidence["core"].get("err") == "", "missing or unexpected core diagnostics")


def check(evidence):
    require(evidence.get("phase") == "complete", "incomplete capture")
    provenance(evidence)
    left, right = evidence["baseline"], evidence["candidate"]
    compare(left, right)
    require(evidence["core"]["code"] == 0, "core observation failed")
    for name in ("baseline", "candidate"):
        rows = evidence[name]
        require(rows["index"]["code"] == 0 and "6 extracted" in rows["index"]["err"], "index")
        require(rows["show"]["code"] == 0 and all(
            token in rows["show"]["out"] for token in ("Burst Alpha", "Burst Beta", "titles disagree")),
            "show copy titles")
        for key, code, message in (("invalid", 2, "--single-pass"), ("missing", 1, "cannot read")):
            row = rows[key]
            require(row["code"] == code and message in row["err"] and not row["out"], key)
        assess(CASES, rows, evidence)
    print(f"{len(COMMANDS)} identical commands, {len(CASES)} report checks per CLI")


def run(args):
    root = fresh(args.output)
    programs = {key: getattr(args, key).resolve(strict=True)
                for key in ("fixture", "baseline", "candidate")}
    evidence = dict(root=str(root), phase="fixture",
                    binaries={key: digest(path) for key, path in programs.items()})
    save(root, evidence)
    (root / "state").mkdir()
    evidence["core"] = capture(root, programs["fixture"], [])
    save(root, evidence)
    require(evidence["core"]["code"] == 0, "core observation failed")
    (root / "state").rmdir()
    evidence["inputs"] = snapshot(root)
    for label in ("baseline", "candidate"):
        side(root, programs[label], label, evidence)
        require(digest(programs[label]) == evidence["binaries"][label], "changed executable")
    evidence["phase"] = "complete"
    save(root, evidence)
    check(evidence)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(allow_abbrev=False)
    commands = parser.add_subparsers(required=True)
    launch = commands.add_parser("run")
    for field in ("fixture", "baseline", "candidate", "output"):
        launch.add_argument(field, type=Path)
    replay = commands.add_parser("check")
    replay.add_argument("file", type=Path)
    arguments = parser.parse_args()
    if hasattr(arguments, "file"):
        check(json.loads(arguments.file.read_bytes()))
    else:
        run(arguments)
