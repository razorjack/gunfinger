"""Recreate (or verify) two standalone clients from just the pinned sources."""
import hashlib
from pathlib import Path
import subprocess
import sys

from instrument import instrument

BASE = "85d468e4e719d1c6bc1d299a4221a5c1b63c0586"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CORE = "crates/gunfinger-core"
CLIENT = "docs/research/library-resources"
PRIOR = "docs/research/index-updates"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def read(path):
    return git("show", f"{BASE}:{path}").decode()


def sources():
    names = git("ls-tree", "-r", "--name-only", BASE, CORE + "/src", CORE + "/Cargo.toml",
                "docs/research/id-watcher/src/fixtures.rs", "docs/research/old-evidence/src/main.rs")
    common = {p: read(p) for p in names.decode().splitlines()}
    common["Cargo.toml"] = read("Cargo.toml").replace(', "crates/gunfinger", "crates/gunfinger-eval"', '')
    for name in ("Cargo.toml", "Cargo.lock"):
        common[f"{CLIENT}/{name}"] = read(f"{PRIOR}/{name}").replace(
            '"index-updates"', '"library-resources"')
    common[f"{CLIENT}/Cargo.toml"] += "\n[features]\ncontrolled = []\n"
    for path in sorted((HERE / "src").glob("*.rs")):
        common[f"{CLIENT}/src/{path.name}"] = path.read_text()
    trial = common.copy()
    trial[f"{CLIENT}/src/update.rs"] = read(f"{PRIOR}/src/update.rs")
    trial[f"{CORE}/src/index.rs"] += read(f"{PRIOR}/adapter.rs").split("// Observe")[0]
    trial[f"{CORE}/src/index.rs"] += (HERE / "copy.rs").read_text()
    trial[f"{CORE}/src/lib.rs"] += "\npub mod control;\n"
    trial[f"{CORE}/src/control.rs"] = (HERE / "control.rs").read_text()
    instrument(trial, CORE + "/src/", CLIENT + "/src/update.rs")
    for tree, files in [("reference", common), ("trial", trial)]:
        for name, body in files.items():
            yield f"{tree}/{name}", body.encode()


def prepare(dest, verify):
    expected = dict(sources())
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
            raise ValueError("source changed")
        print(hashlib.sha256(data).hexdigest(), name)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), sys.argv[2:] == ["--verify"])
