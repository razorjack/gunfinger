# 1424. The parent and extracted CLI agree on the generated queries

[1420](1420-shared-identification.md), [commands](../session-220-checklist.md).
The fixed parent generator and unchanged 1410 checker passed the
direct pair. All 19 commands and 15 report checks per side agreed
on the four queries from [1421](1421-parent-cli.md). Complete stdout,
saved bytes, exit and replacement decisions agreed. Only elapsed time
was excluded from the specified diagnostics. All 13 checker tests and
the replay passed. Both builds used the same decoder binaries.

The [separate client](../research/identification-client.rs) agreed on
17 comparisons, including all 12 method and playback combinations on
the open mix. PCM matched the WAV samples. Ordered plays, resolved
copies, segments including both clocks and all evidence, confidence
and settings agreed. First-pass completions agreed, sorting with two
workers. The 128 s mix took two blocks. Gap mode reported 82 parts,
even when it ran the second search. Under coverage it searched no
stretch. Without the cover it searched 27.588953125000003 to
100.027046875 s, samples `220712..800216`, and recovered the middle
file. The pre-grouping fixture kept 510, 317 and 317 hits in order.
Joining by hits kept the competing 426 hits over the confident 317.

The extra batch test **failed raw stderr equality**. FFmpeg printed
different addresses for the broken input. The first replay expected
the final saved report inside the checkpoint and stopped. Reading
the retained files verified the report before and after replacing
malformed JSON. With just the one FFmpeg address per side masked,
all eight additional pairs agreed, including stats, explain, shifted
and gap masking, store-only fallback and the stereo FLAC result in the
failed batch. Neither the 1410 checker nor its evidence changed.
Synthetic wiring checks alone cannot establish general equivalence.

After review, repeated the open mix with one worker and terminal stderr.
Both builds emitted identical stdout and stderr, including the clear
after 82 updates for gaps and 164 for both. The CLI now clears the
line after grouping. Previously it cleared the line before grouping.
The verbose search duration now includes grouping. The terminal check
compared bytes, not when each progress update reached the terminal.
