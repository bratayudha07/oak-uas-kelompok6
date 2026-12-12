---
title: iGPU dan Akselerator AI
tags:
  - oak
  - bus
  - ai
  - igpu
aliases:
  - iGPU dan AI
  - Token per Detik
bab: 4
---

# 4.3 · iGPU sebagai akselerator heterogen

[[00-peta-laporan|← Peta laporan]] · Bab 4 · BUS & I/O

## Situasinya

Kedua sistem **tidak punya NPU** dan tidak punya VRAM. Satu-satunya akselerator adalah iGPU yang
memakai DRAM yang sama dengan CPU (*Unified Memory Architecture*). Ini membatasi apa yang masuk
akal dijalankan di PC lab.

## Throughput FP32 teoretis

```
UHD 730  : 24 EU × 8 lane × 2 FLOP × 1,45 GHz ≈   557 GFLOPS
Vega 7   : 448 SP × 2 FLOP × 1,9 GHz          ≈ 1.702 GFLOPS
rasio                                          ≈ 3,1×
```

- `2 FLOP` per lane per clock = satu FMA (fused multiply-add) menghitung 2 operasi.
- 24 EU × 8 lane = 192 jalur FP32 untuk UHD 730.
- Vega 7 punya 7 CU × 64 SP = 448 shader.

> [!note] Kenapa 1,45 GHz, bukan 1,3 GHz
> Clock dinamis maksimum UHD 730 menurut Intel ARK adalah **1,45 GHz**. Memakai angka lain membuat
> perbandingan meleset: dengan 1,3 GHz hasilnya 498 GFLOPS dan rasio Vega jadi 3,4× — bukan 3,1×.

## Tapi TFLOPS menyesatkan untuk inferensi

Dekode LLM bersifat **memory-bound**: untuk menghasilkan **satu** token, model harus membaca
**seluruh** bobotnya. Jadi batas atas laju dekode ditentukan bandwidth memori, bukan GFLOPS:

```
token/detik ≤ bandwidth memori ÷ ukuran bobot
```

| Model | Presisi | Ukuran bobot | Batas teoretis |
|---|---|---|---|
| 3 miliar parameter | INT8 (1 B/param) | 3 GB | **≈17 token/s** |
| 7 miliar parameter | INT8 | 7 GB | **≈7,3 token/s** |
| 7 miliar parameter | FP16 (2 B/param) | 14 GB | **≈3,7 token/s** |

Hitung: `51,2 GB/s ÷ 3 GB = 17,07`. `51,2 ÷ 7 = 7,31`. `51,2 ÷ 14 = 3,66`.

## Konsekuensi yang harus kamu ucapkan

1. **iGPU tidak menambah bandwidth.** Karena UMA, memindahkan inferensi dari CPU ke iGPU hanya
   menambah ALU, bukan jalur data. Untuk model kecil, CPU dengan AVX2 sering setara.
2. **INT8 memberi percepatan ≈2×** dibanding FP16 murni — bukan karena ALU lebih cepat, tetapi
   karena bobot yang dibaca separuh.
3. **PC lab tanpa NPU/VRAM tidak layak untuk model >7 miliar parameter.** Bahkan 7B hanya ~7
   token/s secara teoretis, dan itu batas atas: overhead, KV-cache, dan bandwidth yang dipakai
   bersama membuat angka nyata lebih rendah.
4. **Vega 7 unggul 3,1× di FP32** tetapi keunggulan itu tidak otomatis terasa pada inferensi,
   karena keduanya terikat 51,2 GB/s.

> [!important] Kalimat untuk sidang
> "Untuk AI lokal, yang menentukan bukan TFLOPS melainkan berapa GB bobot yang harus dibaca per
> token. Dengan 51,2 GB/s, model 3B INT8 maksimal sekitar 17 token/detik — dan iGPU tidak
> mengubah angka itu karena memakai DRAM yang sama."

## Perangkat lunak yang tersedia

| Stack | Platform | Catatan |
|---|---|---|
| OpenVINO | Intel (CPU + iGPU) | optimasi untuk UHD 730, mendukung INT8 |
| ONNX Runtime / DirectML | keduanya | jalur netral, dukungan GPU via DirectML |
| llama.cpp | CPU + iGPU (backend terbatas) | populer untuk model GGUF terkuantisasi |

## Hubungan ke bab lain

| Konsep | Muncul di |
|---|---|
| Bandwidth DDR4 51,20 GB/s | [[01-bandwidth]] |
| UMA: iGPU berbagi DRAM dengan CPU | [[03-diagram-blok]] |
| Working set & RAM 16 GB | [[04-beban-kerja]] |
| Daya: iGPU menambah beban paket | [[02-perf-per-watt]] |

## Latihan

1. Kenapa Model 7B FP16 hanya ~3,7 token/s padahal GFLOPS iGPU 557?
2. Kalau RAM diganti DDR5-4800 (76,8 GB/s), berapa batas token/s model 3B INT8?
3. Apakah menambah GPU diskrit 8 GB menyelesaikan masalah? (Jawab dari sisi bandwidth, bukan harga.)

<details>
<summary>Jawaban</summary>

1. Karena inferensi dekode tidak dibatasi ALU. Setiap token butuh membaca 14 GB bobot; dengan
   51,2 GB/s itu minimal 0,27 detik per token ≈ 3,7 token/s. GFLOPS besar tidak menolong.
2. `76,8 ÷ 3 = 25,6 token/s` — naik 50 % seiring bandwidth, bukan seiring GFLOPS.
3. Ya, dari sisi bandwidth: VRAM GPU punya jalur sendiri (ratusan GB/s), sehingga bobot tidak
   lagi dibaca dari DRAM sistem. Tetapi biaya dan daya naik — dan untuk PC lab itu biasanya tidak
   sepadan.

</details>

→ Lanjut: [[01-keamanan-hardware]]
