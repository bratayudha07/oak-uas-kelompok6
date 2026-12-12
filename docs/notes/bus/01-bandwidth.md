---
title: Bandwidth BUS
tags:
  - oak
  - bus
  - bandwidth
aliases:
  - Bandwidth BUS
  - Encoding PCIe
bab: 4
---

# 4.1 · Anggaran lane dan bandwidth

[[00-peta-laporan|← Peta laporan]] · Bab 4 · BUS & I/O

![[bus-budget.svg]]

## Prinsip: bandwidth efektif = rate × encoding × lebar

Tidak ada angka bandwidth yang "diberikan" begitu saja. Semua dihitung dari tiga hal:

1. **Transfer rate** (GT/s atau MT/s) — bukan clock, karena transfer bisa 2× per clock.
2. **Encoding** — berapa bit berguna dari tiap bit yang dikirim.
3. **Lebar jalur** — jumlah lane, kanal, atau bit.

| Antar-muka | Encoding | Efisiensi |
|---|---|---|
| PCIe 3.0 dan lebih baru | 128b/130b | 98,46 % |
| USB 3.2 Gen 2 dan lebih baru | 128b/130b | 98,46 % |
| SATA 6 Gb/s, USB 3.2 Gen 1 | 8b/10b | 80 % |
| DDR4 / DDR5 | tanpa encoding simbol, 8 bit per transfer | 100 % |

Encoding 8b/10b berarti 2 dari 10 bit dipakai untuk sinkronisasi — 20 % hilang. 128b/130b hanya
kehilangan 2 dari 130 bit, jadi jauh lebih efisien. Inilah sebabnya PCIe 3.0 dan seterusnya bisa
naik bandwidth tanpa menaikkan clock secara dramatis.

## Tabel hasil (isi `bus_bandwidth.csv`)

| Link | Perhitungan | Efektif |
|---|---|---|
| DDR4-3200 2 kanal | 3200 × 8 B × 2 | 51,20 GB/s |
| DDR5-4800 2 kanal | 4800 × 8 B × 2 | 76,80 GB/s |
| PCIe 5.0 x16 | 32 GT/s × 16 × 128/130 ÷ 8 | 63,02 GB/s |
| PCIe 4.0 x16 | 16 GT/s × 16 × 128/130 ÷ 8 | 31,51 GB/s |
| PCIe 4.0 x4 (NVMe) | 16 GT/s × 4 × 128/130 ÷ 8 | 7,88 GB/s |
| PCIe 3.0 x4 (NVMe) | 8 GT/s × 4 × 128/130 ÷ 8 | 3,94 GB/s |
| DMI 4.0 x4 | setara PCIe 4.0 x4 | 7,88 GB/s |
| SATA 6 Gb/s | 6 × 0,8 ÷ 8 | 0,60 GB/s |
| USB 3.2 Gen 1 (5 Gb/s) | 5 × 0,8 ÷ 8 | 0,50 GB/s |
| USB 3.2 Gen 2 (10 Gb/s) | 10 × 128/130 ÷ 8 | 1,23 GB/s |
| USB 3.2 Gen 2x2 (20 Gb/s) | 20 × 128/130 ÷ 8 | 2,46 GB/s |
| USB4 / Thunderbolt 3 (40 Gb/s) | 40 × 128/130 ÷ 8 | 4,92 GB/s |

> [!tip] Cara cepat mengingat
> PCIe 4.0 ≈ **2 GB/s per lane** (7,88 ÷ 4), PCIe 5.0 ≈ **4 GB/s per lane**. SATA 6 Gb/s
> "6 gigabit" nyatanya hanya 0,6 GB/s karena 8b/10b dan konversi bit→byte.

## Anggaran lane tiap platform

| | i5-12400 + B660 | 5600G + B550 |
|---|---|---|
| Lane dari CPU | 16× PCIe 5.0 + 4× PCIe 4.0 | 16× PCIe 3.0 + 4× PCIe 3.0 |
| Lane dari chipset | 6× PCIe 4.0 + 8× PCIe 3.0 | 10× PCIe 3.0 |
| Uplink CPU↔chipset | DMI 4.0 x4 · 7,88 GB/s | PCIe 3.0 x4 · 3,94 GB/s |
| SATA | 4 port | 4–6 port |

Dua hal yang mudah salah:

- **Jumlah lane ≠ bandwidth total.** B660 punya 14 lane PCIe, tetapi semuanya bermuara ke satu
  DMI 4.0 x4. Menambah perangkat menambah antrean, bukan kapasitas.
- **Lane Gen4 B550 tidak berguna untuk 5600G.** CPU-nya hanya Gen3, jadi seluruh jalur turun ke
  Gen3. Ini alasan NVMe di platform AMD mentok 3,94 GB/s.

## Yang tidak terpakai di PC lab

| Jalur | Kapasitas | Realita pemakaian |
|---|---|---|
| PCIe 5.0 x16 | 63,02 GB/s | **idle** — tidak ada GPU diskrit |
| PCIe 4.0 x16 | 31,51 GB/s | tidak relevan |
| DDR5-4800 | 76,80 GB/s | opsional, konfigurasi acuan memakai DDR4 |

Ini bukan sekadar catatan: 63 GB/s yang menganggur adalah anggaran yang lebih baik dialihkan ke
kapasitas RAM (lihat [[04-beban-kerja]]) atau bifurkasi x16 menjadi dua NVMe x4.

## Latihan

1. Berapa bandwidth efektif PCIe 3.0 x16?
2. Kenapa SATA "6 Gb/s" hanya menghasilkan 0,60 GB/s, bukan 0,75 GB/s?
3. Kalau dua NVMe Gen4 x4 dipasang di lane CPU (bifurkasi), berapa total bandwidth yang tersedia?

<details>
<summary>Jawaban</summary>

1. 8 GT/s × 16 × 128/130 ÷ 8 = **15,75 GB/s** (setengah dari PCIe 4.0 x16).
2. Karena 8b/10b: 6 Gb/s × 0,8 = 4,8 Gb/s berguna; dibagi 8 = 0,6 GB/s. Angka 0,75 hanya akan
   benar bila encoding 100 %.
3. Dua jalur x4 Gen4, masing-masing 7,88 GB/s, total ≈ **15,75 GB/s** — keduanya tidak berebut
   DMI karena langsung ke CPU.

</details>

→ Lanjut: [[02-bottleneck-dmi]]
