#!/usr/bin/env python3
"""Quantitative analysis for the OAK report (Kelompok 3).

Consumes the Ripes JSON reports in sim/reports/ and produces:
  * sim/reports/page_fifo_lru.csv  - FIFO vs LRU page-replacement faults
  * sim/reports/amat.csv           - AMAT per CPU and per workload scenario
  * sim/reports/analysis.md        - markdown tables pasted into the report

Run after sim/run_all.sh:  python3 sim/analyze.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
PAGE_SIZE = 4096

# ----------------------------------------------------------------- page repl --
# Traces are page numbers of a multitasking workstation (map: 1-3 = e-learning
# tab, editor and OS shell, i.e. the hot working set; 4+ = streaming pages of
# a background job such as a build, a video call or a file copy).
TRACE_HOTCOLD = [1, 2, 3, 4, 1, 2, 3, 5, 1, 2, 3, 6, 1, 2, 3, 7, 1, 2, 3, 8]
TRACE_BELADY = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
TRACE_SCAN = [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24]


def faults_fifo(trace: list[int], frames: int) -> list[str]:
    mem: list[int] = []
    out: list[str] = []
    for p in trace:
        if p in mem:
            out.append("hit")
        else:
            if len(mem) < frames:
                mem.append(p)
            else:
                mem.pop(0)
                mem.append(p)
            out.append("FAULT")
    return out


def faults_lru(trace: list[int], frames: int) -> list[str]:
    mem: list[int] = []
    out: list[str] = []
    for p in trace:
        if p in mem:
            mem.remove(p)
            mem.append(p)          # refresh recency
            out.append("hit")
        else:
            if len(mem) < frames:
                mem.append(p)
            else:
                mem.pop(0)         # least recently used
                mem.append(p)
            out.append("FAULT")
    return out


def page_table() -> None:
    rows = ["trace,frames,algo,faults,hit_rate"]
    detail = ["# Page replacement (page size 4 KiB)", ""]
    for name, trace, frame_sets in [
        ("hotcold (hot set 1-3 + stream)", TRACE_HOTCOLD, [4]),
        ("belady anomaly", TRACE_BELADY, [3, 4]),
        ("sequential scan", TRACE_SCAN, [4]),
    ]:
        detail += [f"## {name} (n={len(trace)})", "",
                   "| # | page | FIFO | LRU |", "|---|---|---|---|"]
        results = {}
        for frames in frame_sets:
            for algo, fn in (("FIFO", faults_fifo), ("LRU", faults_lru)):
                res = fn(trace, frames)
                results[(frames, algo)] = res
                hits = res.count("hit")
                rows.append(f"{name},{frames},{algo},{res.count('FAULT')},"
                            f"{hits / len(trace):.4f}")
        # one row per reference, showing the 4-frame variant
        for i, p in enumerate(trace):
            detail.append(f"| {i + 1} | {p} | {results[(frame_sets[0], 'FIFO')][i]} "
                          f"| {results[(frame_sets[0], 'LRU')][i]} |")
        for frames in frame_sets:
            f = results[(frames, "FIFO")].count("FAULT")
            l = results[(frames, "LRU")].count("FAULT")
            detail.append(f"\n{frames} frames: FIFO {f} faults, LRU {l} faults "
                          f"(LRU saves {f - l}).")
        detail.append("")
    (REPORTS / "page_fifo_lru.csv").write_text("\n".join(rows) + "\n")
    (REPORTS / "page_analysis.md").write_text("\n".join(detail) + "\n")


# ----------------------------------------------------------------------- AMAT --
# Latency measurements (Chips and Cheese, pointer-chasing):
#   Golden Cove: L1D 5 cyc, L2 15 cyc, L3 74 cyc, DRAM 471 cyc @ ~5.2 GHz
#   Zen 3:       L1D 4 cyc, L2 12 cyc, L3 54 cyc, DRAM 406 cyc @ ~5.05 GHz
# Converted to ns so both CPUs are comparable; cycles are re-derived at the
# nominal 4.4 GHz boost of the i5-12400 / Ryzen 5 5600G.
CPUS = {
    "i5-12400 (Golden Cove)": {"L1": 5 / 5.2, "L2": 15 / 5.2, "L3": 74 / 5.2,
                               "DRAM": 471 / 5.2},
    "Ryzen 5 5600G (Zen 3)": {"L1": 4 / 5.05, "L2": 12 / 5.05, "L3": 54 / 5.05,
                              "DRAM": 406 / 5.05},
}
SCENARIOS = {
    "A. Office ringan (cache-friendly)": {"L1": 0.95, "L2": 0.85, "L3": 0.90},
    "B. Multitasking berat (working set > cache)": {"L1": 0.85, "L2": 0.60, "L3": 0.70},
    "C. Conflict-miss (pola uji Ripes, 1-way)": {"L1": 0.00, "L2": 0.90, "L3": 0.90},
    "D. Conflict-miss setelah 2-way": {"L1": 0.7273, "L2": 0.90, "L3": 0.90},
}
CLOCK_GHZ = 4.4


def amat(lat: dict[str, float], hr: dict[str, float]) -> float:
    m1, m2, m3 = 1 - hr["L1"], 1 - hr["L2"], 1 - hr["L3"]
    return lat["L1"] + m1 * (lat["L2"] + m2 * (lat["L3"] + m3 * lat["DRAM"]))


def amat_table() -> None:
    rows = ["cpu,scenario,amat_ns,amat_cycles_4_4ghz"]
    md = ["# AMAT (ns; cycles at 4.4 GHz)", "",
          "AMAT = L1 + m1*(L2 + m2*(L3 + m3*DRAM))", "",
          "| CPU | Skenario | AMAT (ns) | AMAT (cycles @4.4 GHz) |",
          "|---|---|---|---|"]
    for cpu, lat in CPUS.items():
        for scen, hr in SCENARIOS.items():
            a = amat(lat, hr)
            rows.append(f"{cpu},{scen},{a:.2f},{a * CLOCK_GHZ:.0f}")
            md.append(f"| {cpu} | {scen} | {a:.2f} | {a * CLOCK_GHZ:.0f} |")
    (REPORTS / "amat.csv").write_text("\n".join(rows) + "\n")
    (REPORTS / "amat_analysis.md").write_text("\n".join(md) + "\n")


# ------------------------------------------------------------------ Ripes ----
def ripes_summary() -> None:
    summary = REPORTS / "summary.csv"
    if not summary.exists():
        return
    md = ["# Ringkasan Ripes", "",
          "| Program | Proc | Cache | Cycles | Retired | CPI | L1d hit rate |",
          "|---|---|---|---|---|---|---|"]
    for line in summary.read_text().splitlines()[1:]:
        f = line.split(",")
        md.append(f"| {f[0]} | {f[1]} | {f[2]} | {f[3]} | {f[4]} | {f[5]} | {f[10] or '-'} |")
    (REPORTS / "ripes_summary.md").write_text("\n".join(md) + "\n")


def emat_table() -> None:
    """Effective memory access time including page-fault service.

    Page-in cost is taken as 100 us (NVMe SSD, typical 4 KiB random read plus
    kernel fault handling), so the page-fault term dominates the cache term.
    """
    service_ns = 100_000
    rows = ["trace,frames,algo,fault_rate,amat_ns,emat_ns"]
    md = ["# EMAT dengan page fault (service 100 us, NVMe)", "",
          "EMAT = (1-p)*AMAT + p*service", "",
          "| Trace | Frames | Algo | p (fault rate) | AMAT (ns) | EMAT (ns) |",
          "|---|---|---|---|---|---|"]
    amat_ns = amat(CPUS["i5-12400 (Golden Cove)"], SCENARIOS["A. Office ringan (cache-friendly)"])
    for name, trace, frames in [("hotcold", TRACE_HOTCOLD, 4), ("belady", TRACE_BELADY, 4)]:
        for algo, fn in (("FIFO", faults_fifo), ("LRU", faults_lru)):
            res = fn(trace, frames)
            p = res.count("FAULT") / len(res)
            e = (1 - p) * amat_ns + p * service_ns
            rows.append(f"{name},{frames},{algo},{p:.4f},{amat_ns:.2f},{e:.0f}")
            md.append(f"| {name} | {frames} | {algo} | {p:.2f} | {amat_ns:.2f} | {e:,.0f} |")
    (REPORTS / "emat.csv").write_text("\n".join(rows) + "\n")
    (REPORTS / "emat_analysis.md").write_text("\n".join(md) + "\n")


# ------------------------------------------------------------------- BUS ------
# Effective bandwidth after 128b/130b encoding (PCIe, USB 3.2 Gen2+).
BUS_LINKS = [
    ("DDR4-3200 (2 kanal)", 3200e6 * 8 * 2 / 1e9, "GB/s"),
    ("DDR5-4800 (2 kanal)", 4800e6 * 8 * 2 / 1e9, "GB/s"),
    ("PCIe 5.0 x16", 32e9 * 128 / 130 * 16 / 8 / 1e9, "GB/s"),
    ("PCIe 4.0 x16", 16e9 * 128 / 130 * 16 / 8 / 1e9, "GB/s"),
    ("PCIe 4.0 x4 (NVMe)", 16e9 * 128 / 130 * 4 / 8 / 1e9, "GB/s"),
    ("PCIe 3.0 x4 (NVMe)", 8e9 * 128 / 130 * 4 / 8 / 1e9, "GB/s"),
    ("SATA 6 Gb/s", 6e9 * 0.8 / 8 / 1e9, "GB/s"),
    ("USB 3.2 Gen 1 (5 Gb/s)", 5e9 * 0.8 / 8 / 1e9, "GB/s"),
    ("USB 3.2 Gen 2 (10 Gb/s)", 10e9 * 128 / 130 / 8 / 1e9, "GB/s"),
    ("USB 3.2 Gen 2x2 (20 Gb/s)", 20e9 * 128 / 130 / 8 / 1e9, "GB/s"),
    ("USB4 / Thunderbolt 3 (40 Gb/s)", 40e9 * 128 / 130 / 8 / 1e9, "GB/s"),
]


def bus_table() -> None:
    rows = ["link,effective_gbs"]
    md = ["# Bandwidth efektif antar-muka", "",
          "| Link | Bandwidth efektif |", "|---|---|"]
    for name, gbs, unit in BUS_LINKS:
        rows.append(f"{name},{gbs:.2f}")
        md.append(f"| {name} | {gbs:.2f} {unit} |")
    (REPORTS / "bus_bandwidth.csv").write_text("\n".join(rows) + "\n")
    (REPORTS / "bus_analysis.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    PAGE_SIZE  # documented constant
    page_table()
    amat_table()
    emat_table()
    bus_table()
    ripes_summary()
    for name in ("page_fifo_lru.csv", "amat.csv", "emat.csv", "bus_bandwidth.csv",
                 "page_analysis.md", "amat_analysis.md", "emat_analysis.md",
                 "bus_analysis.md", "ripes_summary.md"):
        print("wrote", REPORTS / name)
