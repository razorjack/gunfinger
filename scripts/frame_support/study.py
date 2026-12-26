"""1300. Inventory the fixed inputs and search unlabelled batches under each selection."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
A = HERE.parent / 'analysis'
sys.path.insert(0, str(A))
from shared_signals import require
import mixing_score as mixing
import passage_study as passage
from space import require_space

S = Path(os.environ['S'])
W = S.parent
MIX = W / 's184/study'
CONTROL = W / 's184/control'
PILOT = W / 's194/pilot'
ARCHIVE = W / 's207'
SELECTIONS = ('base', 'pair')
OLD = ('REGISTERED', 'WORK-DONE', 'results.sha256', 'result.json',
       'master-summary.py', 'master-summary.log')


def read(path):
    return json.loads(path.read_bytes())


def write(path, obj):
    with path.open('x') as out:
        json.dump(obj, out, sort_keys=True, allow_nan=False)
        out.write('\n')


def digest(path):
    require(path.is_file() and path.resolve(strict=True) == path, 'file or link')
    with path.open('rb') as src:
        h = sha256()
        while chunk := src.read(1024 * 1024):
            h.update(chunk)
        return h.hexdigest()


def inventory(metadata=False):
    roots = [MIX, PILOT, CONTROL / 'Q', CONTROL / 'R']
    roots += [CONTROL / 'L' / arm / 'library' for arm in mixing.mc.ARMS]
    files = [CONTROL / 'summary.json', MIX.parent / 'result.json']
    files += [ARCHIVE / f for f in OLD]
    for root in roots:
        require(root.resolve(strict=True) == root, 'directory link')
        for path in sorted(root.rglob('*')):
            require(not path.is_symlink(), 'input link')
            if path.is_file() and (not metadata or path.suffix not in ('.wav', '.mp3')):
                files.append(path)
    return {str(p.relative_to(W)): digest(p) for p in files}


def verify_inputs(metadata=False):
    pins = read(S / 'inputs.json')
    if metadata:
        pins = {k: v for k, v in pins.items() if not k.endswith(('.wav', '.mp3'))}
    require(digest(S / 'inputs.json') == PIN and pins == inventory(metadata),
            'changed historical input')


def archive_digest(path):
    # The three authorised ZIPs have same-name links into local dataset
    # storage. Only the pinned bytes at the assigned names are inputs.
    require(path.parent == W / 's176/input' and path.parent.resolve(strict=True) == path.parent
            and path.name in {f'mixotic-set{n}-excerpts.zip' for n in ('044', '222', '281')},
            'unassigned archive')
    if path.is_symlink():
        target = path.readlink()
        require(target.name == path.name and target.is_relative_to(W / 'datasets')
                and '..' not in target.parts and target.resolve(strict=True) == target,
                'unexpected archive link')
    with path.open('rb') as src:
        return mixing.mc.recipe.digest(src)


def references(dest):
    design = mixing.mc.control(CONTROL)
    members = mixing.mc.gp.library_members(design)
    root = dest / 'present'
    require(set(mixing.mc.recipe.ARCHIVES) == {'044', '222', '281'}, 'development split')
    for number, (size, pin) in mixing.mc.recipe.ARCHIVES.items():
        folder = f'mixotic-set{number}-excerpts'
        path = W / 's176/input' / (folder + '.zip')
        require(archive_digest(path) == pin and path.stat().st_size == size, 'archive changed')
        with ZipFile(path) as archive:
            for info in archive.infolist():
                name = info.filename
                if not info.flag_bits & 0x800:
                    name = name.encode('cp437').decode('utf-8')
                key = f'set{number}/{Path(name).name}'
                if name != folder+'/refsongs/'+Path(name).name or key not in design['targets']:
                    continue
                target = root / key
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(info) as src, target.open('xb') as out:
                    shutil.copyfileobj(src, out)
                require(digest(target) == design['excerpts'][key]['mp3_sha256'], 'wrong reference')
    for arm, files in members:
        if arm != 'present':
            for key in files:
                link = dest / arm / key
                link.parent.mkdir(parents=True, exist_ok=True)
                link.hardlink_to(root / key)
        require(mixing.mc.gp.listed(dest / arm) == set(files), 'fold membership')


def plan(searching=False):
    design = mixing.mc.control(CONTROL)
    targets = design['targets']
    require(len(set(targets)) == 117 and design['fold_of'] == mixing.mc.gp.folds_of(targets, 2410),
            'targets or folds')
    for arm, members in mixing.mc.gp.library_members(design):
        root = S / 'refs' / arm
        for i in range(3):
            batch = MIX / str(i)
            queries = read(batch / 'plays.json')
            selected = {q['name'] + '.wav': q['sha256'] for q in queries
                        if arm == 'present' or arm == f"fold-{q['fold']}"}
            yield 'main', i, arm, root, sorted(members), batch / 'queries', dict(sorted(selected.items()))
    for i in range(3):
        root = PILOT / str(i)
        for arm in passage.ARMS:
            expected, queries = passage.pilot_inputs(root, i, arm)
            if searching:
                require(passage.inventory(root / arm) == expected
                        and passage.inventory(root / 'queries') == queries, 'pilot membership')
            yield 'pilot', i, arm, root / arm, list(expected), root / 'queries', queries


def header(stream, files):
    return passage.header(stream, files)


def copy_trace(source, dest, limit):
    written = 0
    while chunk := source.read(1024 * 1024):
        written += len(chunk)
        require(written <= limit, 'trace budget exceeded')
        dest.write(chunk)
    return written


def search(out, binary):
    require_space(out, 60 * 2**30)
    require(digest(S / 'previous.json') == digest(MIX.parent / 'result.json'), 'missing replay')
    references(S / 'refs')
    out.mkdir()
    original = digest(binary)
    totals = {'main': 0, 'pilot': 0}
    frozen = {}
    remaining = 25 * 2**30
    for kind, i, arm, library, files, source, queries in plan(searching=True):
        require_space(out, 60 * 2**30)
        name = f'{kind}-{i}-{arm}'
        folder = out / name
        folder.mkdir()
        for q, expected in queries.items():
            require(Path(q).name == q and digest(source / q) == expected, 'query identity')
            shutil.copyfile(source / q, folder / q)
        require(passage.inventory(folder) == queries, 'copy differs')
        meta = None
        for mode in SELECTIONS:
            path = out / f'{name}-{mode}.jsonl'
            require_space(out, 35 * 2**30)
            cmd = [binary, library, folder, '12']
            with path.open('xb') as stream, subprocess.Popen(
                    cmd, env=dict(os.environ, SELECTION=mode), stdout=subprocess.PIPE,
                    stdin=subprocess.DEVNULL) as probe:
                try:
                    remaining -= copy_trace(probe.stdout, stream, min(2**30, remaining))
                except BaseException:
                    probe.kill()
                    raise
                require(probe.wait() == 0, 'failed probe')
            with path.open() as stream:
                actual = header(stream, files)
                require(meta is None or actual == meta, 'selection catalogue')
                meta = actual
                require([json.loads(s)['query'] for s in stream] == list(queries), 'query order')
            frozen[path.name] = digest(path)
            print(name, mode, len(queries), flush=True)
        require(passage.inventory(folder) == queries, 'query changed')
        shutil.rmtree(folder)
        totals[kind] += len(queries)
    require(totals == dict(main=11232, pilot=2400) and len(frozen) == 96
            and digest(binary) == original, 'incomplete run')
    verify_inputs()
    write(out / 'frozen.json', frozen)
    print('Frozen', digest(out / 'frozen.json'))


def previous():
    verify_inputs()
    replay = S / 'previous.json'
    subprocess.run([sys.executable, '-IB', A / 'mixing_score.py', CONTROL,
                    '--study', MIX, '--output', replay], check=True)
    require(digest(replay) == digest(MIX.parent / 'result.json'), '1080 changed')
    summary = subprocess.check_output([sys.executable, '-IB', ARCHIVE / 'master-summary.py',
                                       ARCHIVE / 'result.json'])
    log = (ARCHIVE / 'master-summary.log').read_bytes().splitlines()
    require(summary.splitlines() == log[1:-1] and log[-1] == b'EXIT=0', '1290 summary changed')
    lines = (ARCHIVE / 'results.sha256').read_text().splitlines()
    require([line.split()[0] for line in lines if Path(line.split()[-1]).name == 'result.json']
            == [digest(ARCHIVE / 'result.json')], '1290 checksum')
    print('1080 and 1290 replay verified')


PIN = 'b47c1903cdf4d9f24cba29bd51f6e07c8af542488dbcb653cd868e075ec52bf6'

if __name__ == '__main__':
    if sys.argv[1:] == ['pin']:
        write(S / 'inputs.json', inventory())
        print(digest(S / 'inputs.json'))
    elif sys.argv[1:] == ['previous']:
        previous()
    elif sys.argv[1:] == ['search']:
        search(S / 'run', S / 'target/release/gunfinger')
    else:
        sys.exit('expected pin, previous or search')
