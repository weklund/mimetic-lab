"""Render the registered coverage grid and check the published denominators."""

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).parent


def draw():
    cells = {}
    with (ROOT/"recovery.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 172:
        raise ValueError("incomplete recovery table")
    for row in rows:
        p, c, u = (float(row[k]) for k in ("call_primary", "call_copier", "unresolved"))
        if abs(p+c+u-1) > 2e-10:
            raise ValueError("selective denominator")
        wrong = p if row["truth"].startswith("G") else c
        if p+c > .001 and abs(float(row["error_among_calls"])-wrong/(p+c)) > 2e-7:
            raise ValueError("conditional error denominator")
        if row["mode"] == "calibrated" and row["truth"] in ("L", "S"):
            cells[row["arm"], int(row["measured"]), float(row["error"])] = float(row["balanced"])

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 460" '
           'role="img" aria-labelledby="title description">',
           '<title id="title">How often does the analyst recover the rule?</title>',
           '<desc id="description">Balanced accuracy for each pair using known reporting error. '
           'Rows give the number of reports among 512 groups. Columns give the error rate.</desc>',
           '<rect width="1080" height="460" fill="#f8fafc"/>',
           '<g font-family="system-ui, sans-serif" text-anchor="middle" fill="#182d42">']

    def label(x, y, text, size=15, style=""):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" {style}>{text}</text>')

    label(540, 38, "Can the analyst distinguish the two rules?", 26, 'font-weight="700"')
    label(540, 68, "Balanced forced accuracy  ·  512 groups  ·  Known reporting error", 17)
    for arm, start, name in (("B", 16, "Learning vs selective copying"),
                             ("C", 550, "Coordination vs selective copying")):
        label(start+253, 112, name, 20, 'font-weight="650"')
        label(start+40, 148, "Reports", 14)
        for j, error in enumerate((0, 5, 10, 15, 20, 30, 50)):
            x = start+82+60*j
            label(x+29, 148, f"{error}%")
            for i, m in enumerate((512, 384, 256, 128, 0)):
                y = 160+43*i
                if not j:
                    label(start+40, y+26, m)
                p = cells[arm, m, error/100]
                color = ("#08685f" if p >= .8 else "#a8d9cf" if p >= .7
                         else "#dbe9ef" if p >= .6 else "#e8edf3")
                svg.append(f'<rect x="{x}" y="{y}" width="58" height="41" rx="4" fill="{color}"/>')
                label(x+29, y+26, f"{p*100:.2f}", 15, 'fill="white"' if p >= .8 else "")
    label(540, 406, "Columns show the chance that a report reverses the private cue.", 16)
    label(540, 434, "Cells show percent correct. Dark green marks at least 80%. Chance is 50%.", 15)
    return "\n".join([*svg, "</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    path = ROOT/"recovery.svg"
    chart = draw()
    if parser.parse_args().check:
        if chart != path.read_text():
            raise ValueError("I5 chart changed")
    else:
        path.write_text(chart)
