---
title: Ringkasan Angka
tags:
  - oak
  - referensi
  - sidang
aliases:
  - Ringkasan Angka
  - Cheat Sheet OAK
bab: 0
---

# Ringkasan angka + sumbernya

[[00-peta-laporan|← Peta laporan]] · lembar rujukan

> [!tip] Cara pakai
> Ini halaman terakhir yang dibaca sebelum sidang. Setiap angka punya **berkas sumber**; kalau
> ditanya "dari mana?", kamu membuka berkasnya, bukan menjelaskan ulang dari nol.

## Sepuluh angka yang wajib hafal

| # | Angka | Arti | Sumber |
|---|---|---|---|
| 1 | **17** siklus · CPI **1,70** | load-use hazard tertangani | `sim/reports/hazard_loaduse.RV32_5S.txt` |
| 2 | **28** siklus · CPI **2,80** | tanpa forwarding | `...RV32_5S_NO_FW.txt` |
| 3 | **10** siklus · **6** instruksi · `0x1000000f` | tanpa hazard unit (salah senyap) | `...RV32_5S_NO_HZ.txt` |
| 4 | **18 → 15** siklus | dual-issue hanya untuk kode independen | `summary.csv` |
| 5 | **0 % vs 72,73 %** | hit rate 1-way vs 2-way | `cache_conflict.*.json` |
| 6 | **6,17 → 2,38 ns** (−61 %) | AMAT conflict → 2-way | `amat.csv` |
| 7 | **14 vs 8** fault | FIFO vs LRU (EMAT 70 → 40 µs) | `page_fifo_lru.csv` |
| 8 | **7,88 GB/s** | DMI 4.0 x4, satu-satunya titik jenuh | `bus_bandwidth.csv` |
| 9 | **≈180 vs ≈139** poin/W | efisiensi i5 vs 5600G (+29 %) | laporan §5.4 |
| 10 | **+460 kWh** ≈ **Rp782 rb**/tahun | selisih 20 PC | laporan §5.5 |

## Tabel lengkap per bab

### Bab 1 — profil sistem

| Angka | Nilai | Sumber |
|---|---|---|
| Core/thread keduanya | 6 / 12 | Intel ARK, AMD |
| L2 per core | 1,25 MB vs 512 KB | ARK, WikiChip |
| L3 | 18 MB vs 16 MB | ARK, AMD |
| Bandwidth DDR4-3200 2 kanal | 51,20 GB/s | dihitung |
| Working set sesi lab | 3,5–6,9 GB | estimasi |
| Cakupan L3 18 MB | 0,3–0,5 % working set | dihitung |

### Bab 2 — CPU & pipeline

| Angka | Nilai | Sumber |
|---|---|---|
| Ideal 10 instruksi, 5 tahap | 14 siklus | `n + k − 1` |
| Stall load-use | 1 siklus | grid pipeline |
| Stall `ecall` | 2 siklus | grid + `rv5s_hazardunit.h` |
| Dekomposisi | 14 + 1 + 2 = 17 | laporan §2.5 |
| NOP | tetap 17 siklus, 11 instruksi | `hazard_nopfix.RV32_5S.txt` |
| Dependent chain | 15 siklus di kedua model | `summary.csv` |
| Independent chain | 18 → 15 (IPC 0,67 → 0,80) | `summary.csv` |
| Tanpa forwarding | 28 siklus, 2 stall per dependensi | grid `NO_FW` |

### Bab 3 — memori

| Angka | Nilai | Sumber |
|---|---|---|
| Cache uji | 512 B (32 × 16 B) | preset Ripes |
| Stream | 65 akses, 48 hit, 73,85 % | `cache_stream.*.txt` |
| Conflict 1-way | 33 akses, 0 hit, 0 % | `cache_conflict.dm.txt` |
| Conflict 2-way | 33 akses, 24 hit, 72,73 % | `cache_conflict.2way.txt` |
| Siklus stream / conflict | 526 / 192 (identik semua asosiativitas) | `summary.csv` |
| AMAT A/B/C/D (i5) | 1,28 / 3,88 / 6,17 / 2,38 ns | `amat.csv` |
| AMAT A/B/C/D (5600G) | 1,05 / 3,24 / 5,04 / 1,95 ns | `amat.csv` |
| FIFO/LRU hot-cold | 14 vs 8 fault | `page_fifo_lru.csv` |
| Belady 3→4 frame FIFO | 9 → 10 (anomali) | `page_fifo_lru.csv` |
| Belady 3→4 frame LRU | 10 → 8 | `page_fifo_lru.csv` |
| EMAT hot-cold | 70.000 vs 40.001 ns | `emat.csv` |

### Bab 4 — BUS & AI

| Angka | Nilai | Sumber |
|---|---|---|
| DDR4 / DDR5 | 51,20 / 76,80 GB/s | `bus_bandwidth.csv` |
| PCIe 5.0 x16 | 63,02 GB/s | dihitung (128b/130b) |
| PCIe 4.0 x4 / DMI | 7,88 GB/s | dihitung |
| PCIe 3.0 x4 | 3,94 GB/s | dihitung |
| SATA / USB 3.2 Gen2 | 0,60 / 1,23 GB/s | dihitung |
| Salin image 50 GB | 6,3 s (CPU) · 6,8 s (PCH) · 12,7 s (5600G) | dihitung |
| FP32 UHD 730 | ≈557 GFLOPS | 24 EU × 8 × 2 × 1,45 GHz |
| FP32 Vega 7 | ≈1.702 GFLOPS (≈3,1×) | 448 × 2 × 1,9 GHz |
| Token/s 3B INT8 | ≈17 | 51,2 ÷ 3 |

### Bab 5 — keamanan & daya

| Angka | Nilai | Sumber |
|---|---|---|
| CB R23 | 11.119–12.458 vs 10.551–10.860 | review [7][8][9] |
| Daya paket | 65–66 W vs 76–77 W | [7][10] |
| Poin/W | ≈180 vs ≈139 (+29 %) | dihitung |
| Beban lab 20 PC | 1,80 vs 2,03 kW | dihitung |
| Energi/tahun | 3.600 vs 4.060 kWh | dihitung |
| Biaya/tahun | Rp6,12 vs 6,90 juta | dihitung |
| Panas | 1.800 vs 2.030 W (≈785 BTU/jam ekstra) | dihitung |

## Kalau angka ditantang

| Pertanyaan | Jawaban satu baris |
|---|---|
| "Kenapa 17, bukan 14?" | 14 ideal + 1 load-use + 2 `ecall`; semuanya terlihat sebagai `-` di grid |
| "Kenapa `x28` = `0x1000000f`?" | forwarding meneruskan alamat `0x10000004` (hasil ALU `lw`), lalu `11 + 0x10000004` |
| "Kenapa cache 512 B?" | memperbesar efek pemetaan agar conflict muncul dalam 33 akses; mekanismenya sama dengan cache nyata |
| "Kenapa siklus cache tidak berubah?" | Ripes tidak membebankan latensi cache; hit rate masuk ke AMAT |
| "Dari mana 6,17 ns?" | `0,96 + 1,00×(2,88 + 0,10×(14,23 + 0,10×90,58))` — latensi Chips and Cheese, hit rate Ripes |
| "Kenapa DMI yang jadi bottleneck?" | semua periferal PCH berbagi 7,88 GB/s; satu NVMe Gen4 x4 sudah menghabiskannya |
| "Kenapa poin/W beda padahal TDP sama?" | TDP hanya kelas pendinginan; daya terukur 65,5 vs 76,5 W |
| "Ini data lab?" | bukan; vendor + simulasi + hitungan, §1.4 menyediakan perintah verifikasi |

## Tiga caveat yang harus selalu ikut

1. Ripes = RISC-V in-order, **bukan** Golden Cove/Zen 3 → mekanisme, bukan performa x86.
2. Ripes **tidak** membebankan latensi cache ke siklus → hit rate untuk AMAT, bukan untuk siklus.
3. Tidak ada pengukuran PC lab → spesifikasi vendor, AMAT dari literatur, asumsi biaya page-in 100 µs.

## Peta berkas bukti

| Berkas | Isi |
|---|---|
| `sim/reports/summary.csv` | 24 run: siklus, CPI, IPC, hit rate |
| `sim/reports/hazard_loaduse.*.txt` | grid pipeline + nilai register |
| `sim/reports/cache_*.json` | telemetry cache per asosiativitas |
| `sim/reports/amat.csv`, `emat.csv` | AMAT & EMAT |
| `sim/reports/page_fifo_lru.csv` | fault FIFO/LRU per trace |
| `sim/reports/bus_bandwidth.csv` | bandwidth efektif tiap link |
| `docs/sheets/Kelompok6_OAK_Perhitungan.xlsx` | 6 lembar berformula (Google Sheets) |
| `docs/diagram/diagram-oak.drawio` | 11 halaman diagram editable |
| `evidence/lab/*.png` | tangkapan GUI Ripes |
| `evidence/screenshots/*.png` | render diagram 2000 px |

→ Kembali ke [[00-peta-laporan]] · atau ke [[00-peta-bacaan]] untuk detail Bab 2.
