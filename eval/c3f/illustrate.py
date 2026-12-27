"""Plot the five registered speed and overlap comparisons with a five-point mark."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).parent


def figure(result):
    rows = [("L154", "Earlier by two turns", 119), ("L155", "Two more shared", 165),
            ("L160", "Earlier by two turns", 262), ("L161", "Blocks vs alternation", 308),
            ("L158", "Earlier by two turns", 405)]
    def x(value):
        return 410 + 34*value

    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 490" role="img">',
           '<title>Changes in the chance of reaching unanimity, in percentage points</title>',
           '<desc>Speed effects are positive. Both estimates for added overlap are near zero. '
           'Only the fixed-grid speed interval clears five points.</desc>',
           '<rect width="980" height="490" fill="#fcfbf7"/>',
           '<g font-family="system-ui,sans-serif" font-size="16" fill="#162e39">',
           '<text x="22" y="32" font-weight="600" font-size="19">Change in unanimity</text>',
           '<text x="946" y="32" text-anchor="end">Percentage points · 95% simultaneous intervals</text>']
    for tick in (-3, 0, 5, 10, 12):
        color = {0: "#344956", 5: "#b34816"}.get(tick, "#ccd4d8")
        style = 'stroke-dasharray="5 4"' if tick == 5 else ""
        out.append(f'<path d="M{x(tick)},65v370" {style} stroke="{color}" stroke-width="1.5"/>')
        out.append(f'<text x="{x(tick)}" y="458" text-anchor="middle">{tick}</text>')
    out.append(f'<text x="{x(5)}" y="481" fill="#a6491d" text-anchor="middle">Registered minimum</text>')
    for y, label in ((80, "Fixed schedules"), (223, "Rotating schedules"), (366, "Consecutive window")):
        out.append(f'<text x="22" y="{y}" font-size="18" font-weight="600">{label}</text>')
    for key, label, y in rows:
        part = result["claims"][key]["parts"][0]
        lo, mean, hi = (part[k]*100 for k in ("lower", "estimate", "upper"))
        color = "#185e94" if key in ("L155", "L161") else "#007668"
        out.append(f'<text x="22" y="{y+6}">{key} · {label}</text>')
        out.append(f'<path d="M{x(lo):.2f},{y}H{x(hi):.2f}" stroke="{color}" stroke-width="4"/>')
        out.append(f'<circle cx="{x(mean):.2f}" cy="{y}" r="7" fill="{color}"/>')
        out.append(f'<text x="935" y="{y+6}" text-anchor="end" fill="{color}" '
                   f'font-weight="600">{mean:+.3f}</text>')
    return "\n".join(out+["</g></svg>"])+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE/"timing.svg"
    text = figure(json.loads((HERE/"results.json").read_text()))
    if args.check:
        if path.read_text() != text:
            raise ValueError("Chart differs from registered results")
    else:
        path.write_text(text)
