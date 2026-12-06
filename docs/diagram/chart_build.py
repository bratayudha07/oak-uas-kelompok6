#!/usr/bin/env python3
"""Bar charts for the slide deck, drawn from measured/derived values only."""
from pathlib import Path

OUT = Path(__file__).resolve().parent
INK, MUTED, LINE = "#16222e", "#5a6b7c", "#c9d3dd"
BLUE, BLUE2, GREEN, RED, AMBER = "#1f4e79", "#6f9fc4", "#2e6b24", "#a02c20", "#b8860b"


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family="Source Sans 3, IBM Plex Sans, sans-serif">'
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>' + "".join(body) + "</svg>")


def t(x, y, s, size=13, weight="400", fill=INK, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}">{s}</text>')


def ipc_bars():
    b = [t(28, 34, "Siklus eksekusi: kapan dual-issue benar-benar membantu", 19, "700"),
         t(28, 56, "Program yang sama dijalankan pada RV32_5S dan RV32_6S_DUAL; batang pendek = lebih baik.", 12, fill=MUTED)]
    groups = [("6 ALU dependen", [("RV32_5S", 15), ("RV32_6S_DUAL", 15)],
               "0 perubahan · IPC 0,60", RED),
              ("6 ALU independen", [("RV32_5S", 18), ("RV32_6S_DUAL", 15)],
               "−3 siklus · IPC 0,67 → 0,80 (+19 %)", GREEN)]
    x0, unit = 300, 21.0
    for gi, (name, bars, verdict, col) in enumerate(groups):
        gy = 96 + gi * 128
        b.append(t(x0, gy - 6, name.upper(), 12, "700", BLUE))
        for bi, (label, val) in enumerate(bars):
            y = gy + bi * 40
            w = val * unit
            fill = BLUE2 if bi == 0 else (GREEN if "independen" in name else BLUE)
            b.append(f'<rect x="{x0}" y="{y}" width="{w}" height="28" fill="{fill}"/>')
            b.append(t(x0 + w + 10, y + 19, f"{val} siklus", 12.5, "600"))
            b.append(t(x0 - 12, y + 19, label, 11.5, fill=MUTED, anchor="end"))
        b.append(t(x0 + 250, gy + 96, verdict, 12.5, "700", col))
    b.append(t(28, 340, "Tanpa instruksi independen, lebar issue tidak pernah terpakai — alasan CPU nyata menambah", 11.5, fill=MUTED))
    b.append(t(28, 358, "out-of-order window dan prediksi cabang, bukan sekadar melebarkan decode.", 11.5, fill=MUTED))
    return svg(860, 376, b)


def daya_bars():
    b = [t(28, 34, "Performance-per-watt (Cinebench R23 multi ÷ daya paket)", 19, "700"),
         t(28, 56, "Batang = poin per watt; label kecil = skor CB R23 dan daya paket yang diukur.", 12, fill=MUTED)]
    rows = [("Intel i5-12400", 180, 12458, "65–66 W", GREEN, 180),
            ("AMD Ryzen 5 5600G", 139, 10860, "76–77 W", BLUE, 139)]
    x0, y0, maxw, scale = 270, 96, 480, 480 / 200
    for i, (name, ppw, cb, watt, col, _) in enumerate(rows):
        y = y0 + i * 78
        b.append(t(x0 - 16, y + 30, name, 14, "600", anchor="end"))
        b.append(f'<rect x="{x0}" y="{y}" width="{ppw * scale:.1f}" height="42" fill="{col}"/>')
        b.append(t(x0 + ppw * scale + 12, y + 29, f"{ppw} poin/W", 15, "700"))
        b.append(t(x0 + 10, y + 60, f"CB R23 ≈ {cb:,} · paket {watt}".replace(",", "."), 11, fill=MUTED))
    b.append(t(28, 272, "Selisih ≈29 % per unit. Untuk 20 PC × 8 jam × 250 hari: ≈460 kWh ≈ Rp0,78 juta/tahun.", 12, fill=MUTED))
    b.append(t(28, 294, "Daya idle sistem keduanya 30–37 W; MTP 117 W hanya berlaku 56 detik, bukan beban berkelanjutan.", 12, fill=MUTED))
    return svg(860, 312, b)


def ipc_compact():
    b = [t(24, 26, "Siklus eksekusi: 5-stage vs dual-issue", 15, "700")]
    rows = [("dependent", "RV32_5S", 15, BLUE2), ("dependent", "RV32_6S_DUAL", 15, BLUE),
            ("independen", "RV32_5S", 18, BLUE2), ("independen", "RV32_6S_DUAL", 15, GREEN)]
    x0, y0, unit, rh = 300, 56, 22.0, 34
    for i, (grp, model, val, fill) in enumerate(rows):
        y = y0 + i * rh
        b.append(t(x0 - 14, y + 19, f"{grp} · {model}", 11.5, fill=MUTED, anchor="end"))
        b.append(f'<rect x="{x0}" y="{y}" width="{val * unit}" height="26" fill="{fill}"/>')
        b.append(t(x0 + val * unit + 9, y + 18, f"{val}", 12, "600"))
    b.append(t(884, y0 + 66, "0 perubahan · IPC 0,60", 11.5, "700", RED, "end"))
    b.append(t(884, y0 + 134, "−3 siklus · IPC 0,80 (+19 %)", 11.5, "700", GREEN, "end"))
    b.append(t(24, 206, "Tanpa instruksi independen, lebar issue tidak terpakai; CPU nyata menambah out-of-order window.", 10.5, fill=MUTED))
    return svg(900, 220, b)


def daya_compact():
    b = [t(20, 26, "Performance-per-watt", 16, "700"),
         t(20, 44, "Cinebench R23 multi ÷ daya paket (W)", 11, fill=MUTED)]
    rows = [("Intel i5-12400", 180, "CB 12.458 · 65–66 W", GREEN),
            ("AMD Ryzen 5 5600G", 139, "CB 10.860 · 76–77 W", BLUE)]
    x0, y0, scale = 172, 66, 1.9
    for i, (name, ppw, sub, col) in enumerate(rows):
        y = y0 + i * 84
        b.append(t(x0 - 12, y + 24, name, 12.5, "600", anchor="end"))
        b.append(f'<rect x="{x0}" y="{y}" width="{ppw * scale:.1f}" height="34" fill="{col}"/>')
        b.append(t(x0 + ppw * scale + 10, y + 24, f"{ppw} poin/W", 15, "700"))
        b.append(t(x0, y + 52, sub, 10, fill=MUTED))
    b.append(t(20, 250, "Selisih ≈29 % per unit · 20 PC × 8 jam × 250 hari ≈ 460 kWh ≈ Rp0,78 juta/tahun.", 10.5, fill=MUTED))
    b.append(t(20, 268, "Daya idle 30–37 W; MTP 117 W hanya 56 detik, bukan beban berkelanjutan.", 10.5, fill=MUTED))
    return svg(600, 286, b)


if __name__ == "__main__":
    for name, fn in [("ipc-bars", ipc_bars), ("daya-bars", daya_bars), ("ipc-compact", ipc_compact), ("daya-compact", daya_compact)]:
        (OUT / f"{name}.svg").write_text(fn())
        print("wrote", OUT / f"{name}.svg")
