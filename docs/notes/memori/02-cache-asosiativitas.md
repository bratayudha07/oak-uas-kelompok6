---
title: Cache dan Asosiativitas
tags:
  - oak
  - memori
  - cache
aliases:
  - Eksperimen Cache
  - Conflict Miss
bab: 3
---

# 3.2 · Eksperimen cache: kenapa 0 % hit

[[00-peta-laporan|← Peta laporan]] · Bab 3 · Hierarki memori

![[cache-mapping.svg]]

## Setup: satu cache, dua program

Keduanya dijalankan pada cache L1 data yang **sama**: 32 entri × 4 word = **512 byte**, block
16 byte. Tiga konfigurasi: direct-mapped (1-way), 2-way set associative, fully associative.

| Program | Pola akses | Akses L1d total |
|---|---|---|
| `cache_stream.S` | 64 word berurutan + 1 `sw` | 65 |
| `cache_conflict.S` | dua array 16 word, 512 B terpisah, akses bergantian + 1 `sw` | 33 |

`sw` ikut dihitung karena ia juga akses L1 data — ini sering terlewat saat orang menghitung manual.

## Aritmetika pemetaan (bagian yang harus bisa kamu turunkan)

Cache 512 B dengan block 16 B:

```
jumlah blok = 512 / 16 = 32 blok
direct-mapped  -> 32 set, index = (alamat / 16) mod 32
2-way          -> 16 set, 2 blok per set
```

Kedua array di `cache_conflict.S` dipisahkan `.zero 448` sehingga array `b` berada **512 byte**
setelah `a`. Maka:

```
selisih blok = 512 / 16 = 32 blok
32 mod 32   = 0   -> index sama
```

Dua alamat berbeda, **satu set yang sama**. Pada direct-mapped hanya satu blok bisa menempati set
itu, jadi setiap akses `b[i]` membuang `a[i]` dan sebaliknya — **setiap akses miss**.

## Hasil

| Program | Asosiativitas | Akses | Hit | Miss | Hit rate | Cycles |
|---|---|---|---|---|---|---|
| `cache_stream` | 1-way | 65 | 48 | 17 | 73,85 % | 526 |
| `cache_stream` | 2-way | 65 | 48 | 17 | 73,85 % | 526 |
| `cache_stream` | fully assoc | 65 | 48 | 17 | 73,85 % | 526 |
| `cache_conflict` | 1-way | 33 | 0 | 33 | **0 %** | 192 |
| `cache_conflict` | 2-way | 33 | 24 | 9 | **72,73 %** | 192 |
| `cache_conflict` | fully assoc | 33 | 24 | 9 | **72,73 %** | 192 |

Turunan angkanya:

- **stream, 17 miss** = 16 blok wajib (compulsory, 64 word / 4 word per blok) + 1 `sw` ke alamat
  `result`. Sisanya 48 hit.
- **conflict 2-way, 9 miss** = 8 blok wajib (4 blok array `a` + 4 blok array `b`) + 1 `sw`.
  Sisanya 24 hit.
- **conflict 1-way, 33 miss** = semuanya, karena tiap akses membuang blok pasangannya.

> [!important] Inti temuannya
> Total data kedua array hanya **128 byte**, jauh di bawah kapasitas cache 512 byte. Tetap 0 % hit.
> Jadi ini **bukan** masalah kapasitas, melainkan **pemetaan** (conflict miss).

## Kenapa 2-way langsung menyelesaikan

Dengan 2-way, set yang sama boleh menampung dua blok. `a[i]` dan `b[i]` yang bertabrakan bisa
tinggal bersama, sehingga setelah pemanasan semua akses berikutnya hit. Fully associative memberi
hasil identik — masuk akal, karena masalahnya hanya dua alamat yang bertabrakan, bukan lebih.

## Jebakan metodologis: cycles identik

> [!warning] Ripes tidak membebankan latensi cache ke siklus
> `cache_stream` tetap **526 siklus** dan `cache_conflict` tetap **192 siklus** di ketiga
> asosiativitas. Jangan pernah menulis "2-way mempercepat dari 192 ke …" — di Ripes tidak ada
> perubahan siklus sama sekali.
>
> Yang berubah hanya **hit rate**. Hit rate itu masuk ke rumus AMAT di [[03-amat]] bersama latensi
> dari literatur, dan di situlah percepatannya muncul (6,17 → 2,38 ns).

Ini juga alasan `cache_stream` disertakan: sebagai **kontrol**. Kalau pola aksesnya berurutan,
ketiga asosiativitas identik — jadi perbedaan pada `cache_conflict` memang disebabkan pemetaan,
bukan kebetulan atau noise.

## Mitigasi di dunia nyata

| Teknik | Yang diperbaiki | Contoh |
|---|---|---|
| Padding array | menghindari jarak kelipatan 512 B / ukuran set | `float a[16][17]` bukan `[16][16]` |
| Loop blocking / tiling | membuat working set per iterasi muat cache | matriks 512×512 diproses per blok 32×32 |
| Asosiativitas lebih tinggi | menoleransi tabrakan | L1 12-way, L2 16-way |
| Prefetch / akses berurutan | memanfaatkan spatial locality | traversal baris, bukan kolom |

Pesan untuk pengadaan: membeli CPU dengan cache lebih besar **tidak** menyelesaikan pola akses
yang buruk. Di kasus ini, mengubah layout data lebih murah dan lebih efektif.

## Cara mereproduksi

```bash
ripes --mode cli --src "$PWD/sim/asm/cache_conflict.S" -t asm --proc RV32_5S \
      --cache-preset "32-entry 4-word direct-mapped" --json --all --timeout 20000 \
      --output "$PWD/sim/reports/cache_conflict.dm.json"
```

Ganti preset ke `"32-entry 4-word 2-way set associative"` atau
`"32-entry 4-word fully associative"`. Nama preset harus **persis** seperti itu; nama lain
membuat Ripes mencetak bantuan dan keluar. Simulasi cache selalu berakhir `double free` (exit 134)
**setelah** laporan ditulis — periksa berkasnya, bukan kode keluarnya.

## Latihan

1. Kenapa total akses `cache_conflict` 33, bukan 32?
2. Kalau jarak kedua array diubah menjadi 256 B, apakah direct-mapped masih 0 % hit?
3. Kalau asosiativitas dinaikkan ke 4-way, apakah hit rate bisa melebihi 72,73 %?

<details>
<summary>Jawaban</summary>

1. Karena 16 iterasi × 2 `lw` = 32 akses data, ditambah satu `sw` hasil ke `result` = 33.
2. Tidak. Jarak 256 B = 16 blok; `16 mod 32 = 16`, jadi array `b` menempati set berbeda dan tidak
   lagi membuang `a`. Keduanya muat berdampingan.
3. Tidak untuk pola ini. Miss yang tersisa hanyalah 8 blok wajib + 1 `sw` — semuanya compulsory,
   bukan conflict. Asosiativitas hanya menghapus conflict miss.

</details>

→ Lanjut: [[03-amat]]
