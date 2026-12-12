# AGENTS.md — UTSOAKA (OAK UAS Project)

## What this workspace is
Not a code repository. It holds the UAS brief for **Organisasi dan Arsitektur Komputer (INF62310)** and will hold the group's deliverables (report, slides, simulation evidence). There is no build, test, or lint step.

Source of truth: `Panduan Proyek Akhir (UAS) - Organisasi dan Arsitektur Komputer.pdf`. Read it before producing anything.

PDF → text (the installed `markitdown` is broken: `ModuleNotFoundError: No module named 'markitdown'`):

```bash
pdftotext -layout "Panduan Proyek Akhir (UAS) - Organisasi dan Arsitektur Komputer.pdf" /tmp/opencode/panduan.txt
```

## Current assignment state
- **Kelompok 6 — Komputer Laboratorium Kampus / PC Kantor Standar** (Intel Core i5 / AMD Ryzen 5).
- Focus: pipelining & superscalar execution, L1/L2/L3 hierarchy, PCIe / SATA-NVMe / USB interconnects.
- **Mandatory simulation**: a data-dependent instruction sequence in Ripes **5-stage pipeline** mode showing a pipeline hazard and its handling. This criterion is worth 15 of the report's 60 points (tied with memory and AI/security) — capture the pipeline diagram, not just numbers.
- Lab PCs may be inspected directly for real specs; cite vendor datasheets (Intel ARK, AMD, WikiChip, TechPowerUp) — never copied images, all diagrams redrawn in Draw.io/Canva.

## Non-negotiable deliverable format
- Report: A4, 12–15 pages (excl. appendices), PDF named `Kelompok6_<StudiKasus>_OAK2026.pdf`.
- Fixed chapter order: (1) Profil Sistem & Tabel Spesifikasi; (2) CPU & Simulasi Instruksi; (3) Hierarki Memori & Page Replacement; (4) Diagram BUS, I/O & Akselerator AI; (5) Keamanan Hardware & Efisiensi Daya; (6) Daftar Pustaka.
- Slides: 8–10, visual-first (diagrams, comparison tables, screenshots).
- Every chapter must answer the 5 mandatory steps in §4 of the brief (role split, spec table, self-made block diagram, simulation screenshots + calculation tables, bottleneck/security/power analysis). A report missing any of the five loses points even if otherwise complete.
- Report 60% (CPU sim 15, memory/cache/AMAT 15, BUS 10, AI+security+power 15, writing 5); presentation + individual Q&A 40%. Memory chapter needs FIFO vs LRU on Google Sheets and AMAT; power chapter needs performance-per-watt.
- Deliverable language: Indonesian, standard technical register.

## Layout (current, all populated)
```
docs/      laporan.html, salindia.html, diagram/*.svg + diagram/diagram-oak.drawio, sheets/*.xlsx, *.pdf,
           notes/*.md + notes/{profil,rips,memori,bus,daya}/*.md (catatan belajar, Obsidian-ready)
sim/       asm/*.S, gen_asm.py, run_all.sh, analyze.py, make_pipeline_svg.py, reports/
evidence/  screenshots/*.png (SVG renders), lab/*.png (Ripes GUI captures), drawio/*.png +
           diagram-oak.pdf (Draw.io), sheets/*.pdf
```
Diagrams are *generated*, not drawn by hand: `docs/diagram/build_diagrams.py` (block, hierarchy,
cache mapping, FIFO/LRU, bus budget) and `docs/diagram/chart_build.py` (slide bar charts) emit SVG
from primitives in code, and `sim/make_pipeline_svg.py` renders the pipeline timeline straight from
Ripes' JSON. Regenerating the PDFs is one command: `bash docs/build.sh` (headless Chromium).

Draw.io sources are real, editable diagrams (not bitmaps): `docs/diagram/svg_to_drawio.py`
converts every SVG into one page of `docs/diagram/diagram-oak.drawio`, where each rect/label/line
becomes a native mxCell — 11 pages, 486 shapes (85 for the block diagram, 155 for the pipeline grid). Open them in
app.diagrams.net. The cache/AMAT/FIFO-LRU/bus/power arithmetic lives in a formula workbook
(`docs/sheets/build_workbook.py` → `docs/sheets/Kelompok6_OAK_Perhitungan.xlsx`, 6 sheets, all
computed cells are live formulas so it imports cleanly into Google Sheets).

## Ripes CLI (installed: `ripes-bin` 2.3.1 at `/usr/bin/ripes`)
GUI is unnecessary; the CLI produces the telemetry those tables/screenshots need. Verified gotchas:

- **`--src` must be an absolute path.** The wrapper `cd`s to `/usr/lib/ripes`, so relative paths fail with `ERROR: Failed to open input file`.
- The `qt.qpa.plugin: Could not find the Qt platform plugin "wayland"` line on every run is harmless noise.
- **The program must terminate.** Without `li a7, 10` + `ecall` the model loops forever and never prints a report. Always add `--timeout <ms>` as a backstop (non-zero exit, `ERROR: Simulation did not finish within the specified timeout`).
- **Any L1 cache simulation crashes at teardown** (`double free or corruption (out)`, exit 134, core dump) *after* writing the full report. Use `--output <file>` (written correctly) or redirect stdout, and ignore the exit code. Add `ulimit -c 0` to avoid core files.
- `--output` does **not** create parent directories: a missing `sim/reports/` gives exit 1 and no file. `mkdir -p` first.
- `-t c` fails with `ERROR: No C compiler set` unless a RISC-V GCC path is configured in the GUI. Write `.S` assembly instead.
- `--reginit` register file is `gpr` (not `int`/`fp`/`pc`): `--reginit "gpr:10=7,11=9"`. Pre-loaded values are visible only if the program does not overwrite them.

Baseline pipeline/hazard run:

```bash
ripes --mode cli --src "$PWD/sim/hazard.S" -t asm --proc RV32_5S \
      --pipeline --cycles --cpi --json --output "$PWD/sim/reports/hazard.json"
```

Load-use hazard shows as `-` stall slots in the `pipeline` diagram (IF ID EX MEM WB grid); that grid is the evidence for chapter 2.

Cache hit/miss + writeback telemetry (feeds chapter 3 and AMAT; combine with datasheet latencies):

```bash
ripes --mode cli --src "$PWD/sim/t2.S" -t asm --proc RV32_5S \
      --cache-config "$PWD/sim/cache.json" --json --output "$PWD/sim/reports/cache.json"
```

`sim/cache.json` (L1I/L1D optional independently; `blocks`, `lines`, `ways` required ints):

```json
{"L1I": {"blocks": 8, "lines": 8, "ways": 1},
 "L1D": {"blocks": 8, "lines": 8, "ways": 2, "writePolicy": "writeback",
         "writeAllocatePolicy": "writeallocate", "replacementPolicy": "lru"}}
```

`--cache-preset` accepts only these exact GUI labels: `32-entry 4-word direct-mapped`, `32-entry 4-word fully associative`, `32-entry 4-word 2-way set associative`. Any other value prints the help text and exits — an unknown name is an error, not a silent fallback.

Processor models (`--proc`), with measured behaviour on one `lw` → `add` load-use sequence:

| Model | Meaning | cycles | CPI | result |
|---|---|---|---|---|
| `RV32_5S` | 5-stage, forwarding + hazard unit | 14 | 2.0 | correct |
| `RV32_5S_NO_FW` | hazard unit, **no forwarding** (stalls instead) | 21 | 3.0 | correct |
| `RV32_5S_NO_HZ` | forwarding, **no hazard unit** | 7 | 2.33 | wrong registers, run stops early |
| `RV32_5S_NO_FW_HZ` | neither | 7 | 2.33 | wrong registers, run stops early |
| `RV32_6S_DUAL` | 6-stage dual-issue | 14 | 2.0 | correct |
| `RV32_5MC_2M` / `RV32_5MC_1M` | multi-cycle, separate / single memory | — | — | — |
| `RV32_ISS` / `RV64_ISS` | instruction-set simulator (CPI 1) | — | — | — |

`_NO_HZ` variants execute hazard-containing programs **incorrectly and silently** — that is the provable hazard evidence, so pair them with `--regs` and `--timeout`. Bare `RV32_5MC` is not a valid name (help text prints, exit ≠ 0).

## Capturing a Ripes GUI screenshot (appendix / Q&A)

The CLI cannot export images, so a real screenshot comes from the GUI. Verified shortcuts in 2.3.1:
`F3` reset, `F4` reverse, `F5` single clock, `F6` auto-clock, `F8` run to completion. `F5` only advances one
cycle — the run button is `F8`.

1. Open `sim/asm/hazard_loaduse.S` (`Ctrl+O`), stay on the **Processor** tab; the status bar must read
   “5-stage processor · ISA: RV32IMC”. The processor list is behind the chip icon on the left.
2. Press `F8`. Execution info should show **Cycles 17**, **CPI 1.70**, **Insts. retired 10**.
3. Click the rightmost toolbar icon (spreadsheet glyph) = *Show pipeline diagram*. The dialog holds the
   IF/ID/EX/MEM/WB table with the `-` stall slots and a copy button (copies TSV for Sheets).
   Resize the window first so all 17 cycles and the row labels are visible.
4. Capture the whole window + the dialog: `grim -g "$(slurp)" -o evidence/lab/ripes-pipeline.png`
   (Omarchy: the screenshot hotkey). Repeat with the console clear for a second, uncluttered shot.
5. For the silent-wrong-result screenshot, switch to `RV32_5S_NO_HZ`, run `hazard_loaduse.S` and capture
   the register panel showing `x28 = 0x1000000f` with only 10 cycles.

`sim/reports/hazard_loaduse.RV32_5S.txt` already contains the same grid as plain text, and
`sim/make_pipeline_svg.py` renders it to `docs/diagram/pipeline-hazard.svg`; the GUI shot is only needed if
the lecturer asks for a literal screenshot.

## Working rules
- Do not invent hardware numbers. Every spec in the report must trace to a vendor datasheet or a captured Ripes/CircuitVerse/Sheets artifact in `evidence/`.
- When stating cache/AMAT/page-replacement results, save the generated JSON or screenshot alongside the claim; the Q&A session grades individual mastery of exactly these numbers.
- Run CLI experiments with absolute paths and a `--timeout`; never launch GUI Ripes for automation.

## Deliverable status (current)
Built and verified. Nothing here needs re-deriving unless a number changes.

| Artifact | Path | Notes |
|---|---|---|
| Report PDF | `docs/Kelompok6_PC-Lab-Kampus_OAK2026.pdf` | 15 pp: cover + 14 body/appendix, A4, 6 chapters in the mandated order |
| Slides PDF | `docs/salindia.pdf` | 10 slides, A4 landscape, visual-first |
| Simulation data | `sim/reports/*.json`, `*.txt`, `summary.csv` | 24 CLI runs, regenerable via `sim/run_all.sh` |
| Derived tables | `sim/reports/{amat,emat,page_fifo_lru,bus_bandwidth}.csv` | produced by `sim/analyze.py` |
| Diagram PNGs | `evidence/screenshots/*.png` | 2000 px renders for the appendix / Q&A |
| Ripes GUI captures | `evidence/lab/*.png` | 5 shots: correct run (17 cyc), pipeline dialog, no-hazard warning |
| Draw.io sources | `docs/diagram/diagram-oak.drawio` | 11-page editable workbook + `evidence/drawio/diagram-oak.pdf` |
| Calculation workbook | `docs/sheets/Kelompok6_OAK_Perhitungan.xlsx` | 6 formula sheets, Google-Sheets compatible |
| Study notes | `docs/notes/*.md` + `docs/notes/{profil,rips,memori,bus,daya}/` | 26 linked Obsidian notes; start at `00-peta-laporan`, cheat sheet at `05-ringkasan-angka` |

Reference hardware used throughout (lab PCs were *not* measured; the local laptop is a Celeron
N4120 and must never be cited as lab data): **Intel Core i5-12400 + B660** as the primary system,
**AMD Ryzen 5 5600G + B550** as the comparison. Vendor facts come from Intel ARK, AMD, WikiChip,
TechPowerUp; UHD 730 max dynamic clock is **1,45 GHz** (ARK), so FP32 ≈ 24 EU × 8 × 2 × 1,45 GHz ≈
557 GFLOPS, i.e. Vega 7 is ≈ 3,1× (not 2,9×).

## Headline results (these are the numbers graded in Q&A)
- Load-use hazard, `hazard_loaduse.S`: `RV32_5S` 17 cycles / CPI 1,70 / correct; `RV32_5S_NO_FW`
  28 / 2,80 / correct; `RV32_5S_NO_HZ` 10 cycles but **x28 = 0x1000000f (wrong)**. Decomposition:
  14 ideal + 1 load-use stall (shared with `sub`) + 2 `ecall` stalls = 17.
- ILP: dependent chain 15 cycles on both models; independent chain 18 → 15 cycles (IPC 0,67 → 0,80).
- Cache 512 B, 33 accesses: `cache_conflict` 1-way **0 % hit**, 2-way/full **72,73 %** (9 misses);
  `cache_stream` 73,85 % in all three associativities (control). AMAT 6,17 → 2,38 ns (−61 %).
- Page replacement (4 frames): hot/cold trace FIFO 14 faults vs LRU 8; Belady trace 3→4 frames FIFO
  9→10 (anomaly) vs LRU 10→8; pure streaming 12/12 for both.
- Bus: DDR4-3200 51,20 GB/s · PCIe 5.0 x16 63,02 · PCIe 4.0 x4 / DMI 4.0 x4 7,88 · PCIe 3.0 x4 3,94 ·
  SATA 0,60 · USB 3.2 Gen2 1,23 GB/s. Single saturation point: DMI 4.0 x4.
- Power: i5-12400 ≈180 pts/W vs 5600G ≈139 pts/W (CB R23 ÷ package power); 20 PCs × 8 h × 250 d
  ≈ 460 kWh ≈ Rp0,78 M/year difference.

## Methodological caveats that must survive any edit
1. Ripes models RISC-V in-order pipelines, **not** Golden Cove or Zen 3 — cycle counts prove
   mechanisms, never absolute x86 performance.
2. **Ripes does not charge cache latency to cycles**: the same program reports 526/192 cycles whether
   the L1 is 1-way or fully associative. Hit *rates* feed the AMAT calculation; cycles do not.
3. AMAT/EMAT use published pointer-chasing latencies (Chips and Cheese) plus an assumed 100 µs NVMe
   page-in. Swap those for measured lab values and only the numbers change, not the structure.
4. Every hardware number in the report is traceable to `sim/reports/` or a cited vendor page; the
   report says so explicitly in §1.1 and in the closing footnote.
5. The brief's screenshot requirement is met twice over: Gambar 2 is the CLI grid re-rendered from
   the same JSON (`sim/make_pipeline_svg.py`), and Gambar 3–5 are real GUI captures stored in
   `evidence/lab/` (correct run 17 cycles, pipeline dialog with `-` slots, no-hazard warning `a7: 0`).
   The fifth capture, `ripes-no-hazard-pipeline.png`, shows the same program as a grid with no stall at
   all. Captures were taken by hand in the GUI; automation still uses the CLI only, because the GUI
   restores its last session and cannot be scripted reliably here.
