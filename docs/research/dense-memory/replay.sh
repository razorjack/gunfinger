#!/bin/bash
set -euo pipefail
umask 077
ulimit -c 0
ulimit -v 8388608
export CARGO_NET_OFFLINE=true PYTHONDONTWRITEBYTECODE=1
client=docs/research/dense-memory
out=$1
[[ "$out" == /* ]]
export TMPDIR="$out" CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$out/target}"
check_sources() {
    python3 "$client/prepare.py" "$out/src" --verify | cmp - "$out/sources.sha"
    sha256sum --quiet -c "$out/method.sha"
}
case "$2" in
check)
    mkdir "$out"
    rustc --version
    rustfmt --edition 2024 --check "$client"/*.rs
    sha256sum "$client"/*.rs "$client"/*.py "$client"/replay.sh >"$out/method.sha"
    python3 "$client/prepare.py" "$out/src" >"$out/sources.sha"
    target=$CARGO_TARGET_DIR
    for tree in trial clean; do
        if [[ "$tree" == clean ]]; then export CARGO_TARGET_DIR="$target/clean"; fi
        core=(--manifest-path "$out/src/$tree/Cargo.toml" --locked --offline --release -p gunfinger-core --lib)
        cargo clippy "${core[@]}" -- -D warnings
        args=(--manifest-path "$out/src/$tree/$client/Cargo.toml" --locked --offline --release)
        if [[ "$tree" == trial ]]; then
            args+=(--features measured)
            cargo test "${core[@]}" -- meter::tests parallel::refusal_tests --test-threads=1
        fi
        cargo clippy "${args[@]}" --all-targets -- -D warnings
        cargo build "${args[@]}"
        cp "$CARGO_TARGET_DIR/release/dense-memory" "$out/$tree-bin"
    done
    check_sources
    sha256sum "$out/"*-bin >"$out/binaries.sha"
    ;;
capture)
    check_sources
    sha256sum --quiet -c "$out/binaries.sha"
    run="$out/$3"
    mkdir "$run"
    for arm in native budget clean; do
        for jobs in 1 3; do
            bin=trial
            if [[ "$arm" == clean ]]; then bin=clean; fi
            stem="$run/$arm$jobs"
            /usr/bin/time -v -o "$stem.time" timeout 300 "$out/$bin-bin" "$jobs" "$arm" >"$stem.answer" 2>"$stem.events"
            echo "$arm $jobs exit=0"
            python3 "$client/audit.py" "$run" "$arm$jobs" >"$stem.summary"
        done
    done
    python3 "$client/audit.py" "$run" verify
    sha256sum "$run"/* >"$out/$3.sha"
    ;;
verify)
    check_sources
    sha256sum --quiet -c "$out/binaries.sha" "$out/first.sha" "$out/repeat.sha"
    python3 "$client/audit.py" "$out/first" verify "$out/repeat"
    ;;
*) exit 2 ;;
esac
