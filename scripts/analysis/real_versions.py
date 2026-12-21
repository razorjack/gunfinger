"""Reproduce the two development panels' paired searches (1000)."""

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys


def save(path, value):
    path.write_text(json.dumps(value, indent=1) + "\n")


def read(path):
    return json.loads(path.read_text())


def material(root):
    plans = [read(root / "panels" / f"shared-material{n}-seed-2026-development.json")
             for n in ("", "-2")]
    groups = {file: members for members in read(root / "duplicate-clusters.json")["duplicates"]
              for file in members}
    families, recordings, files, pairs = {}, {}, {}, []
    for plan in plans:
        for s in plan["scenarios"]:
            family = s["name"].rsplit("-", 1)[0]
            key = chr(65 + families.setdefault(family, len(families)))
            source = s["played"]
            eligible = set(groups.get(source, [source])).intersection(s["played_recording"])
            ordered = sorted(eligible)
            for file in [ordered[0], source, *ordered[1:]]:
                files.setdefault(file, f"{len(files):02}{Path(file).suffix}")
            for file in ordered:
                recordings[files[file]] = files[source]
            pairs.append((key, s))
    partner = plans[0]["blend_partner"]["file"]
    files[partner] = f"{len(files):02}{Path(partner).suffix}"
    recordings[files[partner]] = files[partner]
    directions = [(key, files[s["played"]], files[s["related"]],
                   s["passage_start_seconds"], s["passage_end_seconds"]) for key, s in pairs]
    # Check that every represented cluster has one role, including across panels.
    for file, asset in files.items():
        members = set(groups.get(file, [file])).intersection(files)
        assert {files[m] for m in members} == copies(recordings, recordings[asset])
    assert len(files) == len(set(files.values())) == 38 and len(directions) == 26
    if (root / "hashes.json").exists():
        hashes = read(root / "hashes.json")
        unique = {}
        for asset, record in sorted(recordings.items(), key=lambda item: (item[0] != item[1], item[0])):
            previous = unique.setdefault(hashes[asset], asset)
            if previous != asset:
                assert record == recordings[previous] and asset != record
                del recordings[asset]
    return files, recordings, directions, files[partner]


def copies(recordings, source):
    return {a for a, record in recordings.items() if record == source}


def run(*args):
    subprocess.run(args, check=True, timeout=300)


def ffmpeg(*args):
    run("ffmpeg", "-nostdin", "-v", "error", "-xerror", "-filter_complex_threads", "1",
        "-filter_threads", "1", "-threads", "1", *args)


def decode(audio, dest):
    ffmpeg("-i", audio, "-map", "0:a:0", "-ac", "1", "-ar", "4000", "-f", "f32le", dest)


def prepare(root, build, library, nas):
    files, _, _, _ = material(root)
    for name in ("library", "pcm", "reports", "queries"):
        (root / name).mkdir()
    save(root / "reports/duplicate-clusters.json", dict(criterion="blind", duplicates=[], pairs=[]))
    (root / "empty.toml").touch()
    hashes = {}
    for file, asset in files.items():
        src = nas / file[15:] if file.startswith("second-library/") else library / file
        target = root / "library" / asset
        shutil.copyfile(src, target)
        decode(target, root / "pcm" / asset)
        hashes[asset] = sha256((root / "pcm" / asset).read_bytes()).hexdigest()
    save(root / "hashes.json", hashes)
    index_unique(root, build)


def index_unique(root, build):
    files, recordings, _, _ = material(root)
    (root / "identical").mkdir()
    for asset in set(files.values()) - recordings.keys():
        (root / "library" / asset).rename(root / "identical" / asset)
    run(build / "gunfinger", "--config", root / "empty.toml", "--peaks-dir", root / "peaks",
        "--jobs", "6", "index", root / "library")


def render(root, name, source, start, duration, kind, other, offset):
    path = root / "queries" / (name + ".wav")
    inputs = ["-i", root / "library" / source]
    rate = 48000 if kind in ("cue", "extended") else 49440
    a = (f"[0:a]aresample=48000,atrim=start={start},asetpts=PTS-STARTPTS,"
         f"asetrate={rate},aresample=48000,atrim=duration={duration}")
    if kind in ("eq", "cross"):
        a += ",bass=g=-12:f=180,treble=g=-6:f=3000,afade=in:d=4"
    if kind in ("cross", "dual"):
        inputs.extend(["-threads", "1", "-i", root / "library" / other])
        b = (f"[1:a]aresample=48000,atrim=start={offset},asetpts=PTS-STARTPTS,"
             f"asetrate=46560,aresample=48000,atrim=duration={duration}")
        if kind == "cross":
            a += f",afade=out:st={duration-24}:d=24"
            b += f",afade=in:st={duration-42}:d=24"
        a += f"[a];{b}[b];[a][b]amix=inputs=2:duration=shortest:normalize=1"
    ffmpeg(*inputs, "-filter_complex", a + "[out]", "-map", "[out]", "-ac", "1",
           "-c:a", "pcm_f32le", path)
    decode(path, root / "pcm" / path.name)
    if abs((root / "pcm" / path.name).stat().st_size / 16000 - duration) > .01:
        raise ValueError(f"Short render {name}")
    return path


def search(root, build, name, paths, excluded):
    library = root / "library"
    removed = root / "removed"
    removed.mkdir(exist_ok=True)
    assert not list(removed.iterdir())
    try:
        for asset in excluded:
            (library / asset).rename(removed / asset)
        indexed = sorted(p.name for p in library.iterdir())
        save(root / f"{name}-index.json", indexed)
        job = root / f"{name}.json"
        # Empty play lists let the harness search even when no source is indexed.
        mixes = [dict(audio=str(p), mix=dict(name=p.name, plays=[],
                      seconds=(root / "pcm" / p.name).stat().st_size / 16000)) for p in paths]
        save(job, dict(mixes=mixes))
        run(build / "gunfinger-eval", "--corpus", root, "--work", root, "--panels", root / "panels",
            "--peaks-dir", root / "peaks", "--same-titles", root / "unused",
            "--verdicts", root / "unused", "--jobs", "8", "--saved-index", "off",
            "external-mixes", "--truth", job)
        report = read(root / "reports" / f"external-mixes-{name}.json")
        assert report["ladder"] == "both" and report["indexed_assets"] == len(indexed)
        assert [x["mix"] for x in report["mixes"]] == [x["mix"] for x in mixes]
        assert all(d["asset"] in indexed for x in report["mixes"] for d in x["detections"])
        return report["mixes"]
    finally:
        for p in removed.iterdir():
            p.rename(library / p.name)


def queries(root, directions, partner, pilot):
    cases = {}
    for i, (family, source, relative, start, end) in enumerate(directions):
        if (family == "A") != pilot:
            continue
        reverse = directions[i ^ 1]
        assert reverse[1:3] == (relative, source)
        for kind in ("cue", "extended", "speed", "eq", "cross", "dual"):
            duration = round(end - start, 1) if kind == "cue" else round(end - start + 35, 1)
            other, offset = (relative, reverse[3]) if kind == "dual" else (partner, 60)
            if kind == "dual":
                duration = 60
            name = f"{i:02}-{kind}"
            seconds = (root / "pcm" / source).stat().st_size / 16000
            begin = start if kind == "cue" else min(start, seconds - duration * 1.03 - 1)
            path = render(root, name, source, begin, duration, kind, other, offset)
            truth = [source] + ([other] if kind in ("cross", "dual") else [])
            cases[path] = dict(family=family, kind=kind, truth=truth, relative=relative)
    return cases


def support(root, query, detection):
    d = detection
    output = subprocess.check_output([root / "support", root / "pcm" / query,
              root / "pcm" / d["asset"], str(d["start_seconds"]), str(d["end_seconds"]),
              str(d["track_start_seconds"]), str(d["speed"])], timeout=120)
    return list(map(float, output.split()))


def measure(root, build, pilot):
    _, recordings, directions, partner = material(root)
    assert set(recordings) == {p.name for p in (root / "library").iterdir()}
    label = "pilot" if pilot else "main"
    cases = queries(root, directions, partner, pilot)
    batches = defaultdict(list)
    for path, case in cases.items():
        source = case["truth"][0]
        batches["present", ()].append(path)
        batches["absent", tuple(sorted(copies(recordings, source)))].append(path)
        if len(copies(recordings, source)) > 1:
            batches["rip", (source,)].append(path)
    rows = []
    for i, ((arm, removed), paths) in enumerate(batches.items()):
        for path in paths:
            case = cases[path]
            assert case["relative"] not in removed
            assert (case["truth"][0] in removed) == (arm != "present")
        results = search(root, build, f"{label}-{i}", paths, removed)
        for path, result in zip(paths, results, strict=True):
            confident = result["score"]["wrong_confident"]
            for d in confident:
                d["support"] = support(root, path.name, d)
            rows.append(dict(**cases[path], query=path.name, arm=arm, detections=confident))
    assert len(rows) == (30 if pilot else 354)
    save(root / f"{label}-rows.json", rows)
    if not pilot:
        search(root, build, "references", [root / "library" / a for a in recordings], ())


if __name__ == "__main__":
    action, *arguments = sys.argv[1:]
    paths = [Path(p).resolve() for p in arguments]
    if action == "prepare":
        prepare(*paths)
    elif action in ("pilot", "main"):
        measure(*paths, pilot=action == "pilot")
    else:
        sys.exit("Use prepare, pilot or main. See 1000 for inputs.")
