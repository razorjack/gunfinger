# 1374. Verify observer inputs and export the exact controls

Final review of [1372](1372-diversity-errors.md) and
[1373](1373-diversity-music.md) found two gaps.

- The original CSV groups source assertions across both partial cue
  sides. The first-window comparison uses only cues with the unique
  part first. Add first.csv using the same cohorts as the registered
  comparison. Export the ranges and medians for the original and
  compatible source groups, keeping the original CSV intact.
- Comparing two commits missed uncommitted changes to the historical
  probe inputs. Check the actual Python and Rust inputs against the
  1300 registration before generation. The original build used the
  pinned bytes. Regenerating under the stronger check reproduced
  all 46 files byte for byte.

Both new fixtures and the earlier 107 tests passed. Record the review
commit in S/REVIEWED. Compare all existing outputs byte for byte and
verify the first-window table independently. Use the same frozen
traces and the original [definitions](1370-window-diversity.md).
No change to the scoring, inputs, selection or conclusions.
