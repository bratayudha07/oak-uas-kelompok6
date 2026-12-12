---
title: Peta Laporan — OAK Kelompok 6
tags:
  - oak
  - moc
  - peta
aliases:
  - Peta Laporan
  - Index OAK
  - Bacaan OAK
status: selesai
bab: 0
---

# Peta laporan — dari spesifikasi sampai biaya listrik

> [!info] Ini apa
> Satu set catatan untuk **memahami laporan UAS Kelompok 6** (PC Laboratorium Kampus),
> bukan untuk menghafal angka. Isinya dipecah per subsistem supaya bisa dibaca sesuai
> pembagian peran: CPU, memori, BUS, keamanan/daya.

> [!tip] Cara pakai
> Pilih **satu jalur** di bawah sesuai peranmu, jangan baca berurutan dari atas. Setiap
> catatan ±5–8 menit, punya "Latihan" dengan jawaban terlipat, dan diakhiri tautan lanjutan.
> Bab 2 (CPU/Ripes) sudah punya set sendiri: [[00-peta-bacaan]].

## Peta empat subsistem

| Bab | Topik | Folder catatan | Isi | Artefak bukti |
|---|---|---|---|---|
| 1 | Profil sistem & spesifikasi | `docs/notes/profil/` | konteks, tabel spesifikasi, diagram blok, beban kerja | `docs/diagram/blok-sistem.svg` |
| 2 | CPU & simulasi instruksi | `docs/notes/rips/` | pipeline, hazard, ILP, dekomposisi CPI | `sim/reports/hazard_*.txt` |
| 3 | Hierarki memori & paging | `docs/notes/memori/` | latensi L1–L3, cache, AMAT, FIFO/LRU | `sim/reports/amat.csv`, `page_fifo_lru.csv` |
| 4 | BUS, I/O & akselerator | `docs/notes/bus/` | bandwidth, DMI, iGPU | `sim/reports/bus_bandwidth.csv` |
| 5 | Keamanan & daya | `docs/notes/daya/` | TPM, side-channel, poin/W, kWh | `docs/sheets/Kelompok6_OAK_Perhitungan.xlsx` |

## Jalur baca sesuai peran

| Peran | Urutan | Target bisa menjawab |
|---|---|---|
| **1 · CPU & pipeline** | [[01-konteks-dan-metode]] → [[02-tabel-spesifikasi]] → [[00-peta-bacaan]] → `rips/03` s.d. `rips/06` | "kenapa 17 siklus, kenapa tanpa hazard unit salah" |
| **2 · Memori & virtual memory** | [[01-konteks-dan-metode]] → [[04-beban-kerja]] → [[01-hierarki-dan-latensi]] → [[03-amat]] → [[04-fifo-lru]] | "dari mana 6,17 ns dan kenapa LRU menang" |
| **3 · BUS, I/O & AI** | [[03-diagram-blok]] → [[01-bandwidth]] → [[02-bottleneck-dmi]] → [[03-igpu-ai]] | "kenapa DMI satu-satunya titik jenuh" |
| **4 · Keamanan & daya** | [[02-tabel-spesifikasi]] → [[01-keamanan-hardware]] → [[02-perf-per-watt]] → [[03-anggaran-listrik]] | "kenapa poin/W beda padahal TDP sama" |
| Semua | [[00-peta-laporan]] → [[05-ringkasan-angka]] | angka kunci + di mana buktinya |

## Tiga lapis bukti (aturan main laporan)

Laporan ini tidak pernah menulis angka tanpa asal-usul. Setiap klaim jatuh ke salah satu dari tiga lapis:

| Lapis | Sumber | Dipakai untuk | Tidak boleh dipakai untuk |
|---|---|---|---|
| 1 · Vendor | Intel ARK, AMD, WikiChip, TechPowerUp | kapasitas cache, lane PCIe, TDP, fitur keamanan | menyimpulkan performa nyata |
| 2 · Simulasi | Ripes 2.3.1 + skrip Python | mekanisme: hazard, conflict miss, ILP, FIFO vs LRU | mengklaim angka absolut Golden Cove |
| 3 · Perhitungan | `sim/analyze.py`, workbook `.xlsx` | turunan: AMAT, EMAT, GB/s, poin/W, kWh, Rp | dianggap pengukuran lapangan |

> [!warning] Batas kejujuran yang harus kamu sebut sendiri
> Tidak ada PC lab yang diukur. Konfigurasi acuan berasal dari datasheet, dan semua "hasil"
> adalah simulasi atau hitungan di atas data vendor. Menyebut batas ini lebih kuat daripada
> pura-pura punya data lapangan — penguji hampir selalu menanyakannya.

## Angka yang dinilai di sesi tanya jawab

| Klaim | Angka | Bukti |
|---|---|---|
| Load-use hazard tertangani | 17 siklus · CPI 1,70 · `x28` = 33 | `sim/reports/hazard_loaduse.RV32_5S.txt` |
| Tanpa forwarding | 28 siklus · CPI 2,80 | `...RV32_5S_NO_FW.txt` |
| Tanpa hazard unit | 10 siklus · **6** instruksi · `x28` = `0x1000000f` | `...RV32_5S_NO_HZ.txt` |
| Superscalar butuh ILP | 18 → 15 siklus (IPC 0,67 → 0,80) | `summary.csv` |
| Conflict miss | 0 % vs 72,73 % hit | `cache_conflict.*.json` |
| AMAT conflict | 6,17 → 2,38 ns (−61 %) | `amat.csv` |
| FIFO vs LRU | 14 vs 8 fault (EMAT 70 → 40 µs) | `page_fifo_lru.csv`, `emat.csv` |
| Titik jenuh BUS | DMI 4.0 x4 = 7,88 GB/s | `bus_bandwidth.csv` |
| Efisiensi daya | ≈180 vs ≈139 poin/W (+29 %) | laporan §5.4 |
| Biaya listrik | +460 kWh/tahun ≈ Rp782 ribu | laporan §5.5 |

## Peta konsep

```mermaid
graph TD
    A[Spec vendor: i5-12400 vs 5600G] --> B[Diagram blok: CPU + PCH]
    B --> C[Bab 4: bandwidth & DMI]
    A --> D[Bab 2: pipeline Ripes]
    D --> E[Hazard, stall, forwarding]
    A --> F[Bab 3: hierarki memori]
    F --> G[Cache 512 B: 0% vs 72,73%]
    G --> H[AMAT 6,17 -> 2,38 ns]
    F --> I[FIFO vs LRU: 14 vs 8 fault]
    I --> J[EMAT 70 -> 40 us]
    C --> K[iGPU: 557 GFLOPS, ~17 token/s]
    A --> L[Bab 5: fTPM, Spectre, poin/W]
    H --> M[Kesimpulan: RAM > lane PCIe]
    J --> M
    L --> N[Biaya listrik +Rp782 rb/tahun]
```

## Cara membuka catatan ini di Obsidian

Buka **folder repo** (`UTSOAKA`) sebagai vault, bukan folder `docs/notes`. Alasannya: catatan
menyisipkan gambar dari `docs/diagram/` dan `evidence/lab/` dengan `![[...]]`, dan Obsidian
mencari berkas itu dari akar vault.

```bash
obsidian open "UTSOAKA"
# atau: File > Open folder as vault… > pilih folder repo
```

→ Mulai dari [[01-konteks-dan-metode]] untuk Bab 1, atau langsung ke [[00-peta-bacaan]] kalau
yang kamu butuhkan hanya Ripes.
