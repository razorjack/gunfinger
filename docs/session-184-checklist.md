# Session 184 checks

- Verified [base and scope](brief-184.md), clean branch and primary
  `work/s184/ACTIVE`. Keep the marker for integration. All scratch,
  builds, logs and outputs under that directory (`S`), umask 077.
- Batch wrapper for 184, CPUs 0–7 and 16–23, up to eight jobs, 23 GiB RAM,
  100 GiB disk plus shared headroom. Startup space check passed at 245 GiB.
  Pause heavy work for each review (184-review on 0 and 16).
- Check the release build with the control after registration. Verify
  both control scores, paired estimates and denominators before final
  review and handoff.

## Registered commands

Use Python 3.11+, FFmpeg and Rust on PATH with cached dependencies.
From the root with S set to fresh session scratch and ARCHIVES to the
three permitted local ZIPs, use the batch wrapper and set TMPDIR under S.
Run the [registration](experiments/1080-mixing-conditions.md) in order,
stopping on failure. CARGO_NET_OFFLINE=true throughout.

```sh
python3 -B scripts/analysis/space.py 245 "$S"
python3 -IB scripts/analysis/reproduce_public.py --archives-dir "$ARCHIVES" --out "$S/control" --jobs 8
python3 -IB scripts/analysis/mixing_score.py "$S/control" --output "$S/control-check.json"
python3 -B scripts/analysis/space.py 220 "$S"
python3 -IB scripts/analysis/mixing_conditions.py "$S/control" "$S/study" --jobs 8
python3 -IB scripts/analysis/mixing_score.py "$S/control" --study "$S/study" --output "$S/result.json"
```

From scripts/analysis, `python3 -B -m unittest test_mixing_conditions test_reproduce_public test_unmixdb_window test_public_rescues test_fixed_hit_replay`
passed 59 synthetic tests after review (S/tests3.log), including a reduced-rate
batch, native report joins and the four interval requirements. Skip scripts/check.sh because
it compiles restricted inputs and reads judgments.

Use the offline release build made by the control for all six searches
in each batch. Run detached as `gf184-mixing-a` on a dedicated tmux
socket in S. S/launch runs S/job with resource figures in S/resources.log
and a final EXIT line in S/run.log. Inspect the active stage and exit
before resuming. Keep the primary S/REGISTERED SHA, control/run.log,
control/summary.json, control-check.json, study/{0,1,2} with designs,
truth, R searches and logs, and result.json. The launch checks the
registered head and clean sources. No retry over an existing directory.

## Budget and interpretation

Each batch holds 1,872 float queries averaging 40 s at 44.1 kHz mono,
about 12.3 GiB. Three batches plus the control, locked build, reports
and extracted archives fit the initial allowance. Allow roughly 90
minutes for the paired searches by scaling the shared times in 0851.
The generator also checks for 45 GiB free before each batch.

On any overlap, contrast the change in signed L2r minus L+S points
from 3 s to 7 s, from equal to louder at 7 s, and from phase below
5 s to phase at least 5 s. Use the same target draws across conditions.
Report the absolute gap beside directional disagreement counts. The
criteria use the signed difference interval. Boundary contact alone
leaves the result unresolved. A wrong file means another file present
or any omitted-arm file, for any of the three rules. Count unmatched
events separately even if the name is right. Check exact target and
fold membership, one row per query per arm and measured fits at their
own grid (spans within 1 ms as in 0850).

Independent Sol high review before scoring prompted a support floor
and competitor margins. Require 40 targets with rescues per primary
population for a positive conclusion. At 40 of 40 with all retained,
the descriptive Wilson lower endpoint for that target fraction is
91.2%. This motivates the floor. A perfect play fraction necessarily
bootstraps to [1, 1] on nonempty draws and describes only observed
support. It gives no bound on future losses. The tolerances allow one
lost recovery in ten and two net changes per hundred plays.

Report 240 minus the largest competing hit count in ≥3 windows, on
each arm. L2r includes L and measured recounts. Below the 40-entry
export floor a shifted count can be missing. Describe those margins as
observed, with the floor and any clamps. Also report median context
relative to target in dB RMS after each ramp, counting silent target
edges separately. Moving onset changes analysis framing as well as grid
placement. Frozen-only IoU credit can differ from merged recount credit.

Registration `6671998289419e0167b991371bcc89603370e311` preceded all
scoring. S/REGISTERED matches the control revision. The offline locked
build used Rust 1.99.1, Python 3.15.3 and FFmpeg 9.0.3 on x86-64 Linux.
All archive, design and render checks passed. The 34 comparisons
matched. Separately, `sha256sum "$S/control/score.json"` (or
`shasum -a 256 "$S/control/score.json"` on macOS) gave the 1021 digest
`4ea469580ee6fa51c1bb62ea9c04dd59eac5f4e2fc74004cf90ba4fd74d52c56`
(S/hash-check.log). Both scorers agree through strict retention.
The new scorer also reproduced 1071 with losses allowed.

The detached job finished with EXIT=0 after 42:17 on a shared host.
Maximum reported resident set was 4,879,284 KiB. Scratch occupied
44 GiB before cleanup. Check S/verified.log for the separate arithmetic
reconciliation of each row, marginal, duration cell and contrast.
Result SHA-256 `84b7dae1a36e0708ffad644ba59ef832881825ab923875852ae0a1c250d454ec`.
All planned cells completed without a rerun or any change to the
registered design or scoring. S/check-record.py checks the four measured
tables against result.json, the local links and experiment note lengths.

The final independent Sol high review verified both scores in all
88 reported cells per score and confirmed the unresolved result.
Recorded the separate control digest check and clarified the common
scale factor. S/direct.py reconstructed the positive-overlap counts
from confident search spans and 5 s hit regrouping without the aggregate
scorer. All six rows of 1081 agree (S/direct.log). All 59 targeted
tests passed again (S/tests-final.log). Removed the regenerable
control/target build. Keep the audio under control/Q and study for
the scorer's digest and phase-pair checks during integration.
