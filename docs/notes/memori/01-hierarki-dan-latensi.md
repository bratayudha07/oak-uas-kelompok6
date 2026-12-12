---
title: Hierarki dan Latensi Memori
tags:
  - oak
  - memori
  - latensi
aliases:
  - Hierarki Memori
  - Latensi L1 L2 L3
bab: 3
---

# 3.1 · Hierarki memori dan latensi

[[00-peta-laporan|← Peta laporan]] · Bab 3 · Hierarki memori

![[hierarki-memori.svg]]

> [!note] Gambar 6 laporan
> Kapasitas dari datasheet vendor; latensi (ns dan siklus) dari pengukuran *pointer-chasing*
> Chips and Cheese [6]. Panel kanan merangkum AMAT yang dihitung di [[03-amat]].

## Angka mentahnya

| Tingkat | i5-12400 (Golden Cove) | Ryzen 5 5600G (Zen 3) |
|---|---|---|
| L1 data | 48 KB · 12-way · **5 siklus** | 32 KB · 8-way · **4 siklus** |
| L2 per core | 1,25 MB · **15 siklus** | 512 KB · **12 siklus** |
| L3 shared | 18 MB · **74 siklus** | 16 MB · **54 siklus** |
| DRAM | ~**471 siklus** | ~**406 siklus** |
| Clock acuan pengukuran | ~5,2 GHz | ~5,05 GHz |

Dikonversi ke nanodetik (dipakai rumus AMAT):

| Tingkat | i5 (ns) | 5600G (ns) |
|---|---|---|
| L1 | 0,96 | 0,79 |
| L2 | 2,88 | 2,38 |
| L3 | 14,23 | 10,69 |
| DRAM | 90,58 | 80,40 |

Perhatikan: angka siklus diukur pada clock boost referensi (~5,2 GHz), **bukan** 4,4 GHz milik
i5-12400. Karena itu laporan memakai ns sebagai satuan dasar — supaya kedua CPU sebanding tanpa
terikat clock, lalu mengonversi ke siklus 4,4 GHz hanya untuk intuisi.

## Tiga hal yang tidak intuitif

### 1. L1 Intel lebih besar tetapi lebih lambat

48 KB / 12-way (5 siklus) vs 32 KB / 8-way (4 siklus). Asosiativitas lebih tinggi berarti lebih
banyak tag yang harus dibandingkan dan jalur kritis lebih panjang. Jadi "L1 50 % lebih besar"
bukan otomatis menang; ia menang di hit rate, kalah satu siklus di latensi.

### 2. L2 Intel 2,5× lebih besar dengan tambahan 3 siklus

1,25 MB vs 512 KB. Ini strategi sadar: **L3 Golden Cove lambat (74 siklus)**, jadi Intel menutupinya
dengan L2 besar. Untuk PC lab, artinya working set hingga ±1 MB per core berjalan nyaris tanpa
penalti.

### 3. L3 Intel justru lebih lambat 37 %

74 vs 54 siklus. Penyebabnya struktural: L3 Golden Cove melayani satu ring bus yang juga
menghubungkan cluster E-core dan iGPU. Pada i5-12400 (tanpa E-core) tetap ada biaya topologi
tersebut. Zen 3 dengan satu CCX 8 core punya L3 yang lebih "dekat".

> [!important] Kalimat untuk sidang
> "Kedua CPU memakai strategi berbeda: Intel L2 besar untuk menutupi L3 lambat, AMD L3 lebih cepat
> dengan L2 kecil. Yang menentukan bagi lab adalah working set — dan working set lab jauh di atas
> keduanya."

## Kenapa latensi, bukan kapasitas, yang jadi variabel AMAT

AMAT bukan "ukuran cache", melainkan **rata-rata waktu tempuh satu akses**:

```
AMAT = tL1 + m1·(tL2 + m2·(tL3 + m3·tDRAM))
```

- `tL1..tDRAM` = latensi tiap tingkat (tabel ns di atas)
- `m1..m3` = miss rate tingkat 1..3

Karena itu CPU dengan L1 lebih lambat bisa menang AMAT kalau miss rate ke DRAM lebih kecil.
Perhitungan lengkapnya, termasuk contoh angka 6,17 ns, ada di [[03-amat]].

## Kaitan ke eksperimen cache

Eksperimen Ripes memakai cache L1 data **512 B** — jauh lebih kecil dari L1 nyata. Itu disengaja:
tujuannya bukan meniru 48 KB, melainkan **memperbesar** efek pemetaan alamat sehingga conflict
miss muncul dalam 33 akses. Skala kecil = fenomena terlihat. Lihat [[02-cache-asosiativitas]].

## Latihan

1. Kenapa laporan memakai ns, bukan siklus, sebagai satuan AMAT?
2. Kalau L1 Intel 5 siklus dan Zen 3 4 siklus, kenapa AMAT skenario A Intel (1,28 ns) justru lebih
   besar dari AMD (1,05 ns) tetapi selisihnya kecil?
3. Berapa rasio latensi DRAM terhadap L1 pada kedua CPU?

<details>
<summary>Jawaban</summary>

1. Karena clock acuan pengukuran berbeda (5,2 vs 5,05 GHz) dan CPU target punya clock lain lagi
   (4,4 GHz). Memakai ns membuat perbandingan tidak bergantung clock.
2. Karena L1 mendominasi AMAT pada beban cache-friendly (95 % hit). Selisih 1 siklus L1 hanya
   ~0,17 ns.
3. Intel 90,58 / 0,96 ≈ 94×; AMD 80,40 / 0,79 ≈ 102×. Keduanya dua orde besaran — itulah alasan
   miss ke DRAM sangat mahal.

</details>

→ Lanjut: [[02-cache-asosiativitas]]
