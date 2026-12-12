---
title: Hazard dan Forwarding
tags:
  - oak
  - ripes
  - hazard
aliases:
  - Hazard dan Forwarding
  - Load-use Hazard
---

# 03 · Hazard dan forwarding

[[00-peta-bacaan|← Peta bacaan]]

## Masalahnya dalam satu kalimat

`lw` menghasilkan data di akhir tahap **MEM**, sedangkan instruksi berikutnya butuh data itu di
awal tahap **EX**. Kalau tidak ada yang menahan, instruksi kedua membaca nilai yang **belum ada**.

## Urutan yang membuat masalah

```asm
lw   t2, 4(t0)      # muat a[1]
add  t3, t1, t2     # langsung pakai t2
```

| Siklus | 4 | 5 | 6 | 7 |
|---|---|---|---|---|
| `lw t2` | ID | EX | **MEM** (data baru muncul di akhir siklus ini) | WB |
| `add` (tanpa penanganan) | | IF | ID | **EX** — tapi butuh t2 di *awal* siklus 6 |
| `add` (dengan stall) | | IF | ID (ditahan) | **EX** — data sudah tersedia |

Karena data baru tersedia **di akhir** siklus 6 sedangkan `add` butuh di **awal** siklus 6,
selisihnya satu siklus. Itulah **satu-satunya** stall yang dibutuhkan — bukan tiga, bukan lima.
Tanpa forwarding, jarak yang sama harus ditunggu sampai hasil benar-benar ditulis di WB: dua
siklus, dan itulah yang membuat `NO_FW` menjadi 28 siklus.

> [!important] Angka yang harus kamu hafal
> Load-use hazard pada desain ini = **1 siklus stall**. Bukan 2, bukan 3. Kalau ada yang
> menjawab 3, itu model tanpa forwarding.

## Forwarding: solusi untuk 90 % kasus

Forwarding (disebut juga *bypassing*) menambahkan jalur kabel dari keluaran tahap belakang ke
masukan ALU, sehingga hasil bisa dipakai **sebelum** ditulis ke register file.

| Jalur | Dari | Ke | Kapan dipakai |
|---|---|---|---|
| EX/MEM → EX | hasil ALU instruksi sebelumnya | input ALU | `add` diikuti `sub` (ALU → ALU) |
| MEM/WB → EX | hasil load / ALU yang sudah di MEM | input ALU | instruksi setelah load, untuk kasus yang masih bisa diselamatkan |

Dengan forwarding, dua instruksi ALU berurutan **tidak butuh stall sama sekali**; hanya load-use
yang tetap butuh satu siklus, karena datanya memang belum ada sampai MEM selesai.

## Hazard unit: yang memutuskan kapan menahan

Hazard unit adalah rangkaian kombinasional yang memeriksa tiga hal setiap siklus:

1. instruksi di EX adalah **load**? (`ex_do_mem_read_en`)
2. register tujuan load sama dengan register sumber instruksi di ID? (`ex_reg_wr_idx` vs
   `id_reg1_idx`/`id_reg2_idx`)
3. ada instruksi yang akan **menulis register** di MEM atau WB?

Kalau syarat load-use terpenuhi, hazard unit:

- **membekukan** PC dan register IF/ID (tidak ada instruksi baru masuk),
- **menyuntikkan gelembung** (bubble) ke ID/EX, sehingga instruksi di belakang tidak ikut salah.

Akibat yang terlihat di grid: instruksi sesudahnya juga mendapat `-`, walau bukan dia
penyebabnya. Di program kita, `sub` mendapat `-` di siklus 6 karena front-end dibekukan —
bukan karena `sub` punya hazard sendiri (dependensinya ke `add` sudah dibereskan forwarding).

> [!note] Ini pertanyaan favorit penguji
> "Kenapa `sub` juga ada `-`?" Jawab: **stall membekukan seluruh front-end**, jadi semua
> instruksi di belakang ikut mundur satu siklus. Yang benar-benar menunggu data hanya `add`.

## Kasus khusus: `ecall`

`ecall` bukan instruksi ALU biasa. Ripes memperlakukannya sebagai instruksi yang **bergantung
pada seluruh register**, karena syscall bisa membaca register apa pun (termasuk `a7` sebagai
nomor syscall). Karena itu hazard unit menahannya sampai **tidak ada lagi penulisan register
yang tertunda** di tahap MEM dan WB.

Konsekuensinya di program kita:

| Siklus | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|
| `addi x17, x0, 10` (tulis `a7`) | EX | MEM | **WB** | | | |
| `ecall` | ID | EX (ditahan) | `-` | `-` | MEM | WB |

Saat `ecall` mencapai EX di siklus 12, `addi` masih di MEM; satu siklus kemudian masih di WB.
Dua penulisan itulah yang ditunggu → **2 siklus stall**, lalu `ecall` lanjut.

> [!tip] Bukti dari sumber
> `rv5s_hazardunit.h` (Ripes): `hasEcallHazard()` bernilai benar bila instruksi adalah ECALL
> **dan** masih ada `mem_do_reg_write` atau `wb_do_reg_write`. Komentar di sumbernya: *"We are
> implicitly dependent on all registers when performing an ECALL operation."*

Kalau `li a7, 10` diletakkan jauh sebelum `ecall` (misalnya 5 instruksi sebelumnya), stall ini
bisa menjadi 0–1 siklus. Jadi angka 2 bukan harga mati `ecall`, melainkan **jarak** antara
penulisan `a7` dan `ecall` di program ini.

## Ringkasan penanganan

| Kondisi | Stall | Hasil |
|---|---|---|
| ALU → ALU berurutan | 0 | forwarding EX/MEM → EX |
| load → ALU (load-use) | 1 | forwarding MEM/WB → EX setelah ditahan |
| `ecall` setelah tulis register | 1–2 | hazard unit menunggu MEM/WB kosong |
| tanpa forwarding | 2 per dependensi (+2 untuk `ecall`) | menunggu sampai hasil ditulis ke register file |
| tanpa hazard unit | 0 | **salah**, tanpa peringatan |

→ Lanjut: [[04-eksperimen-hazard]]
