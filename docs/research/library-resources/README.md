# Replaying the resource study

Run from the root with the integrated `85d468e4` object, cached locked
dependencies, Git, Python 3.11+, stable Rust, rustfmt and Clippy.
Use a fresh absolute directory on a volume with room for two local
builds. In a scheduled session apply its job wrapper and space checks.

```sh
client=docs/research/library-resources
sh "$client/replay.sh" "$out" check
sh "$client/replay.sh" "$out" capture first
sh "$client/replay.sh" "$out" capture repeat
cmp "$out/first/summary" "$out/repeat/summary"
cmp "$out/first/reference" "$out/repeat/reference"
```

[Preparation](prepare.py) copies the pinned core, 221 and 225 fixture
sources and 226 package settings into two disposable trees. Only the
trial gets [checkpoints](instrument.py), the [request](control.rs),
a [private copy](copy.rs) and the existing edit. Each build uses its
own standalone manifest and the 226 lock with only the client renamed.
The binary is copied before building the other client. Keep targets
outside the generated sources. Preparation verifies the complete source
inventory and binary digests again before capture. The check runs only this client’s tests.

[Capture](src/main.rs) records file order and durations, ordered raw
and scanned postings, lines, surviving chain indices, all detections
and groups. Floats use their bits. The unchanged operation also checks
the explicit trace through grouping against the shared identification
path. [Audit](audit.py) compares complete bytes and must reject a weak
source end moved by one bit step with no change to the grouped answer.
The stress run writes the same first two states after interruptions.
Its progress logs and timing can vary. Preserve the captures locally.
