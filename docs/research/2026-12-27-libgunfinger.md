# A Rust interface for identification

[Proposed ADR 0031](../adr/0031-embedding-gunfinger.md) ·
[Decision 24](../decisions-queue.md#24-embedding-gunfinger) ·
[Independent client](libgunfinger-probe/README.md)

The existing core can reproduce grouped plays. It leaves the caller
responsible for choosing compatible index, search and reporting operations.
Share those choices once, starting with the CLI. Keep identification
independent of how an app stores files and what it does with results.

## What runs today

Trace at `8f188aa0`. The two source roots below are
[CLI](../../crates/gunfinger/src/) and [core](../../crates/gunfinger-core/src/).

1. CLI `main` and `config` resolve flags, environment, configuration and
   defaults. `index` scans a library under its literal ignore rules.
   The core checks path, size, modification time and profile. Unchanged
   records can still need tags. Skip notes for failures and applicable
   length limits persist unless retried. The default length interval
   is 0 through 17 minutes. Probe with slack, decode at most the maximum
   plus a second, check decoded duration, extract peaks and save records.
   Tags and skip notes are separate from the searchable signal.
2. CLI `catalog::Indexable::find` selects current records from a live
   listing or a store. A missing root can fall back to its store with a
   warning. Other listing errors do not license a partial live search.
   Apply exclusions and length policy, report omissions, reject an empty
   searchable index. The peak store is authoritative. With exclusions
   bypass the saved index. Otherwise use it by default if profile, hash
   design, length policy and sources match, or rebuild. Cache the raw
   index before applying `Matcher::index`. A revision of source metadata
   is neither a content digest nor a permanent file ID.
3. `identify::run` preflights paths and plans a batch. For saved reports
   check ownership, collisions, source size and mtime, excerpt, playback,
   library revision and search settings including effective options.
   Skip current reports unless forced with `--again`. Open the catalogue
   while decoding the first pending query, reuse it across the batch
   and check query metadata around decode. Keep output, atomic saves,
   diagnostics and failure policy here.
4. `playback::PlaybackChoice` defaults to both. Append 41 key-lock
   rungs to 41 turntable rungs (0.92 through 1.08 by 0.004) for one
   search. Turntable changes time and pitch together. Key lock changes
   time alone. Each can run separately. Combining two finished lists
   would bypass joint line selection. For `gaps`, run turntable first.
   Core `gap_search` takes the complement of the segments of confident
   plays, keeps gaps of at least 10 s, pads by 10 s each way, clips and
   merges, searches key lock on rounded sample ranges, restores offsets
   and explicitly chooses `GapJoin::ConfidentFirst`. Suppress overlaps
   with confident detections first, then return survivors in hit order.
   Return the searched spans too.
5. The default is `Matcher::Fitted` with its index **and** options.
   `Index::skipping_fullest(0.01)` ranks nonempty lists by length,
   rounds the number to omit and keeps ties at the first retained
   length. It skips lookups in discovery only. In `search::lines`,
   pairs vote in their anchor's 10 s window on the first grid. Keep
   distinct lines (minimum three hits), link with nearby rungs and
   strong links across gaps enabled, then suppress competing chains
   per file. From ten hits, `refine` takes the chain speed from lines
   near the strongest compatible rung and measures again from samples
   with all lists for that file. A chain can disappear. Shorter chains
   stay weak. Rank by hits and suppress overlapping competitors at
   similar speed. The default fit is `ChainSpeed`.
6. Fitted confidence needs 240 hits in at least three windows.
   Possible starts at 60 hits. Opt-in shifted grading also tries a
   five-second shift on the same evidence. `--single-pass` instead
   uses all lists from the start, default links, no refinement,
   200 hits in three windows and no shifted option. The bare
   `search::search` uses default options. Passing an index prepared for
   fitted search to that function mixes policies. `search_peaks` cannot
   repeat the sample analysis at fitted speed.
7. `Report::new` uses core `plays::group` on possible or better
   segments of each file with gaps up to 90 s. Play confidence is the
   best segment grade. Speed and playback come from the segment with
   most hits. Totals describe evidence and never promote a play.
   `merge_same_audio` requires exactly equal ordered detections except
   for the file ID. Return every copy. This does not prove complete
   recording identity. The CLI adds the excerpt start only to query
   positions, reads tags, marks shared material and other titles and
   constructs schema 3. The plain tracklist groups entries, omits
   marked possible plays and compares visible names per ADRs 0017,
   0019 and 0030. The mark requires containment within one confident
   passage of another file (join gaps up to 10 s), after excluding
   same-track matches and copies. Keep detailed plays even when omitted
   there. This mark is separate from finding relations between files.
8. Optional `--under` requires library audio, masks known material
   and does a separate search. CLI `gaps` also finds repeats for
   estimates in uncovered intervals of at least 45 s. Neither operation
   defines the main search. Preserve both in the CLI with the original
   PCM and index still available. Keep report reuse and rendering tests
   separate from matcher comparisons.

The evaluation harness has its own orchestration. Its sweep calls
`Matching::search`, and its scan goes through `ladder_lines::search_audio`
and groups detections. Those paths share matcher primitives but do
not drive CLI `identify` or `Report::new`. Keep harness variants outside
the supported interface. Regression there cannot certify the extraction.

## What the probe establishes

[1401](../experiments/1401-library-results.md) compares a separately
built package to the executable. It uses today's public calls and
no CLI internals. The client builds records from direct PCM. The CLI
indexes generated WAV files and decodes the query itself. Both report
the same grouped evidence in all ten pairs. Replacing the default with
the older single pass changes evidence even on the exact copy.

The positive has one segment at native speed. The two gap pairs would
also pass with turntable alone. The probe cannot establish
multi-segment grouping, recovery in gaps, separation of versions,
behavior near thresholds or parity on compressed, stereo or long
inputs. The test stops at report fields that have core counterparts.
It neither validates the detector independently nor exercises the
proposed API.

## Proposed Rust boundary

Sketches only. The first change uses existing core types. Introduce
a playback choice distinct from `speed::Playback`, which describes
the motion found. Move the choice of ladders, gap dispatch, grouping
and copy merge into one synchronous operation. Keep CLI flags and
serialization in the binary.

```rust
enum SearchMode { Both, Turntable, KeyLock, Gaps }
enum Method { Fitted, FittedShifted, SinglePass }
struct PreparedIndex { index: Index, matcher: Matcher }
struct SearchIdentity {
    profile: String, hashes: String, matching: String, confidence: String,
    mode: SearchMode, method: Method, gap_design: Option<String>,
    grouping: String,
}

struct Grouped {
    plays: Vec<plays::SameAudio>,
    key_lock_ranges: Vec<(f64, f64)>,
    settings: SearchIdentity,
}
fn identify(
    prepared: &PreparedIndex, samples: &[f32], mode: SearchMode,
    grading: Grading, jobs: NonZeroUsize,
    progress: impl Fn(usize, usize) + Sync,
) -> Result<Grouped, Error>;
```

`PreparedIndex` takes ownership of a raw index with the current profile
and its matcher at load time, applies `matcher.index` once and keeps
that matcher for `options()`. Reject shifted grading for single pass
before search. Use the existing search and gap functions unchanged.
The effective method follows from preparation and grading. Keep
read access to the index for the CLI's optional searches. Allow the
CLI to derive settings from the same plan before loading for report
reuse. Preserve existing cache tags and schema. Empty ranges are
unambiguous because the result records the mode.

The CLI continues to resolve local IDs immediately and builds its
report from the grouped result. A future wrapper for an app would call
the same operation and resolve **every** ID into an owned key before
returning. Do not promise this internal API as a stable interface.

### A possible interface for an app

First try opening the existing peak store. Keep library selection
explicit. An app supplies an ordered list of current file descriptions
and unique keys, without needing the CLI's directory or fallback rules.
A store adapter can reuse the existing planning and two-pass build.

```rust
struct FileKey(u64);
struct Snapshot { prepared: PreparedIndex, keys: Vec<FileKey> }
struct Source { key: FileKey, asset: library::Asset }
struct Opened { snapshot: Snapshot, omitted: Vec<Omission> }
struct Omission { key: FileKey, reason: Reason }

fn open_store(
    root: &Path, store: &PeakStore, sources: &[Source], lengths: TrackLength,
    work: &mut Work<'_>,
) -> Result<Opened, Error>;
fn extract(pcm: Pcm<'_>, work: &mut Work<'_>) -> Result<Fingerprint, Error>;
fn build(
    ordered: &[(FileKey, &Fingerprint)], work: &mut Work<'_>,
) -> Result<Snapshot, Error>;

enum Grading { Original, Shifted }
struct Request { mode: SearchMode, grading: Grading } // default Both, Original
impl Snapshot {
    fn identify_file(&self, path: &Path, excerpt: Excerpt, request: Request,
                     work: &mut Work<'_>) -> Result<Identification, Error>;
    fn identify(&self, query: Pcm<'_>, request: Request,
                work: &mut Work<'_>) -> Result<Identification, Error>;
}
struct Identification {
    settings: SearchIdentity,
    origin: Duration,
    searched_samples: usize,
    plays: Vec<FilePlay>,
    key_lock_ranges: Vec<(f64, f64)>,
}
struct FilePlay {
    files: Vec<FileKey>,
    summary: Alignment,
    grade: Confidence,
    segments: Vec<Segment>,
}
struct Alignment {
    query: (f64, f64), file: (f64, f64),
    speed: SpeedRatio, playback: speed::Playback,
}
struct Segment { alignment: Alignment, evidence: Evidence }
```

Offer fitted preparation alone to start. Changing playback or grading
does not require another resident index. Return read-only views with
private fields. Reuse evidence internally and expose only supported
fields through accessors. Avoid coupling an app to research enums.
`SearchIdentity` includes the full profile ID, hash design, versioned
matching design, effective method and confidence text, playback, gap
design if applicable and a grouping version. An app records these with
its file mapping generation, source versions and query bounds. Keep
the generation with the submitted request. An app can then reject a
late result after replacement. The library cannot validate an arbitrary
generation supplied by an app.

The file list is nonempty, ordered for reproducibility and unranked.
The first path in CLI JSON is a reporting convention. Only confident
plays count as identifications. Keep possible plays explicitly graded
and offer a confident-only iterator, preserving time order. Overlapping
confident plays can represent a blend or related versions sharing a
passage. Report all the evidence without selecting a version. The
tag-dependent CLI mark on possible plays would not resolve that ambiguity.

Return the same summaries as core `Play`, including total windows and
hits via accessors. Keep shifted and combined counts on segments.
Positions are in seconds relative to the submitted buffer and indexed
file respectively. Evidence endpoints are first and last supporting
positions, not guaranteed cuts or continuous coverage. Key-lock ranges
describe searched intervals before sample rounding. Speed is reference
seconds per query second. Supply the requested excerpt origin separately
(zero for a buffer). Add it to the query clock exactly once for display.
Return the actual sample count even with no plays. The searched
duration is that count divided by the profile rate. An excerpt can
end at EOF before its requested duration. The file adapter checks
size and modification time before and after decoding, as the CLI does.
Reject a change and ask the caller to retry on a stable file. This
check cannot detect a change that preserves both metadata values.

An empty successful search returns no plays. A sub-ten-second query
cannot cover three 10 s windows on either grid. Moving the origin can
change evidence. Empty output cannot establish absence.

### Building and replacing an index

Check store ownership against the caller's specified library root,
then profile, source versions and length policy. Report missing, stale,
skipped, corrupt and out-of-range records as keyed omissions.
Reject duplicate paths or keys and an empty build. An app decides
whether a partial catalogue is useful
before installing it. A watcher requiring all additions must refuse
a build missing any of them. Check the actual built source table against
the key map after exclusions. Never zip the unfiltered input to the index.

For a small in-memory build, `extract` validates length and owns only
the reusable profile-stamped peaks and duration. Release PCM on return.
Permit independent extraction within one worker and memory allowance.
Build by counting and filling in the same declared order. Reuse
fingerprints on rebuild. No new serialization or changes to the store.
Reject mixed profiles, unaddressable frames and posting overflow.

`AssetId` indexes one snapshot alone. Removal or reordering can
renumber every survivor. Match CLI file order for parity. Compare
incremental updates with clean builds in that order. An app maps
stable keys to files, retains content versions and publishes a new
immutable snapshot only after success. No result retains the index.
Never infer identity from tags, a shared passage or a merged play.

### Samples, work and errors

`Profile::CURRENT` means 8,000 Hz mono float samples. The STFT uses
1,024 samples per frame, hop 128, bins 5 through 499, neighbourhood
half-widths 12 frames and 12 bins and floor −10 dB. Pin the entire
profile ID. Validate rate, nonempty length, finite values and checked
size before analysis. Reject a mismatched profile on reuse. A slice
alone cannot verify how an app downmixed, scaled, resampled or sought.
Use decoder-scale floats with no added clipping or normalization.

Prefer the file adapter for file input. Keep conversion in core
`decode` at the edge. For command parity
use the same FFmpeg executable and excerpt settings, first audio stream,
mono downmix, target rate and f32le output. Retain FFprobe handling,
stdin isolation, concurrent stderr draining, truncation checks, the
two-minute stall timeout and child cleanup. PCM bypasses conversion
only when already canonical. Compare decoded arrays before attributing
any file-vs-buffer difference to search. Never substitute a different
channel policy or concatenate separated gaps to simulate a whole mix.

```rust
struct Pcm<'a> { mono: &'a [f32] }
impl<'a> Pcm<'a> {
    fn current(mono: &'a [f32], rate_hz: u32) -> Result<Self, Error>;
}
struct Work<'a> {
    allowance: &'a mut Allowance, // workers, samples, bytes
    cancelled: &'a AtomicBool,
    progress: &'a (dyn Fn(Progress) + Sync),
}
enum Progress {
    Discover { done: usize, total: usize },
    Refining, SearchingGaps, Grouping,
}
enum Error {
    InvalidInput, DuplicateKey(FileKey), ProfileMismatch, EmptyIndex,
    SourceChanged,
    Capacity, BudgetExceeded, Cancelled, WorkerUnavailable, Decode, Store,
}
```

Carry offending values, limits, operation and source errors in actual
variants. Keep decoder and store errors distinct at the file adapter.
An input failure, cancellation or resource failure gives no partial
identification. Never treat a failure as absence.

Today callbacks run on workers after each block and rung, including
rungs batched by hop. Blocks cover 12 windows. The atomic count can
arrive out of order. Completion of discovery excludes linking,
refinement, grouping and report work. Gap mode reports only the first
turntable ladder. Preserve that signal initially. A later adapter can
coalesce counts by maximum within a phase and issue phase changes
after workers join. Callbacks must be short, thread-safe, nonblocking
and unable to reenter the same operation. Return is the completion
signal. No cancellation exists today. Add cooperative checks before
dispatch, between bounded chunks of pair and posting work, through
fitting and gap searches, and before returning. Stop scheduling, join
workers and release reservations. A file adapter must interrupt and
reap a running child too. Measure worst cancellation delay on dense
inputs before promising any bound.

Budget the resident snapshot, live query, workers, intermediate
lines, chains, gap work and result together. Float PCM costs 32,000
bytes/s, about 110 MiB/hour or 220 MiB for two hours. The packed
index alone costs `4 * postings + 4 * (2^21 + 1)` bytes, before file
tables, capacity slack and temporary allocations. It addresses at most
65,536 files, 65,536 frame positions per file and `u32::MAX` postings.
Include peak records, hash batches and sorting scratch during builds.
The current CLI can overlap index loading and decoding. Rebuilding
while serving can keep two indexes live.

Start with an exclusive borrow of one caller-owned allowance. Serialize
work sharing it and reject oversized requests without waiting. First
measure preflight estimates against observed peaks. Estimates cannot
enforce a cap.

For enforcement, keep the byte counter in a shared allocation owned
by the allowance and its outstanding reservations. Each fingerprint,
snapshot and owned result retains its own reservation. Release bytes
on drop of the last owner of that allocation, even after the mutable
borrow for the call ends. Both snapshots count during replacement.
Reject calls using a different allowance for a live snapshot. Temporary
charges end after workers join, including on failure. Charge borrowed
PCM once in the live working set. Limit decoded samples before buffer
growth, check arithmetic, use fallible reservations before allocations
and charge worker buffers and returned data before growth. Reject work
that cannot fit. Never truncate hits or prune candidates to fit.
Share a worker allowance across calls, builds and decoder processes,
including overlap. Use scoped workers and no nested pools. If a
replacement cannot coexist with the old index, reject the build.
An app can release the old index first and risk having no usable index
if the build fails.
Independent budgets cannot bound the process. Caller-retained data
and external decoder RSS require separate accounting. Today `jobs` is
per call,
allocation and scoped spawn can panic and there is no hard memory
limit. A wrapper alone cannot fix those limitations.

## Order of work and rejection tests

1. Plan one internal operation for the CLI with the existing
   index, matcher, sample slice, playback, window choice, jobs and
   progress function. Return grouped plays and searched ranges.
   Leave the existing report adapter responsible for tags and offsets.
   Compare today's explicit calls with that operation from the probe.
   Reuse core types. Do not add a builder, resource scheduler or new
   crate in this change.
2. Run the cheap direct comparison first on the unchanged parent and
   again on the candidate before its expensive scans. Keep the mandatory
   parent regression before any edits that could change detection.
   Require exact ordered file, segment, grade, evidence, position,
   gap and copy equality after mapping keys, plus unchanged CLI output
   and reuse decisions for fixed inputs. Exercise cold and warm caches,
   exclusions, duplicates with disagreeing tags, repeats, overlaps,
   shifted counts, both single ladders, combined and gap playback,
   single pass, masking, nonzero starts and several job counts. Include
   a non-unit key-locked recovery and a miss under coverage. Compare
   searched ranges directly. Include an overlap where a higher-hit
   possible detection competes with a confident one to distinguish
   the two join policies. Register synthetic burst schedules with
   time-only and joint time/frequency scaling, separated segments and
   shared passages before running. Compare conversion separately.
   Any unexplained difference blocks extraction.
3. Before adoption compare parent and candidate on identical inputs.
   Use the [staged procedure](../evaluation.md#before-changing-detection)
   in full with explicit access. Check provenance and locks, establish
   both parent scales before editing detection, then repeat small and
   NAS on the candidate. Inspect each sweep before scans. Require
   at least 95% recall within ±5% and zero wrong answers. Only decision
   5's checked development route permits retention of any of the
   seven known NAS errors on the same question and file, each at most
   once. Count each as wrong. The current NAS sweep still fails.
   Verify frozen questions and credits and audit immediately before the five scans.
   Stop on any
   new error or failed check. Include all three development mixes,
   two whole-cluster leave-outs and calibration. Run strict comparison
   on all six reports per scale against the frozen baseline and verified
   current parent, with `--no-rerun --strict`. Account for known v3
   differences individually. Never replace the baseline.
4. Study the watcher with existing tools before committing to a
   resident API. Keep the CLI as the first client. If only full reruns
   are safe, check whether subprocess use suffices for the workload.
   Before supporting an app, add validated snapshot construction, then
   limits and cancellation with fault injection, resource accounting
   and concurrent callers. Compile the independent probe using only
   the supported module. Repeat full regression for detection changes.
   Reorder, remove, replace and add files. Compare to clean rebuilds.
   Reject stale-key resolution, leaked reservations, unreaped children,
   partial results, silent omissions or any changed evidence under load.
   If a module cannot keep research options out of supported calls or
   clients must still duplicate policy, revisit the crate boundary.

### First study for an ID watcher

An app saves the mix revision, sample origin, coverage and settings,
and requests a fresh check when files arrive. Register paired trials
on authorized inputs before measuring. Start with one file and small
batches, exact copies, related unplayed versions and unrelated additions.
Include previously absent sources, covered blends, short gaps, cues
straddling both edges and omissions where nothing was added that plays.

Cross a full rebuilt library and additions alone with the whole mix,
saved gaps alone and padded gaps. Use the same frozen rule throughout.
Use the whole mix with the rebuilt library as the parity reference.
Score correctness separately against independent authorized truth.
Compare with the old whole-mix result too. Measure new correct files,
lost detections, new wrong confident files and affected mixes,
duplicate coverage, edge distance, shifted time origins, worker use,
peak memory and time. Report paired counts by mix and source family.
A small index can change the skip cutoff. Cutting a query changes
frame phase, windows, context and suppression. Neither shortcut
can establish absence or equal evidence. A missed new file or extra
wrong name defeats exact replacement. Fall back to the full rerun.
Check incremental updates against a clean rebuild separately.

Test a stronger control on default whole-mix playback. Give the
additions-only index the full rebuilt index's exact skipped hashes
(including tie treatment) via `Index::skipping_hashes`. Line selection,
chaining and overlap suppression are per file. This suggests comparing
all detections for the additions with the full search restricted to
those files, before grouping and after remapping IDs. Require exact
evidence equality, including order within file. This is a hypothesis.
Changing list lengths can change execution paths. A failure rejects
the shortcut. Even success would not update old files affected by
a changed skip set. Regroup all files for copy reporting. Exclude gap
playback from this property because coverage depends on other files.

Use the recurring-passage studies 0267–0268 for the retrieval question
and 0295–0296 before evaluating relations. A future `shared_passages`
operation would return pairs of file keys, aligned spans, speed and
support, with no play grade, selected title or automatic union. Measure
retrieval coverage and unrelated returns independently of naming a
played file. Defer drift and skip maps. Keep the open decisions on
channel repair, break search and related-version presentation separate.
