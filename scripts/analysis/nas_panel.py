#!/usr/bin/env python3
"""Session 109's NAS-scale panel of the collection's own recordings:
the seeded draw (`draw`, `pilot`) and the scoring of the reports that
`gunfinger-eval invariant-nas panel` writes (`score`).

The draw follows `docs/brief-109.md` (decisions D1-D6): clusters are the
union of the clusters in use and session 86's library-wide clusters
(`query_ledger.load_clusters`); a cluster is drawn only when the ledger
(`query_ledger.py ledger`) does not list it as exposed; one excerpt per
cluster, from a file the harness's rules admit. Three arms: `present`,
`absent` (the whole cluster left out of the index) and `relatives` (the
cluster left out, its documented relatives kept).

    nas_panel.py draw --seed 2100 --present 80 --absent 300 --relatives 60 OUT
    nas_panel.py pilot --seed 2109 OUT
    nas_panel.py score PANEL REPORT CHAINS [--ladder REPORT] OUT
"""

import argparse
import hashlib
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import query_ledger as ql  # noqa: E402
import window_rule as wr  # noqa: E402

ROOT = ql.ROOT
S109 = os.path.join(ROOT, 'work/s109')
FILES = os.path.join(S109, 'collection-files.json')
EXPOSED = os.path.join(S109, 'ledger/ledger.json')
CANDIDATES_0065 = os.path.join(ql.REPO, 'docs/experiments/data/0065-nas-candidates.json')
LIBRARY_WIDE_PAIRS = os.path.join(ROOT, 'work/s86/clusters/library-wide.json')
VERDICTS = os.path.join(ql.REPO, 'docs/pair-verdicts.txt')
SAME_TITLES = os.path.join(ql.REPO, 'docs/same-titles.txt')

PREFIX = ql.NAS_PREFIX
EXCERPT = 30.0
MIN_LENGTH = 2 * EXCERPT
MIXED_FOLDER_SHARE = 0.30
SHARED_PASSAGE = 0.40
CONDITIONS = ['control', 'clipping-12db', 'high-pass-1khz', 'blend--6db']
SPEEDS = [-5.0, 4.0]
# Session 114's design (brief 114, D2): `robust`'s recipes under their
# names, at `robust`'s base speeds; key-locked and turntable plays at
# their own speed only.
DESIGNS = {
    's109': {'conditions': CONDITIONS, 'speeds': SPEEDS},
    's114': {
        'conditions': ['control', 'pitch-ride-2pct', 'pink-noise-snr-0db',
                       'beatmatched-0db', 'beatmatched--6db', 'needle-skip-2s',
                       'key-lock-5pct', 'key-lock+5pct',
                       'speed-15pct', 'speed-10pct', 'speed+10pct', 'speed+15pct',
                       'key-lock-15pct', 'key-lock-10pct', 'key-lock+10pct', 'key-lock+15pct'],
        'speeds': [-5.0, 3.0],
    },
    # Session 116's design (brief 116): breaks in a play at the middle and
    # away from it, a cut to another record, a control, a blend, and brief
    # plays for the phase of the windows; one speed.
    's116': {
        'conditions': ['control', 'needle-skip-2s', 'skip+2s-at9s', 'skip+2s-at21s',
                       'skip-2s-at12s', 'skip-2s-at18s', 'cue+16b-at12s', 'cue+64b-at15s',
                       'cue-32b-at18s', 'loop8bx2-at15s', 'cut-at15s', 'beatmatched--6db',
                       'brief12s', 'brief20s'],
        'speeds': [-3.0],
        # A cue jump of 64 beats needs 52 s from the excerpt's start, which
        # the latest start (0.85 of the length less 30 s) leaves from 147 s.
        'min_length': 180.0,
    },
    # The registered panel (brief 116, D9): the brief plays measured on the
    # pilot only, as step 3 asks.
    's116r': {
        'conditions': ['control', 'needle-skip-2s', 'skip+2s-at9s', 'skip+2s-at21s',
                       'skip-2s-at12s', 'skip-2s-at18s', 'cue+16b-at12s', 'cue+64b-at15s',
                       'cue-32b-at18s', 'loop8bx2-at15s', 'cut-at15s', 'beatmatched--6db'],
        'speeds': [-3.0],
        'min_length': 180.0,
    },
    # Session 119's confirmation (brief 119, step 4): the conditions that
    # tell the engines apart, tonight's breaks among them; one speed.
    's119': {
        'conditions': ['control', 'pitch-ride-2pct', 'pink-noise-snr-0db', 'beatmatched-0db',
                       'beatmatched--6db', 'high-pass-1khz', 'bass-kill-26db', 'clipping-12db',
                       'broadcast', 'key-lock+5pct', 'needle-skip-2s', 'skip+2s-at9s',
                       'cue+64b-at15s', 'loop8bx2-at15s'],
        'speeds': [-3.0],
        'min_length': 180.0,
    },
    # Session 122 (brief 122, D5): the damage the acceptance rule decides,
    # at one speed below 1, and a clean play at one speed above.
    's122': {
        'conditions': ['control', 'high-pass-1khz', 'clipping-12db', 'beatmatched-0db',
                       'beatmatched--6db', 'pink-noise-snr-0db', 'speed+5pct'],
        'speeds': [-4.0],
    },
    # Session 127 (brief 127): each excerpt played at 30, 60 and 90 s, the
    # shorter plays cut from the middle of the longest (`lengths`); the
    # left-out arms at 90 s alone. The excerpt's start is the longest
    # play's; the 30 s ride falls on the middle 30 s, held steady around
    # it or rising throughout.
    's127': {
        'conditions': ['control', 'pitch-ride-2pct', 'pitch-ride-2pct-throughout',
                       'clipping-12db', 'beatmatched-0db', 'beatmatched--6db',
                       'pink-noise-snr-0db', 'high-pass-1khz', 'broadcast'],
        'speeds': [-3.0],
        'min_length': 180.0,
        'lengths': [30.0, 60.0, 90.0],
        'left_out_lengths': [90.0],
    },
    # Session 124 (brief 124, step 3): a needle skip and a cue jump at a
    # place drawn for each excerpt (`drawn_breaks`), beside the intact
    # play, at one speed below 1 and one above.
    's124': {
        'conditions': ['control', 'skip2s-drawn', 'cue-drawn'],
        'speeds': [-3.0, 3.0],
        # A cue jump of 64 beats forward from 26 s needs 52 s of render.
        'min_length': 180.0,
        'drawn_breaks': True,
    },
}

BEAT = 60.0 / 174.0


def drawn_breaks(seed, excerpts):
    """Each excerpt's own needle skip and cue jump (brief 124), from a
    generator of their own seeded by the panel's seed, so that the
    excerpts are drawn as without them: each break at a place uniform in
    4-26 s (to a millisecond), the skip 2 s forward or back, the cue jump
    forward or back by 4-64 beats, a jump back no longer than the play
    before it."""
    rng = random.Random(f'breaks-{seed}')
    for e in excerpts:
        skip_at = round(rng.uniform(4.0, 26.0), 3)
        skip = 2.0 if rng.random() < 0.5 else -2.0
        cue_at = round(rng.uniform(4.0, 26.0), 3)
        forward = rng.random() < 0.5
        most = 64 if forward else min(64, math.floor(cue_at / BEAT))
        beats = rng.randint(4, most)
        e['breaks'] = {'skip': {'at': skip_at, 'seconds': skip},
                       'cue': {'at': cue_at, 'beats': beats if forward else -beats}}


def own_speed(condition):
    """The speed in percent a key-locked or turntable play sets for
    itself, as the harness reads its name; None for the others."""
    for prefix in ('key-lock', 'speed'):
        rest = condition[len(prefix):]
        if condition.startswith(prefix) and rest[:1] in '+-' and rest.endswith('pct'):
            return float(rest[:-3])
    return None


def query_plan(conditions, speeds):
    """(condition, speed) for each query of an excerpt, in render order."""
    return [(c, v) for c in conditions
            for v in ([own_speed(c)] if own_speed(c) is not None else speeds)]


def ineligible_paths(candidates):
    """Index paths and folders the draw never plays (D3): 0065's long
    files, its folders of mixed-CD candidates and releases holding a
    mixed disc (joined share at least MIXED_FOLDER_SHARE)."""
    files = {PREFIX + item['path'] for item in candidates['too_long']}
    folders = {PREFIX + item['folder'] + '/' for item in candidates['folder_edges']
               if item['folder'] and item['share_joined'] >= MIXED_FOLDER_SHARE}
    return files, folders


def eligible(path, length, files, folders, min_length=MIN_LENGTH):
    if not path.startswith(PREFIX) or length < min_length:
        return False
    rest = path[len(PREFIX):]
    if '/' not in rest or rest.startswith('sety/'):
        return False
    if path in files:
        return False
    return not any(path.startswith(folder) for folder in folders)


def start_of(length, rng, excerpt=EXCERPT):
    """The sweep's rule: clear of intros and outros. `excerpt` is the
    longest play's length (brief 127)."""
    earliest = 0.15 * length
    latest = 0.85 * length - excerpt
    return round(earliest + rng.random() * max(latest - earliest, 0.0), 3)


def relations(verdicts, pairs, of):
    """Cluster -> {related cluster: [sources]}: `different` verdicts
    (documented) and session 86's pairs that share a passage covering at
    least SHARED_PASSAGE of the shorter file without joining (measured)."""
    out = {}

    def add(a, b, source):
        ca, cb = ql.cluster_of(of, a), ql.cluster_of(of, b)
        if ca == cb:
            return
        out.setdefault(ca, {}).setdefault(cb, set()).add(source)
        out.setdefault(cb, {}).setdefault(ca, set()).add(source)

    for label, a, b, _ in verdicts:
        if label == 'different':
            add(a, b, 'verdict')
    for pair in pairs:
        if not pair.get('same_recording') and pair.get('coverage', 0) >= SHARED_PASSAGE:
            add(pair['query'], pair['found'], 'measured')
    return {c: {r: sorted(s) for r, s in rel.items()} for c, rel in out.items()}


def exposure_kinds(ledger):
    return {cid: {e['kind'] for e in entry['exposures']}
            for cid, entry in ledger.items()}


def draw(seed, sizes, lengths, of, members, exposed, related, ineligible,
         indexed, pilot=False, min_length=MIN_LENGTH, excerpt=EXCERPT):
    """The panel's excerpts and left-out files. `exposed` maps a cluster to
    its exposure kinds; `related` is `relations`' map; `indexed` the
    collection's indexed paths. A pilot draws from exposed clusters only,
    so that it uses up no new recording."""
    rng = random.Random(seed)
    files, folders = ineligible
    by_cluster = {}
    for path in sorted(lengths):
        if eligible(path, lengths[path], files, folders, min_length):
            by_cluster.setdefault(ql.cluster_of(of, path), []).append(path)

    def unexposed(cid, allow_verdict=False):
        kinds = exposed.get(cid)
        if pilot:
            return kinds is not None and 'corpus' not in kinds
        return kinds is None or (allow_verdict and kinds == {'verdict'})

    def removable(cid):
        """Whether leaving out the cluster's indexed files leaves none of
        it in the index: a member outside the collection (a corpus file)
        would stay."""
        return all(m.startswith(PREFIX) for m in ql.members_of(members, cid))

    def members_indexed(cid):
        return [m for m in ql.members_of(members, cid) if m in indexed]

    arm_of = {}
    relatives_kept = set()
    relative_candidates = sorted(c for c in by_cluster
                                 if c in related and unexposed(c, allow_verdict=True)
                                 and removable(c))
    rng.shuffle(relative_candidates)
    for cid in relative_candidates:
        if len([c for c in arm_of if arm_of[c] == 'relatives']) >= sizes['relatives']:
            break
        kept = [r for r in related[cid]
                if any(m in indexed or not m.startswith(PREFIX) for m in ql.members_of(members, r))]
        if not kept or cid in relatives_kept or any(arm_of.get(r) for r in related[cid]):
            continue
        arm_of[cid] = 'relatives'
        relatives_kept.update(related[cid])
    rest = sorted(c for c in by_cluster if c not in arm_of and unexposed(c))
    rng.shuffle(rest)
    for cid in rest:
        n_present = sum(1 for a in arm_of.values() if a == 'present')
        n_absent = sum(1 for a in arm_of.values() if a == 'absent')
        if n_present < sizes['present']:
            arm_of[cid] = 'present'
        elif n_absent < sizes['absent']:
            if cid in relatives_kept or not removable(cid):
                continue
            arm_of[cid] = 'absent'
        else:
            break
    order = {'present': 0, 'absent': 1, 'relatives': 2}
    for arm in ('present', 'absent'):
        drawn = sum(1 for a in arm_of.values() if a == arm)
        if drawn != sizes[arm]:
            sys.exit(f'the draw found {drawn} clusters for the {arm} arm, not {sizes[arm]}')
    clusters = sorted(arm_of, key=lambda c: (order[arm_of[c]], c))
    rng.shuffle(clusters)
    clusters.sort(key=lambda c: order[arm_of[c]])
    excerpts = []
    for cid in clusters:
        asset = rng.choice(by_cluster[cid])
        excerpts.append({
            'number': len(excerpts),
            'arm': arm_of[cid],
            'cluster': cid,
            'cluster_members': ql.members_of(members, cid),
            'asset': asset,
            'duration_seconds': lengths[asset],
            'start_seconds': start_of(lengths[asset], rng, excerpt),
            'relations': related.get(cid, {}),
        })
    for arm in order:
        of_arm = [e for e in excerpts if e['arm'] == arm]
        for i, e in enumerate(of_arm):
            partner = of_arm[(i + 1) % len(of_arm)]
            if partner is e:
                sys.exit(f'arm {arm} needs at least 2 excerpts for its blends')
            e['partner'] = {'asset': partner['asset'],
                            'start_seconds': partner['start_seconds'],
                            'cluster': partner['cluster']}
    excluded = sorted({m for e in excerpts if e['arm'] != 'present'
                       for m in members_indexed(e['cluster'])})
    kept_relatives = sorted(relatives_kept)
    lost = [r for r in kept_relatives if any(m in excluded for m in ql.members_of(members, r))]
    if lost:
        sys.exit(f'{len(lost)} relatives of the relatives arm would be left out, such as {lost[0]}')
    return excerpts, excluded


def load_inputs(exposed=EXPOSED):
    lengths = {item['asset']: item['duration_seconds'] for item in ql.read_json(FILES)}
    of, members = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
    ledger = ql.read_json(exposed)
    verdicts = ql.verdict_lines(VERDICTS)
    pairs = ql.read_json(LIBRARY_WIDE_PAIRS)['pairs']
    return lengths, of, members, exposure_kinds(ledger), relations(verdicts, pairs, of)


def cmd_draw(args, pilot=False):
    if args.exposed is None and args.design != 's109':
        sys.exit(f'--design {args.design} needs --exposed: the ledger of its own session')
    lengths, of, members, exposed, related = load_inputs(args.exposed or EXPOSED)
    ineligible = ineligible_paths(ql.read_json(CANDIDATES_0065))
    sizes = {'present': args.present, 'absent': args.absent, 'relatives': args.relatives}
    design = DESIGNS[args.design]
    plays = design.get('lengths', []) + design.get('left_out_lengths', [])
    excerpts, excluded = draw(args.seed, sizes, lengths, of, members, exposed, related,
                              ineligible, set(lengths), pilot=pilot,
                              min_length=design.get('min_length', MIN_LENGTH),
                              excerpt=max(plays, default=EXCERPT))
    if design.get('drawn_breaks'):
        drawn_breaks(args.seed, excerpts)
    name = f"{args.design}-{'pilot' if pilot else 'panel'}-seed-{args.seed}"
    panel = {
        'name': name,
        'seed': args.seed,
        'drawn_by': 'scripts/analysis/nas_panel.py ' + ('pilot' if pilot else 'draw'),
        'sizes': sizes,
        'conditions': design['conditions'],
        'speeds_percent': design['speeds'],
        'excluded': excluded,
        'excerpts': excerpts,
    }
    if 'lengths' in design:
        panel['lengths_seconds'] = design['lengths']
        panel['left_out_lengths_seconds'] = design['left_out_lengths']
    if args.design != 's109':
        panel['design'] = args.design
        panel['exposed_from'] = os.path.relpath(os.path.abspath(args.exposed), ROOT)
    with open(args.out, 'w') as f:
        json.dump(panel, f, indent=1, ensure_ascii=False)
        f.write('\n')
    counts = {arm: sum(1 for e in excerpts if e['arm'] == arm) for arm in sizes}
    plan = query_plan(design['conditions'], design['speeds'])
    plays = {arm: len(design.get('left_out_lengths' if arm != 'present' else 'lengths', [EXCERPT]))
             for arm in sizes}
    queries = sum(counts[arm] * plays[arm] for arm in sizes) * len(plan)
    print(f'{name}: {counts}, {len(excluded)} files left out, '
          f'{queries} queries; wrote {args.out}')


# Scoring.

RULES = ['R50', 'A58', 'U']
GROUPS = ['a', 'b', 'c', 'd']
# The registered primary configuration: version 1 (quota 20) under its
# rule of 50 on the default range. `score --quota 40 --own 128` or
# `--speeds 0.80..1.30` scores a secondary configuration (A58 and T3-44
# in scaled hits); the bars are judged on the primary only.
PRIMARY = {'quota': 20, 'own': 50, 'speeds': None}
CONFIG = dict(PRIMARY)
# Version 1's design and profile texts as the harness records them for
# the primary configuration (`<design>; <profile>`).
PRIMARY_CONFIGURATION = (
    'invariant-v0 triplets-v0 partners=2/loudest box=128x63 span>=16 quota=20/s intervals=/4 '
    'bands=8 ratio=6bit query-quota=none window=+-2 min-hits=3 line=4st span=2st shift=1bin '
    'per-asset=3 slopes=ladder=0.92..1.08/0.004; events-v0 rate=8000 step=64 cq=72/oct '
    'from=110Hz bins=360 q=brown/36 tile=11x12 floor=-60 blur=3x3 triplets-v0 partners=2/loudest '
    'box=128x63 span>=16 quota=20/s intervals=/4 bands=8 ratio=6bit query-quota=none')


def expected_configuration():
    """The exact configuration text of CONFIG: the primary's with the
    quota in both texts, and the wider range appended to the design as
    `SpeedRange::design` writes it."""
    design, profile = PRIMARY_CONFIGURATION.split('; ')
    quota = f"quota={CONFIG['quota']}/s"
    design = design.replace('quota=20/s', quota)
    profile = profile.replace('quota=20/s', quota)
    if CONFIG['speeds']:
        slowest, fastest = (float(x) for x in CONFIG['speeds'].split('..'))
        design += f' speeds={slowest:g}..{fastest:g}/0.004 fit=admitted'
    return f'{design}; {profile}'


def rule_label(rule):
    """A rule's name in output: the own rule by its threshold."""
    return f"R{CONFIG['own']}" if rule == 'R50' else rule


def passes(rule, det):
    """The three rules of brief 109 on a detection with its chain's hits
    per window, by `window_rule`'s predicates (version 1, quota 20)."""
    if rule == 'R50':
        return wr.passes('B', None, det, CONFIG['quota'], CONFIG['own'])
    if rule == 'A58':
        return wr.passes('A58', 58, det, CONFIG['quota'], None)
    if rule == 'U':
        return wr.passes('AT', 44, det, CONFIG['quota'], None)
    raise ValueError(rule)


def clause_distances(det):
    """How far a detection lies from each clause, in scaled hits (hits x
    20 / quota): its total less the own rule's and less 58, and the
    counted windows (5 scaled hits or more) with their sum less 44."""
    scale = 20 / CONFIG['quota']
    counted = [h * scale for h in det['lines'] if h * scale >= wr.COUNTED]
    return {'windows': det['windows'], 'hits': det['hits'],
            'R50': det['hits'] - CONFIG['own'], 'A58': det['hits'] * scale - 58,
            'T3_windows': len(counted), 'T3': sum(counted) - 44}


def same_title_pairs(path):
    pairs = []
    for label, a, b, _ in ql.verdict_lines(path):
        if label == 'same-title':
            pairs.append((a, b))
    return pairs


def cluster_links(pairs, of):
    out = {}
    for a, b in pairs:
        ca, cb = ql.cluster_of(of, a), ql.cluster_of(of, b)
        if ca != cb:
            out.setdefault(ca, set()).add(cb)
            out.setdefault(cb, set()).add(ca)
    return out


def group_of(asset, excerpt, blend, of, titles, documented):
    """The group of a detection of `asset` on a query of `excerpt`, fixed
    before the run and independent of either engine (brief 109, D6): (a)
    the played recording's cluster, (b) a same-title credit (ADR 0022),
    (c) a documented relation (a `different` verdict), (d) unresolved. On
    a blend, a detection of the partner's cluster or its same-title files
    is `partner`, neither right nor wrong; one of the partner's documented
    relatives is group (c), marked as through the partner."""
    c = ql.cluster_of(of, asset)
    played = excerpt['cluster']
    if c == played:
        return 'a', False
    if c in titles.get(played, ()):
        return 'b', False
    if blend:
        partner = excerpt['partner']['cluster']
        if c == partner or c in titles.get(partner, ()):
            return 'partner', False
    if c in documented.get(played, ()):
        return 'c', False
    if blend and c in documented.get(excerpt['partner']['cluster'], ()):
        return 'c', True
    return 'd', False


def session_96_class(group, ladder_hits):
    """Session 96's classes beside the groups, for a detection of another
    recording: (ii) a verdict line (group c; the shared panels' families
    hold no recording of this panel) or the ladder at 60 hits or more on
    the same file and query; (iii) neither. None for (a), (b), partner."""
    if group not in ('c', 'd'):
        return None
    return 'ii' if group == 'c' or (ladder_hits or 0) >= 60 else 'iii'


def klass_of(group, ladder_hits, witness, ladder_rows):
    """Session 96's class of an invariant detection; for (d) it needs the
    ladder's search beside, so without one only (c) is classed."""
    if ladder_rows:
        return None
    if witness is None:
        return 'ii' if group == 'c' else None
    return session_96_class(group, ladder_hits)


def check_report(report, panel, digest, engine):
    """Refuses a report of another panel file, engine or configuration, or
    one whose queries are not the panel's, each once, in render order."""
    if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
        sys.exit(f'the {engine} report is not of this panel file')
    if report['engine'] != engine:
        sys.exit(f'the report is of the {report["engine"]} engine, not {engine}')
    if engine == 'invariant':
        ok = (report['configuration'] == expected_configuration()
              and report['rule'].startswith(f"confident: {CONFIG['own']} hits in 3 windows;"))
    else:
        ok = report['configuration'] == 'default' and report['rule'].startswith('confident: 240 hits in 3 windows')
    if not ok:
        sys.exit(f'the {engine} report is not of the registered configuration: {report["configuration"]}; {report["rule"]}')
    expected = [(e['number'], e['arm'], e['asset'], c, v) for e in panel['excerpts']
                for c in panel['conditions'] for v in panel['speeds_percent']]
    found = [(q['number'], q['arm'], q['asset'], q['condition'], q['speed_percent'])
             for q in report['queries']]
    if found != expected:
        sys.exit(f'the {engine} report does not hold the panel\'s {len(expected)} queries in order')


def check_removal(panel, queries, of, engine):
    """Stops on any detection, confident or not, of a left-out arm's played
    or partner cluster: a removal that failed."""
    for q in queries:
        e = panel['excerpts'][q['number']]
        if e['arm'] == 'present':
            continue
        gone = {e['cluster'], e['partner']['cluster']}
        for d in q['dets']:
            if ql.cluster_of(of, d['asset']) in gone:
                sys.exit(f'{engine}: {q["render"]} detects {d["asset"]}, which the panel leaves out')


def joined(report, lines):
    """Each query's detections with their chains' hits per window, joined
    by the render's label; every detection must match its line."""
    by_label = {}
    for line in lines:
        if line['label'] in by_label:
            sys.exit(f'two chain lines for {line["label"]}')
        by_label[line['label']] = line
    out = []
    for q in report['queries']:
        line = by_label.get(q['render'])
        if line is None or len(line['detections']) != len(q['detections']):
            sys.exit(f'{q["render"]}: no chain line with its detections')
        dets = []
        for d, traced in zip(q['detections'], line['detections']):
            if traced['asset'] != d['asset']:
                sys.exit(f'{q["render"]}: the chain names {traced["asset"]}, the report {d["asset"]}')
            if abs((traced['speed'] - 1.0) * 100.0 - d['speed_percent']) > 1e-6:
                sys.exit(f'{q["render"]}: the chain\'s speed differs from the report\'s for {d["asset"]}')
            det = wr.det_of(d, traced)
            det.update(confident=d['confident'], speed_percent=d['speed_percent'])
            dets.append(det)
        out.append(dict(q, dets=dets))
    if len(by_label) != len(out):
        sys.exit(f'{len(by_label) - len(out)} chain lines name no query of the report')
    return out


def ladder_queries(report):
    return [dict(q, dets=[dict(d, lines=None) for d in q['detections']]) for q in report['queries']]


def score(panel, queries, of, titles, documented, related, rules, witness=None, ladder_rows=False):
    """Per arm and rule: queries right and missed, confident detections by
    group, per query and per cluster, with the named lists the bars and
    the listening need. `rules` maps a rule name to a predicate on a
    detection. `witness` maps (render, asset) to the ladder's hits;
    `ladder_rows` marks the ladder's own detections, which have no
    session 96 class."""
    excerpts = panel['excerpts']
    out = {}
    for arm in ('present', 'absent', 'relatives'):
        of_arm = [q for q in queries if q['arm'] == arm]
        if not of_arm:
            continue
        clusters = sorted({excerpts[q['number']]['cluster'] for q in of_arm})
        arm_out = {'queries': len(of_arm), 'clusters': len(clusters), 'rules': {}}
        for name, rule in rules.items():
            per_query = []
            for q in of_arm:
                e = excerpts[q['number']]
                blend = q['condition'].startswith('blend')
                found = []
                for d in q['dets']:
                    if not rule(d):
                        continue
                    group, via_partner = group_of(d['asset'], e, blend, of, titles, documented)
                    ladder_hits = (witness or {}).get((q['render'], d['asset']))
                    found.append(dict(asset=d['asset'], group=group, via_partner=via_partner,
                                      hits=d['hits'], windows=d['windows'],
                                      lines=d.get('lines'),
                                      measured='measured' in related.get(e['cluster'], {}).get(
                                          ql.cluster_of(of, d['asset']), ()),
                                      ladder=ladder_hits,
                                      klass=klass_of(group, ladder_hits, witness, ladder_rows)))
                per_query.append(dict(number=q['number'], cluster=e['cluster'], asset=e['asset'],
                                      condition=q['condition'], speed_percent=q['speed_percent'],
                                      right=any(f['group'] in ('a', 'b') for f in found),
                                      found=found))
            counts = {'right': sum(p['right'] for p in per_query)}
            counts['missed'] = len(per_query) - counts['right']
            for g in GROUPS:
                counts[f'detections_{g}'] = sum(1 for p in per_query for f in p['found'] if f['group'] == g)
                counts[f'queries_{g}'] = sum(1 for p in per_query if any(f['group'] == g for f in p['found']))
                counts[f'clusters_{g}'] = len({p['cluster'] for p in per_query
                                               if any(f['group'] == g for f in p['found'])})
            counts['detections_class_iii'] = sum(1 for p in per_query for f in p['found']
                                                 if f['klass'] == 'iii')
            counts['detections_partner'] = sum(1 for p in per_query for f in p['found'] if f['group'] == 'partner')
            wrong = [p for p in per_query if any(f['group'] in ('c', 'd') for f in p['found'])]
            counts['queries_wrong'] = len(wrong)
            counts['clusters_wrong'] = len({p['cluster'] for p in wrong})
            counts['clusters_right'] = len({p['cluster'] for p in per_query if p['right']})
            damaged = [p for p in per_query if p['condition'] != 'control']
            counts['damaged_queries'] = len(damaged)
            counts['damaged_right'] = sum(p['right'] for p in damaged)
            counts['clean_right'] = counts['right'] - counts['damaged_right']
            arm_out['rules'][name] = {'counts': counts, 'per_query': per_query}
        out[arm] = arm_out
    return out


def paired(arm_out, a, b, damaged_only=False):
    """Queries right under `b` and not `a` (gains) and the reverse
    (losses), each with its cluster."""
    qa = arm_out['rules'][a]['per_query']
    qb = arm_out['rules'][b]['per_query']
    gains, losses = [], []
    for x, y in zip(qa, qb):
        if damaged_only and x['condition'] == 'control':
            continue
        if y['right'] and not x['right']:
            gains.append(y)
        elif x['right'] and not y['right']:
            losses.append(x)
    return gains, losses


def strongest_unresolved(queries, panel, of, titles, documented):
    """Per arm, the strongest group (d) detection whatever its rule, with
    its distance to each clause."""
    out = {}
    for q in queries:
        e = panel['excerpts'][q['number']]
        blend = q['condition'].startswith('blend')
        for d in q['dets']:
            group, _ = group_of(d['asset'], e, blend, of, titles, documented)
            if group != 'd':
                continue
            best = out.get(q['arm'])
            if best is None or d['hits'] > best['hits']:
                out[q['arm']] = dict(asset=d['asset'], played=e['asset'], condition=q['condition'],
                                     speed_percent=q['speed_percent'], hits=d['hits'],
                                     windows=d['windows'], lines=d['lines'],
                                     distances=clause_distances(d))
    return out


def bars(result):
    """Brief 109's bars, fixed before the run."""
    present = result['present']
    a58 = present['rules']['A58']['counts']
    u = present['rules']['U']['counts']
    damaged = a58['damaged_queries']
    gains, losses = paired(present, 'A58', 'U', damaged_only=True)
    clean_gains, clean_losses = paired(present, 'A58', 'U')
    clean_losses = [x for x in clean_losses if x['condition'] == 'control']
    r50_gains, r50_losses = paired(present, 'R50', 'U', damaged_only=True)
    points = 100.0 * (u['damaged_right'] - a58['damaged_right']) / max(damaged, 1)
    absent = result['absent']
    unresolved = {r: absent['rules'][r]['counts']['detections_d'] for r in RULES}
    r50_found = {(p['number'], p['condition'], p['speed_percent'], f['asset'])
                 for p in absent['rules']['R50']['per_query'] for f in p['found']}
    documented_new = [dict(number=p['number'], condition=p['condition'],
                           speed_percent=p['speed_percent'], asset=f['asset'], hits=f['hits'])
                      for p in absent['rules']['U']['per_query'] for f in p['found']
                      if f['group'] == 'c'
                      and (p['number'], p['condition'], p['speed_percent'], f['asset']) not in r50_found]
    removal = {arm: result[arm]['rules']['R50']['counts']['detections_a']
               for arm in ('absent', 'relatives') if arm in result}
    if any(removal.values()):
        sys.exit(f'a left-out recording was detected, so its removal failed: {removal}')
    return {
        'P1_points_over_A58': {'value': points, 'bar': '>= 2', 'holds': points >= 2.0},
        'P2_gain_clusters': {'value': len({g['cluster'] for g in gains}), 'bar': '>= 5',
                             'holds': len({g['cluster'] for g in gains}) >= 5},
        'P3_clean_lost_against_A58': {'value': len(clean_losses), 'bar': '0',
                                      'holds': not clean_losses},
        'P4_net_against_R50': {'value': len(r50_gains) - len(r50_losses), 'bar': '>= 0',
                               'holds': len(r50_gains) - len(r50_losses) >= 0},
        'A1_unresolved_confident': {'value': unresolved, 'bar': '0 under each rule',
                                    'holds': all(v == 0 for v in unresolved.values())},
        'A2_documented_new_under_U': {'value': len(documented_new), 'bar': '0',
                                      'holds': not documented_new, 'named': documented_new},
    }


def bound(absent, ladder_absent):
    """Per rule, the absent clusters with a confident detection of group
    (c) or (d), and, only when there is none, the one-sided 95% bound on
    the share of such recordings under the idealisation of independent
    clusters with one shared risk."""
    if absent is None:
        return None
    out = {}
    rules = dict(absent['rules'])
    if ladder_absent:
        rules.update(ladder_absent['rules'])
    for r, x in rules.items():
        k = x['counts']['clusters_wrong']
        out[r] = {'clusters': absent['clusters'], 'clusters_with_an_error': k,
                  'bound_if_none': ql.zero_event_bound(absent['clusters']) if k == 0 else None}
    return out


def cmd_score(args):
    panel = ql.read_json(args.panel)
    of, members = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
    titles = cluster_links(same_title_pairs(SAME_TITLES), of)
    documented = cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(VERDICTS)
                                if label == 'different'], of)
    related = relations(ql.verdict_lines(VERDICTS), ql.read_json(LIBRARY_WIDE_PAIRS)['pairs'], of)
    with open(args.panel, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    report = ql.read_json(args.report)
    check_report(report, panel, digest, 'invariant')
    queries = joined(report, wr.chains(args.chains))
    check_removal(panel, queries, of, 'invariant')
    for q in queries:
        for d in q['dets']:
            if d['confident'] != passes('R50', d):
                sys.exit(f'{q["render"]}: the report\'s confidence differs from 50 hits in 3 windows')
    witness = None
    ladder = None
    if args.ladder:
        lreport = ql.read_json(args.ladder)
        check_report(lreport, panel, digest, 'ladder')
        lq = ladder_queries(lreport)
        check_removal(panel, lq, of, 'ladder')
        if [q['render'] for q in lq] != [q['render'] for q in queries]:
            sys.exit('the ladder report searched other queries')
        witness = {}
        for q in lq:
            for d in q['dets']:
                k = (q['render'], d['asset'])
                witness[k] = max(witness.get(k, 0), d['hits'])
        ladder = score(panel, lq, of, titles, documented, related,
                       {'ladder': lambda d: d['confident']}, ladder_rows=True)
    rules = {r: (lambda d, r=r: passes(r, d)) for r in RULES}
    result = score(panel, queries, of, titles, documented, related, rules, witness)
    primary = CONFIG == PRIMARY
    out = {
        'panel': panel['name'],
        'configuration': dict(CONFIG, text=report['configuration'], rule=report['rule'],
                              primary=primary),
        'rule_labels': {r: rule_label(r) for r in RULES},
        'audit': report['audit'],
        'invariant': {arm: {k: v for k, v in a.items() if k != 'rules'} |
                      {'rules': {r: x['counts'] for r, x in a['rules'].items()}}
                      for arm, a in result.items()},
        'ladder': ladder and {arm: {r: x['counts'] for r, x in a['rules'].items()}
                              for arm, a in ladder.items()},
        'bars': bars(result) if primary and 'present' in result and 'absent' in result else None,
        'bound': bound(result.get('absent'), ladder and ladder.get('absent')),
        'strongest_unresolved': strongest_unresolved(queries, panel, of, titles, documented),
        'paired': {arm: {f'{a}->{b}': {'gains': [(g['cluster'], g['condition'], g['speed_percent'])
                                                for g in paired(result[arm], a, b)[0]],
                                      'losses': [(g['cluster'], g['condition'], g['speed_percent'])
                                                 for g in paired(result[arm], a, b)[1]]}
                         for a, b in (('R50', 'A58'), ('A58', 'U'), ('R50', 'U'))}
                   for arm in result},
        'confident_other': {arm: {r: [dict(number=p['number'], played=p['asset'],
                                           condition=p['condition'], speed_percent=p['speed_percent'],
                                           **f)
                                      for p in a['rules'][r]['per_query'] for f in p['found']
                                      if f['group'] in ('b', 'c', 'd')]
                                  for r in a['rules']}
                            for arm, a in list(result.items()) + [(f'ladder-{k}', v) for k, v in (ladder or {}).items()]},
    }
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print_summary(out)


def print_summary(out):
    c = out['configuration']
    print(f"panel {out['panel']}; quota {c['quota']}, own rule {c['own']}, speeds {c['speeds'] or 'default'}"
          f"{'' if c['primary'] else ' (secondary: no bars)'}; audit {out['audit']}")
    for arm, a in out['invariant'].items():
        print(f"{arm}: {a['queries']} queries of {a['clusters']} clusters")
        rows = list(a['rules'].items()) + [(f'ladder', l) for l in [((out['ladder'] or {}).get(arm) or {}).get('ladder')] if l]
        for r, c in rows:
            print(f"  {out['rule_labels'].get(r, r):6} right {c['right']} (damaged {c['damaged_right']} of {c['damaged_queries']}, clean {c['clean_right']}), "
                  f"missed {c['missed']}; detections a {c['detections_a']} b {c['detections_b']} "
                  f"c {c['detections_c']} d {c['detections_d']} partner {c['detections_partner']}; "
                  f"queries wrong {c['queries_wrong']}, clusters wrong {c['clusters_wrong']}, clusters right {c['clusters_right']}")
    if out['bars']:
        for k, v in out['bars'].items():
            print(f"  bar {k}: {v['value']} ({v['bar']}): {'holds' if v['holds'] else 'FAILS'}")
    for r, b in (out['bound'] or {}).items():
        if b['bound_if_none'] is None:
            print(f"  {out['rule_labels'].get(r, r)}: {b['clusters_with_an_error']} of {b['clusters']} absent clusters with a confident (c) or (d) detection; no zero-event bound")
        else:
            print(f"  {out['rule_labels'].get(r, r)}: none of {b['clusters']} absent clusters with a confident (c) or (d) detection; one-sided 95% bound {b['bound_if_none']:.4f}")
    for arm, s in out['strongest_unresolved'].items():
        distances = {out['rule_labels'].get(k, k): v for k, v in s['distances'].items()}
        print(f"  strongest unresolved, {arm}: {s['asset']} on {s['played']} ({s['condition']}, {s['speed_percent']:+}%): {distances}")


# Is the corpus typical of the collection?

TYPICAL_SPEEDS = (-5.0, 3.0, 5.0)


def quantiles(values):
    """Nearest-rank percentiles (the smallest value with at least the share
    of values at or below it) and the usual median (the mean of the two
    middle values for an even count)."""
    v = sorted(values)
    if not v:
        return None
    n = len(v)
    at = lambda share: v[max(1, math.ceil(round(share * n, 9))) - 1]
    median = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    return {'n': n, 'min': v[0], 'p05': at(0.05), 'p25': at(0.25),
            'median': median, 'max': v[-1]}


def query_strengths(dets, right, other):
    """The strongest right detection's hits (0 if none) and the strongest
    other detection's hits (0 if none) of one query."""
    r = max((d['hits'] for d in dets if right(d)), default=0)
    o = max((d['hits'] for d in dets if other(d)), default=0)
    return r, o


def cmd_typical(args):
    """The present arm's clean queries against the indexed queries of the
    corpus's fresh NAS sweeps at the nearest speeds: the strongest right
    detection's hits per query and the strongest detection of another
    recording, whatever its rule."""
    panel = ql.read_json(args.panel)
    of, _ = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
    titles = cluster_links(same_title_pairs(SAME_TITLES), of)
    with open(args.panel, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    report = ql.read_json(args.report)
    check_report(report, panel, digest, 'invariant')
    for path in args.sweeps:
        sweep = ql.read_json(path)
        if (f"{sweep.get('design')}; {sweep.get('profile')}" != PRIMARY_CONFIGURATION
                or not sweep.get('rule', '').startswith('confident: 50 hits in 3 windows;')):
            sys.exit(f'{path} is not a sweep of the primary configuration')
    ours_r, ours_o = [], []
    for q in report['queries']:
        if q['arm'] != 'present' or q['condition'] != 'control':
            continue
        e = panel['excerpts'][q['number']]
        right = lambda d: ql.cluster_of(of, d['asset']) == e['cluster'] or \
            ql.cluster_of(of, d['asset']) in titles.get(e['cluster'], ())
        r, o = query_strengths(q['detections'], right, lambda d: not right(d))
        ours_r.append(r)
        ours_o.append(o)
    corpus_r, corpus_o = [], []
    for path in args.sweeps:
        for q in ql.read_json(path)['queries']:
            if q['held_out'] or q['speed_percent'] not in TYPICAL_SPEEDS:
                continue
            right = lambda d: d['correct'] or d.get('same_title', False)
            r, o = query_strengths(q['detections'], right, lambda d: not right(d))
            corpus_r.append(r)
            corpus_o.append(o)
    out = {'panel_present_control': {'right': quantiles(ours_r), 'other': quantiles(ours_o),
                                     'without_right': sum(1 for r in ours_r if r == 0)},
           'corpus_sweeps': {'reports': args.sweeps, 'speeds': TYPICAL_SPEEDS,
                             'right': quantiles(corpus_r), 'other': quantiles(corpus_o),
                             'without_right': sum(1 for r in corpus_r if r == 0)}}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(json.dumps(out, indent=1))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('draw', 'pilot'):
        p = sub.add_parser(name)
        p.add_argument('--seed', type=int, required=True)
        p.add_argument('--present', type=int, default=3 if name == 'pilot' else 80)
        p.add_argument('--absent', type=int, default=3 if name == 'pilot' else 400)
        p.add_argument('--relatives', type=int, default=0 if name == 'pilot' else 60)
        p.add_argument('--design', choices=sorted(DESIGNS), default='s109')
        p.add_argument('--exposed', default=None,
                       help="the ledger's ledger.json whose clusters the draw leaves out "
                            "(session 109's by default, for its own design only)")
        p.add_argument('out')
    p = sub.add_parser('score')
    p.add_argument('panel')
    p.add_argument('report')
    p.add_argument('chains')
    p.add_argument('--ladder')
    p.add_argument('--quota', type=int, default=CONFIG['quota'])
    p.add_argument('--own', type=int, default=CONFIG['own'])
    p.add_argument('--speeds', default=None, help='a wider range, such as 0.80..1.30')
    p.add_argument('out')
    p = sub.add_parser('typical')
    p.add_argument('panel')
    p.add_argument('report')
    p.add_argument('out')
    p.add_argument('sweeps', nargs='+')
    args = parser.parse_args(argv)
    if args.command == 'typical':
        cmd_typical(args)
        return
    if args.command == 'score':
        CONFIG.update(quota=args.quota, own=args.own, speeds=args.speeds)
        cmd_score(args)
        return
    if args.command == 'draw':
        cmd_draw(args)
    elif args.command == 'pilot':
        cmd_draw(args, pilot=True)


if __name__ == '__main__':
    main()
