---
title: AMAT
tags:
  - oak
  - memori
  - amat
aliases:
  - AMAT
  - Average Memory Access Time
bab: 3
---

# 3.3 · AMAT: dari hit rate ke nanodetik

[[00-peta-laporan|← Peta laporan]] · Bab 3 · Hierarki memori

## Rumusnya

```
AMAT = tL1 + m1·(tL2 + m2·(tL3 + m3·tDRAM))
```

- `tL1`, `tL2`, `tL3`, `tDRAM` = latensi tiap tingkat dalam **ns** (dari [[01-hierarki-dan-latensi]])
- `m1`, `m2`, `m3` = **miss rate** tingkat 1..3 = 1 − hit rate

Bentuk bersarang ini penting: biaya DRAM hanya dibayar oleh akses yang **miss di ketiga** tingkat,
jadi dikalikan `m1·m2·m3`. Kalau ditulis rata (`tL1 + m1·tL2 + m2·tL3 + m3·tDRAM`) hasilnya salah
besar.

## Latensi yang dipakai

| Tingkat | i5-12400 (ns) | 5600G (ns) |
|---|---|---|
| L1 | 0,96 | 0,79 |
| L2 | 2,88 | 2,38 |
| L3 | 14,23 | 10,69 |
| DRAM | 90,58 | 80,40 |

## Empat skenario

| Skenario | Hit L1 / L2 / L3 | i5 (ns) | i5 (siklus @4,4 GHz) | 5600G (ns) | 5600G (siklus) |
|---|---|---|---|---|---|
| A. Office ringan | 95 / 85 / 90 % | 1,28 | 6 | 1,05 | 5 |
| B. Multitasking berat | 85 / 60 / 70 % | 3,88 | 17 | 3,24 | 14 |
| C. Conflict 1-way (uji Ripes) | 0 / 90 / 90 % | 6,17 | 27 | 5,04 | 22 |
| D. Conflict setelah 2-way | 72,7 / 90 / 90 % | 2,38 | 10 | 1,95 | 9 |

## Hitung sendiri: skenario C pada i5-12400

```
m1 = 1 − 0,00 = 1,00
m2 = 1 − 0,90 = 0,10
m3 = 1 − 0,90 = 0,10

AMAT = 0,96 + 1,00 × (2,88 + 0,10 × (14,23 + 0,10 × 90,58))
     = 0,96 + 1,00 × (2,88 + 0,10 × (14,23 + 9,06))
     = 0,96 + 1,00 × (2,88 + 0,10 × 23,29)
     = 0,96 + 1,00 × (2,88 + 2,33)
     = 0,96 + 5,21
     = 6,17 ns
```

## Hitung sendiri: skenario D

Yang berubah hanya `m1`, dari 1,00 menjadi 0,2727 (1 − 0,7273):

```
AMAT = 0,96 + 0,2727 × 5,21
     = 0,96 + 1,42
     = 2,38 ns
```

Turun dari 6,17 → 2,38 ns = **−61 %**, tanpa mengubah satu byte kapasitas cache. Yang berubah
hanya cara alamat dipetakan. Inilah klaim paling kuat di Bab 3.

## Tiga kesimpulan kuantitatif

| Perbandingan | Selisih | Kenapa |
|---|---|---|
| A: Intel vs AMD | 0,23 ns (≈18 %) | L1 mendominasi, kedua CPU mirip |
| B: Intel vs AMD | 0,64 ns (≈20 %) | L2/L3 5600G lebih kecil, miss ke DRAM lebih sering |
| C → D: Intel | −3,79 ns (−61 %) | conflict miss dihapus oleh 2-way |

Pesan praktisnya: pada beban ringan, memilih CPU hampir tidak terasa. Pada beban multitasking,
hierarki cache mulai terasa. Dan pada pola akses yang buruk, **layout data** bisa lebih menentukan
daripada spesifikasi CPU.

## Kenapa kolom siklus hanya untuk intuisi

Laporan mengonversi ns → siklus pada 4,4 GHz (clock boost kedua CPU). Angka siklus membantu
membayangkan "berapa siklus terbuang", tetapi perbandingan antar-CPU tetap memakai ns, karena clock
acuan pengukuran latensi berbeda (5,2 vs 5,05 GHz). Kalau kamu membandingkan kolom siklus seolah
itu hasil pengukuran, kamu akan salah menjelaskannya.

> [!warning] Batas yang harus disebut
> Latensi L1–DRAM berasal dari pengukuran pihak ketiga (Chips and Cheese), bukan dari PC lab.
> Hit rate C dan D berasal dari simulasi Ripes (cache 512 B). A dan B adalah **asumsi skenario
> beban**, bukan hasil ukur. Ganti angka latensi dengan hasil ukur lab, dan hanya nilainya yang
> berubah — rumus dan strukturnya tetap.

## Uji sensitivitas cepat (biar tidak kaget kalau ditanya)

| Perubahan | Efek ke AMAT i5 |
|---|---|
| Hit L1 skenario D naik 72,7 → 90 % | 0,96 + 0,10 × 5,21 = **1,48 ns** |
| Hit L3 turun 90 → 50 % (working set besar) | 0,96 + 1,00 × (2,88 + 0,10 × (14,23 + 0,5×90,58)) = **9,79 ns** |
| DRAM 90,58 → 70 ns (DDR5 lebih cepat) | 0,96 + 1,00 × (2,88 + 0,10 × (14,23 + 7,0)) = **5,96 ns** |

Terlihat bahwa hit rate L3 dan latensi DRAM adalah tuas paling besar — bukan L1.

## Latihan

1. Kenapa rumus AMAT bersarang, bukan penjumlahan rata?
2. Dengan hit L1 95 %, berapa persen akses yang benar-benar mencapai DRAM pada skenario A?
3. Kalau kapasitas L2 digandakan tetapi latensinya naik 3 siklus, apakah AMAT pasti membaik?

<details>
<summary>Jawaban</summary>

1. Karena akses ke L2 hanya terjadi bila miss di L1, ke L3 hanya bila miss di L1 dan L2, dan
   seterusnya. Probabilitasnya berlipat, jadi biayanya juga harus dikalikan berlapis.
2. `m1·m2·m3` = 0,05 × 0,15 × 0,10 = 0,00075 → **0,075 %**. Itu sebabnya AMAT skenario A hanya
   1,28 ns, sangat dekat dengan latensi L1.
3. Tidak otomatis. Kapasitas lebih besar menurunkan `m2`, tetapi latensi lebih tinggi menaikkan
   `tL2`. Hasilnya bergantung pada mana yang lebih besar pengaruhnya — persis pola yang sama
   dengan L2 1,25 MB vs L3 74 siklus di [[01-hierarki-dan-latensi]].

</details>

→ Lanjut: [[04-fifo-lru]]
