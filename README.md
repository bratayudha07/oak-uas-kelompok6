# UAS Organisasi dan Arsitektur Komputer — PC Laboratorium Kampus

Analisis arsitektur PC laboratorium kampus: **Intel Core i5-12400 + B660** sebagai sistem acuan dan
**AMD Ryzen 5 5600G + B550** sebagai pembanding, dibuktikan dengan simulasi Ripes 2.3.1 (24 run CLI)
dan perhitungan yang dapat direproduksi.

## Luaran

| Berkas | Isi |
|---|---|
| `docs/Kelompok6_PC-Lab-Kampus_OAK2026.pdf` | Laporan 15 halaman A4, 6 bab + lampiran |
| `docs/salindia.pdf` | Salindia 10 slide A4 landscape |
| `docs/sheets/Kelompok6_OAK_Perhitungan.xlsx` | Buku kerja 6 lembar, semua sel hasil berupa formula (kompatibel Google Sheets) |
| `docs/diagram/diagram-oak.drawio` | Sumber Draw.io satu berkas, 11 halaman (shape mxCell, bukan bitmap) |
| `docs/notes/` | Catatan belajar modular, 26 berkas Markdown Obsidian-ready (peta + 5 bab) |

## Hasil utama

- **Load-use hazard** (`sim/asm/hazard_loaduse.S`): `RV32_5S` 17 siklus / CPI 1,70 (benar);
  `RV32_5S_NO_FW` 28 / 2,80; `RV32_5S_NO_HZ` 10 siklus tetapi `x28 = 0x1000000f` (salah senyap).
  Dekomposisi: 14 siklus ideal + 1 stall load-use + 2 stall `ecall` = 17.
- **Superscalar**: rantai dependen 15 siklus di kedua model; rantai independen 18 → 15 siklus
  (IPC 0,67 → 0,80) hanya pada `RV32_6S_DUAL`.
- **Cache 512 B**: `cache_conflict` 1-way 0 % hit (33 miss), 2-way/full 72,73 % (9 miss) →
  AMAT 6,17 → 2,38 ns (−61 %); `cache_stream` 73,85 % di semua asosiativitas (kontrol).
- **Page replacement** (4 frame): FIFO 14 fault vs LRU 8 pada trace hot-cold; anomali Belady
  FIFO 9 → 10 saat frame 3 → 4, LRU 10 → 8.
- **BUS**: DDR4-3200 51,20 · PCIe 5.0 x16 63,02 · PCIe 4.0 x4 7,88 · DMI 4.0 x4 7,88 ·
  USB 3.2 Gen2 1,23 · SATA 0,60 GB/s. Satu titik jenuh: DMI 4.0 x4.
- **Daya**: ≈180 vs ≈139 poin Cinebench R23 per watt; 20 PC × 8 jam × 250 hari ≈ 460 kWh ≈
  Rp0,78 juta/tahun selisih.

## Reproduksi

```bash
bash sim/run_all.sh                        # 24 run Ripes (butuh ripes-bin 2.3.1)
python3 sim/analyze.py                     # AMAT, FIFO/LRU, EMAT, bandwidth
python3 sim/make_pipeline_svg.py           # timeline pipeline dari JSON Ripes
python3 docs/diagram/build_diagrams.py     # diagram blok, hierarki, cache, FIFO/LRU, BUS
python3 docs/diagram/chart_build.py        # grafik batang salindia
python3 docs/diagram/svg_to_drawio.py      # SVG -> satu .drawio, 11 halaman
uv run --with openpyxl python3 docs/sheets/build_workbook.py
bash docs/build.sh                         # PDF laporan + salindia (Chromium headless)
```

## Catatan metodologi

1. Ripes memodelkan pipeline RISC-V in-order, **bukan** Golden Cove atau Zen 3; angka siklus
   membuktikan mekanisme, bukan performa x86 absolut.
2. Ripes **tidak** membebankan latensi cache ke siklus (526/192 siklus identik di semua
   asosiativitas), sehingga hit rate menjadi masukan AMAT, bukan pengganti pengukuran waktu.
3. Latensi cache/DRAM berasal dari pengukuran pihak ketiga (Chips and Cheese); ganti dengan nilai
   terukur lab dan hanya angkanya yang berubah, bukan strukturnya.
4. Seluruh angka perangkat keras dapat dilacak ke `sim/reports/` atau halaman vendor yang dikutip
   di Bab 6. Tidak ada gambar yang disalin dari internet.

Ringkasan konteks kerja dan jebakan CLI Ripes ada di [`AGENTS.md`](AGENTS.md).

Penjelasan bertahap untuk seluruh laporan ada di [`docs/notes/00-peta-laporan.md`](docs/notes/00-peta-laporan.md):
peta per bab, jalur baca sesuai peran, dan tabel angka + sumbernya. Untuk Bab 2 (Ripes) langsung
ke [`docs/notes/rips/00-peta-bacaan.md`](docs/notes/rips/00-peta-bacaan.md); ringkasan angka
seluruh bab ada di [`docs/notes/05-ringkasan-angka.md`](docs/notes/05-ringkasan-angka.md).

### Membaca catatan di Obsidian

```bash
obsidian open "UTSOAKA"   # atau: File > Open folder as vault -> folder repo ini
```

Buka **folder repo** sebagai vault (bukan `docs/notes/rips` saja), supaya embed `![[pipeline-hazard.svg]]`
dan `![[ripes-5stage.png]]` menemukan berkasnya di `docs/diagram/` dan `evidence/lab/`.
