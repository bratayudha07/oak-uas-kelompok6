---
title: Glosarium
tags:
  - oak
  - ripes
  - referensi
aliases:
  - Glosarium Ripes
---

# 09 · Glosarium

[[00-peta-bacaan|← Peta bacaan]]

| Istilah | Arti singkat | Dibahas di |
|---|---|---|
| **ISA** | kontrak instruksi yang dilihat program (RISC-V RV32I, x86-64) | [[01-isa-vs-mikroarsitektur]] |
| **Mikroarsitektur** | cara ISA diwujudkan: pipeline, forwarding, cache | [[01-isa-vs-mikroarsitektur]] |
| **RV32I** | varian RISC-V 32-bit, instruksi dasar, 32 register | [[01-isa-vs-mikroarsitektur]] |
| **ABI name** | nama lain register (`t0` = `x5`, `a7` = `x17`) | [[01-isa-vs-mikroarsitektur]] |
| **Pseudo-instruction** | instruksi assembly yang dipecah jadi beberapa instruksi mesin (`la`, `li`, `nop`) | [[01-isa-vs-mikroarsitektur]] |
| **Pipeline** | teknik mengerjakan beberapa instruksi bersamaan di tahap berbeda | [[02-pipeline-5-tahap]] |
| **IF/ID/EX/MEM/WB** | lima tahap: fetch, decode, execute, memory, write back | [[02-pipeline-5-tahap]] |
| **Pipeline register** | penyimpan antar tahap (IF/ID, ID/EX, EX/MEM, MEM/WB) | [[02-pipeline-5-tahap]] |
| **Bubble** | gelembung: slot yang sengaja dikosongkan saat stall | [[03-hazard-dan-forwarding]] |
| **Stall** | penahanan pipeline selama satu atau beberapa siklus | [[03-hazard-dan-forwarding]] |
| **Hazard** | kondisi yang membuat instruksi berikutnya tidak bisa jalan | [[02-pipeline-5-tahap]] |
| **Data hazard (RAW)** | baca setelah tulis: butuh nilai yang belum ditulis | [[03-hazard-dan-forwarding]] |
| **Load-use hazard** | bentuk khusus data hazard: `lw` langsung dipakai instruksi berikut | [[03-hazard-dan-forwarding]] |
| **Forwarding / bypassing** | meneruskan hasil dari tahap belakang ke masukan ALU | [[03-hazard-dan-forwarding]] |
| **Hazard unit** | rangkaian pendeteksi hazard; membekukan front-end dan menyuntik gelembung | [[03-hazard-dan-forwarding]] |
| **Interlock** | mekanisme menahan instruksi sampai datanya siap | [[03-hazard-dan-forwarding]] |
| **Front-end** | bagian pipeline yang mengambil dan mengurai instruksi (PC, IF/ID, ID) | [[05-membaca-grid-pipeline]] |
| **CPI** | clock per instruction = siklus ÷ instruksi retire | [[02-pipeline-5-tahap]] |
| **IPC** | instruksi per clock = 1 / CPI | [[02-pipeline-5-tahap]] |
| **Retired** | instruksi yang benar-benar selesai (sampai WB) | [[04-eksperimen-hazard]] |
| **Ideal cycles** | `n + (k − 1)`: waktu minimum pipeline tanpa stall | [[02-pipeline-5-tahap]] |
| **Dual-issue** | dua instruksi diambil/dijalankan per siklus | [[07-skenario-pendukung]] |
| **ILP** | instruction-level parallelism: banyak instruksi independen | [[07-skenario-pendukung]] |
| **Superscalar** | CPU yang bisa menerbitkan lebih dari satu instruksi per siklus | [[07-skenario-pendukung]] |
| **Out-of-order** | eksekusi tidak berurutan program untuk mencari ILP | [[07-skenario-pendukung]] |
| **Direct-mapped** | cache 1-way: satu blok per set | [[07-skenario-pendukung]] |
| **Set associative** | cache n-way: n blok per set | [[07-skenario-pendukung]] |
| **Conflict miss** | miss karena dua alamat jatuh ke set yang sama | [[07-skenario-pendukung]] |
| **Hit rate** | persentase akses yang ditemukan di cache | [[07-skenario-pendukung]] |
| **AMAT** | average memory access time: waktu rata-rata satu akses memori | [[07-skenario-pendukung]] |
| **Page fault** | halaman yang diminta belum ada di memori fisik | [[07-skenario-pendukung]] |
| **FIFO / LRU** | kebijakan penggantian halaman: yang paling lama masuk / paling lama tak dipakai | [[07-skenario-pendukung]] |
| **Anomali Belady** | fenomena FIFO: menambah frame justru menambah fault | [[07-skenario-pendukung]] |
| **Syscall** | permintaan layanan ke sistem (di Ripes: `ecall`, nomor di `a7`) | [[06-kegagalan-senyap]] |
| **Gagal senyap** | kesalahan yang tidak memunculkan error, hanya data salah | [[06-kegagalan-senyap]] |
| **Trace** | deret alamat/akses yang dipakai untuk menguji cache atau halaman | [[07-skenario-pendukung]] |

## Simbol di laporan

| Simbol | Arti |
|---|---|
| `-` pada grid pipeline | instruksi tidak maju pada siklus itu |
| `x28` / `t3` | register nomor 28, nama ABI `t3` |
| `0x...` | bilangan heksadesimal |
| `PCIe 4.0 x4` | jalur PCIe generasi 4 dengan 4 lane |
| `DMI 4.0 x4` | jalur CPU–chipset Intel, setara PCIe 4.0 x4 |

## Berkas sumber yang sering dirujuk

| Berkas | Isi |
|---|---|
| `sim/asm/hazard_loaduse.S` | program bukti load-use hazard |
| `sim/reports/hazard_loaduse.RV32_5S.txt` | grid + register run yang benar |
| `sim/reports/hazard_loaduse.RV32_5S_NO_HZ.txt` | run yang salah (bukti kegagalan senyap) |
| `sim/reports/summary.csv` | semua angka siklus/CPI/IPC dari 24 run |
| `evidence/lab/*.png` | tangkapan antarmuka Ripes |
| `docs/diagram/pipeline-hazard.svg` | timeline hasil render data Ripes |

---

[[00-peta-bacaan|← Kembali ke peta bacaan]]
