# 0026: A second engine with speed-invariant hashes, kept in the tree

## Status

Accepted (2026-12-05). An exception to the brief's §6.3 ("do not build the
second for comparison") and §11 ("the losing candidate, if any, is gone
from the tree"), and to `AGENTS.md`'s "No dead code" for the engine as a
whole. ADR 0001 stands: the ladder engine stays the default.

## Context

The brief named two candidates. A, exact pair hashes searched on a ladder
of assumed speeds, passed on its first build (ADR 0001), so B, hashes that
a change of speed leaves unchanged (Six & Leman 2014; Six 2021), was never
built. Since then the ladder engine has had 88 sessions of measurement and
tuning. The invariant design has had three brushes, and none tested it as
a design:

- Experiment 0014 estimated triplets offline, but its triplets keep exact
  coordinates on the ladder. They are longer hashes, not invariant ones.
- Experiment 0150 ran Panako 2.1, the authors' Java software, once, at
  its defaults with one stricter threshold, at 262 tracks, against a
  confidence rule calibrated on the same sweeps. It found 59% of the sweep
  queries, 26 of 27 development-mix tracks and 105 of 115 generated-mix
  plays (Gunfinger: all, 27 and 106). The setup checks pointed at settings
  or the implementation (a match lost at 128 kbit/s MP3 and after a 4 ms
  delay, kept at 192 kbit/s), and nobody followed that up.
- The roadmap then demoted a larger Panako run.

Gunfinger does what its user needs. The aim of this work is different: a
public record of implementing the invariant design from its papers and
tuning it as hard as the ladder was tuned, with every experiment kept,
whatever the outcome. Adopting it in the product would be a side effect.

## Decision

1. **A second engine.** We build candidate B in `gunfinger-core` beside
   the ladder engine, on `master`, with its history. Its name is
   `invariant`. Panako is the name of the authors' software, so our code
   and documents use our name and cite the papers. An enum selects the
   engine; the ladder is the default, and no default, rule or output of
   the product changes without a further ADR.
2. **It stays in the tree while the work runs**, even where it loses to
   the ladder. Inside it the old rule holds: a variant that loses is
   deleted, and its result lives in `docs/experiments/`. Removing the
   engine at the end, or keeping it, is our decision then.
3. **From the papers only.** The engine is written from Six & Leman
   (2014), Six (2021), the constant-Q literature and textbooks. No session
   reads the source code of a fingerprinting implementation: Panako, Olaf,
   Gaborator, JGaborator, audfprint, Qfp or any other. Published papers,
   documentation and configuration values are not source code. The one
   exception: a session that runs Panako unmodified as an outside
   benchmark may read what it needs to run it and to read its output; such
   a session writes no engine code, and nothing of Panako is committed.
4. **Its own front end and stores.** A front end with logarithmic
   frequency picks other peaks, so the engine has its own profile and its
   own peak stores (ADR 0003 holds for each engine). It never writes the
   ladder's stores, saved indexes or clusters. Sessions may build its
   store of the NAS collection without asking; the NAS itself is read,
   never written.
5. **One protocol.** The engine is measured under ADR 0004's protocol,
   on the panels the ladder was measured on, with the held-out test set
   and the validation halves untouched. Every session ends with both
   ladder regressions identical.
6. **A failed bar ends a variant, not the work.** Each variant is
   registered before its scored runs and reported as it falls. The work
   continues while something interesting, useful or insightful may still
   come of it.
7. **No licence file for now.** The papers-only rule keeps every later
   choice of licence open.

## Consequences

- The core holds two engines, and the index-size rule applies to each:
  the invariant engine reports its postings per second, bytes per posting
  and what each stored field is for.
- Results on a private corpus cannot be rerun by others. Public datasets
  (UnmixDB, and Mixotic once its archives can be downloaded) carry the
  scores a reader can reproduce; the roadmap's "Public DJ-mix datasets"
  item gains weight.
- Panako itself is run again, tuned on one sweep seed and confirmed on
  the others, as an outside benchmark beside both engines.
- Where the papers leave a detail open, the session chooses, records the
  choice and its reason in the experiment or the design note, and a later
  variant may test another choice. That the papers leave it open is a
  finding of its own.
- Standing rules for these sessions are in `docs/session-rules.md`, "The
  invariant engine".
