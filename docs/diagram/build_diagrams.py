#!/usr/bin/env python3
"""Build the hand-drawn (self-made) SVG diagrams used in report and slides.

Every diagram is generated from primitives here, so the report contains no
copied images. Numbers embedded in the diagrams are the measured ones from
sim/reports/ and the vendor specifications cited in the report.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent
INK = "#1f2d3d"
MUTED = "#5b6b7c"
LINE = "#b8c4d0"
BLUE = "#dbe7f3"
BLUE2 = "#9fc0e0"
GREEN = "#dff0da"
AMBER = "#f6e3bd"
DMI_LINE = "#b8c4d0"
RED = "#c0392b"


def svg(w, h, body: list[str], title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" font-family="Inter, Helvetica, Arial, sans-serif" '
        f'role="img" aria-label="{escape(title)}">\n'
        f'<rect width="{w}" height="{h}" fill="#ffffff"/>\n'
        + "\n".join(body)
        + "\n</svg>\n"
    )


def box(x, y, w, h, fill="#ffffff", stroke=LINE, rx=6, sw=1.4, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def text(x, y, s, size=12, weight="400", fill=INK, anchor="start", mono=False):
    fam = ' font-family="ui-monospace, SFMono-Regular, Menlo, monospace"' if mono else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{fam}>{escape(s)}</text>')


def arrow(x1, y1, x2, y2, color=MUTED, sw=1.6, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
            f'stroke-width="{sw}" marker-end="url(#ar)"{d}/>')


HEAD = ('<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{MUTED}"/></marker></defs>')


# --------------------------------------------------------------- blok sistem --
def blok() -> str:
    b = [HEAD]
    W, H = 980, 560
    b.append(text(24, 30, "Diagram blok PC Lab Informatika — Intel Core i5-12400 + B660", 15, "700"))
    b.append(text(24, 48, "Garis tebal = jalur data berbandwidth tinggi; garis putus-putus merah = titik jenuh potensial.", 10.5, fill=MUTED))

    # CPU package
    b.append(box(24, 66, 392, 236, "#f7fafd", INK, 8, 1.8))
    b.append(text(40, 88, "Intel Core i5-12400 · LGA1700 · PBP 65 W (MTP 117 W)", 12, "700"))
    b.append(text(40, 105, "6× Golden Cove P-core / 12 thread · L3 18 MB shared", 10.5, fill=MUTED))
    for i in range(6):
        x = 40 + (i % 3) * 122
        y = 118 + (i // 3) * 52
        b.append(box(x, y, 112, 44, BLUE))
        b.append(text(x + 56, y + 18, f"Core {i}", 11, "600", anchor="middle"))
        b.append(text(x + 56, y + 33, "L1D 48K · L2 1,25M", 9, fill=MUTED, anchor="middle"))
    b.append(box(40, 226, 112, 44, AMBER))
    b.append(text(96, 244, "UHD 730", 11, "600", anchor="middle"))
    b.append(text(96, 259, "24 EU · 1,45 GHz", 9, fill=MUTED, anchor="middle"))
    b.append(box(160, 226, 112, 44, GREEN))
    b.append(text(216, 244, "IMC", 11, "600", anchor="middle"))
    b.append(text(216, 259, "2× DDR4-3200", 9, fill=MUTED, anchor="middle"))
    b.append(box(280, 226, 116, 44, BLUE))
    b.append(text(338, 244, "PCIe root", 11, "600", anchor="middle"))
    b.append(text(338, 259, "5.0 x16 + 4.0 x4", 9, fill=MUTED, anchor="middle"))
    b.append(text(40, 291, "Ring/LLC interconnect: core, iGPU, IMC, dan PCIe berbagi L3 18 MB", 9.5, fill=MUTED))

    # DRAM
    b.append(box(470, 96, 210, 88, GREEN, INK, 6, 1.6))
    b.append(text(575, 118, "2× 8 GB DDR4-3200", 11.5, "700", anchor="middle"))
    b.append(text(575, 136, "dual-channel, 64 bit/ch", 9.5, fill=MUTED, anchor="middle"))
    b.append(text(575, 154, "51,2 GB/s · ~80 ns", 10, "600", anchor="middle"))
    b.append(text(575, 171, "dipakai CPU + iGPU (UMA)", 9, fill=MUTED, anchor="middle"))
    b.append(arrow(416, 140, 466, 140))
    b.append(text(441, 132, "DDR4", 8.5, fill=MUTED, anchor="middle"))

    # NVMe direct to CPU
    b.append(box(470, 226, 210, 76, BLUE, INK, 6, 1.6))
    b.append(text(575, 248, "NVMe SSD M.2", 11.5, "700", anchor="middle"))
    b.append(text(575, 266, "PCIe 4.0 x4 (langsung CPU)", 9.5, fill=MUTED, anchor="middle"))
    b.append(text(575, 284, "7,88 GB/s teoretis", 10, "600", anchor="middle"))
    b.append(arrow(416, 264, 466, 264))
    b.append(text(441, 256, "PCIe 4.0 x4", 8.5, fill=MUTED, anchor="middle"))

    # PCH
    b.append(box(720, 96, 236, 206, "#fbf7ef", INK, 8, 1.8))
    b.append(text(736, 118, "Intel B660 (PCH)", 12, "700"))
    b.append(text(736, 135, "DMI 4.0 x4 → 7,88 GB/s", 9.5, fill=RED))
    b.append(text(736, 152, "6× PCIe 4.0 + 8× PCIe 3.0", 9.5, fill=MUTED))
    b.append(text(736, 169, "4× SATA 6 Gb/s · USB 3.2", 9.5, fill=MUTED))
    b.append(box(736, 182, 204, 100, "#ffffff"))
    for i, (lab, val) in enumerate([("LAN 2,5 GbE", "0,31 GB/s"), ("Audio + USB 2.0", "—"),
                                   ("Wi-Fi 6E (AX211)", "~0,3 GB/s"), ("Slot PCIe x1/x4", "0,98–3,94 GB/s")]):
        b.append(text(746, 202 + i * 22, lab, 9.5))
        b.append(text(930, 202 + i * 22, val, 9.5, fill=MUTED, anchor="end"))
    b.append(arrow(416, 205, 716, 205, RED, 2.2, "5 4"))
    b.append(text(566, 196, "DMI 4.0 x4 — dipakai bersama semua perangkat PCH", 8.5, fill="#a33", anchor="middle"))

    # downstream devices on a shared PCH bus
    devs = [("SATA SSD / HDD", "0,6 GB/s", 135), ("USB 3.2 Gen 2x2", "2,46 GB/s", 369),
            ("USB 3.2 Gen 2", "1,23 GB/s", 603), ("LAN 2,5 GbE + Wi-Fi 6E", "~0,6 GB/s", 837)]
    b.append(f'<line x1="135" y1="352" x2="837" y2="352" stroke="{LINE}" stroke-width="1.6"/>')
    b.append(arrow(838, 302, 838, 348))
    for lab, val, cx in devs:
        b.append(box(cx - 111, 380, 222, 52, "#ffffff"))
        b.append(text(cx, 402, lab, 9.5, "600", anchor="middle"))
        b.append(text(cx, 418, val, 9, fill=MUTED, anchor="middle"))
        b.append(arrow(cx, 354, cx, 376, LINE, 1.4))
    b.append(text(480, 346, "bus downstream PCH (berbagi DMI)", 8.5, fill=MUTED, anchor="middle"))

    # bottleneck callout
    b.append(box(24, 480, 700, 58, "#fdf1ef", RED, 6, 1.4))
    b.append(text(40, 500, "Bottleneck BUS: satu-satunya jalur CPU↔PCH adalah DMI 4.0 x4 (7,88 GB/s).", 10.5, "700", fill="#8e2b20"))
    b.append(text(40, 518, "NVMe pada M.2 CPU-attached tidak berbagi jalur ini; bila dipindah ke slot PCH, throughput NVMe dan USB saling berebut.", 9.5, fill="#8e2b20"))
    b.append(text(40, 532, "PCIe 5.0 x16 di SKU ini praktis idle pada PC lab tanpa GPU diskrit — 63 GB/s tidak terpakai.", 9.5, fill="#8e2b20"))
    return svg(W, H, b, "Diagram blok sistem PC lab i5-12400")


# ------------------------------------------------------------- hierarki cache --
def hierarki() -> str:
    b = [HEAD]
    W, H = 940, 428
    b.append(text(24, 30, "Hierarki memori dan latensi terukur (ns)", 17, "700"))
    b.append(text(24, 50, "Latensi dari pengukuran pointer-chasing Chips and Cheese; kapasitas dari Intel ARK / AMD / WikiChip.", 11.5, fill=MUTED))

    levels = [
        ("Register", "32 x 64 bit", "0 siklus", "", "#eef2f6"),
        ("L1D per core", "48 KB (i5) - 32 KB (5600G)", "0,96 - 0,79 ns", "5 - 4 siklus", BLUE),
        ("L2 per core", "1,25 MB (i5) - 512 KB (5600G)", "2,88 - 2,38 ns", "15 - 12 siklus", BLUE2),
        ("L3 shared", "18 MB (i5) - 16 MB (5600G)", "14,2 - 10,7 ns", "74 - 54 siklus", AMBER),
        ("DRAM", "16 GB DDR4-3200", "~90 - ~80 ns", "~471 - ~406 siklus", "#f3d9d5"),
    ]
    for i, (name, cap, ns, cyc, fill) in enumerate(levels):
        w = 566 - i * 58
        x = 24 + i * 30
        y = 70 + i * 66
        b.append(box(x, y, w, 54, fill, LINE))
        b.append(text(x + 16, y + 22, name, 13, "700"))
        b.append(text(x + 16, y + 41, cap, 10.5, fill=MUTED))
        b.append(text(x + w - 16, y + 22, ns, 12, "600", anchor="end"))
        b.append(text(x + w - 16, y + 41, cyc, 10, fill=MUTED, anchor="end"))
    b.append(text(24, 402, "Nilai kiri = i5-12400 (Golden Cove), kanan = Ryzen 5 5600G (Zen 3).", 10.5, fill=MUTED))

    px = 636
    b.append(box(px, 70, 280, 318, "#fbfcfe", LINE))
    b.append(text(px + 18, 94, "AMAT skenario", 13, "700"))
    rows = [("A. Office ringan", "1,28", "1,05"), ("B. Multitasking > cache", "3,88", "3,24"),
            ("C. Conflict 1-way", "6,17", "5,04"), ("D. Conflict 2-way", "2,38", "1,95")]
    b.append(text(px + 18, 116, "Skenario", 10, fill=MUTED))
    b.append(text(px + 206, 116, "i5 (ns)", 10, fill=MUTED, anchor="end"))
    b.append(text(px + 262, 116, "5600G (ns)", 10, fill=MUTED, anchor="end"))
    for i, (sc, a, c) in enumerate(rows):
        y = 140 + i * 26
        b.append(text(px + 18, y, sc, 10.5))
        b.append(text(px + 206, y, a, 10.5, "600", anchor="end"))
        b.append(text(px + 262, y, c, 10.5, "600", anchor="end"))
    b.append(text(px + 18, 266, "AMAT = L1 + m1(L2 + m2(L3 + m3 x DRAM))", 9.5, fill=MUTED))
    b.append(text(px + 18, 288, "Hit rate A 95/85/90 %,", 9.5, fill=MUTED))
    b.append(text(px + 18, 303, "B 85/60/70 %, C memakai 0 % L1", 9.5, fill=MUTED))
    b.append(text(px + 18, 318, "(hasil uji conflict Ripes), D 72,7 %.", 9.5, fill=MUTED))
    b.append(text(px + 18, 348, "Cache L1 48 KB hanya menutupi", 9.5, fill=MUTED))
    b.append(text(px + 18, 363, "~1,5 % dari 3 MB working set", 9.5, fill=MUTED))
    b.append(text(px + 18, 378, "browser + IDE + OS.", 9.5, fill=MUTED))
    return svg(W, H, b, "Hierarki memori dan AMAT")


# ------------------------------------------------------------- cache mapping --
def cache_map() -> str:
    b = [HEAD]
    W, H = 640, 572
    b.append(text(24, 28, "Mengapa 2-way menang", 16, "700"))
    b.append(text(24, 46, "Dua array 512 B terpisah memetakan ke set yang sama (a = 0x10000000, b = 0x10000200).", 10.5, fill=MUTED))

    b.append(text(24, 76, "Dekomposisi alamat, blok 16 B:", 11, "600"))
    cells = [("tag", 190, "#eef2f6"), ("set index 5 bit", 150, BLUE), ("offset 4 bit", 96, GREEN)]
    x = 24
    for lab, w, fill in cells:
        b.append(box(x, 86, w, 36, fill))
        b.append(text(x + w / 2, 109, lab, 11, anchor="middle"))
        x += w
    b.append(text(24, 140, "keduanya: set 0, tag berbeda", 10, fill=MUTED))

    # panel 1: direct mapped
    b.append(box(24, 160, 592, 168, "#fdf7f5", RED, 7, 1.5))
    b.append(text(44, 186, "1-way (direct-mapped), kapasitas 512 B", 12.5, "700", fill="#8e2b20"))
    b.append(box(44, 198, 190, 62, "#ffffff"))
    b.append(text(139, 220, "set 0 · way 0", 10, fill=MUTED, anchor="middle"))
    b.append(text(139, 240, "a[0] → evict → b[0]", 11, "600", anchor="middle"))
    b.append(text(44, 288, "setiap akses bergantian a[i], b[i] berakhir miss", 11, fill=MUTED))
    b.append(text(300, 216, "33 akses · 0 hit · 0 %", 15, "700", fill=RED))
    b.append(text(300, 240, "AMAT 6,17 ns", 11.5, fill=MUTED))
    b.append(text(300, 262, "selalu membawa blok baru", 10, fill=MUTED))
    b.append(text(300, 288, "waktu akses 2,6× lebih lama", 10.5, "600", fill=RED))

    # panel 2: 2-way
    b.append(box(24, 336, 592, 150, "#f5faf2", "#4c7a3f", 7, 1.5))
    b.append(text(44, 362, "2-way (LRU), kapasitas 512 B", 12.5, "700", fill="#2e6b24"))
    b.append(box(44, 374, 190, 30, "#ffffff"))
    b.append(text(139, 394, "set 0 · way 0 = a[0..3]", 10, anchor="middle"))
    b.append(box(44, 406, 190, 30, "#ffffff"))
    b.append(text(139, 426, "set 0 · way 1 = b[0..3]", 10, anchor="middle"))
    b.append(text(44, 458, "keduanya tetap tinggal di cache", 11, fill=MUTED))
    b.append(text(300, 388, "33 akses · 24 hit · 72,7 %", 15, "700", fill="#2e6b24"))
    b.append(text(300, 412, "AMAT 2,38 ns (−61 %)", 11.5, fill=MUTED))
    b.append(text(300, 434, "hanya 9 miss wajib (compulsory)", 10, fill=MUTED))
    b.append(text(24, 512, "Conflict miss bukan soal kapasitas: 512 B cukup untuk 8 blok,", 10.5, fill=MUTED))
    b.append(text(24, 528, "tetapi pemetaan 1-way memaksa dua blok bersaing di satu set.", 10.5, fill=MUTED))
    b.append(text(24, 556, "Sumber: cache_conflict.S, preset 32-entry 4-word, 33 akses L1d.", 10, fill=MUTED))
    return svg(W, H, b, "Pemetaan cache direct-mapped vs 2-way")


# ---------------------------------------------------------------- fifo/lru ----
def fifo_lru() -> str:
    b = [HEAD]
    W, H = 900, 350
    b.append(text(24, 28, "FIFO vs LRU pada beban multitasking: hot page dibuang FIFO", 14, "700"))
    b.append(text(24, 46, "Trace 20 referensi, 4 frame 4 KiB; halaman 1–3 = tab e-learning, editor, shell (hot); 4–8 = streaming background.", 10, fill=MUTED))

    frames_fifo = ["2", "3", "4", "5"]
    frames_lru = ["1", "2", "3", "5"]
    for panel, (title, frames, sub, col) in enumerate([
        ("FIFO", frames_fifo, "evict halaman paling lama masuk", RED),
        ("LRU", frames_lru, "evict halaman paling lama dipakai", "#2e6b24"),
    ]):
        x0 = 60 + panel * 450
        b.append(text(x0, 92, title, 13, "700", fill=col))
        b.append(text(x0, 110, sub, 9, fill=MUTED))
        for i, f in enumerate(frames):
            x = x0 + i * 92
            hot = title == "LRU" and f in {"1", "2", "3"}
            fill = GREEN if hot else "#ffffff"
            b.append(box(x, 126, 80, 56, fill, LINE if not hot else "#4c7a3f"))
            b.append(text(x + 40, 150, f"frame {i}", 8, fill=MUTED, anchor="middle"))
            b.append(text(x + 40, 172, f"page {f}", 11, "700", anchor="middle"))
        b.append(text(x0, 208, "setelah referensi ke-9 (halaman 1)", 8.5, fill=MUTED))
        faults = "14 fault · hit 30 %" if title == "FIFO" else "8 fault · hit 60 %"
        b.append(text(x0, 232, faults, 11, "700", fill=col))

    b.append(box(24, 252, 856, 70, "#f7fafd", LINE))
    b.append(text(40, 272, "Halaman 1–3 dipakai ulang setiap putaran, tetapi FIFO mengeluarkannya karena paling awal masuk.", 10))
    b.append(text(40, 290, "Akibatnya FIFO 14 page fault vs LRU 8 (−43 %); EMAT turun dari 70 µs ke 40 µs per referensi.", 10))
    b.append(text(40, 308, "Pada trace streaming murni keduanya sama (12/12 fault): keunggulan LRU bergantung pada lokalitas temporal.", 9, fill=MUTED))
    return svg(W, H, b, "Perbandingan FIFO dan LRU")


# ------------------------------------------------------------- bus budget -----
def bus_budget() -> str:
    b = [HEAD]
    W, H = 900, 402
    b.append(text(24, 30, "Anggaran bandwidth tiap link (GB/s teoretis) dan batas DMI", 17, "700"))
    b.append(text(24, 50, "Batang merah = jalur yang dipakai bersama seluruh periferal; garis putus-putus = kapasitas DMI 4.0 x4.", 11, fill=MUTED))

    links = [
        ("DDR4-3200 dual-channel", 51.20, GREEN),
        ("DDR5-4800 dual-channel", 76.80, "#eef2f6"),
        ("PCIe 5.0 x16 (CPU)", 63.02, "#eef2f6"),
        ("PCIe 4.0 x4 NVMe (CPU)", 7.88, BLUE),
        ("PCIe 3.0 x4 NVMe (5600G)", 3.94, BLUE),
        ("DMI 4.0 x4 (CPU <-> PCH)", 7.88, "#f3d9d5"),
        ("USB 3.2 Gen 2x2", 2.46, AMBER),
        ("USB 3.2 Gen 2", 1.23, AMBER),
        ("SATA 6 Gb/s", 0.60, AMBER),
        ("LAN 2.5 GbE", 0.31, AMBER),
    ]
    x0, y0, maxw, rowh = 232, 74, 560, 28
    scale = maxw / 80.0
    for i, (name, val, fill) in enumerate(links):
        y = y0 + i * rowh
        b.append(text(x0 - 12, y + 4, name, 11, anchor="end"))
        b.append(f'<rect x="{x0}" y="{y - 9}" width="{max(2, val * scale):.1f}" height="17" '
                 f'fill="{fill}" stroke="{DMI_LINE}" stroke-width="0.8"/>')
        b.append(text(x0 + max(6, val * scale) + 8, y + 4,
                      f"{val:.2f}", 10.5, "600"))

    dmi_x = x0 + 7.88 * scale
    b.append(f'<line x1="{dmi_x:.1f}" y1="{y0 - 22}" x2="{dmi_x:.1f}" y2="{y0 + len(links) * rowh - 6}" '
             f'stroke="{RED}" stroke-width="1.6" stroke-dasharray="5 4"/>')
    b.append(text(636, y0 - 12, "batas DMI 4.0 x4 = 7,88 GB/s", 11, "600", fill="#8e2b20"))
    b.append(
        f'<line x1="628" y1="{y0 - 16}" x2="{dmi_x + 6:.1f}" y2="{y0 - 16}" '
        'stroke="#8e2b20" stroke-width="1"/>'
    )

    b.append(text(24, y0 + len(links) * rowh + 18,
                  "Dua NVMe Gen4 x4 pada jalur PCH (7,88 + 7,88 GB/s) sudah melebihi DMI; "
                  "satu drive saja menghabiskan seluruh anggaran periferal.", 10.5, fill=MUTED))
    return svg(W, H, b, "Anggaran bandwidth link")


def bus_compact() -> str:
    b = [HEAD]
    W, H = 940, 286
    b.append(text(24, 28, "Bandwidth tiap link (GB/s) vs batas DMI 4.0 x4", 16, "700"))
    links = [("DDR4-3200 dual", 51.20, GREEN), ("PCIe 5.0 x16", 63.02, "#eef2f6"),
             ("PCIe 4.0 x4 NVMe", 7.88, BLUE), ("PCIe 3.0 x4 NVMe", 3.94, BLUE),
             ("DMI 4.0 x4", 7.88, "#f3d9d5"), ("USB 3.2 Gen 2x2", 2.46, AMBER),
             ("SATA 6 Gb/s", 0.60, AMBER), ("LAN 2.5 GbE", 0.31, AMBER)]
    x0, y0, rowh, scale = 250, 58, 26, 620 / 70.0
    for i, (name, val, fill) in enumerate(links):
        y = y0 + i * rowh
        b.append(text(x0 - 12, y + 4, name, 12, anchor="end"))
        b.append(f'<rect x="{x0}" y="{y - 8}" width="{max(2, val * scale):.1f}" height="16" '
                 f'fill="{fill}" stroke="{DMI_LINE}" stroke-width="0.8"/>')
        b.append(text(x0 + max(6, val * scale) + 8, y + 4, f"{val:.2f}", 11, "600"))
    dmi_x = x0 + 7.88 * scale
    b.append(f'<line x1="{dmi_x:.1f}" y1="{y0 - 20}" x2="{dmi_x:.1f}" y2="{y0 + len(links) * rowh - 8}" '
             f'stroke="{RED}" stroke-width="1.6" stroke-dasharray="5 4"/>')
    b.append(text(700, y0 - 12, "batas DMI 7,88 GB/s", 11.5, "600", fill="#8e2b20"))
    b.append(text(24, H - 14, "Satu NVMe Gen4 x4 sudah menghabiskan seluruh anggaran periferal PCH.", 11, fill=MUTED))
    return svg(W, H, b, "Bandwidth tiap link")


if __name__ == "__main__":
    for name, fn in [("blok-sistem", blok), ("hierarki-memori", hierarki),
                     ("cache-mapping", cache_map), ("lru-fifo", fifo_lru),
                     ("bus-budget", bus_budget), ("bus-compact", bus_compact)]:
        (OUT / f"{name}.svg").write_text(fn())
        print("wrote", OUT / f"{name}.svg")
