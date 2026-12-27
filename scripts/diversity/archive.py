"""Check only the authorised leaves of the three older inventories."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.extend(str(HERE.parent / d) for d in ('analysis', 'frame_support', 'splice'))

import compatible_evidence as ce
import placement_stability as ps
import study
from shared_length import safe, require

S = study.S
W = S.parent
PINS = {
    206: ('094273e65b14f6b8c0ff70f887bf4c6006a63a45', '9f6523b554418a75e73f5d2484f73564f2b73e98',
          '20b21b08bb26ad949c9ae19733bb0873e5a2c1f09c5cf5f87d2f1a1e0af00f22'),
    207: ('e8b9d118ae2cc0338ac2e5077eeb59c5efdbcf43', 'f328fc4b6dbec3ef704c7b7b5e5617eeaa73b770',
          '9555c60f902cca23d39e332ea7d7110aee9b94611ca3f873cb1cc3320d767d4f'),
    208: ('c151d25d52c77ef2e09d4997800b34f8d3d6e6dd', '0e6a6b3aead29da9ebcdaeaa81c470c718546ec5',
          '44733e502704da376d5333aa0e2c18c39be24a8b5dd958a91427f399068ae8b1'),
}
EXTRA = {206: ['REGISTERED', 'prior.json', 'identity.log', 'score.log',
               'run-base/frozen.json', 'run-pair/frozen.json'],
         207: ['REGISTERED'], 208: ['run/frozen.json']}


def check(path, expected):
    require(study.digest(safe(path)) == expected, 'digest mismatch')


def local(path, name):
    key = Path(name)
    require(not key.is_absolute() and '..' not in key.parts and key.parts, 'unsafe member')
    return safe(path / key)


def archive(n):
    registration, done, pin = PINS[n]
    root = W / f's{n}'
    for name, value in [('REGISTERED', registration), ('WORK-DONE', done)]:
        require(ce.data(root / name) == (value + '\n').encode(), 'study version')
    manifest = root / 'results.sha256'
    check(manifest, pin)
    wanted = {root / k for k in ['result.json', *EXTRA[n]]}
    for line in manifest.read_text().splitlines():
        digest, name = line.split('  ')
        path = root / name
        if path in wanted:
            check(path, digest)
            wanted.remove(path)
    require(not wanted, 'missing checksum')


def synthetic():
    root = W / 's206'
    for name in ('score.log', 'identity.log'):
        require(ce.data(root / name).splitlines()[-1] == b'EXIT=0', 'failed original')
    require(list(ce.SEEDS) == list(range(192000, 192024)), 'wrong calibration')
    for mode in ('base', 'pair'):
        run = root / ('run-' + mode)
        groups = study.read(run / 'frozen.json')['outputs']
        require(set(groups) == {f'{s}/{i}' for s in ce.SEEDS for i in ce.GROUPS}, 'wrong groups')
        for key, pins in groups.items():
            slots = ce.GROUPS[int(key.split('/')[1])]
            reports = {f'{slot}-{rule}/{j:02}.json' for slot in ce.SLOTS.values()
                       for rule in ce.RULES for j in slots}
            require(set(pins) == reports | {'1.json', '2.json', 'cli.log'}, 'wrong reports')
            for name, pin in pins.items():
                check(local(run / key, name), pin)


def music():
    root = W / 's208'
    check(root / 'inputs.json', study.PIN)
    pins = study.read(root / 'inputs.json')
    names = ['s184/control/Q/plays.json']
    for i in range(3):
        names.append(f's184/study/{i}/plays.json')
        names.extend(f's194/pilot/{i}/{k}.json' for k in ['queries', 'truth', *study.passage.ARMS])
    for key in names:
        check(local(W, key), pins[key])
    for name, pin in [('pairs.jsonl', ps.PAIRS), ('summary.json', ps.SUMMARY)]:
        check(W / 's213/pairs' / name, pin)
    traces = study.read(root / 'run/frozen.json')
    expected = {f'{k}-{i}-{a}-{mode}.jsonl' for i in range(3) for mode in study.SELECTIONS
                for k, arms in [('main', ps.mc.ARMS), ('pilot', study.passage.ARMS)] for a in arms}
    require(len(traces) == 96 and set(traces) == expected, 'trace names')
    for name, pin in traces.items():
        check(local(root / 'run', name), pin)
    return pins


def observer_inputs():
    import build
    files = ['frame_support/build.py', 'frame_support/probe.rs',
             'analysis/build_gain.py', 'analysis/build_spectral.py', 'analysis/space.py',
             'analysis/compatible.rs', 'analysis/compatible_tests.rs',
             'analysis/spectral_fit.rs', 'analysis/passage_gain.rs']
    for name in files:
        expected = build.git('show', PINS[208][0] + ':scripts/' + name)
        require(ce.data(HERE.parent / name) == expected, 'historical generator changed')


def verify():
    import build
    require(safe(S).name == 's215' and (S / 'ACTIVE').is_file(), 'scratch')
    for n in PINS:
        archive(n)
    for version in (build.BASE, ce.run.BASE):
        source = build.git('show', version + ':' + build.CORE + 'search.rs')
        require(b'lines-chains-v2 ' in source, 'wrong matcher')
    observer_inputs()
    synthetic()
    music()
    print('Checked 23040 reports, both inventories, 96 music traces and paired archive.')


if __name__ == '__main__':
    verify()
