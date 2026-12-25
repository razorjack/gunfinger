#!/bin/sh
# Offline checks with generated fixtures. Keep scripts/check.sh for the full suite.
set -eu
cd "$(dirname "$0")/.."
if [ "$#" -ne 0 ]; then
    echo "Usage: scripts/check-public.sh (no arguments). For private checks run scripts/check.sh." >&2
    exit 2
fi

export CARGO_NET_OFFLINE=true
python3 -IB -c 'import sys; sys.version_info >= (3, 11) or sys.exit("Python 3.11 or newer is required")'
python3 -IB scripts/analysis/space.py 5 "${CARGO_TARGET_DIR:-target}"
ffmpeg -version >/dev/null
ffprobe -version >/dev/null
node -e 'const [major, minor] = process.versions.node.split(".").map(Number);
if (major < 22 || (major === 22 && minor < 7)) {
  console.error("Node 22.7 or newer is required"); process.exit(1);
}'

echo "Public fixtures only. The original shared plans, title credit and authored cases require scripts/check.sh."
cargo fmt --all --check
cargo clippy --locked --workspace --all-targets --no-default-features -- -D warnings
cargo clippy --locked -p gunfinger-core -p gunfinger-eval --all-targets \
    --no-default-features --features gunfinger-eval/search-profile -- -D warnings

# Some audio tests return early if FFmpeg cannot create their fixtures.
# Show those diagnostics even when the Rust test runner reports success.
log=$(mktemp "${TMPDIR:-/tmp}/gunfinger-tests.XXXXXX")
trap 'rm -f "$log"' EXIT
if ! cargo test --locked --workspace --no-default-features -- --nocapture >"$log" 2>&1; then
    cat "$log" >&2
    exit 1
fi
cat "$log"
if grep -Ei 'skipped: ffmpeg|skipping .*test: .ffmpeg|[1-9][0-9]* ignored' "$log"; then
    echo "Incomplete Rust suite. Check FFmpeg and the tests listed above." >&2
    exit 1
fi

node --test crates/gunfinger-eval/src/audition/web/tests/*.test.mjs
cd scripts/analysis
python3 -ESB -m unittest -v test_reproduce_public test_unmixdb_window \
    test_public_rescues test_fixed_hit_replay
