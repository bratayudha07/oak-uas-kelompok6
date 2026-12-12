---
title: Skenario Pendukung
tags:
  - oak
  - ripes
  - cache
  - ilp
aliases:
  - Skenario Pendukung
  - ILP
  - Cache
---

# 07 · Skenario pendukung

[[00-peta-bacaan|← Peta bacaan]]

Bab 2 tidak hanya berisi satu program. Ada empat eksperimen lain; masing-masing menguji **satu**
variabel supaya kesimpulannya tidak bercampur.

## 1. NOP bukan percepatan — `hazard_nopfix.S`

Program yang sama, ditambah satu `nop` setelah load kedua:

```asm
lw   t2, 4(t0)
nop                    # "perbaikan" manual
add  t3, t1, t2
```

| Model | Siklus | Instruksi | CPI |
|---|---|---|---|
| `RV32_5S` (tanpa NOP) | 17 | 10 | 1,70 |
| `RV32_5S` (dengan NOP) | 17 | 11 | 1,55 |
| `RV32_5S_NO_FW` (dengan NOP) | 28 | 11 | 2,55 |

Kesimpulan: NOP **tidak menghilangkan** stall, ia hanya menempati slot yang sudah ada. Perhatikan
CPI turun ke 1,55 — tetapi itu karena pembaginya (jumlah instruksi) bertambah, bukan karena
programnya lebih cepat. **Siklusnya tetap 17.**

> [!tip] Kenapa ini penting
> Ini contoh "angka yang menyesatkan bila dibaca tanpa konteks". Kalau hanya melihat CPI, NOP
> terlihat menguntungkan. Yang menentukan adalah waktu, bukan CPI sendirian.

## 2. Batas superscalar — uji ILP

Dua program, masing-masing 6 operasi ALU:

- `ilp_dependent.S`: setiap hasil dipakai instruksi berikutnya (rantai).
- `ilp_independent.S`: enam operasi yang tidak saling bergantung.

| Program | Model | Siklus | Instruksi | IPC |
|---|---|---|---|---|
| dependen | `RV32_5S` | 15 | 9 | 0,60 |
| dependen | `RV32_6S_DUAL` | 15 | 9 | 0,60 |
| independen | `RV32_5S` | 18 | 12 | 0,67 |
| independen | `RV32_6S_DUAL` | **15** | 12 | **0,80** |

Kesimpulan:

- Pada kode **berantai**, dual-issue tidak memberi apa pun (15 → 15).
- Pada kode **independen**, dual-issue memangkas 18 → 15 siklus (IPC 0,67 → 0,80, +19 %).
- Itu sebabnya CPU modern menambah *out-of-order window*: tanpa jendela yang cukup untuk
  menemukan instruksi independen, lebar issue tidak terpakai.

## 3. Cache: kapasitas bukan satu-satunya penentu

Konfigurasi yang diuji: cache L1 data 512 B (32 entri × 4 word), tiga tingkat asosiativitas.

| Program | Asosiativitas | Akses | Hit | Miss | Hit rate |
|---|---|---|---|---|---|
| `cache_stream` | 1-way / 2-way / FA | 65 | 48 | 17 | 73,85 % |
| `cache_conflict` | 1-way | 33 | 0 | 33 | **0 %** |
| `cache_conflict` | 2-way / FA | 33 | 24 | 9 | **72,73 %** |

Cara membacanya:

- `cache_stream` mengakses memori berurutan → ketiga asosiativitas sama saja. Ini **kontrol**.
- `cache_conflict` mengakses dua array 16 word yang jaraknya tepat 512 B. Pada direct-mapped,
  keduanya jatuh ke **set yang sama** dan saling membuang → 0 % hit. Pada 2-way, keduanya muat →
  72,73 %.

> [!warning] Ripes tidak membebankan latensi cache ke siklus
> Program yang sama tetap 526 siklus (stream) atau 192 siklus (conflict) di ketiga
> asosiativitas. Karena itu hit rate dipakai sebagai **masukan AMAT**, bukan untuk menjelaskan
> siklus. AMAT dihitung terpisah (6,17 → 2,38 ns) dengan latensi dari literatur/vendor.

## 4. FIFO vs LRU — bukan Ripes

Ini simulasi terpisah (skrip Python + buku kerja Google Sheets), karena Ripes tidak punya model
*page replacement*.

| Trace | FIFO | LRU |
|---|---|---|
| hot/cold (4 frame) | 14 fault | **8 fault** |
| Belady (3 → 4 frame) | 9 → **10** fault (anomali) | 10 → **8** fault |
| streaming murni | 12 | 12 |

Kesimpulan: FIFO bisa **memburuk** saat frame ditambah (anomali Belady), sedangkan LRU tidak.
Eksperimen ini masuk Bab 3, bukan Bab 2 — jangan campur saat presentasi.

## Peta cepat: eksperimen mana menjawab apa

| Pertanyaan | Eksperimen | Angka kunci |
|---|---|---|
| Apa itu hazard dan bagaimana ditangani? | `hazard_loaduse` | 17 siklus, CPI 1,70 |
| Seberapa mahal tanpa forwarding? | `hazard_loaduse` `NO_FW` | 28 siklus, CPI 2,80 |
| Apa jadinya tanpa hazard unit? | `hazard_loaduse` `NO_HZ` | 10 siklus, `x28` salah |
| Apakah NOP membantu? | `hazard_nopfix` | 17 siklus juga |
| Kapan dual-issue berguna? | `ilp_*` | 18 → 15 siklus |
| Apakah cache besar selalu lebih baik? | `cache_*` | 0 % vs 72,73 % |
| Kapan FIFO kalah dari LRU? | trace halaman | 14 vs 8 fault |

→ Lanjut: [[08-tanya-jawab]]
