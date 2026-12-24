#!/usr/bin/env python3
"""Build a native CLI archive, or check all four before drafting a release."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile

from analysis.space import require_space


TARGETS = (
    "aarch64-apple-darwin",
    "x86_64-apple-darwin",
    "aarch64-unknown-linux-gnu",
    "x86_64-unknown-linux-gnu",
)


def version():
    metadata = subprocess.check_output(
        ["cargo", "metadata", "--locked", "--no-deps", "--format-version=1"]
    )
    packages = json.loads(metadata)["packages"]
    number = next(p["version"] for p in packages if p["name"] == "gunfinger")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", number):
        raise SystemExit(f"expected a stable CLI version, got {number}")
    return number


def checksum(archive):
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    return f"{digest}  {archive.name}\n"


def check_archive(archive, target):
    with tarfile.open(archive, "r:gz") as tar:
        members = tar.getmembers()
        if len(members) != 1 or members[0].name != "gunfinger":
            raise SystemExit(f"{archive}: expected only gunfinger")
        binary = members[0]
        if not binary.isfile() or binary.mode != 0o755 or not binary.size:
            raise SystemExit(f"{archive}: expected an executable file")
        with tar.extractfile(binary) as stream:
            header = stream.read(20)
        # 64-bit little-endian Mach-O cputype or ELF e_machine.
        arm = target.startswith("aarch64")
        if target.endswith("darwin"):
            magic = b"\xcf\xfa\xed\xfe"
            cpu = int.from_bytes(header[4:8], "little")
            expected = 0x0100000C if arm else 0x01000007
        else:
            magic = b"\x7fELF\x02\x01"
            cpu = int.from_bytes(header[18:20], "little")
            expected = 183 if arm else 62
        if not header.startswith(magic) or cpu != expected:
            raise SystemExit(f"{archive}: expected target {target}")


def package(target, number, output):
    host = subprocess.check_output(["rustc", "-vV"], text=True).splitlines()
    if f"host: {target}" not in host:
        raise SystemExit(f"run on a native {target} host")
    require_space(tempfile.gettempdir(), 2 * 2**30)
    require_space(output, 100 * 2**20)
    with tempfile.TemporaryDirectory() as tmp:
        build = Path(tmp) / "build"
        # Panic locations can contain absolute source paths even after stripping.
        cargo_home = os.environ.get("CARGO_HOME", Path.home() / ".cargo")
        flags = [
            f"--remap-path-prefix={Path.cwd()}=/src",
            f"--remap-path-prefix={cargo_home}=/cargo",
            f"--remap-path-prefix={build}=/build",
        ]
        subprocess.run(
            [
                "cargo", "build", "--release", "--locked", "-p", "gunfinger",
                "--bin", "gunfinger", "--target", target, "--target-dir", build,
            ],
            env=dict(
                os.environ,
                CARGO_PROFILE_RELEASE_DEBUG="false",
                CARGO_PROFILE_RELEASE_STRIP="symbols",
                CARGO_ENCODED_RUSTFLAGS="\x1f".join(flags),
            ),
            check=True,
        )
        binary = build / target / "release" / "gunfinger"
        archive = Path(tmp) / f"gunfinger-{number}-{target}.tar.gz"
        with tarfile.open(archive, "w:gz") as tar, binary.open("rb") as stream:
            info = tarfile.TarInfo("gunfinger")
            info.size = binary.stat().st_size
            info.mode = 0o755
            tar.addfile(info, stream)
        check_archive(archive, target)
        home = Path(tmp) / "test home"
        home.mkdir()
        with tarfile.open(archive) as tar:
            tar.extractall(home, filter="data")
        cli = home / "gunfinger"
        env = {"HOME": str(home), "PATH": os.environ["PATH"]}
        actual = subprocess.check_output([cli, "--version"], env=env, text=True)
        if actual.strip() != f"gunfinger {number}":
            raise SystemExit(f"wrong CLI version: {actual}")
        subprocess.run(
            [cli, "identify", "--help"], env=env, check=True, stdout=subprocess.DEVNULL
        )
        output.mkdir(parents=True)
        shutil.copyfile(archive, output / archive.name)
        (output / "SHA256SUMS").write_text(checksum(archive))


def collect(inputs, number, output):
    if set(inputs.iterdir()) != {inputs / target for target in TARGETS}:
        raise SystemExit("expected one directory per target")
    archives = []
    sums = []
    for target in TARGETS:
        folder = inputs / target
        archive = folder / f"gunfinger-{number}-{target}.tar.gz"
        manifest = folder / "SHA256SUMS"
        if set(folder.iterdir()) != {archive, manifest} or any(
            p.is_symlink() or not p.is_file() for p in (archive, manifest)
        ):
            raise SystemExit(f"unexpected contents in {folder}")
        line = checksum(archive)
        if manifest.read_text() != line:
            raise SystemExit(f"{archive}: checksum mismatch")
        check_archive(archive, target)
        archives.append(archive)
        sums.append(line)
    output.mkdir(parents=True)
    for archive in archives:
        shutil.copyfile(archive, output / archive.name)
    (output / "SHA256SUMS").write_text("".join(sums))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", help="require the CLI version to match vX.Y.Z")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--target", choices=TARGETS)
    action.add_argument("--collect", type=Path)
    parser.add_argument("output", type=Path, help="a new directory")
    args = parser.parse_args()
    release = version()
    if args.tag is not None and args.tag != f"v{release}":
        parser.error(f"expected v{release}")
    if args.target:
        package(args.target, release, args.output)
    else:
        collect(args.collect, release, args.output)
