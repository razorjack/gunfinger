"""Build the CLI and a standalone package, without running either."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib
from scratch import scratch, target

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def packages(path):
    with path.open("rb") as lock:
        return {(p["name"], p["version"], p.get("source"), p.get("checksum"))
                for p in tomllib.load(lock)["package"]}


def main(directory):
    if directory.is_relative_to(ROOT):
        raise ValueError("use fresh scratch outside the checkout")
    directory.mkdir(mode=0o700)
    (directory / "src").mkdir()
    shutil.copyfile(HERE / "main.rs", directory / "src/main.rs")
    core = ROOT / "crates/gunfinger-core"
    (directory / "Cargo.toml").write_text(f"""[package]
name = "probe218"
version = "0.0.0"
edition = "2024"
publish = false

[workspace]

[dependencies]
gunfinger-core = {{ path = {json.dumps(str(core))} }}
""")
    lock = directory / "Cargo.lock"
    shutil.copyfile(ROOT / "Cargo.lock", lock)
    # Prune unrelated workspace packages and add only the probe itself.
    subprocess.run(["cargo", "tree", "--offline"], cwd=directory, check=True)
    if packages(lock) - packages(ROOT / "Cargo.lock") != {("probe218", "0.0.0", None, None)}:
        raise ValueError("unexpected dependency")
    build = ["cargo", "build", "--release", "--offline", "--locked"]
    subprocess.run(build + ["-p", "gunfinger", "--no-default-features"], cwd=ROOT, check=True)
    subprocess.run(build, cwd=directory, check=True)


if __name__ == "__main__":
    target()
    for tool in ("cargo", "rustc"):
        program = shutil.which(tool)
        if not program or Path(program).resolve().name == "rustup":
            sys.exit("put a single installed toolchain bin first on PATH")
    os.environ["RUSTC"] = shutil.which("rustc")
    main(scratch(sys.argv[1]))
