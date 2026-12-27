# Session 217 checks

Branch `s217-article-revision`, base and scope in the [brief](brief-217.md).
Primary scratch is `S=work/s217`, with ACTIVE through integration.
Use the absolute day runner for every command and review. Affinity 0–11,
12 cores total, 32 GiB memory, 60 GiB additional storage. Require 90 GiB
free before batches with `python3 scripts/analysis/space.py 90 "$S"`.
Use canonical paths, serial checks and private logs. No scored runs.

- [x] Verify clean base, marker, affinity, storage and filtered startup.
- [x] Independent plan and evidence review (Sol high). Preserve both failed
  checks, pair margins, clean losses, two sorts of deletion and the
  denominator after removing a condition. Keep the example separate.
- [x] Original number check and offline locked website install.
- [x] Check the revised numbers, aggregate sources and static figures.
- [x] Check the site, build and test. Inspect both figures in both themes
  on phones and desktop, including keyboard and script-free states.
- [x] Independent final review, repairs and repeat checks.
- [x] Verify retained build, logs and visuals. Inspect both diffs and
  protected files, commit locally and leave WORK-DONE for integration.

## Local replay

Set S to the absolute primary scratch directory. From the checkout root,
prefix each command with the absolute day runner. The retained S/job
checks space, sets private temporary and npm log directories, disables
fetches, logs the command and affinity and records GNU time and exit.
S/site uses S/job and runs from website. Pick unused log names on replay.

```sh
bash "$S/job" ci npm --prefix website ci --offline --ignore-scripts
bash "$S/job" numbers4 python3 -B docs/publication/paper/check_numbers.py --list
bash "$S/job" units4 python3 -B docs/publication/paper/test_check_numbers.py
bash "$S/site" check4 npm run check
bash "$S/site" build4 npm run build
bash "$S/site" screens4 env PAGES=0 FIGURES=research npm run screenshots -- "$S/screens"
bash "$S/site" test4 npm test
```

The original 1,337 numerical references passed before editing.
The first new check caught the new table header and a missing source
for the illustrated speed difference. The first website check caught
four deprecated Svelte constructs. The first reduced-motion test
caught the plotted dot in transit at the exact tie. Disable transitions
on the plot itself. The revised checks passed on Node 24.18.0 with
cached packages and Chromium. The browser serves built files locally
and rejects requests to other hosts.

The [revision checks](publication/paper/check.md#13-session-217-two-comparisons)
cover 1,502 numerical references and eight checker tests. Five website
unit tests passed with no skips. Inspect S/screens/figures at 320,
390 and 1280 px. Both interactive themes and the script-free views
were checked. As elsewhere on the site, with scripts disabled the
page uses the light palette even with a dark system preference.
No bundle, new study, Rust suite or distribution run in this session.
The first two full browser runs passed all 27 checks. The second run checks
the sticky labels on the new table at 320 and 390 px too. S/dist and
S/screens/figures are covered by S/inventory (SHA-256).

## Final review

A fresh independent review (Sol high) found one wording error in
the engine listing. We hold the historical thresholds fixed. We
did not recheck error ceilings for the new weights. Corrected the
listing and checked the built research index for the new text.
Repeat the six post-install commands above with `-final` instead
of `4` on each log name and a fresh screenshot destination.
The retained S/inventory covers the final build and captures.
All six commands passed again. The final browser run passed 27 checks.
Verified 66 relative references in the changed Markdown, checked SVG
syntax and compared all 147 files in the tested and retained builds.
The 42 final figure captures include the interactive and script-free
views. Check the inventory with `sha256sum --quiet -c inventory` in S.
The worktree build, dependencies, Astro cache and redundant pre-review
copies are regenerable. Keep S/dist, screenshots, logs and review notes.
