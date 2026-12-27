"""Draw the Markdown alternatives from the same aggregates as the site."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def drawing(title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 300" role="img">
<title>{title}</title>
<rect width="640" height="300" fill="#fffdf8"/>
<g font-family="sans-serif" font-size="17" fill="#1a1b19">
<text x="24" y="32" font-weight="bold">{title}</text>
{body}
</g>
</svg>
'''


def links(data):
    before, after = data["ordinary"], data["compatible"]
    rows = []
    for y, (field, label) in enumerate([
        ("clean", "Clean answers"), ("affected", "Reports with errors"), ("wrong", "Wrong names")
    ], 1):
        rows.append(f'''<g transform="translate(24 {164 + 30*y})">
<text>{label}</text><text x="316">{before[field]}</text><text x="490">{after[field]}</text>
</g>''')
    return drawing("Illustration · restore one line in the next window", f'''<text x="24" y="69">0.996 · 11 hits</text>
<path d="M155 63 H265 M310 63 H420" stroke="#ba2c28" stroke-width="3"/>
<path d="M155 63 L420 102" stroke="#008971" stroke-width="3"/>
<text x="435" y="69">1.004 · cannot link</text>
<text x="435" y="108">1.000 · 10 hits · links</text>
<path d="M24 128 H615" stroke="#aaa"/>
<text x="24" y="162" font-weight="bold">Measured · {data["placements"]} placements</text>
<text x="308" y="162">Winners only</text><text x="460" y="162">Restore a line</text>
{chr(10).join(rows)}''')


def weights(data):
    first, last = data["other"], data["interrupted"]
    a, b = [(r["triplet"] - r["pair"]) / r["queries"] for r in (first, last)]
    tie = a / (a - b)
    observed = last["queries"] / (first["queries"] + last["queries"])
    panels = []
    for left, end, scale, mark, name in [(65, 1, 320, observed, "Observed"), (370, .1, 2600, tie, "Tie")]:
        x = 225 * mark / end
        panels.append(f'''<g transform="translate({left} 100)">
<path d="M0 0 H225" stroke="#1a1b19"/><text x="-24" y="6">0</text>
<path d="M0 {-a*scale:.3f} L225 {-(a+(b-a)*end)*scale:.3f}" stroke="#b53609" stroke-width="3"/>
<path d="M{x:.3f} -50 V147" stroke="#535650" stroke-dasharray="4 3"/>
<text x="{x+6:.2f}" y="133">{name} {mark:.2%}</text>
<text y="165">0%</text><text x="225" y="165" text-anchor="end">{end:.0%}</text>
</g>''')
    return drawing("B4 joint · triplet minus pair recall (percentage points)", f'''{chr(10).join(panels)}
<text x="12" y="234">−40</text><text x="328" y="234">−5</text>
<text x="320" y="291" text-anchor="middle">Interrupted share of 30 s queries · detail at right</text>''')


if __name__ == "__main__":
    for name, render in [("search-links", links), ("engine-weights", weights)]:
        data = json.loads((HERE / f"{name}.json").read_text())
        (HERE / f"{name}.svg").write_text(render(data))
