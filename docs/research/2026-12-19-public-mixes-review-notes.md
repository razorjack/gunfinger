# Notes on the review of public mixes and reproducibility (2026-12-19)

The user asked GPT Pro a second question for the publication: which
real DJ mixes are published under an open licence together with their
source tracks, and how published work makes results checkable when the
audio cannot be shared. Its report is kept in
`2026-12-19-public-mixes-review.md`, with three tables:
`-candidates.csv` (34 mixes), `-source-tracks.csv` (367 track positions
with their pages and licences) and `-evidence.csv` (the sources read).
The copies are unchanged apart from em dashes, replaced by en dashes.
These notes say what was checked and what it changes. Nothing here is a
decision of the user, and nothing here is legal advice.

## What was checked

- The three "Break the Mixter" mixes by s.c.mixer exist on the Internet
  Archive with the lengths and the licence the report gives (CC BY-NC
  3.0; 56:08, 55:29 and 56:00), each with MP3 and Ogg files.
- "Toucan Music presents 2017" is on the label's page under CC BY-NC
  3.0, with a download for each track.
- Six source-track pages drawn at random from the table (ccMixter and
  Toucan) answered.
- Not checked: that each page's audio is the version played, any
  licence beyond the mix pages, and every other mix of the table.

## What it gives us

1. **Public drum and bass mixes with their tracks.** Volume 2 ("Warm-up
   Drum & Bass", 15 of 15 tracks on ccMixter) and volume 3 ("Hi-energy
   Drum & Bass", 14 of 15) are real mixes of the collection's own
   genre. Their source tracks are tagged from 151 to 190 BPM, so the DJ
   must have changed their speeds by several percent, which the
   ladder's speed settings are made for. Volume 1 (electro breaks, 15
   of 15) and Toucan's 2010 and 2017 mixes (18 and 17 tracks, all
   located; two pairs of an original and its remix in 2017) widen the
   styles. Together about 5 h 23 min and 79 of 80 tracks.
2. **Their limit.** Tracks of 3 to 6 minutes in mixes of 56 minutes are
   long plays. No page shows a play of 15 to 25 s or a double drop.
   These mixes can anchor "the engines find real plays at real speeds
   on public material", not the finding about short plays. That finding
   needs generated plays (UnmixDB's open half) or mixes the user
   annotates.
3. **No times.** Every tracklist is ordered and untimed. Start and end
   times have to be written by ear, by two listeners where possible,
   before any search is read.
4. **Mixotic.** Its archives return a sign-in page to everyone, not
   only to us, and most of its tracks can no longer be found elsewhere
   (0 of 12 to 8 of 18 per mix). The comparison with the 2016 paper
   depends on getting those three archives.
5. **Reproducibility.** The report's advice, which agrees with the
   adviser's of the same day (`work/advice/astra-2026-12-19.md`): run
   the same frozen settings on public material and on the private
   collection; publish manifests, annotations, exact queries, index
   membership, each method's decisions including "no answer", and a
   scorer that recomputes every table offline; keep peaks, hashes and
   the index of the private collection unpublished. ISMIR 2027 asks for
   an ethics section and encourages a reproducibility paragraph.
6. **Licences.** The mixes are CC BY-NC; several source tracks carry
   ShareAlike or the retired Sampling+ licences. The safe form of a
   release is times and decisions with links to the pages, without
   copies of audio.

## Proposed roles, for the user to decide before anything is searched

- Development: volume 1 (electro breaks) and Toucan 2010.
- Kept for the one final test: volumes 2 and 3 and Toucan 2017.

Session 140 only downloads the five mixes and their tracks with a
manifest of checksums and licences. No file is decoded, fingerprinted
or searched until the roles are decided and the kept mixes are
committed as kept.
