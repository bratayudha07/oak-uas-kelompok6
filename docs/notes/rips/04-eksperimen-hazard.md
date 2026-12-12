---
title: Eksperimen Hazard
tags:
  - oak
  - ripes
  - eksperimen
aliases:
  - Eksperimen Hazard
  - Desain 2x2
---

# 04 · Eksperimen hazard: apa yang diuji dan bagaimana

[[00-peta-bacaan|← Peta bacaan]]

## Tujuan

Menunjukkan tiga hal sekaligus dengan **satu program**:

1. hazard benar-benar terjadi (ada siklus stall),
2. hazard ditangani dengan benar (hasil sesuai),
3. kalau tidak ditangani, hasilnya **salah tanpa error**.

Poin 3 yang membuat eksperimen ini layak masuk laporan: kegagalan senyap lebih berbahaya
daripada crash.

## Program uji

`sim/asm/hazard_loaduse.S` — 8 baris assembly, menjadi **10 instruksi mesin**.

```asm
.data
arr: .word 11, 22, 33, 44
.text
main:
    la   t0, arr        # -> auipc + addi   (2 instruksi)
    lw   t1, 0(t0)      # a[0] = 11
    lw   t2, 4(t0)      # a[1] = 22
    add  t3, t1, t2     # load-use hazard terhadap t2
    sub  t4, t3, t1     # ALU -> ALU, cukup forwarding
    addi t5, t4, 5      # 27
    sw   t5, 8(t0)      # simpan agar hasilnya terlihat
    li   a7, 10         # -> addi x17, x0, 10
    ecall               # exit
```

Kenapa harus ada `sw` dan `ecall`? Karena tanpa keduanya, program tidak punya "pengamat":
`sw` membuat hasil terlihat di memori, `ecall` membuat simulasi berhenti sendiri. Tanpa
`li a7, 10; ecall`, Ripes akan berputar selamanya dan tidak pernah menulis laporan.

## Desain 2 × 2: satu variabel tiap kali

Program yang sama dijalankan pada empat model. Yang berubah hanya dua saklar di dalam CPU:

| | **hazard unit aktif** | **hazard unit dimatikan** |
|---|---|---|
| **forwarding aktif** | `RV32_5S`<br>17 siklus · **benar** | `RV32_5S_NO_HZ`<br>10 siklus · **salah** |
| **forwarding dimatikan** | `RV32_5S_NO_FW`<br>28 siklus · **benar** | `RV32_5S_NO_FW_HZ`<br>10 siklus · **salah** |

Cara membacanya:

- **Hazard unit menentukan benar/salah.** Tanpa dia, CPU tidak tahu harus menunggu.
- **Forwarding menentukan cepat/lambat.** Tanpa dia, hazard unit menunggu sampai hasil benar-benar
  ditulis ke register file.

Dua model tambahan untuk pembanding:

| Model | Arti | Hasil |
|---|---|---|
| `RV32_6S_DUAL` | pipeline 6 tahap, dua instruksi per siklus | 18 siklus, benar |
| `RV32_5S` + NOP | program diperbaiki manual (1 `nop`) | 17 siklus, 11 instruksi |

## Tabel hasil lengkap (angka yang dipakai di laporan)

| Model | Siklus | Instruksi retire | CPI | x28 (t3) |
|---|---|---|---|---|
| `RV32_5S` | 17 | 10 | 1,70 | 33 ✔ |
| `RV32_5S_NO_FW` | 28 | 10 | 2,80 | 33 ✔ |
| `RV32_5S_NO_HZ` | 10 | 6 | 1,67 | `0x1000000f` ✘ |
| `RV32_5S_NO_FW_HZ` | 10 | 6 | 1,67 | `0x1000000f` ✘ |
| `RV32_6S_DUAL` | 18 | 10 | 1,80 | 33 ✔ |
| `RV32_5S` + NOP | 17 | 11 | 1,55 | 33 ✔ |

> [!warning] Dua angka yang sering disalahartikan
> 1. **10 siklus** pada `NO_HZ` bukan prestasi — programnya berhenti di tengah, hanya 6
>    instruksi selesai.
> 2. **NOP 17 siklus** menunjukkan NOP tidak mempercepat apa pun. Ia hanya "mengisi" slot yang
>    memang sudah ada.

## Cara menjalankan sendiri

### Lewat CLI (angka)

```bash
ripes --mode cli --src "$PWD/sim/asm/hazard_loaduse.S" -t asm \
      --proc RV32_5S --json --all --timeout 20000 \
      --output "$PWD/sim/reports/hazard_loaduse.RV32_5S.json"
```

Ganti `--proc` untuk mengulang baris tabel: `RV32_5S_NO_FW`, `RV32_5S_NO_HZ`,
`RV32_5S_NO_FW_HZ`, `RV32_6S_DUAL`.

Semua sekaligus:

```bash
bash sim/run_all.sh      # 24 run, menulis sim/reports/summary.csv
```

> [!caution] Jebakan yang sudah terverifikasi
> - `--src` dan `--output` **harus path absolut** (wrapper Ripes berpindah direktori).
> - `--output` **tidak** membuat folder induk; `mkdir -p sim/reports` dulu.
> - Program harus berakhir dengan `li a7, 10` + `ecall`, kalau tidak simulasi tidak berhenti.
> - Simulasi cache selalu berakhir `double free` (exit 134) **setelah** laporan ditulis. Periksa
>   berkasnya, bukan kode keluarnya.
> - Tambahkan `--timeout` sebagai jaring pengaman.

### Lewat GUI (tangkapan layar / demonstrasi)

1. Buka `sim/asm/hazard_loaduse.S` dengan **Ctrl+O**.
2. Tetap di tab **Processor**; status bar harus menulis `5-stage processor · ISA: RV32IM`.
3. **F8** = jalankan sampai selesai (`F5` hanya satu siklus — ini jebakan yang bikin bingung).
4. Klik ikon paling kanan di toolbar (glyph spreadsheet) = *Show pipeline diagram*.
5. Untuk versi salah: ganti model ke `w/o hazard detection` (ikon chip di kiri), **F3** reset,
   lalu **F8**.

Shortcut terverifikasi Ripes 2.3.1: `F3` reset · `F4` reverse · `F5` satu clock · `F6`
auto-clock · `F8` run.

## Apa yang harus dicatat

| Untuk laporan | Sumber |
|---|---|
| siklus, instruksi retire, CPI, IPC | berkas `*.txt` atau panel *Execution info* |
| grid pipeline | `sim/reports/hazard_loaduse.RV32_5S.txt` atau dialog pipeline diagram |
| nilai register (bukti benar/salah) | blok "register values" di `*.txt`, atau panel *Registers* |
| tangkapan layar | `evidence/lab/` |

> [!tip] Aturan emas
> Setiap angka di laporan harus bisa dilacak ke satu berkas di `sim/reports/` atau satu
> tangkapan di `evidence/lab/`. Kalau tidak bisa, jangan tulis angkanya.

→ Lanjut: [[05-membaca-grid-pipeline]]
