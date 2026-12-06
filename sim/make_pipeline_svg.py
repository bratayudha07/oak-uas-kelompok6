#!/usr/bin/env python3
"""Render Ripes' textual pipeline grid into an SVG figure.

Source of truth: sim/reports/hazard_loaduse.RV32_5S.txt (produced by Ripes CLI).
Keeps the figure byte-for-byte consistent with the measured run instead of
redrawing the timeline by hand.
"""
from pathlib import Path
import html
import re

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sim" / "reports" / "hazard_loaduse.RV32_5S.txt"
OUT = ROOT / "docs" / "diagram" / "pipeline-hazard.svg"

STAGE_COLORS = {
    "IF": "#dbe7f3",
    "ID": "#c7d9ec",
    "EX": "#9fc0e0",
    "MEM": "#f2d6a2",
    "WB": "#b9d8b4",
}
STALL = "#f0f0f0"


def parse(path: Path):
    lines = path.read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip().startswith("0\t1\t2"))
    header = lines[start].split("\t")
    ncols = len([c for c in header if c.strip()])
    rows = []
    for line in lines[start + 1:]:
        if not line.strip() or line.startswith("====="):
            break
        cells = [c.strip() for c in line.split("\t")]
        instr = cells[0]
        stages = cells[1:]
        # drop trailing empties, keep alignment by cycle index
        while stages and stages[-1] == "":
            stages.pop()
        rows.append((instr, stages))
    return ncols, rows


def main() -> None:
    ncols, rows = parse(SRC)
    label_w, cell_w, cell_h, pad = 214, 50, 34, 18
    width = label_w + ncols * cell_w + pad * 2
    height = 66 + len(rows) * cell_h + 40

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="Inter, Helvetica, Arial, sans-serif">',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="{pad}" y="24" font-size="16.5" font-weight="700" fill="#1f3a5f">'
        'Timeline pipeline 5-stage (RV32_5S), program hazard_loaduse</text>',
        f'<text x="{pad}" y="42" font-size="12.5" fill="#555">'
        'Sumber: keluaran Ripes CLI, 17 siklus, 10 instruksi retired, CPI 1,70</text>',
    ]

    for c in range(ncols):
        x = pad + label_w + c * cell_w
        parts.append(f'<text x="{x + cell_w / 2}" y="62" font-size="12.5" fill="#666" '
                     f'text-anchor="middle">{c}</text>')

    for r, (instr, stages) in enumerate(rows):
        y = 66 + r * cell_h
        if r % 2 == 0:
            parts.append(f'<rect x="{pad}" y="{y}" width="{label_w + ncols * cell_w}" '
                         f'height="{cell_h}" fill="#fafbfc"/>')
        label = re.sub(r"\s+", " ", instr)
        parts.append(f'<text x="{pad + label_w - 8}" y="{y + 23}" font-size="13" '
                     f'fill="#222" text-anchor="end">{html.escape(label)}</text>')
        for c, stage in enumerate(stages):
            stage = stage.strip()
            if not stage:
                continue
            x = pad + label_w + c * cell_w
            fill = STAGE_COLORS.get(stage, "#ffffff")
            stroke = "#c0392b" if stage == "-" else "#b8c4d0"
            text = "stall" if stage == "-" else stage
            parts.append(f'<rect x="{x}" y="{y + 4}" width="{cell_w - 4}" '
                         f'height="{cell_h - 8}" rx="3" fill="{fill}" stroke="{stroke}"/>')
            parts.append(f'<text x="{x + (cell_w - 4) / 2}" y="{y + 23}" font-size="11.5" '
                         f'fill="#233" text-anchor="middle">{text}</text>')

    # legend
    lx, ly = pad, height - 18
    for i, (stage, col) in enumerate(STAGE_COLORS.items()):
        parts.append(f'<rect x="{lx + i * 86}" y="{ly - 9}" width="12" height="10" '
                     f'fill="{col}" stroke="#b8c4d0"/>')
        parts.append(f'<text x="{lx + i * 86 + 17}" y="{ly}" font-size="11.5" '
                     f'fill="#444">{stage}</text>')
    parts.append(f'<rect x="{lx + 5 * 86}" y="{ly - 9}" width="12" height="10" '
                 f'fill="{STALL}" stroke="#c0392b"/>')
    parts.append(f'<text x="{lx + 5 * 86 + 17}" y="{ly}" font-size="11.5" fill="#a33">'
                 'stall (hazard)</text>')
    parts.append("</svg>")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(parts) + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
