"""Draw the Markdown comparison from the interactive figure's aggregate counts."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def draw(study):
    width = 16 * study["querySeconds"]
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 340" '
        'font-family="sans-serif" font-size="16" fill="#1a1b19">',
        '<title>Extra names under the shifted rule</title>',
        '<desc>The striped part of each cue is shared. Lines mark the second grid.</desc>',
        '<rect width="100%" height="100%" fill="#fffef9"/>',
        '<pattern id="copy" patternUnits="userSpaceOnUse" width="6" height="6">'
        '<rect width="6" height="6" fill="#e1e9fa"/>'
        '<path d="M0 6L6 0" stroke="#3166cd" stroke-width="2"/></pattern>',
        '<text x="12" y="24">Shared half (striped) · second grid in seconds</text>',
        '<text x="680" y="24" text-anchor="middle">With extras</text>',
    ]
    for t in [0, *study["additional"], study["querySeconds"]]:
        lines.append(f'<text x="{80 + 16 * t}" y="51" text-anchor="middle">{t}</text>')
    for i, placement in enumerate(study["placements"]):
        y = 78 + 138 * i
        onset = placement["onset"]
        tail = study["querySeconds"] - study["cueSeconds"] - onset
        lines.append(f'<text x="12" y="{y}" font-weight="bold">{onset} s before, {tail} s after</text>')
        for side in ("last", "first"):
            y += 42
            start = onset + (study["cueSeconds"] - study["copySeconds"] if side == "last" else 0)
            lines.extend([
                f'<text x="12" y="{y}">{side.title()}</text>',
                f'<rect x="80" y="{y-20}" width="{width}" height="28" fill="#efece1"/>',
                f'<rect x="{80 + onset*16}" y="{y-20}" width="{16*study["cueSeconds"]}" '
                'height="28" fill="#fbe9df" stroke="#b53609"/>',
                f'<rect x="{80 + start*16}" y="{y-20}" width="{16*study["copySeconds"]}" '
                'height="28" fill="url(#copy)" stroke="#3166cd"/>',
                f'<text x="680" y="{y}" text-anchor="middle">{placement[side]} of '
                f'{study["queriesPerSide"]} queries</text>',
            ])
            for t in study["additional"]:
                lines.append(f'<path d="M{80+16*t} {y-24}v36" stroke="#1a1b19" stroke-width="2"/>')
    return "\n".join([*lines, "</svg>", ""])


if __name__ == "__main__":
    (HERE / "cue-placement.svg").write_text(draw(json.loads((HERE / "cue-placement.json").read_text())))
