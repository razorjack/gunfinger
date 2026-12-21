# Repeating the public short-play test from the archives

The [recipe](../publication/unmixdb-window-test.md) and
[kit](../publication/README.md#the-public-half-as-a-kit) reproduced the
published numbers with a fresh checkout. Every original command for
the 702 queries succeeded. This repeats [0851](../experiments/0851-unmixdb-window-test-result.md)
on the same development recordings with the same FFmpeg version.
It tests the instructions and the present code. It gives no independent
estimate of performance on new music.

## First attempt

I used only those two guides for the procedure before consulting the
earlier methods. Code at `f2cc8d38`, [registration](../experiments/1020-public-reproduction.md)
at `0d218936` before search. Empty home, target and working directory,
Linux x86-64, Rust 1.99.1, Cargo 1.99.1, Python 3.15.3, FFmpeg and
FFprobe 9.0.3, Info-ZIP UnZip 6.00. Cargo was outside the login PATH.
I put the installed stable toolchain’s bin directory on PATH.
`cargo build --release --locked --workspace` fetched dependencies and
built both binaries. No prior results or configuration were needed.

I fetched each ZIP over HTTPS from Zenodo record 1422385 with
`curl -fsSL "https://zenodo.org/records/1422385/files/$f?download=1" -o "$f.download"`
and renamed the completed download. All three returned HTTP 200.
No cache fallback. Each size and SHA-256 matched the recipe.

| Set | Bytes | SHA-256 |
|---|---:|---|
| 044 | 889,938,864 | `a07a5a381ae4bc705c9d04a8583440332368ef9824b5cc9ac1dcb87cd725cf0f` |
| 222 | 85,106,114 | `d82183a9b5c8cc0894a662f5132f2666335086f01362bde90937b5ecff13802c` |
| 281 | 1,113,151,140 | `735109f45e9eab578af569d34c0d651197507c7e5af519f32517c815e83b808b` |

Before extraction I checked member paths, types and uniqueness. Only
the expected top directories and Mac metadata were allowed. I ran the
recipe’s shell blocks through “The scores”, restoring its variables and
positional arguments for each timed stage. The generator used seed 2410
and six workers, with 117 targets and 24 surrounding excerpts.
All 141 decoded excerpts and 702 WAVs matched the committed list.
The list itself and the design file also matched byte for byte by digest.

| File | SHA-256 in this run |
|---|---|
| Q/digests.txt | `e5d415694c7b49e39e8c3c21fb4a9f1c68796fd41dc8352e29990231a08b1d3b` |
| Q/plays.json | `32a59ce829a076e3c7ae03c8574cf251c06ca11a9a099b86947104d0a9eae4fb` |
| score.json | `4ea469580ee6fa51c1bb62ea9c04dd59eac5f4e2fc74004cf90ba4fd74d52c56` |
| B/manifest.json | `68359df5307b3b814cf9e91de43e4a6f52cfc0d127aa1808238fcfc6eb8748da` |

## Searches and comparison

All six libraries used empty configuration and labels, singleton clusters
and their own peak stores. Indexing extracted 117, 93, 93, 94, 94 and
94 files without failures. The present search over 702 plays gave 463
confident, 226 possible, nine weak and four missing. No other file was
named. The five omitted folds covered 144, 144, 138, 138 and 138 queries.
No rule named any file there. The strongest other file reached 27 hits
in three windows on the first grid and 32 with the second. None reached
the 40-hit floor for saving timed hits in this control.

`unmixdb_window_score.py` found no differences from the report in
first-grid detections or confident plays, and none on replay of the
1,390 timed candidates. All cells below match under both any overlap
and one-to-one events at intersection over union of at least 0.30.
Zero false events. Each duration shows cuts then fades, each out of 117.

| Rule | 15 s | 20 s | 25 s | Total of 702 |
|---|---:|---:|---:|---:|
| L 240 | 53 / 20 | 103 / 67 | 114 / 106 | 463 |
| L 187 | 55 / 21 | 104 / 68 | 116 / 110 | 474 |
| L+S 240 | 90 / 36 | 107 / 103 | 114 / 109 | 559 |
| L2r 240 | 91 / 37 | 108 / 104 | 114 / 109 | 563 |
| L2r 198 | 95 / 38 | 109 / 105 | 115 / 113 | 575 |
| V3 200 | 106 / 97 | 109 / 107 | 115 / 113 | 647 |
| W2 187 | 106 / 99 | 109 / 107 | 116 / 113 | 650 |
| Z20 114 | 112 / 107 | 112 / 112 | 116 / 113 | 672 |
| A15 187 | 3 / 2 | 108 / 102 | 116 / 113 | 444 |
| S15 187 | 103 / 8 | 107 / 105 | 116 / 112 | 551 |

The three registered comparisons agreed at the published precision.
Each 95% interval uses 10,000 bootstrap samples with seed 2410.
The two paired comparisons resample all 117 recordings, keeping the
six plays of each recording together.

- L+S 240 minus L 240 gained 96 plays on 63 recordings and lost none,
  +13.68 percentage points [+11.11, +16.24].
- L+S 240 minus V3 200 lost 88 plays on 75 recordings and gained none,
  −12.54 points [−14.39, −10.54]. Of those 88, 77 lasted 15 s.
- L 240 missed 239 plays on 97 recordings. Replaying only the target’s
  saved first-grid hits within each labelled play, 165 misses passed at
  some other window placement and 74 never passed. The placement share
  was 0.690 [0.589, 0.796]. For this interval the scorer resamples those
  97 recordings and divides the total misses that passed elsewhere by
  the total misses in each sample. The replay considers the full range
  of grid starts. One extra search recovered 96 plays.

Of 14,040 labelled seconds, L 240 covered 9,349, L+S 240 covered 10,872
and V3 200 covered 12,045. The same events extended 73, 78 and 81 seconds
outside the labels respectively. Absence of false events on these
examples cannot establish equal risk on related versions.

## What a reader needs

The site provides instructions and links. The reader needs access to a
checkout for Rust sources, the generator and scoring scripts with their
local imports, and the 0854 digest list. The public exporter also reads
that list as an inventory of allowed names. The site withholds the three
tables under [decision 21](../decisions-queue.md#publication).
I used only `evidence_bundle.py export-public` with a fresh key outside
the bundle (mode 0600). The new manifest covers 1,404 material rows,
2,808 opportunities and 1,390 timed candidates. A new key changes
identifiers and table digests. Check the export against its own manifest.

The kit originally described the check as needing Python and the bundle.
The four files in B exclude the checker. I copied B and only
`evidence_bundle.py` to an empty directory outside the checkout.
`python3 -I -S evidence_bundle.py check --public B` reproduced all 40
comparisons, line for line with the checkout check. It needs neither
the inventory nor the key. The guides now name the separate checker,
the storage estimate, the digest checks and the point to switch from
scoring to export. The 1,212-mix threshold transfer uses separate inputs
and was outside this repeat.

I built the two material pages with Astro in scratch using Node 24.18.0,
`npm ci` and `npm run build`. The test used the new manifest and synthetic
placeholders for unrelated figure and audio inputs. Chromium followed the
links between the kit and recipe at 390 and 1280 CSS pixels. All six
recipe blocks and three kit blocks matched the Markdown. The standalone
command from the rendered page passed the same 40 checks. This verifies
the local instructions with a checkout. It does not check remote repository
availability or a deployed site.

## Resources

Indicative elapsed times on a shared machine, six CPUs. The release build
took 52.17 s and overlapped the 10 min 35.44 s download. From verification
through the checkout check took 9 min 57.43 s. The separate isolated check
took 40.81 s. The largest reported maximum resident set was 4,806,308 KiB
during generation.

| Stage | Seconds |
|---|---:|
| Verify archives and paths | 1.10 |
| Extract | 9.96 |
| Generate and compare | 14.98 |
| Make libraries and index | 34.84 |
| Six searches | 271.36 |
| Score | 221.96 |
| Export | 2.30 |
| Check | 40.83 |

The working directory used 8,597,760,769 apparent bytes with ZIPs and
extracted files retained, counting hard links once (`du -sb` on Linux).
Q used 4,311,550,441 bytes, R 35,886,496, score.json 825,975 and B
9,726,497. The separate build directory used 430,652,910 bytes.
See the [checklist](../session-170-checklist.md) for logs and retained files.

## Paired check after the repeat

After both studies finished, we compared the new evidence with the
original searches used in [1011](../experiments/1011-public-rescue-results.md).
The six files have different row orders. Sorting each pair of files by
line in the C locale gives identical bytes for all 1,404 rows. The
present-library report also matches byte for byte.

Running the [paired analysis](2026-12-21-public-rescues.md) on the new
`Q` and `R` reproduced the entire aggregate output. Of the 96 plays
found by searching again after a default miss, 94 also passed when we
shifted the windows on the original evidence. The shifted decision
found six more plays that the second search missed. This retrospective
check was separate from the 40 public bundle comparisons.
