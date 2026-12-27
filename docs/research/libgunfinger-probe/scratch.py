"""Constrain the recipe to a single private scratch directory."""
import os
from pathlib import Path


def scratch(path):
    root = Path(os.environ["PROBE_SCRATCH"]).resolve(strict=True)
    checkout = Path(__file__).resolve().parents[3]
    if (root.is_relative_to(checkout) or root.stat().st_mode & 0o077
            or root.stat().st_uid != os.getuid()):
        raise ValueError("use a private directory outside the checkout")
    path = Path(path).resolve()
    if path.parent != root:
        raise ValueError("expected a direct child of PROBE_SCRATCH")
    return path


def target():
    path = scratch(os.environ["CARGO_TARGET_DIR"])
    if path.name != "target" or not Path(os.environ["CARGO_TARGET_DIR"]).is_absolute():
        raise ValueError("set CARGO_TARGET_DIR to the absolute scratch target")
    return path
