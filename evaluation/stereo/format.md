# Stereo notes v1

One UTF-8 JSON object per take, listener and save. Keep the entire file
private, including the checksum, codes and free text. The page never
copies the WAV path or file name into JSON. A seal separates passes in
the page. It cannot authenticate hand-edited files or prove full review.

| Field | Meaning |
| --- | --- |
| `version` | Integer 1 |
| `take`, `listener` | Local codes, 1–24 ASCII letters, digits, hyphens or underscores |
| `role`, `reader` | `ordinary` or `exercise`, and `independent`, `dj` or `informed` at the first pass |
| `audio` | PCM sample `rate` in Hz, stereo `frames`, file `bytes`, rounded `duration_ms` and `block_hash` |
| `position_ms` | Playhead at save. Seeking alone does not mark the notes as changed. |
| `stage`, `first`, `marks` | `draft` has null first and editable marks. `sealed` has the completed first array and null marks. `aided` includes the unchanged first array and separate working marks. |

The supported source is a RIFF WAVE file with a single stereo integer
PCM data chunk (format 1, 16 or 24 bit). The page plays a local object
URL and reads the file sequentially for the overview and content check.
For `block_hash`, SHA-256 each successive 4 MiB block of the entire file,
including any shorter last block, concatenate the binary digests and
SHA-256 that sequence. Store lowercase hex. Changing metadata also
changes this value. The overview samples every eighth frame within each
block. Use the recording itself for judgments.

Each interval has the following fields.

- `id` is a positive integer in creation order. `layer` starts with
  the first interval's id. A return gets another id and keeps the layer
  number. Best times on the same layer cannot overlap. An open interval
  extends to the end for this check. Different layers and plausible
  uncertainty ranges can overlap. Layer numbers are listener-local links,
  independent of deck or recording identity.
- `in` and `out` are triples of earliest, best and latest plausible
  integer milliseconds from the first WAV frame, including any silence.
  Use half-open intervals. Best in precedes best out. The plausible
  extremes may overlap. Equal limits record no extra range and imply
  no measurement precision. An open interval has null `out` and must
  be completed before sealing or handing off a completed aided pass.
- `support` is `heard`, `possible`, `disputed` or `no` (not heard
  on review). `notes` holds up to 2,000 UTF-16 code units.
- Only aided marks have `identity` (`unknown`, `candidate`, `family`,
  `exact` or `disputed`) and `ref` (a local reference code, same
  syntax as a take code, or empty unless exact). Original ids and layers
  remain in order. Later additions follow them. Compare against the sealed
  file and use the separate review sheet for adjudication.

## Repeating the page check

With Node, an existing Playwright installation and its Chromium, run
from the repository root. Set `TMPDIR` to an existing private scratch
directory. No server, site build or access to a recording is needed.

```sh
NODE_PATH="$M/website/node_modules" node evaluation/stereo/test.cjs
```

Here M is the checkout with Playwright installed. The script creates a
fresh directory for its generated WAVs, downloads and screenshots and
prints the path. It checks playback, keys and pointer seeking, overlapping
intervals, returns, boundary review, invalid edits, undo, save warnings,
pass separation, rejected files and reopening in an offline context.
Inspect the captures for legibility. The checks cover visible control
labels and horizontal overflow. They do not measure human timing, confirm
hardware routing or substitute for assistive technology or macOS testing.
