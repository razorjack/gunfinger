"""Compare each file on unchanged input. Reconstruct discovery from the raw lines."""
from collections import Counter, defaultdict

from collect import require
import chain_model as model
from recount import verify

MODES = ('base', 'direct')
FIELDS = ('anchors', 'pairs', 'posted', 'entries', 'posting_anchors')


def line(row):
    asset, w, locked, speed, *fields = row
    return model.Line(asset, w, 'KeyLocked' if locked else 'Turntable', speed, *fields)


def by_file(lines):
    result = defaultdict(list)
    for x in lines:
        result[x.name].append(x)
    return result


def emitted(rungs, size):
    counts = Counter(n=1)
    raw = [[], []]
    touched = set()
    for (rung, speed), (totals, moved, before, after) in zip(model.LADDER, rungs, strict=True):
        all_pairs, errors = totals
        for row, prefix in ((all_pairs, ''), (errors, 'moved_')):
            a, p, q, h, b = row
            require(0 <= b <= a <= p <= 2*a and b <= q <= h and q <= p, 'pair counts')
            for k, v in zip(FIELDS, row, strict=True):
                counts[prefix+k] += v
                counts[rung+'_'+prefix+k] += v
                if speed == 1:
                    counts['unit_'+prefix+k] += v
        require(all(a >= b for a, b in zip(all_pairs, errors)), 'impossible movements')
        require(errors == [len({m[0] for m in moved}), len(moved),
                           sum(bool(m[-1]) for m in moved), sum(len(m[-1]) for m in moved),
                           len({m[0] for m in moved if m[-1]})], 'movement detail')
        affected = set()
        for _, frame, _, cursor, own, assets in moved:
            require(int(frame/speed/625) == own == cursor-1, 'assignment')
            for asset in assets:
                require(0 <= asset < size, 'moved asset')
                touched.add(asset)
                affected.update(((asset, own), (asset, cursor)))
        counts['rungs'] += 1
        counts['moved_rungs'] += bool(moved)
        counts['posted_rungs'] += bool(errors[2])
        rows = []
        for i, lines in enumerate((before, after)):
            group = defaultdict(list)
            for x in map(line, lines):
                require(0 <= x.name < size and model.rung(x) == (rung, speed), 'rung or asset')
                group[x.name, x.window].append(x)
                raw[i].append(x)
            rows.append(group)
        changes = {key for key in set(rows[0]) | set(rows[1]) if rows[0][key] != rows[1][key]}
        require(changes <= affected, 'line outside moved postings')
        counts['changed_rungs'] += bool(changes)
        counts['changed_cells'] += len(changes)
    return counts, raw, touched


def survivors(refined, assets):
    require(refined == sorted(refined, key=lambda x: (-x[4], x[0])), 'candidate order')
    kept = []
    for row in refined:
        i, a, b, speed = row[:4]
        if not any(assets[j] == assets[i] and start < b and a < end
                   and abs(speed / other - 1) <= .006 for j, start, end, other in kept):
            kept.append((i, a, b, speed))
    return [row[0] for row in kept]


def stages(raw, record, samples):
    lines, proposed, selected, refined = record['stages']
    lines = list(map(line, lines))
    require(model.distinct(raw)[0] == lines, 'distinct order')
    model.verify(lines, list(map(tuple, proposed)), list(map(tuple, selected)))
    files = defaultdict(lambda: defaultdict(list))
    for k, group in (('raw', raw), ('distinct', lines)):
        for f, rows in by_file(group).items():
            files[f][k] = rows
            if k == 'distinct':
                files[f]['links'] = model.edges(rows)
    for k, group in (('proposed', proposed), ('selected', selected)):
        for ids in group:
            files[lines[ids[0]].name][k].append(tuple(lines[i] for i in ids))
    assets = [lines[ids[0]].name for ids in selected]
    kept = survivors(refined, assets)
    require(kept == [d['id'] for d in record['detections']], 'second suppression decisions')
    seen = {}
    for i, *values in refined:
        f = lines[selected[i][0]].name
        require(i not in seen, 'duplicate fit')
        seen[i] = f, values
        files[f]['refined'].append(values)
        if i not in kept:
            files[f]['suppressed'].append(tuple(lines[j] for j in selected[i]))
    for i, ids in enumerate(selected):
        eligible = model.weight(lines, ids) >= 10
        require((i in seen and seen[i][1][-1] is None) == (not eligible), 'fit floor')
        if eligible:
            files[assets[i]]['eligible'].append(tuple(lines[j] for j in ids))
            if i not in seen:
                files[assets[i]]['empty_fit'].append(tuple(lines[j] for j in ids))
    data = []
    for d in record['detections']:
        i = d['id']
        f, values = seen.pop(i)
        require(f == d['file'] and values == [*d['span'], d['speed'], *d['native'],
                d['shift'] if 'fit' in d else None], 'second suppression')
        data.append((d, verify(d, samples)))
        files[f]['kept'].append({k: v for k, v in d.items() if k != 'id'})
        files[f]['counts'].append((d['native'], d['shift']))
        files[f]['timing'].append((d['span'], d['track']))
    return files, data


def compare(rows, size):
    counts, raw, touched = emitted(rows['rungs'], size)
    data = {}
    files = []
    for mode, source in zip(MODES, raw):
        f, data[mode] = stages(source, rows[mode], rows['n'])
        files.append(f)
    counts.update(moved=bool(counts['moved_pairs']), supported=bool(touched))
    for f in set(files[0]) | set(files[1]):
        a, b = (group[f] for group in files)
        changed = set()
        for key in ('raw', 'distinct', 'links', 'proposed', 'selected', 'eligible', 'empty_fit',
                    'refined', 'suppressed', 'kept',
                    'counts', 'timing'):
            x, y = a[key], b[key]
            if x != y:
                changed.add(key)
                counts[key] = 1
                counts[key+'_files'] += 1
                counts[key+'_new'] += not x
                counts[key+'_lost'] += not y
            for mode, values in zip(MODES, (x, y)):
                counts[mode+'_'+key] += len(values)
        for stage, cause in [('distinct','raw'), ('links','distinct'), ('proposed','links'),
                             ('selected','proposed'), ('eligible','selected'), ('empty_fit','eligible'),
                             ('suppressed','selected'), ('refined','selected'), ('kept','selected'),
                             ('counts','kept'), ('timing','kept')]:
            require(stage not in changed or cause in changed, 'unexplained '+stage)
        require(not changed or f in touched, 'unchanged posting control')
        for mode, state in zip(MODES, (a, b)):
            counts[mode+'_first_suppressed'] += len(state['proposed'])-len(state['selected'])
            counts[mode+'_second_suppressed'] += len(state['refined'])-len(state['kept'])
            counts[mode+'_empty'] += len(state['selected'])-len(state['refined'])
    return counts, files, data
