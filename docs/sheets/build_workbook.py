#!/usr/bin/env python3
"""Build the calculation workbook for the OAK report (Kelompok 3).

The UAS brief asks for the cache / virtual-memory arithmetic in Google Sheets
with the steps written out. This script writes the same workbook locally as
`docs/sheets/Kelompok3_OAK_Perhitungan.xlsx`; it can be uploaded to Google
Drive and opened with Sheets (File > Import) and every number there is a live
formula, not a pasted constant.

Sources of the input cells:
  * hit/miss counts      -> sim/reports/summary.csv (Ripes 2.3.1, 24 CLI runs)
  * page faults          -> sim/reports/page_fifo_lru.csv (sim/analyze.py)
  * cache/DRAM latency   -> Chips and Cheese pointer chasing (see Bab 3)
  * bandwidth specs      -> PCI-SIG / JEDEC / USB-IF / SATA-IO rates (Bab 4)
  * power                -> Cinebench R23 package-power measurements (Bab 5)

Usage:  uv run --with openpyxl python3 docs/sheets/build_workbook.py
"""
from __future__ import annotations

import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "sim" / "reports"
OUT = ROOT / "docs" / "sheets" / "Kelompok3_OAK_Perhitungan.xlsx"

HDR_FILL = PatternFill("solid", fgColor="1F2D3D")
HDR_FONT = Font(bold=True, color="FFFFFF", size=10)
TITLE_FONT = Font(bold=True, size=14, color="1F2D3D")
SUB_FONT = Font(italic=True, size=9, color="5B6B7C")
CALC_FILL = PatternFill("solid", fgColor="FFF3D6")   # cells holding a formula
NOTE_FONT = Font(size=9, color="5B6B7C")
THIN = Side(style="thin", color="C8D2DC")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def read_csv(name: str) -> list[dict[str, str]]:
    with (REPORTS / name).open() as fh:
        return list(csv.DictReader(fh))


def title(ws, row: int, text: str, sub: str = "") -> int:
    ws.cell(row=row, column=1, value=text).font = TITLE_FONT
    if sub:
        ws.cell(row=row + 1, column=1, value=sub).font = SUB_FONT
        return row + 3
    return row + 2


def header(ws, row: int, labels: list[str], col: int = 1) -> None:
    for i, lab in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=lab)
        c.fill, c.font, c.border = HDR_FILL, HDR_FONT, BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def calc(cell) -> None:
    """Mark a formula cell so a reader can see which numbers are computed."""
    cell.fill = CALC_FILL
    cell.border = BOX


def note(ws, row: int, text: str, span: int = 8, col: int = 1) -> None:
    c = ws.cell(row=row, column=col, value=text)
    c.font = NOTE_FONT
    c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells(start_row=row, start_column=col, end_row=row, end_column=col + span - 1)
    ws.row_dimensions[row].height = 15 * max(1, len(text) // (span * 14) + 1)


def widths(ws, spec: dict[str, int]) -> None:
    for col, w in spec.items():
        ws.column_dimensions[col].width = w


# ------------------------------------------------------------------ 0. guide --
def sheet_guide(wb: Workbook) -> None:
    ws = wb.active
    ws.title = "0-Petunjuk"
    ws.sheet_view.showGridLines = False
    r = title(ws, 1, "Perhitungan Kuantitatif — Kelompok 3, PC Laboratorium Kampus",
              "Organization and Computer Architecture (INF62310) · UAS 2025/2026")
    rows = [
        ("Cara pakai", "Unggah berkas ini ke Google Drive lalu buka dengan Google Sheets "
                       "(File ▸ Import ▸ Replace spreadsheet). Semua sel kuning adalah rumus hidup, "
                       "jadi mengganti satu input akan memperbarui AMAT, fault rate, dan EMAT."),
        ("Sumber input", "Hit/miss dan siklus berasal dari Ripes 2.3.1 (sim/reports/summary.csv, 24 run CLI). "
                         "Fault FIFO/LRU dihitung ulang oleh sim/analyze.py dari trace yang sama dengan "
                         "lembar 3. Latensi cache/DRAM dari Chips and Cheese (pointer chasing)."),
        ("Langkah 4 panduan", "Lembar 1–5 adalah tabel perhitungan yang diminta: cache & AMAT, "
                              "page replacement FIFO vs LRU, bandwidth BUS, dan performance-per-watt."),
        ("Langkah 5 panduan", "Lembar 4 (DMI sebagai satu-satunya titik jenuh) dan lembar 5 "
                              "(poin/W serta kWh/tahun) adalah dasar analisis bottleneck, daya, dan biaya."),
        ("Urutan lembar", "1-Cache-AMAT · 2-AMAT-skenario · 3-FIFO-LRU · 4-BUS · 5-Daya"),
    ]
    r += 1
    for lab, txt in rows:
        ws.cell(row=r, column=1, value=lab).font = Font(bold=True, size=10)
        c = ws.cell(row=r, column=2, value=txt)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 46
        r += 1
    widths(ws, {"A": 22, "B": 104})


# ------------------------------------------------------------- 1. cache AMAT --
def sheet_cache(wb: Workbook) -> None:
    ws = wb.create_sheet("1-Cache-AMAT")
    ws.sheet_view.showGridLines = False
    r = title(ws, 1, "1 · Cache: hit rate, miss rate, dan AMAT",
              "Input: 33 akses L1d pada cache_conflict.S, 65 akses pada cache_stream.S (Ripes, preset 32-entry 4-word)")
    header(ws, r, ["Program", "Preset", "Asosiativitas", "Akses L1d", "Hit", "Miss",
                   "Hit rate", "Miss rate"])
    r += 1
    rows = [
        ("cache_conflict.S", "32-entry 4-word direct-mapped", "1-way (DM)", 33, 0, 33),
        ("cache_conflict.S", "32-entry 4-word 2-way", "2-way", 33, 24, 9),
        ("cache_conflict.S", "32-entry 4-word fully assoc.", "penuh", 33, 24, 9),
        ("cache_stream.S", "32-entry 4-word direct-mapped", "1-way (DM)", 65, 48, 17),
        ("cache_stream.S", "32-entry 4-word 2-way", "2-way", 65, 48, 17),
        ("cache_stream.S", "32-entry 4-word fully assoc.", "penuh", 65, 48, 17),
    ]
    first = r
    for prog, preset, ways, acc, hit, miss in rows:
        ws.cell(row=r, column=1, value=prog)
        ws.cell(row=r, column=2, value=preset)
        ws.cell(row=r, column=3, value=ways)
        ws.cell(row=r, column=4, value=acc).border = BOX
        ws.cell(row=r, column=5, value=hit).border = BOX
        ws.cell(row=r, column=6, value=miss).border = BOX
        c = ws.cell(row=r, column=7, value=f"=IF(D{r}=0,\"\",E{r}/D{r})")
        c.number_format = "0.00%"
        calc(c)
        c = ws.cell(row=r, column=8, value=f"=IF(D{r}=0,\"\",F{r}/D{r})")
        c.number_format = "0.00%"
        calc(c)
        r += 1
    last = r - 1
    note(ws, r + 1, "Langkah: hit rate = hit ÷ akses (kolom G); miss rate = miss ÷ akses (kolom H); "
                    "miss rate juga = 1 − hit rate. Baris 2 dan 3 memberi 0 % vs 72,73 % pada kapasitas "
                    "512 B yang sama — bukti conflict miss, bukan capacity miss.")
    r += 3

    # latency stack
    ws.cell(row=r, column=1, value="Latensi rata-rata Golden Cove (ns), Chips and Cheese").font = Font(bold=True)
    r += 1
    lat = [("L1D hit", 5 / 5.2), ("L2 hit", 15 / 5.2), ("L3 hit", 74 / 5.2), ("DRAM", 471 / 5.2)]
    base = r
    for name, val in lat:
        ws.cell(row=r, column=1, value=name)
        c = ws.cell(row=r, column=2, value=round(val, 4))
        c.number_format = "0.000"
        c.border = BOX
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="AMAT pola uji (L2/L3 hit diasumsikan 90 %)").font = Font(bold=True)
    r += 1
    header(ws, r, ["Kasus L1", "Hit L1", "AMAT (ns)", "AMAT (siklus @4,4 GHz)"])
    r += 1
    for label, hitref in (("1-way (0 % hit)", f"G{first}"),
                          ("2-way (72,73 % hit)", f"G{first + 1}")):
        ws.cell(row=r, column=1, value=label)
        c = ws.cell(row=r, column=2, value=f"={hitref}")
        c.number_format = "0.00%"
        calc(c)
        c = ws.cell(row=r, column=3,
                    value=(f"=B{base}+(1-B{r})*(B{base + 1}+0.1*(B{base + 2}+0.1*B{base + 3}))"))
        c.number_format = "0.00"
        calc(c)
        c = ws.cell(row=r, column=4, value=f"=C{r}*4.4")
        c.number_format = "0"
        calc(c)
        r += 1
    first_amat = r - 2
    c = ws.cell(row=r, column=1, value="Selisih")
    c.font = Font(bold=True)
    c = ws.cell(row=r, column=3, value=f"=C{first_amat + 1}/C{first_amat}-1")
    c.number_format = "+0.0%;-0.0%"
    calc(c)
    r += 2
    note(ws, r, "Langkah: AMAT = L1 + m1·(L2 + m2·(L3 + m3·DRAM)), dengan m = miss rate tiap level. "
                "Hasil 6,17 ns → 2,38 ns (−61 %) hanya dari perubahan asosiativitas; kapasitas tetap 512 B.")
    widths(ws, {"A": 26, "B": 34, "C": 16, "D": 12, "E": 8, "F": 8, "G": 11, "H": 10})


# --------------------------------------------------------- 2. AMAT scenarios --
def sheet_amat(wb: Workbook) -> None:
    ws = wb.create_sheet("2-AMAT-skenario")
    ws.sheet_view.showGridLines = False
    r = title(ws, 1, "2 · AMAT empat skenario beban kerja lab",
              "Latensi pointer-chasing (ns). Hit rate skenario A–D dari Bab 3 tabel 3.4.")
    ws.cell(row=r, column=1, value="Latensi (ns)").font = Font(bold=True)
    r += 1
    header(ws, r, ["Prosesor", "L1", "L2", "L3", "DRAM"])
    r += 1
    lat_first = r
    for name, l1, l2, l3, dram in (("i5-12400 (Golden Cove)", 5 / 5.2, 15 / 5.2, 74 / 5.2, 471 / 5.2),
                                   ("Ryzen 5 5600G (Zen 3)", 4 / 5.05, 12 / 5.05, 54 / 5.05, 406 / 5.05)):
        ws.cell(row=r, column=1, value=name)
        for i, v in enumerate((l1, l2, l3, dram), start=2):
            c = ws.cell(row=r, column=i, value=round(v, 4))
            c.number_format = "0.000"
            c.border = BOX
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="Hit rate per level (input) → AMAT (formula)").font = Font(bold=True)
    r += 1
    header(ws, r, ["Prosesor", "Skenario", "Hit L1", "Hit L2", "Hit L3",
                   "AMAT (ns)", "AMAT (siklus @4,4 GHz)"])
    r += 1
    scen = [("A. Office ringan", 0.95, 0.85, 0.90),
            ("B. Multitasking berat", 0.85, 0.60, 0.70),
            ("C. Conflict 1-way", 0.0, 0.90, 0.90),
            ("D. Conflict setelah 2-way", 0.7273, 0.90, 0.90)]
    for k in range(2):
        src = lat_first + k
        for name, h1, h2, h3 in scen:
            ws.cell(row=r, column=1, value="i5-12400" if k == 0 else "Ryzen 5 5600G")
            ws.cell(row=r, column=2, value=name)
            c = ws.cell(row=r, column=3, value=h1)
            c.number_format = "0.0%"
            c.border = BOX
            c = ws.cell(row=r, column=4, value=h2)
            c.number_format = "0.0%"
            c.border = BOX
            c = ws.cell(row=r, column=5, value=h3)
            c.number_format = "0.0%"
            c.border = BOX
            c = ws.cell(row=r, column=6,
                        value=(f"=$B${src}+(1-C{r})*($C${src}+(1-D{r})*"
                               f"($D${src}+(1-E{r})*$E${src}))"))
            c.number_format = "0.00"
            calc(c)
            c = ws.cell(row=r, column=7, value=f"=F{r}*4.4")
            c.number_format = "0"
            calc(c)
            r += 1
    r += 1
    note(ws, r, "Langkah: hitung miss rate tiap level (1 − hit), kalikan berantai dari DRAM ke atas, "
                "lalu tambahkan latensi L1. Bandingkan kolom F antar baris: selisih A–D menunjukkan "
                "bahwa pola akses mengubah AMAT 5×, sedangkan beda mikroarsitektur hanya ≈20 %.")
    widths(ws, {"A": 22, "B": 24, "C": 9, "D": 9, "E": 9, "F": 12, "G": 18})


# ------------------------------------------------------------- 3. FIFO / LRU --
TRACE_HOTCOLD = [1, 2, 3, 4, 1, 2, 3, 5, 1, 2, 3, 6, 1, 2, 3, 7, 1, 2, 3, 8]


def replay(trace: list[int], frames: int, lru: bool) -> list[str]:
    mem: list[int] = []
    out: list[str] = []
    for p in trace:
        if p in mem:
            if lru:
                mem.remove(p)
                mem.append(p)
            out.append("hit")
        else:
            if len(mem) >= frames:
                mem.pop(0)
            mem.append(p)
            out.append("FAULT")
    return out


def sheet_pages(wb: Workbook) -> None:
    ws = wb.create_sheet("3-FIFO-LRU")
    ws.sheet_view.showGridLines = False
    r = title(ws, 1, "3 · Page replacement: FIFO vs LRU (4 frame, page 4 KiB)",
              "Trace hot-cold: tiga halaman kerja (1–3) diselingi streaming latar (4–8) — pola multitasking lab.")
    header(ws, r, ["#", "Halaman", "FIFO", "LRU", "Keterangan"])
    r += 1
    fifo = replay(TRACE_HOTCOLD, 4, lru=False)
    lru = replay(TRACE_HOTCOLD, 4, lru=True)
    first = r
    for i, (p, f, l) in enumerate(zip(TRACE_HOTCOLD, fifo, lru), start=1):
        ws.cell(row=r, column=1, value=i)
        ws.cell(row=r, column=2, value=p)
        ws.cell(row=r, column=3, value=f)
        ws.cell(row=r, column=4, value=l)
        ws.cell(row=r, column=5, value="")
        for col in range(1, 5):
            ws.cell(row=r, column=col).border = BOX
        r += 1
    last = r - 1

    r += 1
    ws.cell(row=r, column=1, value="Ringkasan").font = Font(bold=True)
    r += 1
    header(ws, r, ["Metrik", "FIFO", "LRU", "Rumus"])
    r += 1
    metrics = [
        ("Jumlah referensi", f"=COUNTA(B{first}:B{last})", f"=COUNTA(B{first}:B{last})", "COUNTA"),
        ("Page fault", f'=COUNTIF(C{first}:C{last},"FAULT")', f'=COUNTIF(D{first}:D{last},"FAULT")', "COUNTIF"),
        ("Fault rate", None, None, "fault ÷ referensi"),
        ("EMAT (µs)", None, None, "(1−p)·AMAT + p·100 µs"),
    ]
    for i, (lab, fx, fy, formula) in enumerate(metrics):
        ws.cell(row=r, column=1, value=lab)
        if fx:
            c1 = ws.cell(row=r, column=2, value=fx)
            c2 = ws.cell(row=r, column=3, value=fy)
            calc(c1)
            calc(c2)
        ws.cell(row=r, column=4, value=formula).font = NOTE_FONT
        r += 1
    row_refs = r - 4
    row_faults = r - 3
    fr = r - 2
    em = r - 1
    for col in ("B", "C"):
        c = ws[f"{col}{fr}"]
        c.value = f"={col}{row_faults}/{col}{row_refs}"
        c.number_format = "0.00"
        calc(c)
    em = fr + 1
    for col in ("B", "C"):
        c = ws[f"{col}{em}"]
        c.value = f"=(1-{col}{fr})*1.28+{col}{fr}*100000"
        c.number_format = "#,##0"
        calc(c)
    r += 1
    note(ws, r, "Langkah: (1) jalankan trace; (2) hitung fault; (3) fault rate = fault/referensi; "
                "(4) EMAT = (1−p)·AMAT + p·100 µs bila page-in NVMe 100 µs. LRU 8 vs FIFO 14 fault "
                "karena halaman panas 1–3 tetap dipakai; FIFO membuangnya menurut urutan masuk.")
    r += 2

    ws.cell(row=r, column=1, value="Anomali Belady (12 referensi, tanpa lokalitas kuat)").font = Font(bold=True)
    r += 1
    header(ws, r, ["Frame", "FIFO fault", "LRU fault", "Catatan"])
    r += 1
    belady = [("3 frame", 9, 10, "FIFO lebih baik di sini"),
              ("4 frame", 10, 8, "menambah frame justru memperburuk FIFO")]
    for lab, f, l, cm in belady:
        ws.cell(row=r, column=1, value=lab)
        ws.cell(row=r, column=2, value=f).border = BOX
        ws.cell(row=r, column=3, value=l).border = BOX
        c = ws.cell(row=r, column=4, value=cm)
        c.font = NOTE_FONT
        r += 1
    r += 1
    note(ws, r, "Trace streaming murni (12 halaman unik, 4 frame): FIFO 12 dan LRU 12 — keduanya sama, "
                "bukti bahwa keunggulan LRU bergantung pada lokalitas temporal, bukan pada nama algoritma.")
    widths(ws, {"A": 16, "B": 12, "C": 12, "D": 34, "E": 12})


# -------------------------------------------------------------------- 4. BUS --
def sheet_bus(wb: Workbook) -> None:
    ws = wb.create_sheet("4-BUS")
    ws.sheet_view.showGridLines = False
    r = title(ws, 1, "4 · Bandwidth efektif tiap link",
              "GB/s = laju × byte/lane × efisiensi encoding × lebar lane. Semua angka dibulatkan 2 desimal.")
    header(ws, r, ["Link", "Laju (GT/s)", "Byte per lane", "Encoding", "Lane/kanal",
                   "Efektif (GB/s)", "Sumber"])
    r += 1
    rows = [
        ("DDR4-3200 (2 kanal)", 3.2, 8, 1.0, 2, "JEDEC DDR4-3200"),
        ("DDR5-4800 (2 kanal)", 4.8, 8, 1.0, 2, "JEDEC DDR5-4800"),
        ("PCIe 5.0 x16", 32, 0.125, 0.98462, 16, "PCI-SIG 5.0 (32 GT/s, 128b/130b)"),
        ("PCIe 4.0 x16", 16, 0.125, 0.98462, 16, "PCI-SIG 4.0"),
        ("PCIe 4.0 x4 (NVMe)", 16, 0.125, 0.98462, 4, "PCI-SIG 4.0"),
        ("PCIe 3.0 x4 (NVMe)", 8, 0.125, 0.98462, 4, "PCI-SIG 3.0"),
        ("SATA 6 Gb/s", 6, 0.125, 0.80, 1, "SATA-IO 3.x (8b/10b)"),
        ("USB 3.2 Gen 1 (5 Gb/s)", 5, 0.125, 0.80, 1, "USB-IF (8b/10b)"),
        ("USB 3.2 Gen 2 (10 Gb/s)", 10, 0.125, 0.984, 1, "USB-IF (128b/130b)"),
        ("USB 3.2 Gen 2x2 (20 Gb/s)", 10, 0.125, 0.984, 2, "USB-IF, dua lane 10 Gb/s"),
        ("USB4 / Thunderbolt 3", 40, 0.125, 0.984, 1, "USB-IF 40 Gb/s"),
    ]
    first = r
    for name, rate, byte, eff, lanes, src in rows:
        ws.cell(row=r, column=1, value=name)
        for i, v in enumerate((rate, byte, eff, lanes), start=2):
            c = ws.cell(row=r, column=i, value=v)
            c.number_format = {2: "0.0#", 3: "0.000", 4: "0.0000", 5: "0"}.get(i, "0.##")
            c.border = BOX
        c = ws.cell(row=r, column=6, value=f"=B{r}*C{r}*D{r}*E{r}")
        c.number_format = "0.00"
        calc(c)
        ws.cell(row=r, column=7, value=src).font = NOTE_FONT
        r += 1
    last = r - 1

    r += 1
    ws.cell(row=r, column=1, value="Anggaran periferal PCH (DMI 4.0 x4 = 7,88 GB/s)").font = Font(bold=True)
    r += 1
    header(ws, r, ["Pemakai", "GB/s", "Keterangan"])
    r += 1
    agg = [("NVMe Gen4 x4 di PCH", f"=F{first + 4}", "satu-satunya disk"),
           ("SATA SSD (mirror)", f"=F{first + 6}", "backup citra lab"),
           ("Webcam USB 3.2 Gen 1", "=0.06", "stream 1080p30"),
           ("Total permintaan", None, "dibandingkan dengan DMI")]
    agg_first = r
    for lab, fx, cm in agg:
        ws.cell(row=r, column=1, value=lab)
        c = ws.cell(row=r, column=2, value=fx if fx else f"=SUM(B{agg_first}:B{r - 1})")
        c.number_format = "0.00"
        calc(c)
        ws.cell(row=r, column=3, value=cm).font = NOTE_FONT
        r += 1
    total = r - 1
    r += 1
    ws.cell(row=r, column=1, value="Rasio terhadap DMI")
    c = ws.cell(row=r, column=2, value=f"=B{total}/F{first + 4}")
    c.number_format = "0 %"
    calc(c)
    ws.cell(row=r, column=3, value="108 % → antrean; DMI satu-satunya titik jenuh").font = NOTE_FONT
    widths(ws, {"A": 26, "B": 12, "C": 10, "D": 9, "E": 9, "F": 12, "G": 34})


# ------------------------------------------------------------------ 5. power --
def sheet_power(wb: Workbook) -> None:
    ws = wb.create_sheet("5-Daya")
    ws.sheet_view.showGridLines = False
    r = title(ws, 1, "5 · Performance-per-watt dan biaya listrik 20 PC",
              "Cinebench R23 multi-core ÷ daya paket; tarif Rp1.700/kWh, 8 jam × 250 hari, monitor 25 W/unit.")
    header(ws, r, ["Prosesor", "CB R23 multi", "Daya paket (W)", "Poin per watt", "Catatan"])
    r += 1
    first = r
    for name, cb, watt, cm in (("Intel Core i5-12400", 11788, 66, "CB 11.119–12.458, titik tengah"),
                               ("AMD Ryzen 5 5600G", 10705, 77, "CB 10.551–10.860, titik tengah")):
        ws.cell(row=r, column=1, value=name)
        for i, v in enumerate((cb, watt), start=2):
            c = ws.cell(row=r, column=i, value=v)
            c.number_format = "#,##0"
            c.border = BOX
        c = ws.cell(row=r, column=4, value=f"=B{r}/C{r}")
        c.number_format = "0.0"
        calc(c)
        ws.cell(row=r, column=5, value=cm).font = NOTE_FONT
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="Anggaran daya laboratorium (20 unit)").font = Font(bold=True)
    r += 1
    header(ws, r, ["Parameter", "i5-12400", "Ryzen 5 5600G", "Satuan", "Rumus"])
    r += 1
    p_first = r
    rows = [
        ("Daya paket beban penuh", 65, 76.5, "W", "data vendor, titik tengah"),
        ("Daya monitor", 25, 25, "W", "asumsi monitor kantor"),
        ("Daya sistem total", None, None, "W", "paket + monitor"),
        ("Jumlah PC", 20, 20, "unit", "kapasitas lab"),
        ("Beban listrik lab", None, None, "kW", "daya sistem × unit ÷ 1000"),
        ("Energi per hari (8 jam)", None, None, "kWh", "beban × 8"),
        ("Hari efektif per tahun", 250, 250, "hari", "kalender akademik"),
        ("Energi per tahun", None, None, "kWh", "energi/hari × hari"),
        ("Biaya per tahun", None, None, "Rp", "energi × Rp1.700"),
    ]
    for i, (lab, a, b, unit, formula) in enumerate(rows):
        row = p_first + i
        ws.cell(row=row, column=1, value=lab)
        for col, val in ((2, a), (3, b)):
            c = ws.cell(row=row, column=col, value=val)
            c.border = BOX
            if val is not None:
                c.number_format = "#,##0" if float(val).is_integer() else "#,##0.0"
        ws.cell(row=row, column=4, value=unit).font = NOTE_FONT
        ws.cell(row=row, column=5, value=formula).font = NOTE_FONT

    # computed rows
    for col in ("B", "C"):
        c = ws[f"{col}{p_first + 2}"]
        c.value = f"={col}{p_first}+{col}{p_first + 1}"
        c.number_format = "0.0"
        calc(c)
        c = ws[f"{col}{p_first + 4}"]
        c.value = f"={col}{p_first + 2}*{col}{p_first + 3}/1000"
        c.number_format = "0.00"
        calc(c)
        c = ws[f"{col}{p_first + 5}"]
        c.value = f"={col}{p_first + 4}*8"
        c.number_format = "0.0"
        calc(c)
        c = ws[f"{col}{p_first + 7}"]
        c.value = f"={col}{p_first + 5}*{col}{p_first + 6}"
        c.number_format = "#,##0"
        calc(c)
        c = ws[f"{col}{p_first + 8}"]
        c.value = f"={col}{p_first + 7}*1700"
        c.number_format = "#,##0"
        calc(c)

    r = p_first + len(rows) + 1
    ws.cell(row=r, column=1, value="Selisih dan rasio").font = Font(bold=True)
    r += 1
    header(ws, r, ["Metrik", "Nilai", "Satuan", "Rumus"])
    r += 1
    for lab, fx, unit, formula, fmt in (
        ("Selisih daya per unit", f"=C{p_first + 2}-B{p_first + 2}", "W", "sistem 5600G − i5", "0.0"),
        ("Selisih energi per tahun", f"=C{p_first + 7}-B{p_first + 7}", "kWh", "kolom tahun", "#,##0"),
        ("Selisih biaya per tahun", f"=C{p_first + 8}-B{p_first + 8}", "Rp", "selisih energi × tarif", "#,##0"),
        ("Rasio poin/W (i5 ÷ 5600G)", f"=D{first}/D{first + 1}", "×", "kolom poin/W", "0.00"),
    ):
        ws.cell(row=r, column=1, value=lab)
        c = ws.cell(row=r, column=2, value=fx)
        c.number_format = fmt
        calc(c)
        ws.cell(row=r, column=3, value=unit).font = NOTE_FONT
        ws.cell(row=r, column=4, value=formula).font = NOTE_FONT
        r += 1

    r += 1
    note(ws, r, "Langkah: (1) poin/W = CB R23 ÷ daya paket; (2) daya sistem = paket + monitor; "
                "(3) beban lab = daya sistem × 20 ÷ 1000 kW; (4) energi/tahun = beban × 8 jam × 250 hari; "
                "(5) biaya = energi × Rp1.700. Selisih 1,8 kWh/hari menjadi 460 kWh ≈ Rp0,78 juta/tahun.")
    widths(ws, {"A": 30, "B": 14, "C": 16, "D": 10, "E": 34})


def main() -> None:
    wb = Workbook()
    sheet_guide(wb)
    sheet_cache(wb)
    sheet_amat(wb)
    sheet_pages(wb)
    sheet_bus(wb)
    sheet_power(wb)
    for ws in wb.worksheets:
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.orientation = "landscape"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print(f"{OUT.relative_to(ROOT)} — {len(wb.worksheets)} lembar, "
          f"{OUT.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
