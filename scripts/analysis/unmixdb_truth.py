#!/usr/bin/env python3
"""UnmixDB's labels as the harness's truth (brief 97).

Reads the extracted folders of UnmixDB's open sets (each
`mixotic-setNNN-excerpts/`, with `mixes/` and `refsongs/`), and writes:

- `truth.json` for `gunfinger-eval external-mixes --truth`: each mix with
  audio, its audio path and its three plays as `PlannedMix` holds them;
  `truth-stretch.json` the same for the `stretch` timescale's mixes;
- `lists/references.txt` and `lists/mixes.txt`: the reference excerpts
  and the mixes with audio, absolute paths, one per line;
- `lists/truth.tsv` and `lists/README.txt`: the same truth as one plain
  table, for tools that read no harness code.

The library (`--library`) holds a hard link to every reference excerpt
under `setNNN/<file name>`, the name the truth gives each play's file.

How a label line becomes a play. Columns: start time, end time, track
number (1-3, the playlist position), kind, value. `start` places the
excerpt's time 0 at that mix time; `speed` is excerpt seconds per mix
second (sox `speed` or `tempo` factor; 1 without time scaling), so the
excerpt position heard at mix time t is (t - start) * speed. The play is
audible from the start of its `fadein` (the mix's start for the first
track) to the end of its `fadeout`; these become `start_seconds` and
`end_seconds`, clipped to the mix's length, and `source_start_seconds`
is the excerpt position at `start_seconds`. Some mixes' audio ends before
their labels do; `labelled_end_seconds` keeps the labels' end of each play.

Sets 123, 230 and 275 are kept unsearched for a later confirmation (brief
97, D1): the script refuses them, and reads nothing of a set it is not
given. Run it with `python3 -I`.
"""

import argparse
import concurrent.futures
import csv
import json
import os
import re
import subprocess
import sys
from pathlib import Path

KEPT_SETS = {"123", "230", "275"}
SET_FOLDER = re.compile(r"^mixotic-set(\d{3})-excerpts$")
MIX_NAME = re.compile(r"^set(\d{3})mix(\d+)-(none|resample|stretch)-(none|bass|compressor|distortion)-(\d+)$")
TRACKS_PER_MIX = 3
# Labels and the excerpts' tables give times to 1e-9 s or better; a
# play's length times its speed must give the excerpt's length within this.
LENGTH_TOLERANCE_SECONDS = 0.05


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--set", dest="sets", action="append", required=True, type=Path,
                        help="an extracted mixotic-setNNN-excerpts folder (repeatable)")
    parser.add_argument("--library", required=True, type=Path,
                        help="the library root the harness indexes (corpus/library)")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--jobs", type=int, default=8, help="FFprobe processes at once")
    args = parser.parse_args()

    mixes, references, labels_without_audio = [], [], []
    for folder in args.sets:
        number = set_number(folder)
        refs = sorted((folder / "refsongs").glob("*.mp3"))
        excerpts = {ref.name: excerpt_seconds(ref) for ref in refs}
        link_library(refs, args.library / f"set{number}")
        references += [(number, ref) for ref in refs]
        for labels in sorted((folder / "mixes").glob("*.labels.txt")):
            name = labels.name[: -len(".labels.txt")]
            audio = labels.with_name(name + ".mp3")
            if not audio.is_file():
                labels_without_audio.append(name)
                continue
            mixes.append((number, name, audio, read_labels(labels), excerpts))

    durations = mix_durations([audio for _, _, audio, _, _ in mixes], args.jobs)
    planned = [planned_mix(number, name, audio, tracks, excerpts, durations[audio])
               for number, name, audio, tracks, excerpts in mixes]
    write_outputs(args.out, planned, references)
    plays = [play for mix in planned for play in mix["mix"]["plays"]]
    speeds = [play["speed"] for play in plays]
    print(f"{len(args.sets)} sets, {len(references)} reference excerpts, {len(planned)} mixes with audio "
          f"({len(plays)} plays), {len(labels_without_audio)} labels files without audio")
    print(f"speeds {min(speeds):.4f}..{max(speeds):.4f}; mix lengths "
          f"{min(durations.values()):.1f}..{max(durations.values()):.1f} s")


def set_number(folder):
    """The set's number, from the folder's name as given and as resolved
    (a link to a kept set is refused too)."""
    numbers = set()
    for name in (folder.name, folder.resolve().name):
        match = SET_FOLDER.match(name)
        if not match:
            sys.exit(f"{folder} is not an extracted mixotic-setNNN-excerpts folder")
        if match.group(1) in KEPT_SETS:
            sys.exit(f"set {match.group(1)} is kept unsearched (brief 97, D1); give the open sets only")
        numbers.add(match.group(1))
    if len(numbers) != 1:
        sys.exit(f"{folder} resolves to another set's folder")
    return numbers.pop()


def excerpt_seconds(ref):
    """The excerpt's length, from its table (`<excerpt>.txt`: one row of file
    name, bpm, cue points and duration)."""
    path = ref.with_suffix(".txt")
    with open(path, newline="") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    if len(rows) != 1 or rows[0]["filename"].strip('"') != ref.name:
        sys.exit(f"{path}: expected one row, of {ref.name}")
    return float(rows[0]["duration"])


def link_library(refs, folder):
    folder.mkdir(parents=True, exist_ok=True)
    for ref in refs:
        target = folder / ref.name
        if target.exists():
            if not os.path.samefile(ref, target):
                sys.exit(f"{target} exists and is not a link to {ref}")
            continue
        os.link(ref, target)


def read_labels(path):
    """Each track's labels by kind: {track: {kind: (start, end, value)}}."""
    tracks = {}
    with open(path) as file:
        for line_number, line in enumerate(file, 1):
            if not line.strip():
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 5:
                sys.exit(f"{path}:{line_number}: expected 5 tab-separated fields")
            start, end, track, kind, value = fields
            labels = tracks.setdefault(int(track), {})
            if kind in labels:
                sys.exit(f"{path}:{line_number}: a second `{kind}` for track {track}")
            labels[kind] = (float(start), float(end), value.strip('"'))
    if sorted(tracks) != list(range(1, TRACKS_PER_MIX + 1)):
        sys.exit(f"{path}: tracks {sorted(tracks)}, expected 1 to {TRACKS_PER_MIX}")
    return tracks


def mix_durations(paths, jobs):
    def duration(path):
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
             "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, check=True)
        return float(result.stdout.strip())

    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        return dict(zip(paths, pool.map(duration, paths)))


def planned_mix(number, name, audio, tracks, excerpts, duration):
    match = MIX_NAME.match(name)
    if not match or match.group(1) != number:
        sys.exit(f"{audio}: a mix name of another form")
    plays = [planned_play(audio, number, match.group(3), track, tracks[track], excerpts, duration)
             for track in sorted(tracks)]
    return {"audio": str(audio.resolve()),
            "timescale": match.group(3), "effect": match.group(4),
            "mix": {"name": name, "seconds": duration, "plays": plays}}


def planned_play(audio, number, timescale, track, labels, excerpts, duration):
    for kind in ("start", "stop", "speed"):
        if kind not in labels:
            sys.exit(f"{audio}: track {track} has no `{kind}` label")
    placed, _, file = labels["start"]
    stopped, _, stop_file = labels["stop"]
    speed = float(labels["speed"][2])
    if file != stop_file or file not in excerpts:
        sys.exit(f"{audio}: track {track} names `{file}` and `{stop_file}`; the set's refsongs hold no such pair")
    excerpt_seconds = (stopped - placed) * speed
    if abs(excerpt_seconds - excerpts[file]) > LENGTH_TOLERANCE_SECONDS:
        sys.exit(f"{audio}: track {track} spans {excerpt_seconds:.3f} s of `{file}`, "
                 f"whose table gives {excerpts[file]:.3f} s")
    fade_in = labels.get("fadein")
    fade_out = labels.get("fadeout")
    start = max(fade_in[0] if fade_in else placed, 0.0)
    labelled_end = fade_out[1] if fade_out else stopped
    end = min(labelled_end, duration)
    if not start < end:
        sys.exit(f"{audio}: track {track} is audible for no time")
    # Where the audio ends before the labels do, the play is cut, not faded.
    cut = end < labelled_end
    return {
        "asset": f"set{number}/{file}",
        "held_out": False,
        "source_start_seconds": (start - placed) * speed,
        "speed": speed,
        "start_seconds": start,
        "end_seconds": end,
        "fade_in_seconds": fade_in[1] - fade_in[0] if fade_in else 0.0,
        "fade_out_seconds": fade_out[1] - fade_out[0] if fade_out and not cut else 0.0,
        "bass_cut_until": None,
        "bass_cut_from": None,
        "key_locked": timescale == "stretch",
        # Not a field of `PlannedPlay` (serde passes over it): where the
        # labels end the play when the audio ends before it.
        "labelled_end_seconds": labelled_end,
    }


def write_outputs(out, planned, references):
    lists = out / "lists"
    lists.mkdir(parents=True, exist_ok=True)
    with open(out / "truth.json", "w") as file:
        json.dump({"mixes": [{"audio": mix["audio"], "mix": mix["mix"]} for mix in planned]}, file, indent=1)
    with open(out / "truth-stretch.json", "w") as file:
        json.dump({"mixes": [{"audio": mix["audio"], "mix": mix["mix"]} for mix in planned
                             if mix["timescale"] == "stretch"]}, file, indent=1)
    (lists / "references.txt").write_text("".join(f"{ref.resolve()}\n" for _, ref in references))
    (lists / "mixes.txt").write_text("".join(f"{mix['audio']}\n" for mix in planned))
    refs_by_name = {f"set{number}/{ref.name}": ref.resolve() for number, ref in references}
    with open(lists / "truth.tsv", "w", newline="") as file:
        writer = csv.writer(file, delimiter="\t", lineterminator="\n")
        writer.writerow(["mix", "position", "reference", "start_seconds", "end_seconds", "speed",
                         "reference_start_seconds", "timescale", "effect", "labelled_end_seconds"])
        for mix in planned:
            for position, play in enumerate(mix["mix"]["plays"], 1):
                writer.writerow([mix["audio"], position, refs_by_name[play["asset"]],
                                 f"{play['start_seconds']:.6f}", f"{play['end_seconds']:.6f}",
                                 f"{play['speed']:.9f}", f"{play['source_start_seconds']:.6f}",
                                 mix["timescale"], mix["effect"], f"{play['labelled_end_seconds']:.6f}"])
    (lists / "README.txt").write_text(README)


README = """UnmixDB's open half (brief 97, D1: sets 044, 222 and 281), for tools that
read no harness code. Written by scripts/analysis/unmixdb_truth.py from the
dataset's labels; sets 123, 230 and 275 are kept unsearched.

references.txt  the reference excerpts (the library), absolute paths
mixes.txt       the mixes with audio, absolute paths
truth.tsv       one row per play (3 per mix), tab-separated, a header row:
  mix                     the mix's audio file (as in mixes.txt)
  position                the track's place in the playlist, 1 to 3
  reference               the excerpt played (as in references.txt)
  start_seconds           mix time where the play becomes audible: the
                          start of its fade-in (0 for the first track)
  end_seconds             mix time where it falls silent: the end of its
                          fade-out (the mix's end at most)
  speed                   excerpt seconds per mix second (1: native; above
                          1: faster), from the labels' `speed`
  reference_start_seconds the excerpt position heard at start_seconds; the
                          position at mix time t is
                          reference_start_seconds + (t - start_seconds) * speed
  timescale               none (native speed), resample (pitch and tempo,
                          sox speed) or stretch (tempo only, sox tempo)
  effect                  none, bass, compressor or distortion
  labelled_end_seconds    end_seconds as the labels give it: later than
                          end_seconds where the mix's audio ends before its
                          labels do (41 mixes, all resample-compressor)
"""


if __name__ == "__main__":
    main()
