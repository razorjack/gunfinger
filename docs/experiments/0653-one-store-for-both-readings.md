# 0653: one store of refined places serves a profile with whole places, shown at 262 tracks

**Question** (brief 123, step 1's format question; the identity registered in `docs/brief-123.md`, commit `5e25e68`). Does a profile with whole steps and bins, reading its refined twin's store with `--invariant-refined-records`, give results identical to its own store?
**Method.** Build `s123-b`, the 262-track library, session 121's seeds and panels, the union, `--chain-windows`. Pooled-3 (`--invariant-variant query-dense+quota-40 --invariant-front-end pooled-3`) read from the pair's store `peaks-262-pooled-3-refined` (`work/s123/wid`), against pooled-3 from its own store `peaks-262-pooled-3` (session 121's union reports, `s121-c`, the same build behaviour, brief D14); the base read from session 104's `peaks-262-refined` (`work/s123/wid2`) against the base from `peaks-262` (this session's run). Identical: the whole report equal, timing fields and the panel's file name left out (its digest compared), and, between two of this session's runs, the chain files as sets of lines, since parallel searches write them in the order they finish (`data/0652-score262.py`, "Identity"; output `data/0652-score262.txt`). Cut to the time under load (brief D10-D13): pooled-3 from the pair's store at the half-bin speeds was not run.

| Whole profile read from its refined twin's store | Report against its own store's | Chains |
|---|---|---|
| pooled-3, sweep 2212 (720 queries) | identical | (session 121's run has none) |
| pooled-3, mixes 2215 (16 mixes) | identical (this session's and session 121's) | identical, 16 searches |
| base, sweep 2212 (720) | identical | identical, 720 searches |
| this build's base against session 121's, sweeps 2212 and 2213 at both speed sets (2,400); its pooled-3 at the half-bin speeds of 2212 (480) | identical | (no chains in session 121's) |

- **The format's answer: yes.** Every comparison run is identical, 4,336 searches in all (the table's rows), with every detection's chain where both runs kept one. This is what construction predicts (0650): a refined point is the whole point moved by less than half a step and a bin, at the same level and in the same order, and the engine reads every stored place as its rounded step and bin; the core test checks it on a synthetic track for the tests' small profile with one analysis and pooled-3; the reports above check version 0's settings.
- **What it means for the NAS store.** A store of refined pooled places can serve pooled-3 (with `--invariant-refined-records`) and the pair (without), so the choice between them need not be made before the store is built. `invariant-nas` takes `--invariant-front-end` from this session, so both readings reach the collection's size.
- **Not run.** `robust` read from the refined stores (D10, D13); the identity there rests on construction and the core test.

**Conclusion.** One store of refined places serves a profile with whole places with identical results, shown for version 0's front end and for pooled-3 on the 262-track library, so the next NAS store can hold refined pooled places and serve both pooled-3 and the pair. Limits: the reports compared cover sweeps and mixes; `robust` was not run from the refined stores.
