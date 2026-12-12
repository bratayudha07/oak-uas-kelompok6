---
title: ISA vs Mikroarsitektur
tags:
  - oak
  - ripes
  - dasar
aliases:
  - ISA vs Mikroarsitektur
  - RV32I
---

# 01 · ISA vs mikroarsitektur

[[00-peta-bacaan|← Peta bacaan]]

## Dua kata yang sering tertukar

| | ISA (Instruction Set Architecture) | Mikroarsitektur |
|---|---|---|
| Artinya | **kontrak** antara program dan prosesor: instruksi apa yang ada, register apa yang terlihat, hasilnya apa | **cara** kontrak itu diwujudkan di silikon: berapa tahap pipeline, ada forwarding atau tidak, berapa cache |
| Contoh | RISC-V RV32I, x86-64 | Golden Cove (i5-12400), Zen 3 (Ryzen 5 5600G), model 5-stage di Ripes |
| Terlihat oleh programmer? | ya | tidak (kecuali lewat performa) |

Satu ISA bisa punya banyak mikroarsitektur. RV32I yang sama bisa dijalankan CPU satu siklus,
pipeline 5 tahap, atau *out-of-order* 8-wide. **Ripes memilih salah satu mikroarsitektur** dan
menjalankan instruksi RV32I di atasnya.

> [!important] Kalimat kunci untuk sidang
> "Ripes bukan simulator Intel. Ripes adalah simulator **mikroarsitektur pipeline** yang
> kebetulan memakai ISA RISC-V. Yang kami pakai adalah **mekanismenya** — hazard, stall,
> forwarding — bukan angka absolut prosesornya."

## RISC-V RV32I dalam 30 detik

- 32 register integer, `x0`–`x31`, masing-masing 32 bit.
- `x0` selalu bernilai 0 dan tidak bisa ditulis.
- Instruksi berukuran tetap 4 byte (kecuali ekstensi C), jumlahnya kecil dan ortogonal.
- Program yang kita simulasikan hanya memakai belasan instruksi: `lw`, `sw`, `add`, `sub`,
  `addi`, `auipc`, `ecall`.

Nama register punya dua sebutan: nomor (`x5`) dan nama ABI (`t0`). Assembler menerima keduanya;
Ripes menampilkan keduanya. Yang penting untuk membaca laporan:

| Nomor | Nama ABI | Di program kita |
|---|---|---|
| x5 | t0 | alamat array `arr` |
| x6 | t1 | `a[0]` = 11 |
| x7 | t2 | `a[1]` = 22 |
| x17 | a7 | nomor syscall (10 = exit) |
| x28 | t3 | hasil `add` (33 pada run yang benar) |
| x29 | t4 | hasil `sub` (22) |
| x30 | t5 | hasil `addi` (27) |

> [!warning] Jangan tertukar
> Nomor register (`x0`–`x31`) **tidak ada hubungannya** dengan nomor siklus (`0`–`16`).
> Di laporan ada 17 kolom siklus dan juga register `x17`; keduanya kebetulan berangka sama,
> tetapi berbeda Total.

## Satu instruksi assembly ≠ satu instruksi mesin

`la t0, arr` (load address) bukan instruksi RV32I. Assembler mengubahnya menjadi **dua**
instruksi:

```
auipc x5, 0x10000     # ambil alamat dasar + offset atas
addi  x5, x5, 0       # tambahkan offset bawah
```

Itu sebabnya program yang terlihat 8 baris di editor menjadi **10 instruksi** di grid pipeline,
dan itu pula yang muncul di panel *Instruction memory* pada tangkapan layar.

Contoh lain: `li a7, 10` menjadi `addi x17, x0, 10` (satu instruksi), sedangkan `nop` menjadi
`addi x0, x0, 0`.

## Apa yang Ripes TIDAK modelkan

| Tidak dimodelkan | Konsekuensi untuk laporan |
|---|---|
| Eksekusi *out-of-order* | urutan instruksi di grid = urutan program, bukan urutan penyelesaian |
| Prediksi cabang | hazard kontrol disederhanakan; kita tidak memakainya sebagai bukti |
| Latensi cache ke siklus pipeline | hit/miss dipakai untuk **AMAT**, bukan untuk menjelaskan siklus |
| ISA x86 | angka siklus membuktikan mekanisme, bukan performa i5-12400 |

> [!note] Kenapa justru bagus
> Karena semua yang tidak relevan dibuang, yang tersisa hanya mekanismenya. Itu membuat
> penjelasan di sidang jauh lebih mudah dipertahankan daripada mengutip angka benchmark.

## Latihan cepat

1. Kenapa `la t0, arr` menjadi dua instruksi, sedangkan `li a7, 10` hanya satu?
2. Kalau `x0` selalu 0, kenapa `addi x0, x0, 0` (NOP) tetap memakan slot pipeline?
3. Instruksi mana di program kita yang **tidak** menulis register? (Petunjuk: ada dua.)

<details>
<summary>Jawaban</summary>

1. `la` butuh alamat 32-bit yang dibentuk dari PC + offset; RV32I hanya punya immediate 12 bit,
   jadi dipecah menjadi `auipc` (20 bit atas) + `addi` (12 bit bawah). `li` dengan nilai 10 muat
   dalam 12 bit, cukup satu `addi`.
2. Karena pipeline tetap harus **mengalirkan** instruksi itu melewati IF/ID/EX/MEM/WB; menulis ke
   `x0` diabaikan, tetapi waktunya tetap terpakai. Itu sebabnya NOP bukan percepatan
   (lihat [[07-skenario-pendukung]]).
3. `sw` (menulis memori, bukan register) dan `ecall` (tidak menulis register tujuan).

</details>

→ Lanjut: [[02-pipeline-5-tahap]]
