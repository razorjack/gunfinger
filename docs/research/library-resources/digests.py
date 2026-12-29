"""Pin both release binaries between construction and capture."""
from hashlib import sha256
from pathlib import Path
import sys

out = Path(sys.argv[1])
for name in ("reference-bin", "trial-bin"):
    print(sha256((out / name).read_bytes()).hexdigest(), name)
