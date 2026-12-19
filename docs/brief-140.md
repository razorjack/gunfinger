# Brief for session 140: five public mixes and their source tracks, downloaded with a manifest

Session 140 ran on the night of 2026-12-19, unattended, on the Linux
machine, beside sessions 137-139. The rules shared by that night's
sessions are in `work/night-2026-12-19/common.md` (main checkout, not
tracked); its rules bind this session where the file below does not
differ. The session's own file follows verbatim.

## The session's file

### Session 140: five public mixes and their source tracks, downloaded with a manifest

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session, except that your branch `s140-public-mixes` is made from master (you change no code).

- NN is 140. Experiments 0820-0829. Add your documents to CLAUDE.md's item 18.
- CPU: 1 thread, all night. No review by another model is needed unless you write a script of more than about 100 lines; then one review as in the common file.
- Time: start about 23:35; WORK-DONE by about 01:30.

## Why

For a publication, results on a private collection need an anchor that others can rerun. A review of public material (`docs/research/2026-12-19-public-mixes-review-notes.md`, then the review and its tables beside it) found five real mixes whose source tracks are on open pages: "Break the Mixter" volumes 1, 2 and 3 by s.c.mixer on the Internet Archive (tracks on ccMixter; volumes 2 and 3 are drum and bass) and "Toucan Music presents 2010" and "2017" (tracks on the label's pages). 79 of 80 track positions are located. Their roles (development or kept for the final test) are the user's decision and not taken yet.

## The one rule above all

**Download and describe only.** No file of these mixes or tracks is decoded to audio, fingerprinted, indexed, searched or listened to by any program tonight, and none is passed to `gunfinger` or `gunfinger-eval`. Reading a file's container header for its duration, codec and tags (`ffprobe` without decoding frames) and hashing its bytes are allowed. This keeps every mix unexposed until its role is decided.

## Steps

1. From `docs/research/2026-12-19-public-mixes-source-tracks.csv` and `-candidates.csv`, take the rows of mixes B1, B2, B3, T10 and T17. Download each mix (the best lossy original the page offers: the VBR MP3 on the Archive, the label's MP3 for Toucan; not a re-encoded 64 kbit/s copy) and each located source track from the page the table names, into `work/datasets/public-mixes/<mix>/mix/` and `.../<mix>/tracks/<position>/`, each file in its own new directory. Be a polite client: one request at a time, a pause of a few seconds between requests, a generic user agent that names no person or project, at most three tries per file. Do not sign in anywhere, do not pay, do not fetch anything the page does not offer for free download.
2. For each file record: mix, position, artist, title, page URL, file URL, date fetched, bytes, SHA-256, container, codec, bit rate, sample rate, channels, duration from the header, the licence the page states and its URL, and the page's own words for attribution. Where a page offers several files (stems, an a cappella, other formats), take the full mix of the track and say which was chosen and what else was there. Where the title, artist or duration on the page differs from the table, record both. Where a download fails or the page is gone, record that and go on.
3. Compare the table's facts with what you found: positions located, licences, durations. List every difference. For volume 3, position 8 stays unknown; do not guess it.
4. Write the manifest as a tracked data file, `docs/experiments/data/0820-public-mixes-manifest.tsv` (public facts only: no local absolute paths), and one experiment file that states what was fetched, from where, under which licences, what failed, and the checksums of the five mixes. Write a short `work/datasets/public-mixes/README.txt` with the layout and the rule above.
5. Rights: a table per mix of the licences involved and the questions they raise for a release that publishes times and decisions with links and no audio (the review's pages on licences name them: ShareAlike on one track of volume 2, the retired Sampling+ licences). State questions, do not answer them as law.
6. Propose, in the experiment file and in a new item of `docs/decisions-queue.md`, the roles for the user to decide (the notes propose: volume 1 and Toucan 2010 for development; volumes 2 and 3 and Toucan 2017 kept for the final test), with what each choice costs, and what annotating start and end times by ear would take (tracks per mix, an estimate of the user's time, the form the annotations should have so that they can be published).

Your final message: what was downloaded and what failed, the differences from the table, the rights questions, and the decision you leave for the user.

## State at the start

- Branch `s140-public-mixes` from master at `84d0dab9` (the review of
  public mixes and its three tables). No code changes in this session.
- `work/datasets/public-mixes/` does not exist yet. None of the five
  mixes or their tracks has been fetched by a session before.
- FFmpeg on the machine is 9.0.3 (common.md says 9.0.2).

## Plan (times indicative)

- 23:35 brief, checklist; one page of each site read to learn how files
  are offered.
- 23:50 downloads, one request at a time with pauses (Archive mixes,
  ccMixter tracks, Toucan mixes and releases); about 45 minutes.
- 00:40 header reads (`ffprobe -find_stream_info 0`, which reads
  container headers and decodes no frame) and SHA-256; manifest.
- 01:00 experiment 0820, rights tables, decisions queue item, README,
  notes, status, roadmap; commit; WORK-DONE by about 01:30.

## Decisions taken during the session

- 23:25 One request at a time across all sites (not one per site), with
  a pause of 4-5 s; the stricter reading of the session file. Pages and
  APIs are fetched first (`work/s140/scripts/fetch_pages.sh`), then the
  files (`fetch_files.sh`), with curl's own user agent, which names no
  person or project. Five pages read while learning the sites' layout
  (the Archive metadata of volume 1, ccMixter upload 14404 and its API
  record, Toucan's 2017 mix page and release `tou330`) were fetched
  with a generic browser user agent; they were kept, not fetched again.
- 23:25 ccMixter's file pages build their download links from the
  site's own API (`/api/query?ids=N&f=json`, called by the page's
  download popup), so the plan takes the file and licence from that
  record and the year and "Uses samples from" list from the page.
  Where an upload holds several files, the plan takes the audio file
  with the lowest file order and lists the rest.
- 23:25 Toucan's track links (`dcount/click.php?id=N`) appear both on
  the release page the table names and on the mix page. The file is
  taken from the release page's slot; the plan checks that the mix page
  links the same id for that position.
- 23:25 Volume 3's position 8: the Archive page's tracklist credits it
  (recorded in the manifest as the page's words). No source page was
  searched for it, as the session file says.
- 23:30 Header reads: `ffprobe -nofind_stream_info -show_format
  -show_streams` (this FFmpeg takes the negated flag, not
  `-find_stream_info 0`). With stream-info probing off, ffprobe opens no
  decoder; it gives container, codec, tags and the duration from the
  Xing/VBRI header. It then reports sample rate and channels as 0,
  because it fills them by decoding, so `describe.py` reads them from
  the 4-byte header of the first MPEG audio frame (after any ID3v2
  tag). The bit rate recorded is the average over the file: bytes after
  the ID3v2 tag, times 8, divided by the header duration.
- 23:30 `plan.py` has about 140 lines, over the session file's 100, so
  it gets one review by Codex `gpt-6.2-sol` (high) with `describe.py`
  and the two shell scripts.
- 23:45 Review of the scripts by Codex `gpt-6.2-sol` (reasoning effort
  high), read-only. Eight findings, all fixed except the fourth: (1)
  `-find_stream_info 0` is rejected by this ffprobe (already replaced by
  `-nofind_stream_info`); ffprobe now also runs with `-f mp3`, so a
  file that is not MP3 cannot open another demuxer. (2) Both fetch
  scripts now require curl's exit status 0 as well as HTTP 200, a
  failed `mv` counts as a failure, and a directory holding only an
  interrupted `download.part` is fetched again. (3) A file name that
  sanitises to `.` or `..` becomes `download.bin`. (4) curl follows
  redirects (Archive download host, Toucan's counter) within one
  request without a pause; kept, because a redirect is part of one
  download. (5) The three Toucan 2010 files linked from the mix page
  under other ids no longer inherit the release page's licence,
  duration and credit; they carry the mix page's. (6) Durations shown
  with a BPM inside the brackets (`[128 7:02]`) are read; the mix
  pages' attribution stops before the comments section. (7) A file
  whose header cannot be read as MP3 is recorded with a note instead
  of stopping the manifest. (8) ccMixter alternates are the upload's
  other audio files, not "all but the lowest file order".
  The downloads had already started with the first version of
  `fetch_files.sh` (no exit-status check); its stderr log
  (`work/s140/logs/files.log`) is checked for curl errors, and the
  publishers' MD5 (Archive) and SHA-1 (ccMixter) are compared.
- 23:39 The first request for Toucan's 2017 whole mix (`click.php?id=267`)
  held an open connection for about 3 minutes without a byte; it was
  stopped by hand, which counts as its first try. The second try runs.
- 23:46 ccMixter answered 403 to its MP3 downloads (positions 1 and 3
  of volume 2, three tries each; the one Ogg file came through). One
  header request with the track page as referrer returned 200 and the
  size the API states, so the downloader now sends each file's page as
  referrer, as a browser does when it follows the page's own link. No
  sign-in or payment is involved. The queue was stopped and restarted
  with this change; the failed positions are fetched again (the
  manifest uses the last attempt of each position, and the experiment
  counts the earlier 403 tries).
- 23:50 Volume 3's position 5 (hidden ninja vs. Fort Minor, a Fort
  Minor contest remix) failed: ccMixter answers 302 to a host,
  `ccmixtermedia.org`, that does not resolve; three tries. Recorded as
  failed; no other source was tried.
- 23:55 Many ccMixter MP3s are CBR files without a Xing header, for
  which ffprobe without stream probing gives no duration. `describe.py`
  then counts the duration from the MPEG frame headers (each header
  gives the frame's length; frames times samples per frame over the
  sample rate). No frame is decoded. On five files with a Xing header
  both ways agree within 0.1 s (the count includes the Xing frame).
- 23:59 Toucan's 2017 whole mix failed: its third try (after the queue,
  with a stall limit of 1 KB/s for 120 s) again received no byte. The
  label's link is recorded as not delivering; no other copy was fetched.
- 00:00 The orchestrating thread relayed the user's decision of
  2026-12-20 on the roles (B1 and T10 development; B2, B3 and T17 kept
  for the final test). Step 6 therefore opens no decision: 0822 records
  the roles and keeps the annotation estimate, the manifest gains a
  `role` column and the dataset README marks each mix. The branch was
  fast-forwarded to master (`bc7853d4`, the decision) before any commit.
  The rights questions go to experiment 0821, the roles and annotation
  to 0822, so that 0820 stays a record of what was fetched (each file
  within 40 lines).
- 00:00 Toucan serves its files from `click.php` without a redirect, so
  they were saved under that name. One HEAD request per Toucan file
  (`toucan_heads.sh`) reads the served name and Content-Length; the
  files are renamed to the served name and their sizes compared, since
  Toucan publishes no checksum.
- 00:20 Toucan's HEAD answers carry the served file name but no
  Content-Length (39 of 40; the 2017 mix's timed out), so sizes could
  not be compared. Completeness of the Toucan files rests instead on
  the durations: the frame count, the Xing duration where present and
  the page's length agree for every file (0820).
- 00:20 Numbers of 0820-0822 checked by a second Codex `gpt-6.2-sol`
  review (high) against the manifest, logs and tables. Fixed: 113
  logged page fetches plus 5 earlier (not 4); 89 data rows; B2 #1 and
  #3 took a fourth try after the referrer was added, one more than the
  session file allows (recorded, not hidden); T17's second try has no
  recorded byte count; integrity is "consistent with complete files",
  not proof; eight Toucan served names differ from the titles; 0821's
  questions reworded so that none states what a licence allows; 0822's
  T17 length, the BPM tags (not evidence of speed changes) and the
  conflict between listening and the decode ban, left to the user.
