"""Draw the paper's figures as SVG.

Uses matplotlib 3.11.2 on Python 3.15.3, installed in a virtual
environment outside the repository (work/s154/venv in the main checkout):

    python3 -m venv work/s154/venv && work/s154/venv/bin/pip install matplotlib==3.11.2
    work/s154/venv/bin/python docs/publication/paper/figures/draw.py \
        --bundle-check /path/to/work/s152/check.json

Inputs: docs/experiments/data/0794-window-rules-figure.json (fresh panel,
plays found by onset), docs/experiments/data/0851-unmixdb-window-plays.json
(public plays), and the JSON output of `evidence_bundle.py check` on the
bundle work/release/2026-12-20-b/ (0931), which holds the recomputed
strongest unresolved file without a name link on the fresh absent arm.
Figure 2's values are written to figure-2-points.json beside the SVG so
that the figure can be checked without the bundle.
"""

import argparse
import json
import pathlib
from collections import defaultdict

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
FRESH = REPO / "docs/experiments/data/0794-window-rules-figure.json"
PUBLIC = REPO / "docs/experiments/data/0851-unmixdb-window-plays.json"

# Okabe-Ito colours; each rule also has its own line style and marker so
# that the curves stay apart in grey.
RULES = [
    ("L@240", "L@240", "three-window, 240", "#000000", "-", "o"),
    ("L+S@240", "L+S@240", "second search, 240", "#E69F00", "--", "s"),
    ("L2r@240", "L2r@240", "shifted decision, 240", "#0072B2", ":", "^"),
    ("V3@200", "V3@200", "overlapping-window, 200", "#009E73", "-.", "D"),
]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "axes.titlesize": 8,
    "axes.labelsize": 8,
    "legend.fontsize": 7,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "svg.fonttype": "none",
    "svg.hashsalt": "gunfinger-s154",
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def fresh_by_onset(rows, rule, seconds):
    found = defaultdict(int)
    plays = defaultdict(int)
    for r in rows:
        if r["rule"] == rule and r["seconds"] == seconds:
            found[r["onset_in_window"]] += r["found"]
            plays[r["onset_in_window"]] += r["plays"]
    xs = sorted(plays)
    return xs, [found[x] / plays[x] for x in xs], [plays[x] for x in xs]


def public_by_phase(plays, rule, seconds):
    found = defaultdict(int)
    count = defaultdict(int)
    for p in plays:
        if p["length_seconds"] == seconds:
            b = int(p["phase_seconds"]) % 10
            found[b] += p["found"][rule]
            count[b] += 1
    xs = sorted(count)
    return xs, [found[x] / count[x] for x in xs], [count[x] for x in xs]


def figure_1(out, view=None):
    fresh = json.loads(FRESH.read_text())["fresh"]["rows"]
    public = json.loads(PUBLIC.read_text())["plays"]
    fig, axes = plt.subplots(2, 2, figsize=(6.8, 4.7), sharex=True, sharey=True)
    counts = {}
    for row, seconds in enumerate((15, 20)):
        for col, (title, getter) in enumerate((
            ("Private collection, new recordings", lambda r, s: fresh_by_onset(fresh, r, float(s))),
            ("Public (UnmixDB open half)", lambda r, s: public_by_phase(public, r, s)),
        )):
            ax = axes[row][col]
            for fresh_key, public_key, label, colour, style, marker in RULES:
                key = fresh_key if col == 0 else public_key
                xs, ys, ns = getter(key, seconds)
                counts[(col, seconds)] = (min(ns), max(ns))
                ax.plot(xs, ys, color=colour, linestyle=style, marker=marker,
                        markersize=3.5, linewidth=1.3, label=label)
            ax.set_ylim(-0.03, 1.03)
            ax.set_xticks(range(10))
            ax.grid(axis="y", color="#cccccc", linewidth=0.5)
            lo, hi = counts[(col, seconds)]
            ax.set_title(f"{title}: {seconds} s plays\n({lo}-{hi} plays per second of phase)")
            if col == 0:
                ax.set_ylabel("share of plays found")
            if row == 1:
                ax.set_xlabel("play start within the first grid's 10 s window (1 s bins)")
    handles, names = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, names, loc="lower center", ncol=4, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(out, metadata={"Date": None})
    if view:
        fig.savefig(pathlib.Path(view) / (out.stem + ".png"), dpi=200)
    return counts


FIG2 = [
    # (label, rule key in the 0794 figure data, bundle table key that holds
    # the strongest unresolved file under this rule's count, threshold)
    ("three-window, 240", "L@240", "L 240", 240),
    ("three-window, 187", "L@187", "L 187", 187),
    ("second search, 240", "L+S@240", "L+S 240", 240),
    ("shifted decision, 240", "L2r@240", "L2r 198", 240),
    ("shifted decision, 198", "L2r@198", "L2r 198", 198),
    ("two-window, 240", "W2@240", "W2 187", 240),
    ("two-window, 187", "W2@187", "W2 187", 187),
    ("overlapping-window, 240", "V3@240", "V3 200", 240),
    ("overlapping-window, 200", "V3@200", "V3 200", 200),
    ("span, 187", "A15@187", "A15 187", 187),
    ("supported-seconds, 187", "S15@187", "S15 187", 187),
    ("gridless, 114", "Z20@114", "Z20 114", 114),
]


def figure_2(out, bundle_check, points_out, view=None):
    rows = json.loads(FRESH.read_text())["fresh"]["rows"]
    table = json.loads(pathlib.Path(bundle_check).read_text())["0794"]["table"]
    points = []
    for label, rule, bundle_key, threshold in FIG2:
        plays = sum(r["found"] for r in rows
                    if r["rule"] == rule and 11.0 <= r["seconds"] <= 25.0)
        strongest = table[bundle_key]["strongest d2 absent"]
        if bundle_key.replace(" ", "@") == rule:
            assert table[bundle_key]["cells"]["brief"] == plays, (rule, plays)
            assert table[bundle_key]["margin"] == threshold - strongest
        points.append({"rule": label, "data_key": rule, "plays_found_of_4000": plays,
                       "strongest_unresolved_without_name_link": strongest,
                       "threshold": threshold, "margin": threshold - strongest})
    pathlib.Path(points_out).write_text(json.dumps({
        "about": "Figure 2. Plays of 11.0-25 s found on the fresh panel (4,000 plays, "
                 "400 recordings; summed from 0794-window-rules-figure.json) and the "
                 "margin of the threshold over the strongest unresolved file without a "
                 "name link on its 200 absent recordings, under the rule's own count "
                 "(recomputed by evidence_bundle.py check on work/release/2026-12-20-b/, "
                 "0931). Margins of rules at 240 not in the bundle's table use the "
                 "strongest file under the same count at the matched threshold.",
        "points": points}, indent=1) + "\n")

    fig, ax = plt.subplots(figsize=(6.8, 3.9))
    ax.axhline(0, color="#555555", linewidth=0.8)
    ax.axhspan(-70, 0, color="#eeeeee", zorder=0)
    ax.text(2350, -64, "0 or below: that candidate is named",
            fontsize=7, color="#333333", va="bottom")
    # Points that nearly coincide share one label.
    labels = {
        "three-window, 240": ("three-window, 240", (6, 4)),
        "second search, 240": ("second search, 240;\nshifted decision, 240", (8, -4)),
        "two-window, 240": ("two-window, 240", (-78, 3)),
        "overlapping-window, 240": ("overlapping-window, 240", (-114, -6)),
        "shifted decision, 198": ("shifted decision, 198", (6, 4)),
        "three-window, 187": ("three-window, 187;\nspan, 187", (8, -6)),
        "supported-seconds, 187": ("supported-seconds, 187", (6, 4)),
        "overlapping-window, 200": ("overlapping-window, 200", (-118, -2)),
        "two-window, 187": ("two-window, 187", (6, -10)),
        "gridless, 114": ("gridless, 114", (-64, -3)),
    }
    for p in points:
        at240 = p["threshold"] == 240
        ax.plot(p["plays_found_of_4000"], p["margin"],
                marker="o" if at240 else "s", markersize=5,
                markerfacecolor="white" if at240 else "#0072B2",
                markeredgecolor="#0072B2" if not at240 else "#000000",
                linestyle="none")
        if p["rule"] in labels:
            text, (dx, dy) = labels[p["rule"]]
            ax.annotate(text, (p["plays_found_of_4000"], p["margin"]), xytext=(dx, dy),
                        textcoords="offset points", fontsize=6.5, va="center")
    ax.plot([], [], marker="o", markerfacecolor="white", markeredgecolor="#000000",
            linestyle="none", label="default threshold, 240 hits")
    ax.plot([], [], marker="s", color="#0072B2", linestyle="none",
            label="threshold chosen under the ceiling of 108 related queries")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, frameon=False)
    ax.set_xlim(2300, 4000)
    ax.set_ylim(-70, 60)
    ax.set_xlabel("plays of 11-25 s found, of 4,000 (400 new recordings)")
    ax.set_ylabel("margin over the strongest\nunresolved candidate without\na file-name link (hits)")
    ax.grid(color="#dddddd", linewidth=0.5)
    fig.tight_layout()
    fig.savefig(out, metadata={"Date": None})
    if view:
        fig.savefig(pathlib.Path(view) / (out.stem + ".png"), dpi=200)
    return points


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bundle-check", required=True)
    ap.add_argument("--view", help="directory for PNG copies to look at (not committed)")
    args = ap.parse_args()
    counts = figure_1(HERE / "figure-1-phase.svg", args.view)
    points = figure_2(HERE / "figure-2-risk.svg", args.bundle_check,
                      HERE / "figure-2-points.json", args.view)
    print(json.dumps({str(k): v for k, v in counts.items()}))
    for p in points:
        print(p["rule"], p["plays_found_of_4000"], p["margin"])


if __name__ == "__main__":
    main()
