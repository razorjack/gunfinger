# 1061. Preserve the UTF-8 names in the three archives

[1060](1060-public-repeat.md) at `5619322d` exited 1 before indexing.
The three ZIPs passed. Both lists had 843 entries and identical hash
multisets. One decoded excerpt had a different name, so comparison
reported two differences and the design digest also differed. All 702
generated WAV digests matched by name.

Set 222 stores UTF-8 bytes without the ZIP encoding flag. Python decoded
those bytes as CP437, changing a combining diaeresis to two characters.
All unflagged non-ASCII names in these pinned archives decode as UTF-8.
Reverse the fallback before checking paths. Test a synthetic unflagged
name and repeat 1060 with `--out "$S/repeat"`. Same inputs, checks,
scoring and stopping criteria. No change to the expected digests.
