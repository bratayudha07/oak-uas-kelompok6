---
title: Pipeline 5 Tahap
tags:
  - oak
  - ripes
  - pipeline
aliases:
  - Pipeline 5 Tahap
  - IF ID EX MEM WB
---

# 02 · Pipeline 5 tahap

[[00-peta-bacaan|← Peta bacaan]]

## Analogi yang benar

Pipeline itu **jalur perakitan**, bukan "lima CPU paralel". Satu instruksi tetap butuh lima
tahap; yang bertambah adalah **jumlah instruksi yang sedang dikerjakan bersamaan**. Sementara
instruksi ke-1 menulis hasil (WB), instruksi ke-2 membaca memori (MEM), ke-3 menghitung (EX),
ke-4 mengurai (ID), dan ke-5 baru diambil (IF).

| Tahap | Nama | Yang dikerjakan | Unit yang dipakai |
|---|---|---|---|
| IF | Instruction Fetch | mengambil instruksi dari memori instruksi, menaikkan PC | PC + memori instruksi |
| ID | Instruction Decode | mengurai instruksi, membaca register, menghitung immediate | decoder + register file |
| EX | Execute | operasi ALU, hitung alamat efektif, evaluasi branch | ALU |
| MEM | Memory | baca/tulis data memori (hanya `lw`/`sw`) | memori data |
| WB | Write Back | menulis hasil ke register file | register file |

Antar tahap ada **register pipeline** (IF/ID, ID/EX, EX/MEM, MEM/WB). Fungsinya menyimpan
hasil setengah jadi supaya tahap berikutnya bisa bekerja di siklus yang sama.

## Kenapa 10 instruksi = 14 siklus

Rumus untuk pipeline *k* tahap tanpa stall:

```
siklus = n + (k − 1)
```

- `n` = jumlah instruksi
- `k` = jumlah tahap (5)
- `k − 1` = 4 siklus "isi" saat pipeline belum penuh, dan 4 siklus "kosong" di akhir

Untuk program kita (`n = 10`):

```
10 + 4 = 14 siklus ideal
```

Angka 14 ini penting: ia adalah **titik pembanding**. Setiap siklus di atas 14 punya nama dan
penyebab. Di laporan: 14 + 1 (load-use) + 2 (`ecall`) = **17**.

> [!tip] Cara cepat memeriksa
> Instruksi terakhir (`ecall`) selesai WB di siklus 16. Karena siklus dimulai dari 0, jumlah
> siklusnya 17. Kalau hitunganmu menghasilkan 18, kamu menghitung kolom, bukan siklus.

## Throughput naik, latency tidak

| | Tanpa pipeline | Pipeline 5 tahap |
|---|---|---|
| Waktu satu instruksi (latency) | 1 siklus "panjang" | 5 siklus pendek |
| Instruksi selesai per siklus | 1 per 5 siklus | 1 per siklus (saat penuh) |

Yang naik adalah **throughput** (instruksi per detik), bukan kecepatan satu instruksi. Karena
itu pipeline hanya berguna kalau ada banyak instruksi independen — lihat
[[07-skenario-pendukung]] untuk buktinya (uji ILP).

## CPI dan IPC

```
CPI = siklus / instruksi retire          IPC = 1 / CPI
```

| Run | Siklus | Instruksi | CPI | IPC |
|---|---|---|---|---|
| Ideal (tanpa stall) | 14 | 10 | 1,40 | 0,71 |
| `RV32_5S` (nyata) | 17 | 10 | **1,70** | 0,59 |
| `RV32_5S_NO_FW` | 28 | 10 | 2,80 | 0,36 |
| `RV32_5S_NO_HZ` (salah) | 10 | 6 | 1,67 | 0,60 |

> [!warning] Jangan membandingkan CPI dua model kalau instruksi retire-nya beda
> `NO_HZ` punya CPI 1,67 — lebih kecil dari 1,70 — tetapi **hanya 6 instruksi yang selesai**
> karena simulasinya berhenti di tengah. CPI yang bagus dari program yang tidak selesai bukan
> prestasi. Selalu lihat kolom "instruksi retire" bersamanya.

## Tiga jenis hazard

| Jenis | Penyebab | Contoh di program kita | Ditangani oleh |
|---|---|---|---|
| **Struktural** | dua instruksi berebut satu unit | tidak ada (memori instruksi & data terpisah) | — |
| **Data (RAW)** | instruksi butuh nilai yang belum ditulis instruksi sebelumnya | `lw t2` → `add ... t2` | forwarding + hazard unit |
| **Kontrol** | keputusan branch belum selesai saat instruksi berikut diambil | tidak dipakai sebagai bukti | prediksi/penalti branch |

Catatan ini fokus pada **data hazard**, karena itulah yang diminta brief dan yang bisa
dibuktikan dengan angka.

![[pipeline-hazard.svg]]

> [!note] Gambar di atas
> Timeline yang sama dengan isi `sim/reports/hazard_loaduse.RV32_5S.txt`, dirender oleh
> `sim/make_pipeline_svg.py`. Sel `-` adalah siklus di mana instruksi itu tidak maju.
> Cara membacanya baris per baris ada di [[05-membaca-grid-pipeline]].

## Latihan cepat

1. Kalau programnya 100 instruksi (bukan 10), berapa siklus idealnya?
2. Model `RV32_6S_DUAL` punya 6 tahap. Untuk 10 instruksi tanpa stall, berapa siklus idealnya?
   Bandingkan dengan hasil nyatanya di tabel (18) — apa artinya?

<details>
<summary>Jawaban</summary>

1. `100 + 4 = 104`. Perhatikan: tambahan 90 instruksi hanya menambah 90 siklus, bukan 450.
   Itulah keuntungan pipeline.
2. `10 + 5 = 15`. Hasil nyatanya 18 karena rantai dependen tidak bisa di-*dual-issue* dan ada
   biaya tambahan tahap; artinya dual-issue tidak menolong kode berantai
   (lihat [[07-skenario-pendukung]]).

</details>

→ Lanjut: [[03-hazard-dan-forwarding]]
