"""Check the release collector with synthetic executable headers."""

from io import BytesIO
from pathlib import Path
import runpy
import tarfile
import tempfile
import unittest

package = runpy.run_path(str(Path(__file__).with_name("package-cli.py")))
HEADERS = {
    "aarch64-apple-darwin": bytes.fromhex("cffaedfe 0c000001"),
    "x86_64-apple-darwin": bytes.fromhex("cffaedfe 07000001"),
    "aarch64-unknown-linux-gnu": bytes.fromhex("7f454c46 0201") + bytes(12) + b"\xb7\0",
    "x86_64-unknown-linux-gnu": bytes.fromhex("7f454c46 0201") + bytes(12) + b"\x3e\0",
}


class Archives(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.inputs = Path(tmp.name) / "packages"
        self.output = Path(tmp.name) / "release"
        for target, header in HEADERS.items():
            self.write(target, header)

    def write(self, target, header, extra=False):
        folder = self.inputs / target
        folder.mkdir(parents=True, exist_ok=True)
        archive = folder / f"gunfinger-1.2.3-{target}.tar.gz"
        with tarfile.open(archive, "w:gz") as tar:
            info = tarfile.TarInfo("gunfinger")
            info.size = len(header)
            info.mode = 0o755
            tar.addfile(info, BytesIO(header))
            if extra:
                tar.addfile(tarfile.TarInfo("unexpected"))
        (folder / "SHA256SUMS").write_text(package["checksum"](archive))

    def collect(self):
        package["collect"](self.inputs, "1.2.3", self.output)

    def test_exactly_four_archives_and_their_checksums(self):
        self.collect()
        files = sorted(self.output.glob("*.tar.gz"))
        self.assertEqual(len(files), 4)
        lines = (self.output / "SHA256SUMS").read_text().splitlines(True)
        self.assertCountEqual(lines, map(package["checksum"], files))

    def test_missing_manifest(self):
        next(self.inputs.glob("*/SHA256SUMS")).unlink()
        with self.assertRaisesRegex(SystemExit, "unexpected contents"):
            self.collect()

    def test_corruption(self):
        next(self.inputs.glob("*/*.tar.gz")).write_bytes(b"broken")
        with self.assertRaisesRegex(SystemExit, "checksum mismatch"):
            self.collect()

    def test_wrong_cpu(self):
        self.write("x86_64-apple-darwin", HEADERS["aarch64-apple-darwin"])
        with self.assertRaisesRegex(SystemExit, "expected target x86_64"):
            self.collect()

    def test_unexpected_member(self):
        target = "x86_64-unknown-linux-gnu"
        self.write(target, HEADERS[target], extra=True)
        with self.assertRaisesRegex(SystemExit, "expected only gunfinger"):
            self.collect()


if __name__ == "__main__":
    unittest.main()
