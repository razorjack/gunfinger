#!/usr/bin/env python3
"""Check Table 3 from one completed offline extension, without reading audio."""

import argparse
from collections import Counter
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import placement_stability as ps
import window_repeat as repeat
from public_rescues import require
from reproduce_mixing import BATCHES, PINS, recipe, verify

VERSIONS = {'v2': recipe.ORIGINAL, 'v3': recipe.CURRENT}
# Rows and columns follow ps.STATES (neither, earlier, later, both).
# See "Which pairs changed policy outcome?" in the paired-start study.
TRANSITIONS = {
    'default_to_search': ((1226, 13, 23, 0), (0, 24, 0, 370), (0, 0, 11, 285), (0, 0, 0, 856)),
    'default_to_recount': ((1213, 15, 34, 0), (0, 51, 0, 343), (0, 0, 28, 268), (0, 0, 0, 856)),
    'search_to_recount': ((1202, 6, 18, 0), (4, 29, 0, 4), (7, 0, 26, 1), (0, 31, 18, 1462)),
}


def inputs(root, version):
    control = root / 'control'
    info = repeat.read(control / 'versions.json')
    require(re.fullmatch('[0-9a-f]{40}', info['revision']) and
            recipe.matching(control) == version, 'wrong matcher')
    verify(control / 'score.json', recipe.REFERENCES[version].score)
    for name, pin in zip(('control-check', 'result', 'statistics'), PINS[version], strict=True):
        verify(root / f'{name}.json', pin)
    design = control / 'Q/plays.json'
    verify(design, recipe.DESIGN)
    for batch, pin in enumerate(BATCHES):
        verify(root / 'study' / str(batch) / 'plays.json', pin)
    return repeat.read(design)


def replay_batch(base, rows, libraries, audit):
    answers = {q['name']: {} for q in rows}
    for arm, members in libraries:
        records, counts = repeat.load_arm(base, rows, arm, set(members), False)
        present = arm == 'present'
        audit['present' if present else 'held'].update(counts)
        for q in rows:
            if not present and arm != f"fold-{q['fold']}":
                continue
            rec, item = records.pop(q['name'])
            calls = repeat.decisions(q, rec, present, False)
            if present:
                repeat.check_credit(item, calls)
            answers[q['name']][present] = calls
        require(not records, 'unpaired reports')
    return answers


def replay(root, design):
    audit = dict(present=Counter(), held=Counter())
    for batch in range(len(BATCHES)):
        base = root / 'study' / str(batch)
        rows = repeat.read(base / 'plays.json')
        pairs = list(ps.design_pairs(rows, design, batch))
        answers = replay_batch(base, rows, ps.mc.gp.library_members(design), audit)
        for pair in pairs:
            yield ps.blend(pair, answers)
    # The versions agree on credits but differ in the number of measured fits.
    require(audit == repeat.read(root / 'result.json')['audit'], 'fit totals differ')


def check_outcome(outcome):
    for field in ('wrong', 'false_event', 'omitted'):
        require(outcome[field] == '00', 'unexpected file or event')
    for field in ('name', 'clean', 'event'):
        require(outcome[field] == outcome['any'], 'credit differs')
    require(outcome['blank'] == ''.join('1' if bit == '0' else '0' for bit in outcome['any']),
            'miss was not blank')


def additions(matrix):
    completed = matrix['10']['11'] + matrix['01']['11']
    reached = matrix['00']['10'] + matrix['00']['01']
    twice = matrix['00']['11']
    return completed, reached, twice


def summary(rows):
    for row in rows:
        for policy in ps.POLICIES:
            check_outcome(row[policy])
    data = ps.table(rows)
    require((data['pairs'], data['targets'], data['contexts']) == (2808, 117, 24),
            'wrong denominator')
    for name, expected in TRANSITIONS.items():
        matrix = data['transitions'][name]['matrix']
        actual = tuple(tuple(matrix[a][b] for b in ps.STATES) for a in ps.STATES)
        require(actual == expected, 'paired transitions differ')

    lines = ['Method   Both  Earlier-only  Later-only  Neither  Changed']
    for label, policy in zip(('Original', 'Search', 'Recount'), ps.POLICIES, strict=True):
        c = data['counts'][policy]
        changed = c['10'] + c['01']
        lines.append(f"{label:8} {c['11']:4} {c['10']:13} {c['01']:11} {c['00']:8} {changed:8}")
    completed, reached, twice = additions(data['transitions']['default_to_recount']['matrix'])
    lines.append(f'Recount added {completed + reached + 2 * twice} credits. '
                 f'Completed {completed} pairs. From two misses to one credit {reached}, to two {twice}.')
    return '\n'.join(lines)


class ReaderParser(argparse.ArgumentParser):
    def error(self, message):
        super().error('use --matcher v2 or --matcher v3 and one quoted run directory')


def main():
    parser = ReaderParser(prog='check_paired_starts.py', description=__doc__, allow_abbrev=False)
    parser.add_argument('run', type=Path, help='output directory of reproduce_mixing.py')
    parser.add_argument('--matcher', choices=VERSIONS, required=True)
    args = parser.parse_args()
    version = VERSIONS[args.matcher]
    stage = 'checking the matcher and pinned files'
    try:
        design = inputs(args.run, version)
        stage = 'replaying the three batches and matched omissions'
        rows = list(replay(args.run, design))
        stage = 'comparing paired decisions with Table 3'
        result = summary(rows)
    except (OSError, ValueError, LookupError, TypeError, ArithmeticError, AttributeError,
            RecursionError, SystemExit) as error:
        # Legacy readers can exit with a private query label in the message.
        sys.exit(f'Failed while {stage} ({type(error).__name__}). '
                 'Check the matcher and use one intact, successful extended run.')
    print(version, 'Table 3 verified')
    print(result)


if __name__ == '__main__':
    main()
