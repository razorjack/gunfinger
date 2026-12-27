# Replaying 1400

Use a checkout at the registration commit on Linux or macOS with
Python 3.11+, Rust from the project toolchain, FFmpeg and FFprobe on
PATH and the locked crates cached offline. Set `S` to an absolute,
private, empty scratch directory (mode 0700) outside the checkout. Use [scratch.py](scratch.py) through the two scripts. Run from the
root. Set CARGO_HOME and RUSTUP_HOME to the available offline caches
before changing HOME. Use a private temporary directory.

```sh
umask 077
export PROBE_SCRATCH="$S"
# Put the bin directory of one installed Rust toolchain first on PATH.
export HOME="$S/home" TMPDIR="$S/tmp" CARGO_TARGET_DIR="$S/target"
mkdir "$HOME" "$TMPDIR"
export CARGO_NET_OFFLINE=true CARGO_BUILD_JOBS=8
p=docs/research/libgunfinger-probe
python3 -EsB "$p/compare.py" test
python3 -EsB "$p/build.py" "$S/client"
python3 -EsB "$p/compare.py" run "$S/first"
python3 -EsB "$p/compare.py" run "$S/repeat"
cmp "$S/first/rows" "$S/repeat/rows"
python3 -EsB "$p/compare.py" check "$S/first"
```

[build.py](build.py) copies [main.rs](main.rs) into its own package
with only a local path dependency. It derives a lock from the root lock,
checks the resolved package versions, sources and checksums, then builds
both executables locked and offline. [compare.py](compare.py) launches
fresh processes with an explicit empty config, private cache, store and
library. Each run needs a new directory. Keep rows and JSON for `check`.
The two WAV copies and the mix are generated noise. The synthetic source
timestamp is a placeholder for an in-memory build, never a cache key.
The independent client uses current public functions, with orchestration
that would otherwise have to be copied from the CLI.
