# Which records to read

After [startup](session-rules.md#start-or-resume) use only the applicable
rows, combining them when tasks overlap. Read the relevant [roadmap](roadmap.md)
item and [decision](decisions-queue.md) if one governs the work.
Read the linked evidence before proposing a change or reusing a result.
Use dated decisions over earlier recommendations. A number like 0242
means the note beginning `0242-` in [experiments](experiments/).
For a named session N read `docs/brief-N.md`, `docs/session-N-checklist.md`
where present and its [handoff](session-notes.md#index), unless a narrower
section is specified. Access restrictions always apply.

## Routine changes

- **CLI.** Read the relevant [CLI section](cli.md), implementation and
  tests. For reports start with the README example. For a diagnostic
  confined to configuration use [Configuration](cli.md#configuration).
- **Website.** Read [website maintenance](website.md) for all site work.
  For layout and controls include [design decisions](brief-159.md#decisions).
  For architecture, figures and articles follow [public material](#public-material-and-website).
  Check [publication decisions](decisions-queue.md#publication) and keep draft, privacy and release checks even on small changes.
- **Detection.** Before editing read [evaluation](evaluation.md), including
  both scales and the start exception. Follow the relevant rows below.
  A change intended to preserve every answer still needs regression.

## Maintaining the tools

| Task | Read |
|---|---|
| macOS or Linux support | [Platforms](../AGENTS.md#platforms), ADR 0020, [sessions 32 and 33](history/session-notes-01-39.md), 0155–0158 |
| Listening | ADR 0016, [question guide](audition-questions.md) and every file in [the embedded page](../crates/gunfinger-eval/src/audition/web/) |
| NAS collection | [Brief](brief-nas.md), [checklist](nas-checklist.md), [plan](nas-plan.md), session 33 and the latest store handoff. The code has merged. For an explicitly authorised prune also read [brief 64](brief-64.md) and 0242. |
| Development scans | [Evaluation](evaluation.md), ADRs 0004 and 0022, 0060 and 0100. When working with the third set and authorised to read it, include `corpus/sets/nocny-trans-vertical-2002-08-23/tracklist.toml`. |
| Matching and speed | [Proposals](research/2026-10-14-matching-proposals.md), sessions 19–22. For a memory bandwidth limit include [the search note](research/2026-10-21-low-bandwidth-search.md) and 0167–0174. |
| Shared material | Development panel definitions under `docs/panels/` when permitted, sessions 20, 21, 23–25 and subsequent experiments on that panel. For verification read [version verification](research/2026-10-16-version-verification.md) and [version 2](brief-26.md). |
| Recall beyond the corpus recordings | Roadmap item, 0027, 0068, 0074, 0143–0145 and 0150 (session 24b) |
| Evidence beyond exact pair hashes | Roadmap item, 0054–0058 and session 30 from 0149 (`verifier.rs`) |
| Time without a confident match | Roadmap item, [gaps](research/2026-10-20-unidentified-gaps.md), [registration](research/2026-10-21-gap-measures.md), 0154, 0159–0166, ADRs 0023–0024 |
| Speed that wanders within a play | Roadmap item, 0022, 0024, 0030, 0032, 0166, sessions 37–38 from 0175 and ADR 0021 |
| Masking a louder track | ADR 0025, 0255–0258, 0269–0275, 0281–0284 and [decision 2](decisions-queue.md#2-identify---under-on-by-default-adr-0025-proposed) |

## Windows and scoring by second

Read the roadmap's minimum-span item, 0136–0142 and 0146–0148
(unmerged `s29-span`). Then follow the applicable comparisons below.
Analysis program names here and below refer to [scripts/analysis](../scripts/analysis/)
with suffix `.py`.

- For fixed hits start with session 137 from 0790 (`--ladder-evidence`,
  `window_rules`). Contrast the second search in 136 from 0780
  (`shifted_grid`), its shared first pass in 139 (0810–0812) and the
  safety checks in 142 from 0830 (`shifted_safety`, `--silence-offsets`,
  0285 under library changes).
- For one-search rules read 148 (0900–0909, `window_vote`), 151 from
  0920 (`fresh_strangers`), 153 from 0940 (`relatives_by_placement`)
  and the exploratory threshold in 155 (0960–0962, `two_window_threshold`).
  Finish with ADRs 0027–0028 and 156 (0970–0971). Earlier CLI options
  survive at `bba93940`. Harness options still support those experiments.
- For key lock in gaps read 0292–0293, session 144 (0860–0864,
  `gap_key_lock`, `--gap-join`), 0950 and ADR 0029.

## Invariant engine

Read ADR 0026, [the engine rules](session-rules.md#the-invariant-engine),
[design note](research/2026-12-05-invariant-engine-design.md) §43 for
the synthesis and the relevant design sections, Six & Leman (2014)
and Six (2021) in `work/papers/`, and 0001, 0014 and 0150. Check
the research base [decided on 2026-12-17](history/decisions-queue-161.md#decided). Use the session and
experiment starts below to trace a choice through its retests.

| Question | Sessions and evidence |
|---|---|
| Which hashes survive? | 89 (0299–0303), 91 (0304–0309, 0320–0321), 93–96 (0340, 0360, 0380, 0390), 98 (0410), 100 (0430, wider speeds), 103 (0460, band lookup) |
| Which points should we keep? | 101 (0440), 104 (0470), 106 (0490), 115 (0570), 117 (0590, rejected upper variants at `42ee611`), 121 (0630–0636, `9cc08eb`), 123 (0650, refined records), 126 (0680, `pooled_refined`) |
| How do we accept a chain? | 102 (0450), 105 (0480), 107 (0500, joint rule), 108 (0485), 110 (0520, agreement), 112 (0540, report configuration), 119 (0610, `composed`), 122 (0640, `rule_after_listening`) |
| Can we reduce the work? | 111 (0530, probes), 113 (0550, limited stretches), 114 (0560, equal range), 118 (0600, retired rung schedule), 120 (0620, retired second pass at `3cb5bbe`) |
| What if a record jumps or plays briefly? | 116 (0580, lines and second grid), 124–125 (0660 and 0670, `matched_pooling`, `cut_plays`), 127–130 (0690–0720, `longer_plays`, `first_loss`, `short_plays`, `unmixdb_r`, `mix_pieces`) |
| Which errors recur? | 109 (0510, query ledger), 131–133 (0730, 0740 and synthesis, `pair_everywhere`, `equal_cost`), 134–135 (0760, 0770, `grid_cost`, `stranger_tail`), 136–138 (0780–0805, second grids and `risk_curves`) |

## Public material and website

For site architecture and figure work read sessions 158 and 159 for
D1–D14, design and interaction after the routine website route.
Read the [figure sources](publication/figures/README.md), 0980–0981,
`figure-data mix` and `figure_excerpt_pcm` for the worked examples.

For publication and research pages start with the
[literature notes](research/2026-12-17-literature-review-notes.md),
[review](research/2026-12-17-literature-review.md) and
[source table](research/2026-12-17-literature-sources.csv).
Read the [December 19 and 20 decisions](history/decisions-queue-161.md#decided) and [claims](publication/paper/claims.md)
before the paper. Follow the relevant row.

| Task | Sources |
|---|---|
| UnmixDB | Session 97 from 0400 and `work/s97/lists/README.txt` for the split. For the outside benchmark read session 99 and 0420–0429. For transfer read 141 from 0850, [recipe](publication/unmixdb-window-test.md), `unmixdb_window_plays`, `unmixdb_window_score`, `unmixdb_transfer`. |
| Real public mixes | [Review notes](research/2026-12-19-public-mixes-review-notes.md), 140 (0820–0822, `0820-public-mixes-manifest.tsv` and `work/datasets/public-mixes/README.txt` first), 145 (0870–0874, `public_mixes`). The proposed times in `0870-*-proposed-times.tsv` are search results. |
| Short plays and matched error counts | Sessions 137 and 138, 0794 and 0803. When permitted see `0794-window-rules-figure.json` and `0803-risk-curves.json` under `docs/experiments/data/`. For ablation read 146 (0890–0893, `ladder_ablation`). |
| Evidence | [Bundle](publication/README.md), [schema](publication/evidence-schema.md), 143 (0840–0843), 152 (0930–0934) and `evidence_bundle`. See 0933 before contemplating disclosure. |
| Figures and articles | 147 (0880–0883, `figure_grid`, `figure_risk`, `figure_preview`), 150, 154, 160, [audit §6](publication/paper/check.md) and `check_numbers.py`. See [website maintenance](website.md) for the Markdown sources, switches and tests. |
