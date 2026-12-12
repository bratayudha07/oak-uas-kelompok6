---
title: Performance per Watt
tags:
  - oak
  - daya
  - efisiensi
aliases:
  - Performance per Watt
  - Poin per Watt
bab: 5
---

# 5.4 · Efisiensi daya: poin per watt

[[00-peta-laporan|← Peta laporan]] · Bab 5 · Keamanan & daya

![[daya-bars.svg]]

## Data mentah

| Metrik | i5-12400 | Ryzen 5 5600G | Sumber |
|---|---|---|---|
| Cinebench R23 multi-core | 11.119–12.458 | 10.551–10.860 | [7][8][9] |
| Daya paket saat CB R23 | 65–66 W | 76–77 W | [7][10] |
| Poin per watt (dihitung) | ≈168–189 | ≈137–141 | turunan |
| Daya idle sistem | ≈30–35 W | ≈35–37 W | [11] |
| Batas daya | PBP 65 W · MTP 117 W (56 s) | TDP 65 W · PPT 88 W | [1][3] |

## Hitung sendiri (titik tengah)

```
i5-12400 : (11.119 + 12.458)/2 = 11.788,5 poin
           (65 + 66)/2         = 65,5 W
           poin/W = 11.788,5 / 65,5 ≈ 180

5600G    : (10.551 + 10.860)/2 = 10.705,5 poin
           daya 76–77 W        -> 10.705,5 / 77   ≈ 139
                                 10.705,5 / 76,5 ≈ 140

keunggulan Intel = 180 / 139 ≈ 1,29  ->  +29 %
```

> [!note] Soal pembulatan 139 vs 140
> Laporan memakai **≈139** (daya 77 W, batas atas rentang). Dengan titik tengah 76,5 W hasilnya
> 139,9 ≈ 140. Selisihnya 1 poin/W dan tidak mengubah kesimpulan; sebut saja "≈139–140" kalau
> ingin aman, dan tegaskan pembaginya (daya paket terukur, bukan TDP).

Rentang di tabel (168–189 dan 137–141) berasal dari kombinasi skor terendah/tertinggi dengan daya
terendah/tertinggi. Kalau penguji menanyakan satu angka, sebut **≈180 vs ≈139** dan jelaskan bahwa
keduanya titik tengah.

## Kenapa bisa berbeda padahal TDP sama

| Penjelasan | Benar? | Catatan |
|---|---|---|
| "Intel lebih efisien karena litografi lebih maju" | **sebagian** | Intel 7 (10 nm Enhanced SuperFin) dan TSMC 7 nm berada di kelas densitas yang sama; bukan pembeda utama |
| "Intel membatasi paket di 65 W" | **ya** | strategi daya: performa dipertahankan, konsumsi ditekan |
| "AMD menarik 76–77 W untuk performa lebih rendah" | **ya** | pada beban all-core, PPT 88 W tidak terpakai penuh, tetapi konsumsi tetap lebih tinggi |
| "TDP 65 W di keduanya berarti konsumsi sama" | **tidak** | label TDP/PBP adalah kelas pendinginan, bukan konsumsi nyata |

Intinya: **efisiensi = performa ÷ daya**. Kalau daya ditahan lebih rendah dengan performa yang
masih tinggi, rasio naik. Ini keputusan konfigurasi (power limit), bukan semata silikon.

> [!warning] Batas perbandingan
> Cinebench R23 hanya satu beban (all-core FP/integer campuran). Pada beban office atau idle,
> urutannya bisa berbeda: idle sistem 5600G sedikit lebih tinggi (35–37 W vs 30–35 W), tetapi
> selisihnya kecil dibanding selisih beban penuh.

## Kenapa ini penting untuk lab

PC lab tidak berjalan di beban Cinebench sepanjang hari. Yang menentukan tagihan listrik adalah
**campuran idle + beban sedang**. Karena itu angka poin/W dipakai sebagai *indikator* efisiensi
arsitektur, lalu diterjemahkan ke kWh dengan asumsi beban di [[03-anggaran-listrik]].

| Pertanyaan | Jawaban |
|---|---|
| Kalau lab hanya untuk office, apakah poin/W relevan? | ya, tetapi selisih absolutnya kecil karena daya rata-rata rendah |
| Kalau lab dipakai kompilasi/container? | sangat relevan: beban all-core lebih lama, mitigasi menambah biaya |
| Apakah CPU 125 W lebih baik? | tidak untuk beban ringan — konsumsi naik tanpa manfaat |

## Kaitkan ke bab lain

- Beban kerja: [[04-beban-kerja]] (beban lab ≠ beban benchmark)
- Mitigasi keamanan menambah daya: [[01-keamanan-hardware]]
- Terjemahan ke rupiah: [[03-anggaran-listrik]]

## Latihan

1. Berapa poin/W kalau i5-12400 dijalankan pada MTP 117 W dengan skor yang sama?
2. Kenapa rentang 168–189 lebih lebar daripada rentang AMD 137–141?
3. Apakah "TDP 65 W" boleh dipakai sebagai angka konsumsi di tabel biaya listrik?

<details>
<summary>Jawaban</summary>

1. 11.788,5 / 117 ≈ **101 poin/W**. Daya naik 79 %, efisiensi turun 44 % — inilah alasan MTP hanya
   berlaku 56 detik.
2. Karena skor CB23 Intel bervariasi lebih banyak antar-review (11.119–12.458) dibanding AMD.
   Rentang poin/W mewarisi variasi skor itu.
3. Sebaiknya tidak. Pakai daya paket terukur (65–66 W vs 76–77 W) dan sebut asumsinya. TDP hanya
   kelas pendinginan.

</details>

→ Lanjut: [[03-anggaran-listrik]]
