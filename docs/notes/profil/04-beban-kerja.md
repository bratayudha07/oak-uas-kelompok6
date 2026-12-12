---
title: Beban Kerja
tags:
  - oak
  - profil
  - beban
aliases:
  - Beban Kerja
  - Working Set
bab: 1
---

# 1.5 · Beban kerja: kenapa cache 18 MB tidak cukup

[[00-peta-laporan|← Peta laporan]] · Bab 1 · Profil sistem

## Working set satu sesi praktikum

| Komponen | Working set (RAM) | Ditanggung oleh |
|---|---|---|
| OS + desktop + layanan latar | 1,5–2,0 GB | DRAM, page cache |
| Browser 10–15 tab | 0,8–2,0 GB | L3 (render), DRAM |
| IDE / editor + kompiler | 0,5–1,5 GB | L2/L3 (hot), DRAM (build) |
| Office suite | 0,3–0,6 GB | DRAM |
| Konferensi video | 0,4–0,8 GB | iGPU (encode), DRAM |
| **Total sesi aktif** | **3,5–6,9 GB** | |

Angka ini estimasi dari kebutuhan aplikasi desktop modern, bukan hasil profiling. Fungsinya
bukan presisi, melainkan **skala**: berapa orde besarnya dibanding cache.

## Perbandingan yang menentukan

```
L3 i5-12400 = 18 MB = 0,018 GB
Working set = 3,5–6,9 GB
Cakupan     = 18 MB / 3,5 GB ≈ 0,51 %  …  18 MB / 6,9 GB ≈ 0,26 %
```

Artinya: **99,5 % working set tidak muat di L3**. Ini bukan cacat CPU — tidak ada CPU konsumen
yang L3-nya menampung sesi multitasking penuh. Konsekuensinya:

1. Sebagian besar akses berakhir di DRAM (latensi ~90 ns pada Golden Cove).
2. Hit rate L1/L2/L3 pada beban nyata turun, dan itulah **skenario B** di perhitungan AMAT
   (hit 85 / 60 / 70 %) → 3,88 ns untuk i5 dan 3,24 ns untuk 5600G.
3. Selisih antar-CPU melebar di beban berat, karena L2/L3 5600G lebih kecil.

> [!important] Ini alasan Bab 3 tidak berhenti di "cache lebih besar lebih baik"
> Working set selalu jauh di atas cache. Yang menentukan performa adalah **pola akses** dan
> **asosiativitas**, bukan sekadar kapasitas — dibuktikan di [[02-cache-asosiativitas]].

## Harga satu page fault

Dengan asumsi page-in NVMe + penanganan kernel ≈ 100 µs:

```
satu page fault = 100.000 ns
satu akses L1    ≈ 1,28 ns (AMAT skenario A)
rasio            ≈ 78.000 ×
```

Jadi satu page fault yang terhindar setara puluhan ribu akses cache. Itu sebabnya kebijakan
penggantian halaman ([[04-fifo-lru]]) berdampak jauh lebih besar daripada memilih L1 48 KB vs
32 KB.

## Konsekuensi untuk anggaran lab

| Prioritas | Alasan |
|---|---|
| 1. RAM 16 → 32 GB | working set 3,5–6,9 GB; dua sesi atau Docker menyentuh swap |
| 2. NVMe di slot CPU-attached | menghindari berebut DMI ([[02-bottleneck-dmi]]) |
| 3. SSD SATA untuk image/cadangan | cukup 0,60 GB/s, tidak perlu Gen4 |
| 4. Lane PCIe x16 | tidak terpakai tanpa GPU diskrit |

Rekomendasi ini muncul lagi di §4.4 laporan: **RAM sebelum lane PCIe**. Menambah lane tidak
menambah satu byte pun kapasitas working set.

## Hubungan ke bab lain

| Bab | Bagaimana beban kerja masuk |
|---|---|
| 2 | kode lab didominasi instruksi dependen + akses memori → IPC lebih ditentukan out-of-order & cache daripada clock |
| 3 | skenario A/B/C/D AMAT; B mewakili beban multitasking nyata |
| 4 | imaging lab = beban I/O burst, bukan beban rata-rata |
| 5 | daya diukur pada beban all-core (Cinebench), bukan idle office |

## Latihan

1. Kalau RAM dinaikkan 16 → 32 GB, apakah hit rate cache berubah? Apakah page fault berubah?
2. Kenapa working set besar membuat keunggulan L2 1,25 MB makin terasa?
3. Berapa kali akses L1 setara dengan 10 page fault?

<details>
<summary>Jawaban</summary>

1. Hit rate cache tidak berubah (cache tetap 18 MB). Yang berubah adalah frekuensi page fault dan
   swap: dengan RAM lebih besar, halaman hot tetap di DRAM sehingga tidak ada page-in 100 µs.
2. Karena dengan working set jauh di atas L3, akses yang tidak tertangkap L3 harus dilayani L2
   lebih dulu. L2 2,5× lebih besar menangkap lebih banyak sebelum jatuh ke DRAM 90 ns.
3. 10 × 100 µs = 1 ms; 1 ms / 1,28 ns ≈ 781.000 akses L1.

</details>

→ Lanjut: [[01-hierarki-dan-latensi]]
