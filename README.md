<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/gunfinger-hand-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/gunfinger-hand-light.png">
    <img src="docs/assets/gunfinger-hand-light.png" alt="Gunfinger's hand making a gunfinger gesture and holding a vinyl record with an orange label" width="320">
  </picture>
</p>

# Gunfinger

Gunfinger finds tracks from your music collection in a DJ mix and prints
a tracklist. It compares the audio, so a vinyl rip can match a record
the DJ played a little faster. The names come from your files. Everything
runs locally on macOS or Linux.

Here’s what we got for Stakka & Skynet’s *Knowledge Magazine* mix,
56 minutes of drum & bass on vinyl, with 265 files in the library.

```console
$ gunfinger identify "Stakka & Skynet - Knowledge Magazine Mix (2000).m4a"
 1.    0:00  Stakka And Skynet - Nightlore
 2.    4:45  Stakka & Skynet - Decoy
 3.    9:45  Konflict - Star Trails
 4.   14:22  Stakka & Skynet - Pathogen
 5.   17:32  Stakka & Skynet - Clockwork
 6.   21:22  Kraken - Side Effects (Teebee remix)
 7.   25:20  Kraken+Arkane - Dominion  (also: KRAKEN - dominion)
 8.   31:03  Kemal And Paul Reset - Kontempt
 9.   37:07  Stakka & Skynet feat. Kemal an - Bios-Fear
10.   43:22  Stakka + Skynet - Logistics
11.   49:46  Stakka & K.Tee - Auto Ignition
```

All eleven tracks are here in order. At 25:20 two files matched
*Dominion*. Their tags differ, so you see both names. The cut-off artist
on *Bios-Fear* also comes straight from a tag. Gunfinger leaves the
files alone.

There’s a third detail you can’t see in the tracklist. The library
contains a later remix of *Clockwork*. It matched for 18 seconds inside
the original. Gunfinger kept that weaker match in the
[detailed report](docs/cli.md#reading-a-report) and left it out of the
list of tracks played.

**Proof of concept.** We built Gunfinger for jungle and drum & bass,
with pitch and tempo moving together by up to about 8% either way.
It also checks for changes of tempo with the key held steady. You need
copies of the records you hope to find. A short play can go missing,
and an edit or remix sharing enough audio can get a confident match
of its own. [See the results and limits](#results).

## Getting started

Use stable Rust (the workspace specifies 1.89 or later) and put
`ffmpeg` and `ffprobe` on your `PATH`. For playback you’ll also need
`ffplay`. Install FFmpeg with `brew install ffmpeg` on macOS,
`sudo apt install ffmpeg` on Debian or Ubuntu, or
`sudo dnf install ffmpeg` on Fedora with RPM Fusion.

From the root of this checkout, build the CLI and add it to this shell’s
path.

```sh
cargo build --release --locked -p gunfinger
export PATH="$PWD/target/release:$PATH"
```

Choose a folder of individual tracks and a mix to search. Replace both
paths below with yours. Give the library its own directory for
fingerprints, outside the music folder.

```sh
music="$HOME/Music/library"
mix="$HOME/Mixes/set.m4a"
export GUNFINGER_PEAKS_DIR="$HOME/.local/share/gunfinger/peaks"

gunfinger index "$music"
gunfinger identify "$mix" --library "$music" --save-dir "$HOME/Mixes/reports"
```

The first command decodes the tracks and saves their spectrogram peaks
and tags. Run it again after changing the library. It skips unchanged
tracks. The second prints a tracklist and saves a JSON report. With the
example paths you can now inspect every match without searching again.

```sh
gunfinger show "$HOME/Mixes/reports/set.json" --format human
```

## Usage

Start times mark the first evidence Gunfinger found. During a long blend
you may hear the changeover much later. A line marked `(possible)` is
a lead, too weak to count as an identification. If there are no entries,
you’ll see `no tracks found`.

With only seven of the twelve tracks in my 2003 mix indexed, the first
two entries look like this.

```text
       0:00  ID - ID (2:25 without a confident match; about 1-2 tracks)
 1.    2:25  Future Cut - The Specialist
       6:43  ID - ID (7:57 without a confident match; about 1-3 tracks)
 2.   14:40  Tee Bee - Two Faced
```

`ID - ID` marks at least 45 seconds without coverage by a confident
play. The gap at 6:43 holds two tracks. Gunfinger estimates a range
from repeated passages. Two records built on the same break can
look like one. [Read the full example](docs/cli.md#when-a-name-is-missing).

## Configuration

To use the same library in another shell, set both paths in
`~/.config/gunfinger/config.toml` (under `$XDG_CONFIG_HOME` if set).
Use the same paths you indexed.

```toml
library = "~/Music/library"
peaks_dir = "~/.local/share/gunfinger/peaks"
```

Now `gunfinger index` and `gunfinger identify mix.m4a` work from any
directory with the binary on your path. Without a setting, the peak
store defaults to `work/peaks` **in the current directory**.
Use `gunfinger doctor` to check the settings, tools and files.

[The CLI guide](docs/cli.md) covers exclusions, offline use, batches,
playback, short plays, quieter tracks, listening and exports.

## How it works

The fingerprint describes pairs of peaks in a spectrogram. Each pair
points to places in library files where it occurs. Individual pairs
are common. When many pairs point to the same file and agree on where
the music is playing, we can estimate its speed and position.

At 33:20 in the example, the pairs in ten seconds of audio pointed to
**every file** in the library at one trial speed. For *Kontempt*, 159
hits agreed on the timing. No other file had more than three that
agreed. Across the play, at the fitted speed, Gunfinger counted 4,452
hits in 43 windows. The default requires at least 240 in at least
three windows. [The trace](docs/experiments/0981-figure-4-one-mix.md)
includes a second moment where two records play together.

### Results

On [four draws of excerpts](docs/experiments/0047-fitted-matcher-default.md)
from the original 262-track library, Gunfinger found all 2,160 indexed
examples across the speed range and gave no wrong answers. In
[three development mixes](docs/experiments/0153-nas-macos-linux.md)
against 40,683 files it found 11 of 11, 12 of 12 and 17 of 17 referenced
tracks. Peak memory for those searches was 4.8–4.9 GiB.

The harder case is a recording with other versions in the library.
On a held-out radio broadcast the small library yielded 14 of 16
referenced tracks and no wrong answers. With 33,596 files, Gunfinger
found 21 of 23 but also confidently named an edit and a VIP alongside
the recordings actually played. These are results on specific libraries.
[How we score matches](docs/evaluation.md#what-counts-as-right) explains
the difference between a copy and a related version.

## How it is built

The three Rust crates separate [audio matching](crates/gunfinger-core/),
[the CLI](crates/gunfinger/) and [evaluation](crates/gunfinger-eval/).
There’s no matching service or third-party fingerprinting library.
For changes start with [AGENTS.md](AGENTS.md). Run `scripts/check.sh`
from the root.

## Documentation

- [Using Gunfinger](docs/cli.md) and [maintaining the website](docs/website.md)
- [Evaluating a change](docs/evaluation.md), [harness commands](docs/harness.md)
  and [listening by ear](docs/audition-questions.md)
- [Research findings](docs/publication/findings.md), [calibration](docs/calibration.md)
  and [experiment records](docs/experiments/)
- [Design decisions](docs/adr/), [roadmap](docs/roadmap.md),
  [status](docs/status.md) and [session handoffs](docs/session-notes.md)

## Bibliography

The matcher builds on Wang’s landmark pairs (2003) and Smith and
Serra’s peak interpolation (1987). The research engine follows Six
and Leman (2014) and Six (2021). Sonnleitner and Widmer (2016) informed
the verifier, and Sonnleitner, Arzt and Widmer (2016) the scoring by
second. See [references and datasets](docs/references.md) for the papers,
source links, Mixotic, Schwarz and Fourer’s UnmixDB and the methods we
used from each.
