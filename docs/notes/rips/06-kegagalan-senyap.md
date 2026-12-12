---
title: Kegagalan Senyap
tags:
  - oak
  - ripes
  - hazard
aliases:
  - Kegagalan Senyap
  - NO_HZ
---

# 06 · Kegagalan senyap: `RV32_5S_NO_HZ`

[[00-peta-bacaan|← Peta bacaan]]

## Apa yang terjadi

Model `5-stage processor w/o hazard detection` punya forwarding tetapi **tidak** punya unit yang
mendeteksi hazard. Hasilnya: program selesai lebih cepat, tetapi salah.

![[ripes-no-hazard.png]]

![[ripes-no-hazard-pipeline.png]]

> [!note] Dua gambar di atas
> Kiri/atas: dialog peringatan `Unknown system call in register 'a7': 0`, dengan panel register
> dan *Execution info* (10 siklus, 6 instruksi). Bawah: grid pipeline yang **tidak punya satu pun
> sel `-`** — bandingkan dengan [[05-membaca-grid-pipeline]] yang punya tiga.

## Rantai kejadiannya

| Siklus | 9 | 10 | 11 | 12 |
|---|---|---|---|---|
| `addi x17, x0, 10` (isi `a7`) | IF | ID | EX | MEM → WB siklus 13 |
| `ecall` | | IF | ID | EX — tapi `a7` masih **0** |

Tanpa hazard unit, `ecall` tidak menunggu penulisan `a7` selesai. Saat dieksekusi, `a7` masih
0 → Ripes menganggapnya syscall nomor 0 → **tidak dikenal** → simulasi berhenti di siklus 10
dengan 6 instruksi selesai.

Di GUI, satu-satunya tanda adalah dialog peringatan. Konsol bahkan **masih menampilkan**
`Program exited with code: 0` — jangan tertipu: yang berhenti adalah simulasinya, bukan program
yang selesai dengan benar.

## Kenapa `x28` = `0x1000000f` (dan kenapa itu bukan sampah acak)

Ini bagian yang paling sering ditanya, dan jawabannya rapi:

1. `lw x7, 4(x5)` menghitung alamat `a[1]` di ALU: `0x10000000 + 4 = 0x10000004`.
2. Data hasil load baru muncul setelah tahap MEM.
3. Tanpa hazard unit, `add` mengambil nilai yang **sedang ada di jalur forwarding**, yaitu hasil
   ALU `lw` — **alamatnya**, bukan isinya: `x7` = `0x10000004`.
4. `add x28, x6, x7` = `11 + 0x10000004` = **`0x1000000f`**.
5. `sub x29` = `0x1000000f − 11` = `0x10000004` — alamat itu muncul lagi.

Jadi angka salahnya adalah **alamat array**, bukan nilai acak. Itu bukti bahwa yang gagal adalah
*forwarding tanpa interlock*: kabelnya menyambung, tetapi menyambung ke nilai yang belum siap.

> [!important] Kalimat untuk sidang
> "Tanpa hazard unit, forwarding tetap bekerja — justru karena itu hasilnya salah. Ia meneruskan
> hasil ALU `lw`, yaitu alamat `0x10000004`, seolah-olah itu data yang dimuat. `11 + 0x10000004`
> = `0x1000000f`, persis nilai yang muncul."

## Kenapa ini berbahaya

| Kegagalan keras (crash) | Kegagalan senyap (ini) |
|---|---|
| langsung terlihat | tidak terlihat |
| program berhenti | program "berhasil" |
| mudah dilacak | baru ketahuan saat hasilnya dipakai |

Di CPU nyata, mekanisme ini setara dengan membaca register yang belum di-*commit*. Karena tidak
ada exception, satu-satunya cara menemukannya adalah **memeriksa nilai**, bukan menunggu error.

## Cara mendeteksi di dunia nyata

1. **Uji nilai, bukan hanya "program selesai".** Program kita memeriksa `x28 = 33`; tanpa
   pemeriksaan itu, versi salah akan lolos.
2. **Bandingkan dua model.** Inilah gunanya desain 2×2 di [[04-eksperimen-hazard]]: model tanpa
   hazard unit berfungsi sebagai *referensi negatif*.
3. **Assertion di kode.** `assert t3 == 33` akan menghentikan program pada run yang salah.
4. **Verifikasi formal / model checking** untuk blok kritis — di luar cakupan laporan, tetapi
   layak disebut kalau ditanya "lalu bagaimana mencegahnya?".

## Ringkasan angka

| Model | Siklus | Instruksi | `x28` | `a7` saat `ecall` |
|---|---|---|---|---|
| `RV32_5S` | 17 | 10 | `0x21` (33) ✔ | 10 ✔ |
| `RV32_5S_NO_HZ` | 10 | 6 | `0x1000000f` ✘ | 0 ✘ |

Kontras inilah inti Bab 2 laporan: **hazard unit bukan memperlambat, tetapi membuat hasilnya
benar** — dan itu pertukaran yang selalu layak diambil.

→ Lanjut: [[07-skenario-pendukung]]
