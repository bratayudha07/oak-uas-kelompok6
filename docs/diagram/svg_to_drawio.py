#!/usr/bin/env python3
"""Convert the generated SVG diagrams into editable draw.io (.drawio) sources.

The UAS brief requires the block diagram to be *made in Draw.io or Canva*
("menggunakan Draw.io atau Canva"). The diagrams here are generated from code,
so this script re-expresses every rectangle, label and connector as native
draw.io shapes (mxGraph vertices/edges). The result opens in app.diagrams.net
as an ordinary, editable diagram — nothing is an embedded bitmap.

Usage:
    python3 docs/diagram/svg_to_drawio.py            # all SVG in docs/diagram
    python3 docs/diagram/svg_to_drawio.py a.svg ...  # selected files
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NS = "{http://www.w3.org/2000/svg}"
HERE = Path(__file__).resolve().parent
OUT = HERE / "drawio"


def esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def px(v: str | None, default: float = 0.0) -> float:
    if v is None:
        return default
    m = re.match(r"-?\d+(\.\d+)?", v.strip())
    return float(m.group(0)) if m else default


def text_width(s: str, size: float) -> float:
    # Inter/Source Sans average advance is close to 0.52 em for mixed case.
    return max(8.0, len(s) * size * 0.52)


def convert(src: Path, dst: Path) -> int:
    tree = ET.parse(src)
    root = tree.getroot()
    vb = (root.get("viewBox") or "0 0 900 600").split()
    page_w, page_h = float(vb[2]), float(vb[3])

    cells: list[str] = []
    n = 2

    def add(xml: str) -> None:
        nonlocal n
        cells.append(xml)
        n += 1

    for el in root.iter():
        tag = el.tag.replace(NS, "")
        if tag == "rect":
            w, h = px(el.get("width")), px(el.get("height"))
            if w >= page_w - 1 and h >= page_h - 1:
                continue  # canvas background, not a shape
            x, y = px(el.get("x")), px(el.get("y"))
            fill = el.get("fill", "#ffffff")
            stroke = el.get("stroke", "none")
            sw = px(el.get("stroke-width"), 1.0)
            dash = "dashed=1;dashPattern=6 4;" if el.get("stroke-dasharray") else ""
            rounded = "rounded=1;arcSize=8;" if px(el.get("rx"), 0) > 0 else ""
            style = (f"{rounded}{dash}whiteSpace=wrap;html=0;fillColor={fill};"
                     f"strokeColor={stroke};strokeWidth={sw};")
            add(f'<mxCell id="c{n}" value="" style="{style}" vertex="1" parent="1">'
                f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                f'as="geometry"/></mxCell>')
        elif tag == "text":
            s = "".join(el.itertext()).strip()
            if not s:
                continue
            size = px(el.get("font-size"), 12)
            x, y = px(el.get("x")), px(el.get("y"))
            anchor = el.get("text-anchor", "start")
            bold = el.get("font-weight") in {"600", "700", "bold"}
            color = el.get("fill", "#16222e")
            w = text_width(s, size)
            h = size * 1.3
            if anchor == "middle":
                gx = x - w / 2
            elif anchor == "end":
                gx = x - w
            else:
                gx = x
            align = {"middle": "center", "end": "right"}.get(anchor, "left")
            style = (f"text;html=0;whiteSpace=nowrap;align={align};verticalAlign=middle;"
                     f"fontSize={size:.1f};fontColor={color};fontStyle={1 if bold else 0};")
            add(f'<mxCell id="c{n}" value="{esc(s)}" style="{style}" vertex="1" parent="1">'
                f'<mxGeometry x="{gx:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" '
                f'height="{h:.1f}" as="geometry"/></mxCell>')
        elif tag == "line":
            x1, y1 = px(el.get("x1")), px(el.get("y1"))
            x2, y2 = px(el.get("x2")), px(el.get("y2"))
            color = el.get("stroke", "#5b6b7c")
            sw = px(el.get("stroke-width"), 1.4)
            dash = "dashed=1;" if el.get("stroke-dasharray") else ""
            arrow = ("endArrow=classic;endFill=1;" if el.get("marker-end")
                     else "endArrow=none;")
            style = (f"edgeStyle=none;rounded=0;{dash}{arrow}strokeColor={color};"
                     f"strokeWidth={sw};html=0;")
            add(f'<mxCell id="c{n}" value="" style="{style}" edge="1" parent="1">'
                f'<mxGeometry relative="1" as="geometry">'
                f'<mxPoint x="{x1:.1f}" y="{y1:.1f}" as="sourcePoint"/>'
                f'<mxPoint x="{x2:.1f}" y="{y2:.1f}" as="targetPoint"/>'
                f'</mxGeometry></mxCell>')

    body = "".join(cells)
    xml = (
        '<mxfile host="app.diagrams.net" type="device">'
        f'<diagram id="{esc(src.stem)}" name="{esc(src.stem)}">'
        f'<mxGraphModel dx="{page_w:.0f}" dy="{page_h:.0f}" grid="1" gridSize="8" '
        f'guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" '
        f'pageScale="1" pageWidth="{page_w:.0f}" pageHeight="{page_h:.0f}" math="0" '
        'shadow="0">'
        f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root>'
        "</mxGraphModel></diagram></mxfile>\n"
    )
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(xml)
    return n - 2


def main() -> None:
    args = sys.argv[1:]
    files = [Path(a) for a in args] if args else sorted(HERE.glob("*.svg"))
    for f in files:
        target = OUT / (f.stem + ".drawio")
        count = convert(f, target)
        print(f"{f.name} -> {target.relative_to(HERE.parent.parent)} ({count} shapes)")


if __name__ == "__main__":
    main()
