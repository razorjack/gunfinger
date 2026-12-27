"""Create a disposable source tree or verify it against the pinned core."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

BASE = "ab21f06d623988c878e6eda185a9f25d304195b5"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CORE = "crates/gunfinger-core"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def sources():
    manifest = git("show", BASE + ":Cargo.toml")
    yield "Cargo.toml", manifest.replace(b', "crates/gunfinger", "crates/gunfinger-eval"', b"")
    names = git("ls-tree", "-r", "--name-only", BASE, CORE + "/src", CORE + "/Cargo.toml",
                "docs/research/id-watcher/src/fixtures.rs", "docs/research/old-evidence/src/main.rs",
                "docs/research/id-watcher/verify.py", "docs/research/id-watcher/tables.py",
                "docs/research/id-watcher/test_verify.py", "docs/research/id-watcher/test_tables.py",
                "docs/research/old-evidence/check.py", "docs/research/old-evidence/accept.py",
                "docs/research/old-evidence/test_check.py")
    for path in names.decode().splitlines():
        content = git("show", BASE + ":" + path)
        if path == CORE + "/src/index.rs":
            for i, method in enumerate(("postings", "scanned_postings", "postings_for_asset")):
                signature = f"    pub fn {method}(".encode()
                if content.count(signature) != 1:
                    raise ValueError("unexpected index accessor")
                at = content.index(b"\n", content.index(signature)) + 1
                content = content[:at] + f"        visits::count(hash, {i});\n".encode() + content[at:]
            content += (HERE / "adapter.rs").read_bytes()
        yield path, content
    for path in [HERE / "Cargo.toml", HERE / "Cargo.lock", HERE / "audit.py",
                 HERE / "test_audit.py", *sorted((HERE / "src").glob("*.rs"))]:
        yield str(path.relative_to(ROOT)), path.read_bytes()


def prepare(dest, verify):
    if not verify:
        dest.mkdir()
    expected = dict(sources())
    if not verify:
        for name, contents in expected.items():
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(contents)
    if {str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file()} != expected.keys():
        raise ValueError("unexpected source inventory")
    for name, contents in expected.items():
        if contents != (dest / name).read_bytes():
            raise ValueError("unexpected source change")
        print(sha256(contents).hexdigest(), name)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), sys.argv[2:] == ["--verify"])
