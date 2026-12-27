"""Run from the repository root. S selects the dedicated scratch directory."""
import csv
import sys

import archive
from archive import S, W, study, require
import contrast
import music
import signals


def figure(result, stream):
    report = csv.writer(stream, lineterminator='\n')
    report.writerow(['cohort', 'unit', 'n', 'one_frame', 'tied', 'different_frames',
                     'low', 'middle', 'high', *['median_'+k for k in contrast.METRICS]])
    for key, row in sorted(result['support'].items()):
        for unit in ('all_windows', 'decisive', 'short', 'first', 'weak', 'dropped_windows'):
            d = row[unit]
            if d['n']:
                report.writerow([key, unit, d['n'], d['single'], d['tied'], d['different'],
                                 *d['levels'], *[d['summary'][k][1] for k in contrast.METRICS]])


def first_windows(calls, stream):
    report = csv.writer(stream, lineterminator='\n')
    metrics = ('n', 'frames', 'anchors', 'targets', 'levels')
    report.writerow(['rule', 'phase', 'errors', 'role', 'assertions', 'families',
                     *[f'{stat}_{k}' for k in metrics for stat in ('min', 'median', 'max')]])
    for key, cases, controls in contrast.cohorts(calls):
        for role, rows in [('error', cases), ('source', controls)]:
            if rows:
                d = contrast.distribution([contrast.focus(r) for r in rows])
                report.writerow([*key.split('/'), role, len(rows), len({r['block'] for r in rows}),
                                 *[v for k in metrics for v in d['summary'][k]]])


def removed(rows, rule, phase, arm):
    return sum(r['removed'] for r in rows if r['side'] in ('before', 'after')
               and (r['rule'], r['phase'], r['arm']) == (rule, phase, arm))


def numbers(synthetic, songs, matrix):
    support = contrast.tables(synthetic, songs)
    for rule in ('shifted', 'default'):
        main = support['music/'+rule+'/ordinary']
        ref = matrix['main/present/' + ('B' if rule == 'shifted' else 'L')]
        for old, new in [('raw', 'calls'), ('passing_segments', 'segments'), ('passing_grids', 'grids'),
                         ('windows_removed', 'dropped'), ('hits_removed', 'removed'), ('file_loss', 'lost')]:
            require(main[new] == ref['base_'+old], 'music audit')
        for phase in (0, 64):
            for arm in ('present', 'missing'):
                key = f'{rule}/{phase}/{arm}/error/'
                old, new = support[key+'prior'], support[key+'new']
                ref = study.read(W / 's208/result.json')['rows'][
                    f'synthetic{phase}/{arm}/' + ('B' if rule == 'shifted' else 'L')]
                require((old['calls'], old['lost'], old['calls']+new['calls'],
                         old['lost']+new['lost'], removed(synthetic, rule, phase, arm)) ==
                        (ref['base_pairs'], ref['base_filter_drop_pairs'], ref['pair_pairs'],
                         ref['pair_combined_drop_pairs'], ref['pair_hits_removed']), '1307 audit')
    return dict(support=support, contrasts=contrast.contrasts(synthetic), music=matrix)


def main(action, name):
    require(name.isidentifier() and not (S / name).exists(), 'new scratch output required')
    registration = archive.ce.data(S / 'REGISTERED').decode().strip()
    import build
    repair = archive.ce.data(S / 'REPAIRED').decode().strip()
    revision = archive.ce.data(S / 'REVIEWED').decode().strip()
    require(build.git('rev-parse', repair+'^').decode().strip() == registration, 'repair parent')
    require(build.git('rev-parse', revision+'^').decode().strip() == repair, 'review parent')
    root = archive.HERE.parents[1]
    paths = {p.relative_to(root).as_posix() for p in archive.HERE.glob('*.py')}
    for module in list(sys.modules.values()):
        if getattr(module, '__file__', None):
            path = archive.Path(module.__file__).resolve()
            if path.is_relative_to(root / 'scripts'):
                paths.add(path.relative_to(root).as_posix())
    paths.add('docs/experiments/1371-diversity-count.md')
    paths.add('docs/experiments/1370-window-diversity.md')
    require(all((root / p).read_bytes() == build.git('show', revision+':'+p) for p in paths),
            'method changed')
    require((root / 'docs/session-215-checklist.md').read_bytes().startswith(
        build.git('show', registration+':docs/session-215-checklist.md')), 'protocol changed')
    require(build.git('rev-parse', registration+'^').decode().strip() ==
            '58c4ed2ecea6bb6cef09de227394751ddd1903cb'
            and not build.git('diff', '--name-only', revision, '--', ':/scripts/diversity'),
            'registration changed')
    archive.verify()
    out = S / name
    out.mkdir()
    if action == 'synthetic':
        study.write(out / 'calls.json', signals.replay())
        return
    design = study.read(W / 's184/control/Q/plays.json')
    jobs, matrix = music.audit(design)
    if action == 'probe':
        music.run(jobs, archive.music(), design, S / 'captures')
        return
    require(action == 'score', 'expected synthetic, probe or score')
    songs = music.analyze(jobs, S / 'captures')
    synthetic = study.read(S / 'synthetic/calls.json')
    result = numbers(synthetic, songs, matrix)
    study.write(out / 'music.json', songs)
    study.write(out / 'result.json', result)
    with (out / 'figure.csv').open('x') as stream:
        figure(result, stream)
    with (out / 'first.csv').open('x') as stream:
        first_windows(synthetic, stream)


if __name__ == '__main__':
    main(*sys.argv[1:])
