---
title: Membaca Grid Pipeline
tags:
  - oak
  - ripes
  - grid
aliases:
  - Membaca Grid Pipeline
  - Timeline 17 Siklus
---

# 05 · Membaca grid 17 siklus

[[00-peta-bacaan|← Peta bacaan]]

Sumber: `sim/reports/hazard_loaduse.RV32_5S.txt`, bagian `pipeline state`.

## Anotomi grid

- **Baris** = instruksi, urut sesuai program (10 baris).
- **Kolom** = siklus clock, mulai dari **0**.
- **Isi sel** = tahap yang sedang dikerjakan instruksi itu: `IF`, `ID`, `EX`, `MEM`, `WB`.
- **`-`** = instruksi **tidak maju** pada siklus itu (stall/bubble).

![[pipeline-hazard.svg]]

## Timeline lengkap

| Instruksi | IF | ID | EX | MEM | WB |
|---|---|---|---|---|---|
| `auipc x5, 0x10000` | 0 | 1 | 2 | 3 | 4 |
| `addi x5, x5, 0` | 1 | 2 | 3 | 4 | 5 |
| `lw x6, 0(x5)` | 2 | 3 | 4 | 5 | 6 |
| `lw x7, 4(x5)` | 3 | 4 | 5 | **6** | 7 |
| `add x28, x6, x7` | 4 | 5 | **7** | 8 | 9 |
| `sub x29, x28, x6` | 5 | **7** | 8 | 9 | 10 |
| `addi x30, x29, 5` | 7 | 8 | 9 | 10 | 11 |
| `sw x30, 8(x5)` | 8 | 9 | 10 | 11 | 12 |
| `addi x17, x0, 10` | 9 | 10 | 11 | 12 | **13** |
| `ecall` | 10 | 11 | **12–14** | 15 | 16 |

> [!note] Kenapa ada sel `—` di grid Ripes tetapi tidak di tabel ini
> Tabel di atas merangkum **kapan tiap tahap berjalan**, sedangkan grid Ripes juga menandai
> siklus ketika instruksi ditahan. Dua penahanannya:
> - `add` di siklus **6** (setelah ID siklus 5) → EX baru di 7.
> - `ecall` di siklus **13–14** (setelah EX mulai di 12) → MEM baru di 15.
>
> Jadi kalau membaca grid aslinya: `add` = `IF 0…` → `ID 5` → `- 6` → `EX 7`, dan
> `ecall` = `EX 12` → `- 13` → `- 14` → `MEM 15`.

## Empat momen yang harus bisa kamu jelaskan

### 1. Siklus 4–5: `auipc` selesai, pipeline mulai terisi

Empat instruksi pertama mengalir tanpa hambatan. Kalau programnya berhenti di sini, hasilnya
persis seperti di buku teks: satu instruksi selesai tiap siklus.

### 2. Siklus 6: stall load-use (1 siklus)

- `lw x7` masuk **MEM** di siklus 6; datanya baru tersedia di akhir siklus itu.
- `add x28` butuh `x7` di **awal** EX. Tanpa penahanan, EX-nya jatuh di siklus 6 → data belum ada.
- Hazard unit menahan satu siklus: `add` EX di siklus **7**, bukan 6.

Itu **satu-satunya** stall yang disebabkan data.

### 3. Siklus 6 juga: `sub` ikut `—`

`sub` tidak punya masalah data dengan `lw` (ia butuh `x28`, hasil `add`). Tapi karena hazard
unit membekukan PC dan IF/ID, seluruh front-end berhenti satu siklus. Akibatnya `sub` baru masuk
ID di siklus 7, dan `addi x30` baru di-*fetch* di siklus 7 (bukan 6).

> [!important] Kalimat yang tepat
> "Satu stall load-use menunda **seluruh** instruksi di belakangnya satu siklus. `sub` hanya
> korban antrean, bukan penyebab."

### 4. Siklus 12–14: `ecall` ditahan dua siklus

`addi x17, x0, 10` menulis `a7` dan baru sampai WB di siklus **13**. `ecall` sudah di EX di
siklus 12. Karena `ecall` dianggap bergantung pada semua register, hazard unit menahannya
sampai tidak ada penulisan yang tertunda: siklus 13 (MEM) dan 14 (WB) → dua `—`.

Penjelasan mekanismenya ada di [[03-hazard-dan-forwarding]].

## Kenapa 17, bukan 18

- Instruksi terakhir (`ecall`) selesai **WB di siklus 16**.
- Jumlah siklus = 16 + 1 = **17**.
- Dialog Ripes menampilkan kolom 0–17 (18 kolom) karena lebar rekaman default-nya 18 siklus,
  bukan karena programnya butuh 18. Kolom terakhir kosong.

## Cocokkan dengan rumus

```
ideal          = 10 + (5 − 1)        = 14
load-use       =                      1
ecall          =                      2
------------------------------------------
total          =                     17
CPI            = 17 / 10             = 1,70
```

Kalau ada yang bertanya "dari mana angka 14?", jawabannya ada di [[02-pipeline-5-tahap]].

## Latihan

1. Kalau `ecall` ditempatkan 4 instruksi setelah `li a7, 10`, berapa stall yang tersisa?
2. Kalau `sub` dihapus dari program, apakah stall load-use hilang?
3. Di siklus berapa `sw` menulis memori, dan kenapa itu tidak menambah stall?

<details>
<summary>Jawaban</summary>

1. Kemungkinan **0**: saat `ecall` di EX, `addi x17` sudah lewat WB sehingga tidak ada penulisan
   tertunda. Yang ditunggu hazard unit adalah penulisan yang masih di MEM/WB, bukan jarak tetap.
2. Tidak. Stall load-use disebabkan `lw` → `add`; `sub` hanya ikut tertahan. Menghapus `sub`
   memindahkan `addi x30` satu siklus lebih awal, tetapi stall `add` tetap ada.
3. `sw` menulis memori di siklus **11**. Ia tidak menambah stall karena tidak ada instruksi
   setelahnya yang membaca alamat itu, dan `sw` tidak menulis register.

</details>

→ Lanjut: [[06-kegagalan-senyap]]
