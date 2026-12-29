#!/bin/sh
# From the repository root, with an absolute, private scratch directory.
set -eu
umask 077
export CARGO_NET_OFFLINE=true PYTHONDONTWRITEBYTECODE=1
client=docs/research/library-resources
out=$1
case "$out" in /*) ;; *) exit 2 ;; esac
export TMPDIR="$out" CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$out/target}"
case $2 in
check)
    mkdir "$out"
    rustfmt --edition 2024 --check --config skip_children=true "$client"/*.rs "$client"/src/*.rs
    python3 "$client/prepare.py" "$out/src" >"$out/sources.sha"
    for mode in reference trial; do
        set -- --locked --offline --release --manifest-path "$out/src/$mode/$client/Cargo.toml"
        if test "$mode" = trial; then set -- "$@" --features controlled; fi
        cargo build "$@"
        cp "$CARGO_TARGET_DIR/release/library-resources" "$out/$mode-bin"
        cargo clippy "$@" --all-targets -- -D warnings
        if test "$mode" = trial; then cargo test "$@" -- --test-threads=1; fi
    done
    python3 "$client/prepare.py" "$out/src" --verify | cmp - "$out/sources.sha"
    python3 "$client/digests.py" "$out" >"$out/binaries.sha"
    ;;
capture)
    python3 "$client/digests.py" "$out" | cmp - "$out/binaries.sha"
    python3 "$client/prepare.py" "$out/src" --verify | cmp - "$out/sources.sha"
    run=$out/$3
    mkdir "$run"
    for mode in reference one three stress; do
        bin=trial
        if test "$mode" = reference; then bin=reference; fi
        "$out/$bin-bin" "$mode" >"$run/$mode" 2>"$run/$mode.log" || {
            code=$?
            echo "$mode exit=$code"
            exit "$code"
        }
        echo "$mode exit=0"
    done
    python3 "$client/audit.py" "$run" >"$run/summary"
    python3 "$client/audit.py" "$run" fault
    code=0
    python3 "$client/audit.py" "$run" reject 2>"$run/rejection" || code=$?
    echo "negative exit=$code"
    test "$code" = 1
    grep -qx 'ValueError: ordered capture differs' "$run/rejection"
    cat "$run/summary"
    ;;
*) exit 2 ;;
esac
