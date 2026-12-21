# Which public plays did both methods recover?

Shifting the windows on the first search's saved hits recovers **94 of
the 96** plays recovered by searching again. The two methods disagree
on eight plays across six recordings. The four-play advantage in total
recall hides six gains and two losses. [1011](../experiments/1011-public-rescue-results.md)
gives the paired counts by duration and join.

## Repeat the comparison

After the [public recipe](../publication/unmixdb-window-test.md) has
produced `Q` and `R`, run this in the same shell in `work/window-test`.

```sh
python3 -IB "$root/scripts/analysis/public_rescues.py" Q R > rescues.json
```

This needs only Python's standard library and the repository scripts.
The analysis requires the exact 0850 design and 0854 digest list. A
different decode can fail that check. The inputs are `Q/plays.json`,
`Q/digests.txt`, the six evidence files and the present report. No audio,
cost file or bundle is needed. The output gives aggregate counts under
`any` and `event`, checks, intervals and ranges on disagreements.
Keep the results local under [decision 21](../decisions-queue.md#publication).

The original registration at `7eea7db2` matches the design and digest
list. The generator and scorer still match their registered hashes.
Later changes in `window_rules.py` concern private panel metadata and
name checks. The public replay functions are unchanged. The registration
predates the searches, so its hashes cannot authenticate their outputs.
We recorded those hashes separately and checked the following.

- Each of 117 targets has one phase and six renders (15, 20 and 25 s,
  cut or faded for 3 s at each end). The query name joins each render to
  one present search, one report entry with its target and time span,
  and one search in its assigned omitted fold. All 702 first-grid
  detection lists agree on files, hits, windows and order. The report
  agrees on all 702 confident-play decisions.
- All confident flags agree with the 240-hit, three-window test.
  The measured candidates (694 first, 696 second) reproduce their
  native hits, windows and spans. None is clamped and every confident
  candidate has measured hits. No other file passes in the present arm.
  No file passes on the 702 omitted-fold controls. None there has
  measured hits. The strongest three-window counts are 27 on the
  first grid and 32 across both.
- The original scorer reproduces the six recipe rows by duration and
  join. An independent count uses the two native confidence flags
  with target and overlap checks. For the replay it bins the first
  search's hits by floor((query frame + 312.5) / 625), within 24 frames
  of the fit. Scanning sorted deviations by increasing upper endpoint
  gives the first largest band of width at most two frames per window.
  Keep bands of three or more hits. Test the count, window count and
  overlap of the resulting span. All 702 classifications agree.

## What stays fixed

[0790 D4](../experiments/0790-window-rules-registration.md) asks which default
misses rescued by a second search pass the shifted decision on the
first search's retained alignments. We keep the original public
scorer's requirement that an event of the target overlaps its labelled
play. Private D4 credits the right recording without this label check.
L+S uses each search's own fitted detections before any product merge.
L2r tests each grid separately on the first search's fits and accepts
either decision without pooling hits. Every L2r rescue passes the 5 s grid
alone. Scoring merged events per file at intersection over union ≥ 0.30
changes no decision and gives no false events for the three rules.

[0851](../experiments/0851-unmixdb-window-test-result.md) asked separately
whether **any** continuous placement passes on first-search hits
restricted to the label. That gives 165 of 239 default misses.
Here the replay uses the full saved hits at one specified shift,
and the denominator includes only the 96 second-search rescues.
The replay also finds six plays outside that denominator.

## Why eight plays differ

Each search retained one measured turntable fit of the target in each
case. The fitted speeds differ by 0.000036–0.001790 in absolute ratio,
and the reference intercepts by 0.029–2.314 frames. Both searches'
evidence gives two counted windows at start zero in all eight.
At start five, one fit passes and the other fails.

- **Second search only.** Two 15 s fades, phases 1.18 and 3.35 s
  (play start modulo 10 s). The first fits still give 332–456 hits
  in two windows. The second fits give 315–367 in three.
- **Shifted only.** Three 15 s fades and one 20 s fade, phases
  1.12–2.86 s. The first fits give 319–437 hits in three windows.
  The second fits give 352–532 in two. Two cuts of one recording, 15 and
  20 s at phase 3.46 s, give three windows on both fits. Only the
  first reaches 240 hits (247 against 180 on each render).

For the six fades, count the best band even in windows below the
three-hit minimum. In three cases the decisive window is 5–15 s
and in three it is 25–35 s. The passing fit gives 3–5 hits there,
the other 1–2. A larger total need not supply that third window.
The saved candidates show where the decision changes. They cannot
isolate the effect of refitting from changes in the hits collected
or tell us what happened to candidates suppressed before export.

## Uncertainty and scope

As in D4, resample the 97 recordings with a miss, carrying all their
renders together. The statistic weights each rescued play equally.
The 95% percentile interval for 94/96 is 94.7–100%. In 1,376 of
10,000 draws neither recording with a lost rescue was sampled.
That explains the upper boundary. No draw lacked a rescue. In the
25 s cut cell there is no rescue, so its fraction is undefined.

All 63 recordings with a rescue have at least one shared rescue.
On 61 of 63 **every** rescue survives (96.8%, descriptive Wilson
interval 89.1–99.1%). This gives each recording one vote. Both
intervals treat targets as independent, though surrounding excerpts
can recur. Neither measures variation across speeds or new renders.

The [paper's §5.2](../publication/paper/draft.md) reports private
D4 on 5,600 plays (469/476, 98.5%, 97.4–99.6%, 262 recordings with
rescues). The later 0908 comparison of 2,897 and 2,894 covers only
4,000 shorter plays. The bundle check in 0931 reproduces private D4
and the public margins and placement result. The public intersection
here adds a paired check on different music with a reproducible design.
It was measured retrospectively on seen development data at one speed
and seed. This supports the same explanation for these generated plays.
It provides no independent validation, test of equivalence, estimate of
risk on related versions or reason to change a default.
