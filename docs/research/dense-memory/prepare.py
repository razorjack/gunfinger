"""Reconstruct the clean and measured trees from Git plus this client."""
import hashlib
from pathlib import Path
import subprocess
import sys

from instrument import instrument

BASE = "c535665fd180d5c29fcf5358022eb73ffb24cf83"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CORE = "crates/gunfinger-core"
PRIOR = "docs/research/index-updates"
CLIENT = "docs/research/dense-memory"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode()


def read(name):
    return git("show", f"{BASE}:{name}")


def trees():
    paths = git("ls-tree", "-r", "--name-only", BASE, CORE + "/src", CORE + "/Cargo.toml")
    clean = {p: read(p) for p in paths.splitlines()}
    for name in ("Cargo.toml", "Cargo.lock", "crates/gunfinger/Cargo.toml",
                 "crates/gunfinger-eval/Cargo.toml"):
        clean[name] = read(name)
    for name in ("gunfinger", "gunfinger-eval"):
        clean[f"crates/{name}/src/main.rs"] = "fn main() {}\n"
    clean["clippy.toml"] = read("clippy.toml")
    for name in ("Cargo.toml", "Cargo.lock"):
        clean[f"{CLIENT}/{name}"] = read(f"{PRIOR}/{name}").replace(
            '"index-updates"', '"dense-memory"')
    clean[f"{CLIENT}/Cargo.toml"] += "\n[features]\nmeasured = []\n"
    for name in ("main.rs", "fixtures.rs"):
        clean[f"{CLIENT}/src/{name}"] = (HERE / name).read_text()
    trial = clean.copy()
    src = CORE + "/src/"
    trial[src + "lib.rs"] += "\npub mod meter;\n"
    trial[src + "meter.rs"] = (HERE / "meter.rs").read_text()
    instrument(trial, src)
    for name in trial:
        if name.endswith(".rs") and trial[name] != clean.get(name):
            trial[name] = subprocess.check_output(
                ["rustfmt", "--edition", "2024", "--config", "skip_children=true"],
                input=trial[name].encode(), cwd=ROOT).decode()
    for tree, files in [("clean", clean), ("trial", trial)]:
        for name, body in files.items():
            yield f"{tree}/{name}", body.encode()


def prepare(dest, verify):
    expected = dict(trees())
    if not verify:
        dest.mkdir()
        for name, data in expected.items():
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    if {str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file()} != expected.keys():
        raise ValueError("unexpected source inventory")
    for name, data in sorted(expected.items()):
        if (dest / name).read_bytes() != data:
            raise ValueError(f"source changed in {name}")
        print(hashlib.sha256(data).hexdigest(), name)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), sys.argv[2:] == ["--verify"])
