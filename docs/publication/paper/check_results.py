#!/usr/bin/env python3
"""Check the window paper from completed extended runs. No audio or new search."""

import argparse
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from window_results import changes, ms, replay, require, starts


def section(text, heading):
    _, body = text.split('## ' + heading + '\n')
    return body.split('\n## ')[0]


def claims(text, *phrases):
    for phrase in phrases:
        require(text.count(phrase) == 1, 'missing or repeated claim')


def table(text, caption, header):
    _, block = text.split('**Table ' + caption + '.** ')
    definition, rows = block.split('\n\n', 1)
    if caption == '1':
        claims(definition, 'Both studies use matcher v2. Search adds a second search. '
               'Recount adds a second decision on the first search’s fits. '
               'The last four rows divide the original misses. '
               'A play counts if the right file overlaps the labelled interval.')
    if caption == '2':
        claims(definition, 'The first row tests the full list. The second requires the same fit '
               'to pass again with only in-play hits. Nine extension gains had no measured '
               'first fit and count as failures throughout.')
    lines = rows.split('\n\n')[0].splitlines()
    require(lines[0] == '| ' + header + ' |' and re.fullmatch(r'\|[-:|]+', lines[1]),
            'column labels differ')
    return lines[2:]


def check_rows(actual, expected):
    require(actual == ['| ' + ' | '.join(f'{v:,}' if isinstance(v, int) else v for v in row) + ' |'
                       for row in expected], 'table rows differ')


def signed(points):
    return f'{points:+.2f}'.replace('-', '−')


def interval(bounds):
    return '[' + ', '.join(f'{x:.1%}' for x in bounds) + ']'


def tables(paper, methods, run):
    c = run['first']['plays']
    x = run['primary']['all']['plays']
    one = section(paper, 'Which plays came back?')
    two = section(paper, 'Did the same hits suffice?')
    columns = ' | First study | Extension'
    check_rows(table(one, '1', 'Plays' + columns),
               [(label, c[k], x[k]) for k, label in [
                   ('n', 'Generated'), ('L', 'Original found'), ('L+S', 'Search found'),
                   ('L2r', 'Recount found'), ('both', 'Both recovered'), ('second', 'Search only'),
                   ('recount', 'Recount only'), ('neither', 'Neither')]])
    check_rows(table(two, '2', 'Hits available or selected' + columns),
               [(label, c[k], x[k]) for k, label in [
                   ('A', 'All available hits'), ('B', 'Only hits inside the play'),
                   ('frozen', 'Earlier winners alone suffice'), ('C', 'All earlier winners survive'),
                   ('identical', 'Recount chose exactly those winners')]])
    keys = ['both', 'second', 'recount', 'neither']
    controls = [(f'{length} s {join}', ms.counts([r for r in run['control']
                 if r['length'] == length and r['join'] == join], 'any'))
                for length in ms.mc.LENGTHS for join in ('cut', 'fade')]
    joins = [(label, ms.counts([r for r in run['extension'] if r['join'] == join], 'any'))
             for join, label in [('cut', 'Cut'), ('fade', '3 s'), ('long', '7 s'), ('loud', '7 s +6 dB')]]
    require(all(row['n'] == 117 for _, row in controls) and
            all(row['n'] == 1404 for _, row in joins), 'different cells')
    controls.append((f"All {c['n']:,}", c))
    joins.extend([(f"All {x['n']:,}", x), ('Both 7 s', run['primary']['both_long']['plays'])])
    header = ' | Original | Search | Recount | '
    tail = 'Both | Search only | Recount only | Neither'
    check_rows(table(methods, 'S1', 'Play' + header + 'Misses | ' + tail + ' | Strict'),
               [(name, *(r[k] for k in (*ms.RULES, 'miss', *keys, 'C'))) for name, r in controls])
    check_rows(table(methods, 'S2', 'Join' + header + tail),
               [(name, *(r[k] for k in (*ms.RULES, *keys))) for name, r in joins])


def headline(paper, c, x, short, targets):
    intro = paper.split('\n## ')[0]
    require(short['L+S'] == short['L2r'], 'different short totals')
    claims(intro, f"On {c['n']:,} generated plays with the original matcher (v2), the recount "
           f"recovered **{c['both']} of the {c['rescued']} gains** from searching again. "
           f"Search alone recovered {c['second']} plays and Recount alone recovered {c['recount']}. "
           f"On {x['n']:,} more plays of the same {targets} recordings it recovered "
           f"**{x['both']} of {x['rescued']}**, missing {x['second']} and finding {x['recount']} others. "
           f"On 15-second plays with seven-second fades, each method found just "
           f"**{short['L+S']} of {short['n']}**.")
    claims(section(paper, 'When moving the windows does little'),
           f"original rule found {short['L']} of {short['n']} plays. Search and Recount found "
           f"{short['L+S']} each, **{short['n'] - short['neither']} between them**.")


def control_text(paper, gain, retained, difference):
    low, high = retained['percentile95']
    one = section(paper, 'Which plays came back?')
    claims(one, 'In the first study we specified Search minus Original before searching. '
           f"Search gained **{gain['points']:.2f} percentage points** "
           f"[95% interval {gain['low']:.2f} to {gain['high']:.2f}].",
           f"Recount minus Search came to {signed(difference)} points across all {gain['queries']} plays.",
           f"of the {retained['recordings_resampled']} targets with misses",
           f'The 95% interval runs from {low:.1%} to {high:.0%}')


def original(paper, methods, run):
    c = run['first']['plays']
    x = run['primary']['all']['plays']
    gain, retained, (inside, strict) = run['intervals']
    headline(paper, c, x, run['short'], gain['units'])
    tables(paper, methods, run)
    control_text(paper, gain, retained, run['first']['difference'])
    claims(section(paper, 'Did the same hits suffice?'),
           f"Search gained {c['rescued']} plays in the first study and {x['rescued']} in the extension (v2).",
           f"On {c['frozen']} of the first study’s {c['rescued']} gains, the earlier winners alone",
           f"only {c['C']} gains passed the stricter test",
           f"exactly the frozen set on {c['identical']}.",
           f"left {x['frozen']} successes, including {x['lost']} with losses.")
    require(c['measured'] == c['rescued'] and x['rescued'] - x['measured'] == 9,
            'missing fit counts differ')
    claims(section(methods, 'Which hits did we need?'),
           f"**{c['C']} of {c['rescued']}** passed {interval(strict)}.",
           f"For this analysis we resampled all {gain['units']} targets.",
           f"B, the primary test, again gave [{inside[0]:.1%}, {inside[1]:.0%}]",
           f"including {c['lost']} that lost")
    claims(section(methods, 'What changed in the extension?'),
           f"Of {x['rescued']} Search gains, {x['measured']} had one measured first fit",
           f"Among {x['C']} strict successes, it chose exactly the frozen set on {x['identical']}.")


def extension(paper, methods, primary):
    one = section(paper, 'Which plays came back?')
    claims(one, 'retain more than 90% of Search’s gains and keep recall within two percentage points of Search?',
           'Retention counts only the plays that Search recovered. The recall difference includes '
           'every play in the population, so gains elsewhere can offset losses.',
           'We subtract Search from Recount for each recall difference.',
           f"separately on the {primary['both_long']['plays']['n']:,} plays with seven-second fades.",
           'Both recall differences stayed within the planned limits. '
           '**Both retention intervals cross 90%, leaving the test unresolved.**')
    lines = []
    for key, label in [('all', 'All plays'), ('both_long', 'Seven-second fades')]:
        cell = primary[key]
        p, boot = cell['plays'], cell['bootstrap']
        lo, hi = boot['difference']['ci']
        share = boot['retention']['ci']
        require(share[0] < .90 < share[1] and -2 < lo <= hi < 2 and cell['targets']['rescued'] >= 40
                and not boot['retention']['empty'], 'registered limits differ')
        lines.append(f"- **{label}.** Recount kept {p['both']} of {p['rescued']} gains, or "
                     f"{cell['retention']:.1%} {interval(share)}. The recall difference was "
                     f"{signed(cell['difference'])} points [{signed(lo)}, {signed(hi)}].")
    claims(one, '\n'.join(lines))
    a, b = primary['all'], primary['both_long']
    claims(section(methods, 'What changed in the extension?'),
           'We tested two populations, all extension plays and both seven-second fades together. '
           'In each population the registered comparison required at least 40 targets with Search gains, '
           'a lower 95% retention limit above 90% and a 95% interval for Recount minus Search '
           'strictly inside ±2 percentage points.',
           f"Search helped on {a['targets']['rescued']} targets overall and {b['targets']['rescued']} "
           f"on seven-second fades. Recount kept every gain on {a['all_kept']} and {b['all_kept']} respectively.",
           'We drew 117 whole targets 10,000 times with replacement, keeping both surrounding tracks with each target.')


def version_cells(recipe, version, c, x):
    block = section(recipe, 'Which matcher produced the numbers?')
    header = '| Check | Original v2 | Corrected v3 |'
    _, rows = block.split(header + '\n')
    cells = [line.strip('|').split(' | ') for line in rows.split('\n\n')[0].splitlines()[1:]]
    values = [(label.strip(), (v2 if version == 'v2' else v3).strip()) for label, v2, v3 in cells]
    require(values == [
        (f"Recount on {c['n']} plays", str(c['L2r'])),
        (f"Both / search only / recount only / neither on {c['miss']} misses",
         ' / '.join(str(c[k]) for k in ('both', 'second', 'recount', 'neither'))),
        (f"Strict retention on {c['rescued']} rescues", str(c['C'])),
        (f"Earlier winners alone suffice, allowing losses on those {c['rescued']}", str(c['frozen'])),
        (f"Of those {c['frozen']} successes, plays that lost earlier winners", str(c['lost'])),
        (f"Unrestricted selection equals the frozen set on those {c['rescued']}", str(c['identical'])),
        (f"Strict retention on {x['rescued']} extension rescues", str(x['C'])),
        (f"Unrestricted selection equals the frozen set on those {x['rescued']}", str(x['identical'])),
    ], 'recipe values differ')


def correction(paper, methods, version, run):
    c = run['first']['plays']
    x = run['primary']['all']['plays']
    text = section(paper, 'What changed when we corrected the search?')
    claims(text, 'We compared the same plays under v2 and v3.',
           'The extension’s test of retaining Search gains remains unresolved.',
           'Tables 1 and 2 and the placement plot describe the original runs.')
    col = 0 if version == 'v2' else 1
    for pattern, expected in [
            (r'In the first study Recount fell from \*\*(\d+) to (\d+)\*\*\.', c['L2r']),
            (rf'Strict retention of earlier winners moved from \*\*(\d+) to (\d+) of {c["rescued"]}'
             r'\*\* in the first study', c['C']),
            (rf'and from \*\*(\d+) to (\d+) of {x["rescued"]}\*\* in the extension\.', x['C'])]:
        endpoints, = re.findall(pattern, text)
        require(int(endpoints[col]) == expected, 'correction endpoint differs')
    claims(text, f"On the first study, allowing losses still gave {c['frozen']} and the unrestricted "
           f"recount still picked exactly the frozen set on {c['identical']}.")
    if version == 'v3':
        claims(text, f"Under v3 it still recovered {c['both']} of Search’s {c['rescued']} gains "
               f"and added {c['recount']} others.")
        note = section(methods, 'Repeating the studies after the correction')
        claims(note, f"to {c['C']} of {c['rescued']} {interval(run['intervals'][2][1])}.",
               f"to {x['C']} of {x['rescued']} {interval(run['primary']['all']['bootstrap']['C']['ci'])}.",
               f"A matched the frozen set on {x['identical']} instead of")


def compare(paper, methods, old, new):
    (kept, total), (now, full), (before, after) = changes(old['control'], new['control'], True)
    (a, b), (c, d), changed = changes(old['extension'], new['extension'], False)
    (u, v, w), = before
    (y, z), = after
    require(now == full and y + z > u + v + w, 'different example')
    claims(section(paper, 'What changed when we corrected the search?'),
           f"On one 15 s fade the shifted count went from **{u}, {v} and {w}** hits in three windows "
           f"to **{y} and {z}** in two. More hits, but one window too few.",
           'In the extension, all three methods kept the same credits.')
    claims(section(methods, 'Repeating the studies after the correction'),
           f"One rescue went from keeping {kept} of {total} frozen hits to keeping all {now} on the new fit.",
           f"In the extension one rescue went from {a} of {b} to {c} of {d}.",
           'The second search alone gained a play already found on the first grid. '
           f"The three principal credit lists stayed unchanged even though {changed} first-search lists changed,")


class Parser(argparse.ArgumentParser):
    def error(self, message):
        super().error('specify --v2 RUN, --v3 RUN or both')


def main():
    parser = Parser(prog='check_results.py', description=__doc__, allow_abbrev=False)
    for version in starts.VERSIONS:
        parser.add_argument('--' + version, type=Path, metavar='RUN')
    args = vars(parser.parse_args())
    if not any(args.values()):
        parser.error('specify --v2 RUN, --v3 RUN or both')
    runs = {}
    stage = 'reading the article sources'
    try:
        paper, methods, recipe = [(HERE / name).read_text() for name in
                                  ('draft.md', 'methods.md', '../unmixdb-window-test.md')]
        for version, root in args.items():
            if root is None:
                continue
            stage = f'replaying {version} against its pins'
            run = runs[version] = replay(root, version)
            stage = f'checking {version} against the paper and recipe'
            version_cells(recipe, version, run['first']['plays'], run['primary']['all']['plays'])
            correction(paper, methods, version, run)
            extension(paper, methods, run['primary'])
            if version == 'v2':
                original(paper, methods, run)
        if len(runs) == 2:
            stage = 'checking paired changes'
            compare(paper, methods, runs['v2'], runs['v3'])
    except (OSError, ValueError, LookupError, TypeError, ArithmeticError, AttributeError,
            RecursionError, SystemExit, AssertionError) as error:
        sys.exit(f'Failed while {stage} ({type(error).__name__}). Check versions, files and draft.')
    for version, run in runs.items():
        print(version, 'original tables and headline' if version == 'v2' else 'corrected results')
        for label, cell in [('Control', run['first']), *run['primary'].items()]:
            p = cell['plays']
            print(f"{label} ({p['n']:,} plays): {p['both']} of {p['rescued']} gains retained, "
                  f"Recount minus Search {signed(cell['difference'])} percentage points")
        print('Registered extension test unresolved.')
    print('Individual changes verified.' if len(runs) == 2 else 'No cross-version comparison.')


if __name__ == '__main__':
    main()
