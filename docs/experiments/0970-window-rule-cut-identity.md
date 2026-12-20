# 0970: the product after the window-rule cut gives master's outputs, off and with `--window-rule shifted`

**Question** (brief 156, step 2). The user decided on 2026-12-20 that `identify --shifted-windows` (ADR 0027) leaves the product and that `--window-rule` keeps the value `shifted` only (ADR 0028). Session 156 removed the option, the product's two-grid search and session 139's shared first pass for two grids (`38a7a7f7`'s changes to `search.rs` and `lines.rs` reverted to the form with one shift; brief 156, D1-D6). Are the outputs that remain unchanged?

**Builds.** `s156-base` (`bba93940`, master before the session) against `s156-a` (the change before review 1) and `s156-b` (`7f69ed23`, after review 1, which changed only help text, comments and documents); `work/bin/s156-*/COMMIT` and `SHA256`. Script `work/s156/identity.sh`: `identify` on `stakka-skynet-knowledge`, `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23`, as JSON, tracklist and table (`-f human`), with the option off and with `--window-rule shifted`, 8 jobs, both builds on the same input; standard output compared byte for byte with `cmp`, no tolerance (`work/s156/identity-*/summary.txt`). At 262 tracks the default configuration; at NAS scale `nas-dnb.toml --store-only` (40,666 records, the saved index), one NAS slot.

**Result.**

| Scale | Build | Outputs compared (3 mixes x 3 formats x off/shifted) | Byte-identical |
|---|---|--:|--:|
| 262 tracks | `s156-a` | 18 | 18 |
| 262 tracks | `s156-b` | 18 | 18 |
| NAS | `s156-b` | 18 | 18 |

At NAS scale the mixes hold 29, 30 and 39 confident plays with and without `shifted` (as 0907 and 0950 found). Both strict regressions with `s156-b`: 0971 records them beside the harness's checks.

**The removed options.** With `s156-b`, `identify mix.wav --shifted-windows` fails with clap's "unexpected argument '--shifted-windows' found", and `--window-rule two-windows` and `--window-rule overlapping` with "invalid value ... [possible values: shifted]", each with exit status 2 before any file is read; the end-to-end test `the_removed_window_options_are_refused_by_the_parser` checks the three. There is no alias. A report saved by an earlier build with `--shifted-windows` records `search.second_grid`; the product still reads that field, so `--save-dir` searches that recording again (unit test `a_report_saved_with_the_removed_second_search_is_searched_again`).

**Conclusion.** On these inputs the cut leaves every output of `identify` unchanged, without an option and with `--window-rule shifted`; the default search with one shift gives the same reports as the generic form it replaced. Limits: three seen development mixes, one run per setting and build; identity on them does not prove identity on every input, which rests on the restored file being `38a7a7f7^`'s byte for byte (whose identity with the generic form at one grid 0811 checked) and on review 1.
