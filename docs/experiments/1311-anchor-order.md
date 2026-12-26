# 1311. The first emitting pair can advance the window without a hit

[1310](1310-anchor-windows.md), registration `00b68c1d`,
[commands](../session-209-checklist.md). Both prior scores matched
byte for byte. Rechecked 1253 on 144 partial cue pairs in 24 reused
families, two unit rungs each. Six of 288 comparisons flagged the
same error at both placements, 12 misplaced emitted pairs per
placement across three cues in one family. Same totals per catalogue
and command. After translation, no point, pair or window fingerprint
changed. The flags do not explain a difference in unit-rung assignment.

[on_ladder](../../crates/gunfinger-core/src/search/lines.rs) specifies
the window from the anchor's query time. The loop actually uses the
largest window so far among emitted pairs. Peaks follow integer STFT
frame then bin. A parabolic time offset rounded to 1/64 and limited
to ±31/64 preserves order between frames but can reverse it within a
frame. Both playback modes multiply by a positive time scale. Reversal
can cross one boundary, even with no postings on the advancing hash.

[Release fixtures](../../scripts/anchor_windows/fixtures.rs) confirm
1253's 625.125 and 624.875 anchors with one target at 647. The first
advances to 1. The second stays there despite computing 0. With three
anchors and two targets the first lists are empty. Four later hits
make a line in 1 instead of 0. These are fabricated points. Separate
Gaussian pulses produced a reversal with postings through the STFT.

Both assignments agreed with their own whole-query results at clipped
edges including window 12. The block margins include whole frames
and target reach. Joining blocks neither lost nor duplicated an
emission in the running stream. Direct buckets consumed each in-range pair once.
Both grids and playback modes, non-unit speeds, ties, exact boundaries
and worker repeats passed. A bounded correction could defer only
the emitted records of a boundary frame, flushing in window order.
At 495 candidate bins, even ignoring peak separation, two hashes per
anchor need at most 990 hash/index pairs (7,920 bytes at two u32 each)
per worker. This would preserve peak order and target choice without a
second hit buffer. The bound assumes the current profile. We did not
measure the cost in time.
