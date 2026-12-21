# 1020. Can a reader reproduce the 702 queries?

Register before search on `f2cc8d38` using the [recipe](../publication/unmixdb-window-test.md)
through The scores and [kit](../publication/README.md#the-public-half-as-a-kit).
Repeatability on development material only. No new method or fresh sample.

Build with `cargo build --release --locked --workspace`. Verify the three
ZIPs from record 1422385 (044, 222, 281). Use `unmixdb_window_plays.py`
with seed 2410 and six jobs. Compare 141 decoded excerpts, 702 queries
(117 target recordings, six plays each) and plays.json by digest.
Keep all differences. Search the present library and five omitted folds
using the recipe's isolated indexes, empty labels and singleton clusters.
Score with `unmixdb_window_score.py` and check report agreement.
Use `evidence_bundle.py export-public` with a disposable key and run
`check --public` outside the checkout. Require all 40 checks.

Require the published counts under both overlap rules, duration and
fade breakdowns, zero false events including controls, other-file maxima,
placement split and all three intervals at published precision.
Compare against both tables as written. Report differences separately
from execution failures. No changes to expected values or scoring.
Record commands, elapsed time, storage and any missing steps in the audit.
