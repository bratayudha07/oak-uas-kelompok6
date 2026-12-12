---
title: FIFO vs LRU
tags:
  - oak
  - memori
  - paging
aliases:
  - FIFO vs LRU
  - Page Replacement
bab: 3
---

# 3.4 · Virtual memory: FIFO vs LRU

[[00-peta-laporan|← Peta laporan]] · Bab 3 · Hierarki memori

![[lru-fifo.svg]]

> [!note] Catatan penting
> Ini **bukan** simulasi Ripes. Ripes tidak punya model page replacement. Perhitungan dilakukan
> skrip deterministik `sim/analyze.py` (Python) dan versi berformulanya ada di workbook lembar
> `3-FIFO-LRU`, sehingga bisa dibuka di Google Sheets.

## Tiga trace yang dipakai

Halaman 4 KiB, memori fisik 4 frame (kecuali uji Belady yang juga memakai 3 frame).

| Trace | Isi | Mewakili |
|---|---|---|
| Hot-cold | `1 2 3 4 1 2 3 5 1 2 3 6 1 2 3 7 1 2 3 8` | halaman 1–3 = tab e-learning, editor, shell (hot); 4–8 = streaming proses latar |
| Belady anomaly | `1 2 3 4 1 2 5 1 2 3 4 5` | pola klasik untuk memunculkan anomali FIFO |
| Sequential scan | `2 4 6 … 24` | 12 halaman unik, tanpa reuse sama sekali |

## Hasil

| Trace | Frame | FIFO | LRU | Catatan |
|---|---|---|---|---|
| Hot-cold (20 ref) | 4 | **14** fault (hit 30 %) | **8** fault (hit 60 %) | LRU hemat 6 fault (−43 %) |
| Belady (12 ref) | 3 | 9 | **10** | pada 3 frame LRU justru sedikit lebih buruk |
| Belady (12 ref) | 4 | **10** | **8** | FIFO memburuk saat frame ditambah |
| Sequential scan (12) | 4 | 12 | 12 | tanpa reuse, keduanya sama |

## Jejak FIFO pada trace hot-cold (kenapa 14)

FIFO membuang halaman yang **paling awal masuk**, bukan yang paling jarang dipakai. Isi frame
setelah setiap referensi (kiri = paling awal masuk / paling lama tak dipakai):

| Ref | FIFO (frame setelah akses) | FIFO | LRU (frame setelah akses) | LRU |
|---|---|---|---|---|
| 1 | [1] | fault | [1] | fault |
| 2 | [1 2] | fault | [1 2] | fault |
| 3 | [1 2 3] | fault | [1 2 3] | fault |
| 4 | [1 2 3 4] | fault | [1 2 3 4] | fault |
| 5 | [1 2 3 4] | hit | [2 3 4 1] | hit |
| 6 | [1 2 3 4] | hit | [3 4 1 2] | hit |
| 7 | [1 2 3 4] | hit | [4 1 2 3] | hit |
| 8 | [2 3 4 5] | fault | [1 2 3 5] | fault |
| 9 | [3 4 5 1] | fault | [2 3 5 1] | hit |
| 10 | [4 5 1 2] | fault | [3 5 1 2] | hit |
| 11 | [5 1 2 3] | fault | [5 1 2 3] | hit |
| 12 | [1 2 3 6] | fault | [1 2 3 6] | fault |
| 13 | [1 2 3 6] | hit | [2 3 6 1] | hit |
| 14 | [1 2 3 6] | hit | [3 6 1 2] | hit |
| 15 | [1 2 3 6] | hit | [6 1 2 3] | hit |
| 16 | [2 3 6 7] | fault | [1 2 3 7] | fault |
| 17 | [3 6 7 1] | fault | [2 3 7 1] | hit |
| 18 | [6 7 1 2] | fault | [3 7 1 2] | hit |
| 19 | [7 1 2 3] | fault | [7 1 2 3] | hit |
| 20 | [1 2 3 8] | fault | [1 2 3 8] | fault |
| **total** | | **14** | | **8** |

Perhatikan: pada referensi ke-9 sampai 11, halaman hot 1–3 **telah dibuang** oleh streaming,
padahal baru saja dipakai. Total 14 fault. LRU me-refresh posisi setiap hit, sehingga 1–3 selalu
bertahan dan hanya 8 fault.

## Anomali Belady: FIFO bisa memburuk saat memori ditambah

| Frame | FIFO | LRU |
|---|---|---|
| 3 | 9 fault | 10 fault |
| 4 | **10 fault** | 8 fault |

Menambah frame dari 3 ke 4 membuat FIFO **lebih buruk** (9 → 10). Ini tidak mungkin terjadi pada
LRU (10 → 8). Sebabnya: dengan satu frame ekstra, FIFO menyimpan satu halaman yang lebih lama,
sehingga urutan pembuangannya bergeser dan justru menghapus halaman yang akan segera dipakai.

> [!important] Kalimat yang tepat untuk sidang
> "LRU tidak 'selalu lebih baik'. Ia lebih baik **bila ada lokalitas temporal**. Pada trace
> streaming murni keduanya identik 12 fault; pada 3 frame LRU bahkan kalah 10 vs 9. Yang membuat
> LRU menang di beban lab adalah pola hot-cold: tiga halaman yang dipakai terus-menerus."

## Dari fault menjadi waktu: EMAT

```
EMAT = (1 − p)·AMAT + p · biaya layanan page fault
```

`p` = fault rate, AMAT = 1,28 ns (skenario A i5-12400), biaya layanan = **100 µs** (NVMe acak
4 KiB + penanganan kernel, asumsi konservatif).

| Trace / algoritma | p | EMAT |
|---|---|---|
| Hot-cold · FIFO | 0,70 | 70.000 ns |
| Hot-cold · LRU | 0,40 | 40.001 ns |
| Belady 4 frame · FIFO | 0,83 | 83.334 ns |
| Belady 4 frame · LRU | 0,67 | 66.667 ns |

Contoh hitung hot-cold FIFO:

```
EMAT = 0,30 × 1,28 + 0,70 × 100.000
     = 0,384 + 70.000
     ≈ 70.000 ns = 70 µs
```

Perhatikan: suku AMAT (0,384 ns) praktis tidak terlihat. **Page fault mendominasi 5 orde
besaran.** Itulah alasan kebijakan penggantian halaman jauh lebih penting daripada memilih L1
48 KB vs 32 KB.

## Asumsi yang bisa diganti

| Asumsi | Nilai dipakai | Kalau diganti |
|---|---|---|
| Ukuran halaman | 4 KiB | halaman lebih besar → fault lebih sedikit, biaya per fault lebih besar |
| Biaya page-in | 100 µs | angka ini yang menggeser EMAT; strukturnya tetap |
| Jumlah frame | 4 | menambah frame menurunkan `p`, kecuali FIFO bisa anomali |

Kalau lab punya angka `iostat`/`perf` sendiri, ganti 100 µs dan seluruh tabel EMAT berubah —
tanpa mengubah algoritma FIFO/LRU maupun trace.

## Latihan

1. Kenapa pada trace sequential scan FIFO dan LRU sama-sama 12 fault?
2. Kalau halaman 1–3 adalah tab yang aktif dipakai, algoritma mana yang kamu pilih, dan kenapa?
3. Berapa EMAT hot-cold FIFO bila biaya page-in 50 µs, bukan 100 µs?

<details>
<summary>Jawaban</summary>

1. Setiap halaman hanya disentuh sekali, jadi tidak ada halaman yang bisa dipertahankan. Setiap
   referensi pasti fault, apa pun kebijakannya.
2. LRU, karena ada lokalitas temporal: halaman hot terus di-refresh sehingga tidak pernah menjadi
   korban, sedangkan FIFO membuangnya justru karena paling lama berada di memori.
3. 0,30 × 1,28 + 0,70 × 50.000 = 0,384 + 35.000 ≈ **35.000 ns**.

</details>

→ Lanjut: [[01-bandwidth]]
