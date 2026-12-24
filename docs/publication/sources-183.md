# Which source terms apply to the guide and the window study?

Checked 24 December 2026. Keep the [publication holds](audit-179.md)
and [repository hold](audit-180.md). The strongest evidence for sharing
sound covers the credited Beat Doctor remix only. The largest gap is
the authority to reuse individual recordings in the UnmixDB experiment.
These are findings for the author and questions for Polish counsel.
No release, clearance or change to [D21–22](../decisions-queue.md#publication).

## The guide

All five local MP3 sizes and SHA-256 digests match the development rows
recorded on 19 December in [0820](../experiments/0820-public-mixes-downloaded.md).
The [credits](figures/data/fig2-grid/credits.json) distinguish the roles.
Here and below, digest prefixes identify the copies. Saved pages support
the acquisition notices. Today's links corroborate them without proving
what the sites served at first release or whether they still serve those
bytes. Toucan published no digest with these files.

| Input | Evidence and limits |
|---|---|
| T10 4, `ad745169` | [tou272](https://www.toucanmusic.com/releases/tou272), 28 June 2010, track 1, 5:16, download 338. Album, number, artist and Beat Doctor remix title agree. The EP specifically offers BY 4.0 including commercial use with artist and label credit. The [2010 mix](https://www.toucanmusic.com/mixes/tou2010) links the same file under a broader compilation notice, BY-NC 3.0. [tou258](https://www.toucanmusic.com/releases/tou258), 28 May 2009, track 2, 5:42, download 297, is the original mix under BY-NC 4.0. |
| T10 2, `9992602a` | [tou268](https://www.toucanmusic.com/releases/tou268), 22 January 2010, track 1, 7:02, download 326, BY-NC 4.0. Tags name Redmann, Andrew Amery and Toucan Music. The label says Beat Doctor reused the vocal and melody of the Psychadelik Pedestrian version on [tou202](https://www.toucanmusic.com/releases/tou202), 8 March 2005, now BY-ND 4.0. Check authority for the remix separately. |
| T10 2-mixpage, `3cd8bf4f` | 364.64 s. The mix page dated 31 December 2010 and [Best Bytes Volume 2](https://www.toucanmusic.com/albums/toulp6), 25 October 2013, both link download 74 under BY-NC 3.0 Unported. The album describes remastering. Album tag, track 17 and 6:05 duration agree. The 2010 year tag does not date the master. No basis to apply the EP’s 4.0 entry to this copy or identify the file used in the original DJ mix. |
| B1 5, `829cd713` | [Olenergy](https://ccmixter.org/files/qpec/16673), 14 September 2008, 3:56. The file names Charlie Bit Me (qpec), credits Trifonic and points back to the same upload. Retain both names. |
| B1 9, `b9518d15` | [William Berry](https://ccmixter.org/files/williamberry/11743), 21 September 2007, marked replaced 20 November 2007, 3:43. File credit agrees. The hash identifies the file offered after replacement. The first upload and the change itself remain unverified. |

Both ccMixter files match the saved API SHA-1 values (files 17726 and
11638 respectively). Their copyright frames and music pages specify
BY-NC 3.0 Unported. The footer covers site text and images. Follow the
[track terms](https://ccmixter.org/terms) separately. The [three linked
sample sources](figures/README.md#material-and-licences) carry the same
music notice. The [vocalist’s comment](https://ccmixter.org/reviews/CC_Asia_Band/15953)
does not establish translation rights. No inference about sample audibility,
clearance or identity with the compilation audio.

**Player.** The reference export’s `made.credit.file_sha256` matches T10 4.
The [recipes](figures/README.md#the-audio-excerpt) and 0880/0980 distinguish
the 140–160 s cut from the measured renders. Stereo Opus (`6aa30553`)
reports 20 s and carries title, artist and BY tags. Stereo AAC-LC
(`1c24611d`) has an encoder tag only. Its 44,100 Hz media duration includes
1,024 extra samples. The edit list starts at 1,024 and presents 882,000
samples, exactly 20 s. The 50 ms fades and target bit rates are recipe
evidence. The headerless PCM (`98c7c208`) has 334,080 bytes, consistent
with the [cut script](../../scripts/analysis/figure_excerpt_pcm.py):
167,040 signed 16-bit mono samples at 8 kHz, half scale, no fades,
139.616–160.496 s. The download includes both margins. The
[8 kHz mono control](../../website/src/figures/SoundPicture.svelte)
plays only the central 20 s (140–160 s) from this PCM.
We checked metadata and lineage without decoding,
regenerating or proving sample equality.

Keep the [portable notice](figures/audio/ATTRIBUTION.txt) with all three
files, plots and controls. [BY 4.0 §§1–3](https://creativecommons.org/licenses/by/4.0/legalcode.en)
allows sharing and adaptation within the grant, including timed visuals.
Keep supplied notices, modification history and source links, with no
implied endorsement or downstream restrictions. [Toucan](https://www.toucanmusic.com/licensing/)
asks for its homepage link and flags some sample restrictions generally.
Confirm coverage of underlying works, remix, master, performers and samples
if relying on the offer across releases. The compilation and original
notices alone do not invalidate a separate authorised offer.

**Guide Figure 2.** This audit covers three of the 21 indexed files and
the two unindexed surroundings. The other 18 indexed files remain
outside the audit. Both targets start at source second 60. The EP file
is the Redmann target and the short file is an indexed alternative.
The browser’s grid uses only the other example and aggregate context.
The [full exports](figures/README.md#material-and-licences) include timing
patterns. Review what can be recovered or linked before releasing them.
[BY-NC 3.0 §§3–4](https://creativecommons.org/licenses/by-nc/3.0/legalcode.en)
and [BY-NC 4.0 §§2–3](https://creativecommons.org/licenses/by-nc/4.0/legalcode.en)
matter for the local copying and edits too. Keep change records and credit
each source. Do not automatically impose NC on independent measurements.

## UnmixDB v1

[Zenodo](https://zenodo.org/records/1422385) and [DataCite](https://api.datacite.org/dois/10.5281/zenodo.1422385)
agree on Schwarz and Fourer, issued 20 September 2018, BY-NC-ND 4.0.
Cite the [version DOI](https://doi.org/10.5281/zenodo.1422385) and their
ISMIR 2018 paper as requested in the [README](https://zenodo.org/records/1422385/files/README.txt).
[Zenodo’s metadata waiver](https://about.zenodo.org/terms/) does not
establish terms for deposited files. The README describes splicing
beginnings and ends from the [JKU collection](https://www.cp.jku.at/datasets/fingerprinting/)
(Sonnleitner, Arzt and Widmer, ISMIR 2016). JKU links BY-NC-ND 3.0
Unported for DJ mixes and links the same deed when describing the
references as free or CC. [Mixotic](https://www.mixotic.net/about.php)
states BY-NC-ND 3.0 Unported for its mixes.
Each ZIP’s `license_link.txt` points to BY-NC-ND 3.0 Unported.
Keep all three layers separate.

All three ZIPs match Zenodo MD5 and [recipe sizes and SHA-256](unmixdb-window-test.md#data).
The same attribution file occurs in each. For each development set the
track list and attribution paths agree. Matching basenames after removing
`.excerpt40` and normalising UTF-8 to NFC accounts for all 141 excerpts.
No licence or copyright frame appeared in the ID3v2 headers checked.
Ten references in 281 lacked those headers. Use the accompanying records.

| Playlist for context | Reference notices in the archive | No License field |
|---|---|---:|
| [044, Cotumo](https://www.mixotic.net/free-dj-sets/mixes/44/cotumo-pentagonik-labelmix) | 40 BY-NC-ND 2.0 Germany | 4 of 44 (Pentagonik 007) |
| [222, echtZEIT](https://www.mixotic.net/dj-sets/rave-progressive-tech/222) | BY-NC-SA 2.5 (English deed locale) and BY-NC-SA 3.0, one each | 11 of 13 |
| [281, EE7A](https://www.mixotic.net/dj-mixes/hypnotic-techno/281) | 28 Digital Diamonds BY-NC-ND 3.0 (port unspecified), seven BY-NC-SA 3.0 Germany, three BY-NC-SA 3.0 Unported | 46 of 84 |

The 61 gaps mean no explicit field, not unrestricted use. Check historic
terms with the compilers and labels. [Broque’s general notice](https://www.broque.de/label/info-de)
links BY-NC-ND 2.0 Germany. Compare 222’s [Function](https://www.broque.de/label/en/release/mp3-download-en/1281-050-max-cavalerra-the-bigger-the-better-ep-2),
[She Is and two remixes](https://www.broque.de/label/en/release/mp3-download-en/1923-060-niedermeier-whitehead-mind-loss-e-p-2)
and [Bullet of Choice](https://www.broque.de/label/en/release/mp3-download-en/1961-061-max-cavalerra-eternity-e-p),
plus twelve entries from Broque 101 in 281. A catalogue match cannot prove
the grant for an excerpt. [Digital Diamonds](https://www.digital-diamonds.com/home)
links 3.0 Unported today. [Hope (John Massey Remix)](https://bleepsequence.bandcamp.com/track/hope-john-massey-remix)
appears on the playlist but has no matching title or filename among the
281 references. Do not transfer its BY-NC-SA 4.0 notice to them.

## Separate decisions before publication

- **Inputs.** The [generator](../../scripts/analysis/unmixdb_window_plays.py)
  uses supplied labels for mixes with audio to divide the references into
  117 targets and 24 possible surroundings. It decodes all 141 and creates
  702 new queries (15/20/25 s, cuts or fades, 0.97 speed). The study
  does not run on the DJs’ sets. [ND 4.0 §§2–4](https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode.en)
  allows noncommercial creation and reproduction of adaptations within
  scope but excludes sharing adaptations. [ND 3.0](https://creativecommons.org/licenses/by-nc-nd/3.0/legalcode.en)
  and [German ND 2.0](https://creativecommons.org/licenses/by-nc-nd/2.0/de/legalcode.de)
  lack that express adaptation grant. Confirm authority for splicing,
  retiming, mixing, retention and downstream research, including past
  runs. Check each SA version before sharing adaptations. Leave sounds,
  renders, archives and track lists out of distribution.
- **Results.** Prefer aggregate counts and phase bins with methods,
  citations and archive checksums. The material page links the recipe’s
  digest list. Its 141 decoded paths disclose the reference filenames.
  Query numbers follow sorted targets, so the recipe and archives can
  restore the mapping. Review that list, the runner’s pinned digest and
  links separately before promising an aggregate-only distribution. Review 0851 separately for source identifiers,
  order and timing. For a reduced table test whether local keys, seeds,
  ordering or joins reconstruct the catalogue. Drop those links and
  unnecessary precision before reassessment. Keep all three [kit tables](evidence-schema.md)
  withheld. Material names sources, opportunity records candidates and
  evidence adds timed patterns. Review recording linkage and recoverable
  expression independently of database reuse. Check every reachable
  repository revision, including earlier credits and media.
- **Polish advice.** Under the [Copyright Act](https://eli.gov.pl/api/acts/DU/2025/24/text/U/D20250024Lj.pdf)
  arts 1–3, 18, 21⁴, 26³, 86¹ and 100, ask separately about creative
  selection, protected sound and performance, and non-waivable on-demand
  remuneration even for free BY playback. Under the [Database Act](https://api.sejm.gov.pl/eli/acts/DU/2024/1769/text.html)
  arts 2, 6–8a and 10, check qualifying investment, maker, term,
  substantial transfer, repeated extraction and whether a new database
  triggers ND §4. Test lawful access, express machine-readable reservations
  and necessary retention for mining. No opt-out audit or institutional
  exemption assumed. Mining alone does not establish a right to publish.
- **Tips.** A free educational site without solicitation gives the
  clearest NC case. An unrelated personal tip link is weaker evidence
  of compensation than a request beside music or downloads. Voluntary
  payment without perks does not settle primary purpose. Before adding
  project tips, review ongoing NC uses and future runs, or obtain separate
  permission. The BY-only excerpt has no NC condition of its own.
